"""Orchestrator for the Chhotu vs Monsters Instagram series.

  python -m automation.run sync                 # read comments + stats, refresh dashboard
  python -m automation.run post                 # make + post the episode due now (used by cron)
  python -m automation.run post --episode D03-PM --now     # force one episode immediately
  python -m automation.run preview --episode D01-AM        # render only (no Instagram)
  python -m automation.run dashboard            # rebuild dashboard.json only
"""
import argparse, datetime as dt, json, os, re, shutil, subprocess, sys, time, traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from series import plan  # noqa: E402

IST = plan.IST
DATA = os.path.join(ROOT, 'docs', 'data')
THUMBS = os.path.join(ROOT, 'docs', 'thumbs')
STATE = os.path.join(DATA, 'state.json')
DASH = os.path.join(DATA, 'dashboard.json')
OUT = os.path.join(ROOT, 'out')
REPO = os.environ.get('GITHUB_REPOSITORY', 'chirag639/chhotu-reel-automation')
RELEASE = 'videos'
USER_RE = re.compile(r'^[A-Za-z0-9._]{1,30}$')


def now():
    return dt.datetime.now(IST)


def iso(d=None):
    return (d or now()).isoformat(timespec='seconds')


# ------------------------------------------------------------------ state
def load():
    if os.path.exists(STATE):
        with open(STATE) as f:
            s = json.load(f)
    else:
        s = {}
    s.setdefault('account', {})
    s.setdefault('followers_history', [])
    s.setdefault('episodes', {})
    s.setdefault('users', {})
    s.setdefault('seen_comments', [])
    s.setdefault('series_media', [])
    s.setdefault('shield_history', [])
    s.setdefault('log', [])
    s.setdefault('blocklist', [])
    return s


def save(s):
    os.makedirs(DATA, exist_ok=True)
    s['seen_comments'] = s['seen_comments'][-30000:]
    s['log'] = s['log'][-300:]
    s['followers_history'] = s['followers_history'][-400:]
    with open(STATE, 'w') as f:
        json.dump(s, f, ensure_ascii=False, indent=1)
    write_dashboard(s)


def log(s, msg, level='info'):
    line = {'t': iso(), 'level': level, 'msg': msg}
    s['log'].append(line)
    print(f"[{line['t']}] {level.upper()}: {msg}", flush=True)


def git_push(msg):
    """Commit docs/ so the dashboard shows live progress (only inside GitHub Actions)."""
    if os.environ.get('GITHUB_ACTIONS') != 'true':
        return
    try:
        subprocess.run(['git', 'add', 'docs'], cwd=ROOT, check=True)
        if subprocess.run(['git', 'diff', '--cached', '--quiet'], cwd=ROOT).returncode == 0:
            return
        subprocess.run(['git', 'commit', '-m', f'{msg} [skip ci]'], cwd=ROOT, check=True, capture_output=True)
        for k in range(4):
            subprocess.run(['git', 'pull', '--rebase', '-X', 'ours', 'origin', 'main'], cwd=ROOT, capture_output=True)
            if subprocess.run(['git', 'push', 'origin', 'HEAD:main'], cwd=ROOT, capture_output=True).returncode == 0:
                return
            time.sleep(3)
    except Exception as e:
        print('git push failed:', e)


# ------------------------------------------------------------------ instagram
def ig_client(s):
    tok = os.environ.get('IG_ACCESS_TOKEN', '').strip()
    if not tok:
        return None
    from automation.instagram import IG
    try:
        return IG(tok, user_id=os.environ.get('IG_USER_ID') or None)
    except Exception as e:
        log(s, f'Instagram connection failed: {e}', 'error')
        s['account']['connected'] = False
        s['account']['error'] = str(e)
        return None


def clean_username(u, own):
    if not u:
        return None
    u = u.strip().lstrip('@')
    if not USER_RE.match(u) or u.lower() == (own or '').lower():
        return None
    return '@' + u


def sync(s, ig=None):
    ig = ig or ig_client(s)
    if not ig:
        s['account']['connected'] = False
        log(s, 'Instagram not connected yet (add IG_ACCESS_TOKEN secret) - skipping comment sync', 'warn')
        return False
    acc = ig.account()
    own = acc.get('username', '')
    s['account'].update({'connected': True, 'username': own, 'followers': acc.get('followers_count'),
                         'media_count': acc.get('media_count'), 'updated': iso(), 'error': None})
    s['followers_history'].append([iso(), acc.get('followers_count')])
    media = ig.recent_media(50)
    ids = set(s['series_media'])
    for m in media:
        if plan.TAG.lower() in (m.get('caption') or '').lower():
            ids.add(m['id'])
    s['series_media'] = sorted(ids)
    seen = set(s['seen_comments'])
    new_users, new_comments = 0, 0
    by_id = {m['id']: m for m in media}
    for mid in s['series_media']:
        try:
            cs = ig.comments(mid)
        except Exception as e:
            log(s, f'comments for {mid} failed: {e}', 'warn')
            continue
        for c in cs:
            if c['id'] in seen:
                continue
            seen.add(c['id'])
            s['seen_comments'].append(c['id'])
            u = clean_username(c.get('username'), own)
            if not u or any(b.lower() in u.lower() for b in s.get('blocklist', [])):
                continue
            new_comments += 1
            rec = s['users'].get(u)
            ts = c.get('timestamp') or iso()
            if rec is None:
                rec = s['users'][u] = {'count': 0, 'first': ts, 'last': ts, 'featured': []}
                new_users += 1
            rec['count'] += 1
            rec['last'] = max(rec['last'], ts)
        # per-episode stats
        if mid in by_id:
            for eid, ep in s['episodes'].items():
                if ep.get('media_id') == mid:
                    ep['likes'] = by_id[mid].get('like_count')
                    ep['comments'] = by_id[mid].get('comments_count')
    log(s, f"Synced @{own}: {acc.get('followers_count')} followers, {new_comments} new comments, {new_users} new team members "
           f"({len(s['users'])} total)")
    return True


# ------------------------------------------------------------------ ctx for episodes
def ranked_users(s):
    return sorted(s['users'].items(), key=lambda kv: (-kv[1]['count'], kv[1]['first']))


def build_ctx(s, ep):
    users = ranked_users(s)
    ctx = {}
    if ep['kind'] == 'pm':
        new = [u for u, r in users if not r['featured']][:12]
        fill = [u for u, r in users if r['featured']][:12]
        # shield: most comments since the previous PM episode, preferring someone who hasn't had it
        prev = [e for e in s['episodes'].values() if e.get('kind') == 'pm' and e.get('posted_at')]
        since = max((e['posted_at'] for e in prev), default='')
        recent = [(u, r) for u, r in users if r['last'] >= since] or users
        top = None
        for u, r in recent:
            if u not in s['shield_history']:
                top = u
                break
        if top is None and users:
            top = users[0][0]
        ctx.update({'new_names': new, 'fill_names': fill, 'top_name': top})
    elif ep['kind'] in ('finale', 'thanks'):
        ctx['all_names'] = [u for u, r in users][:40]
        ctx['top_name'] = users[0][0] if users else None
        ctx['leaderboard'] = [[u, r['count']] for u, r in users[:8]]
    return ctx


def mark_featured(s, ep, ctx):
    for u in ctx.get('new_names', []):
        if u in s['users'] and ep['id'] not in s['users'][u]['featured']:
            s['users'][u]['featured'].append(ep['id'])
    if ctx.get('top_name') and ep['kind'] == 'pm':
        s['shield_history'].append(ctx['top_name'])


# ------------------------------------------------------------------ video
def gh_release_upload(path, name, s):
    if not os.environ.get('GH_TOKEN'):
        return None
    try:
        if subprocess.run(['gh', 'release', 'view', RELEASE, '-R', REPO], capture_output=True).returncode != 0:
            subprocess.run(['gh', 'release', 'create', RELEASE, '-R', REPO, '--title', 'Episode videos',
                            '--notes', 'Rendered episodes of Chhotu vs Monsters (auto-uploaded).'], check=True, capture_output=True)
        dst = os.path.join(os.path.dirname(path), name)
        if dst != path:
            shutil.copy(path, dst)
        subprocess.run(['gh', 'release', 'upload', RELEASE, dst, '--clobber', '-R', REPO], check=True, capture_output=True)
        return f'https://github.com/{REPO}/releases/download/{RELEASE}/{name}'
    except subprocess.CalledProcessError as e:
        log(s, f'release upload failed: {e.stderr.decode()[:200] if e.stderr else e}', 'warn')
        return None


def render(s, ep, ctx, fake_tts=False, preview=False):
    from engine import build as B
    spec = plan.make_spec(ep, ctx)
    work = os.path.join(OUT, ep['id'])
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(work, exist_ok=True)
    out = os.path.join(OUT, f"{ep['id']}.mp4")
    res = B.build(spec, work, out, fake_tts=fake_tts, log=lambda m: print('  ' + m, flush=True))
    os.makedirs(THUMBS, exist_ok=True)
    from PIL import Image
    Image.open(res['thumb']).resize((360, 640)).save(os.path.join(THUMBS, f"{ep['id']}.jpg"), quality=80)
    name = f"{'preview-' if preview else ''}{ep['id']}.mp4"
    url = gh_release_upload(out, name, s)
    return spec, out, url, res


# ------------------------------------------------------------------ commands
def due_episode(s, t):
    for ep in plan.schedule():
        pa = dt.datetime.fromisoformat(ep['post_at'])
        st = s['episodes'].get(ep['id'], {}).get('status')
        if st == 'posted':
            continue
        if pa - dt.timedelta(minutes=70) <= t <= pa + dt.timedelta(minutes=150):
            return ep
    return None


def ep_by_id(eid):
    for ep in plan.schedule():
        if ep['id'] == eid:
            return ep
    raise SystemExit(f'unknown episode {eid}')


def cmd_post(args):
    s = load()
    ep = ep_by_id(args.episode) if args.episode else due_episode(s, now())
    if not ep:
        log(s, 'No episode due right now.')
        mark_missed(s)
        save(s)
        git_push('dashboard update')
        return
    rec = s['episodes'].setdefault(ep['id'], {})
    if rec.get('status') == 'posted' and not args.force:
        log(s, f"{ep['id']} already posted - nothing to do")
        save(s)
        return
    rec.update({'kind': ep['kind'], 'status': 'rendering', 'started': iso(), 'error': None})
    log(s, f"Making episode {ep['id']} ({ep['title']})")
    ig = ig_client(s)
    try:
        if ig:
            sync(s, ig)
    except Exception as e:
        log(s, f'sync failed: {e}', 'warn')
    save(s)
    git_push(f"{ep['id']}: rendering")
    ctx = build_ctx(s, ep)
    try:
        spec, path, url, res = render(s, ep, ctx, fake_tts=args.fake_tts)
    except Exception as e:
        rec.update({'status': 'failed', 'error': f'render: {e}'})
        log(s, f"{ep['id']} render failed: {e}\n{traceback.format_exc()[-600:]}", 'error')
        save(s)
        git_push(f"{ep['id']}: failed")
        raise SystemExit(1)
    rec.update({'status': 'ready', 'video_url': url, 'thumb': f"thumbs/{ep['id']}.jpg", 'duration': res['duration'],
                'caption': spec['caption'], 'names': ctx.get('new_names', []), 'top': ctx.get('top_name')})
    log(s, f"{ep['id']} video ready ({res['duration']}s)")
    save(s)
    git_push(f"{ep['id']}: ready")
    if args.no_post:
        return
    if not ig:
        rec['status'] = 'ready'
        log(s, f"{ep['id']}: Instagram not connected - video saved for manual posting", 'warn')
        save(s)
        git_push(f"{ep['id']}: ready (manual)")
        return
    pa = dt.datetime.fromisoformat(ep['post_at'])
    wait = (pa - now()).total_seconds()
    if wait > 0 and not args.now:
        log(s, f"Waiting {int(wait // 60)} min until {pa.strftime('%d %b %I:%M %p')} IST to post")
        save(s)
        git_push(f"{ep['id']}: scheduled")
        time.sleep(min(wait, 75 * 60))
    rec['status'] = 'posting'
    save(s)
    try:
        mid, link = ig.publish_reel(path, spec['caption'], fallback_url=url, log=lambda m: log(s, m))
    except Exception as e:
        rec.update({'status': 'failed', 'error': f'instagram: {e}'})
        log(s, f"{ep['id']} Instagram post failed: {e}", 'error')
        save(s)
        git_push(f"{ep['id']}: post failed")
        raise SystemExit(1)
    rec.update({'status': 'posted', 'media_id': mid, 'permalink': link, 'posted_at': iso()})
    if mid not in s['series_media']:
        s['series_media'].append(mid)
    mark_featured(s, ep, ctx)
    log(s, f"{ep['id']} posted on Instagram: {link}")
    save(s)
    git_push(f"{ep['id']}: posted")


def cmd_preview(args):
    s = load()
    ep = ep_by_id(args.episode)
    ctx = build_ctx(s, ep)
    if not ctx.get('new_names') and ep['kind'] == 'pm' and args.demo_names:
        ctx.update({'new_names': ['@team_chhotu', '@aapka_naam', '@new_yodha'], 'top_name': '@team_chhotu'})
    log(s, f"Preview render {ep['id']}")
    spec, path, url, res = render(s, ep, ctx, fake_tts=args.fake_tts, preview=True)
    rec = s['episodes'].setdefault(ep['id'], {})
    rec['preview_url'] = url
    rec.setdefault('thumb', f"thumbs/{ep['id']}.jpg")
    log(s, f"Preview {ep['id']} done ({res['duration']}s) {url or path}")
    save(s)
    git_push(f"preview {ep['id']}")


def mark_missed(s):
    t = now()
    for ep in plan.schedule():
        pa = dt.datetime.fromisoformat(ep['post_at'])
        rec = s['episodes'].get(ep['id'], {})
        if t > pa + dt.timedelta(minutes=150) and rec.get('status') not in ('posted', 'missed'):
            if rec.get('status') in (None, 'scheduled'):
                s['episodes'].setdefault(ep['id'], {})['status'] = 'missed'


def cmd_sync(args):
    s = load()
    try:
        sync(s)
    except Exception as e:
        log(s, f'sync failed: {e}', 'error')
    mark_missed(s)
    save(s)
    git_push('sync comments + stats')


def cmd_dashboard(args):
    s = load()
    save(s)


# ------------------------------------------------------------------ dashboard json
def write_dashboard(s):
    t = now()
    sched = plan.schedule()
    eps = []
    nxt = None
    for ep in sched:
        rec = s['episodes'].get(ep['id'], {})
        st = rec.get('status') or ('scheduled' if dt.datetime.fromisoformat(ep['post_at']) > t else 'missed')
        e = {'id': ep['id'], 'kind': ep['kind'], 'day': ep['day'], 'title': ep['title'], 'boss': ep['boss'], 'post_at': ep['post_at'],
             'status': st}
        for k in ('permalink', 'video_url', 'preview_url', 'thumb', 'duration', 'likes', 'comments', 'names', 'top', 'error', 'posted_at'):
            if rec.get(k) is not None:
                e[k] = rec[k]
        eps.append(e)
        if nxt is None and st in ('scheduled', 'rendering', 'ready') and dt.datetime.fromisoformat(ep['post_at']) > t - dt.timedelta(minutes=30):
            nxt = e
    users = ranked_users(s)
    posted = [e for e in eps if e['status'] == 'posted']
    keys = max([e['day'] for e in posted if e['kind'] == 'pm'] or [0])
    d = {
        'updated': iso(t), 'repo': REPO, 'tag': plan.TAG, 'slots': ['12:30 PM', '7:30 PM'],
        'account': s['account'], 'followers_history': s['followers_history'][-60:],
        'next': nxt, 'episodes': eps,
        'team': [{'name': u, 'count': r['count'], 'featured': len(r['featured']) > 0} for u, r in users[:60]],
        'team_total': len(users), 'keys': keys, 'keys_total': plan.DAYS,
        'monsters_left': plan.monsters_left(keys) if keys else plan.TOTAL_MONSTERS,
        'posted': len(posted), 'total_episodes': len(eps),
        'log': s['log'][-60:][::-1],
    }
    with open(DASH, 'w') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['sync', 'post', 'preview', 'dashboard'])
    ap.add_argument('--episode')
    ap.add_argument('--now', action='store_true', help='post immediately, do not wait for the slot time')
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--no-post', action='store_true')
    ap.add_argument('--fake-tts', action='store_true')
    ap.add_argument('--demo-names', action='store_true')
    a = ap.parse_args()
    {'sync': cmd_sync, 'post': cmd_post, 'preview': cmd_preview, 'dashboard': cmd_dashboard}[a.cmd](a)


if __name__ == '__main__':
    main()
