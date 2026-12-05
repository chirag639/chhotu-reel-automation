"""Build one episode: spec -> voice -> frames -> mix -> mp4 (+ thumbnail)."""
import json, os, subprocess, time
from . import tts, audio
from .scene import Renderer, W, H, FPS

START, GAP = 0.45, 0.12


def _token_times(n_tokens, wt):
    """Map n caption tokens onto the TTS word times (handles count mismatches)."""
    if not wt:
        return [0.0] * n_tokens
    if n_tokens == len(wt):
        return list(wt)
    if n_tokens == 1:
        return [wt[0]]
    out = []
    for j in range(n_tokens):
        p = j * (len(wt) - 1) / (n_tokens - 1)
        i = int(p)
        f = p - i
        out.append(wt[i] if i + 1 >= len(wt) else wt[i] * (1 - f) + wt[i + 1] * f)
    return out


def chunks_for(lines, TT, LE, total):
    chunks = []
    for i, l in enumerate(lines):
        rom = l['cap'].split()
        hi = set(l.get('hi', []))
        toks = [(r, TT[i][j]) for j, r in enumerate(rom) if r != '_']
        cur, groups = [], []
        for r, t in toks:
            if cur and (len(cur) >= 3 or sum(len(x[0]) for x in cur) + len(r) > 14):
                groups.append(cur)
                cur = []
            cur.append((r, t))
        if cur:
            groups.append(cur)
        for g in groups:
            chunks.append({'w': [x[0] for x in g], 't': g[0][1] - 0.04, 'hi': hi, 'line': i})
    for n, c in enumerate(chunks):
        le = LE[c['line']] + 0.25
        if n + 1 < len(chunks):
            nx = chunks[n + 1]
            c['end'] = nx['t'] if (nx['line'] == c['line'] or nx['t'] - le < 0.45) else le
        else:
            c['end'] = total
    return chunks


def build(spec, workdir, out_mp4, fake_tts=False, log=print, crf=20):
    os.makedirs(workdir, exist_ok=True)
    lines = spec['lines']
    t_start = time.time()
    log(f"voice: {len(lines)} lines")
    clips = tts.synth_lines([l['say'] for l in lines], os.path.join(workdir, 'vo'), fake=fake_tts)
    LS, TT, LE, DUR = [], [], [], []
    t = START
    for i, (path, wl) in enumerate(clips):
        end = wl[-1][0] + wl[-1][1]
        clip = end + 0.22
        wt = [t + w[0] for w in wl]
        n_tok = len(lines[i]['cap'].split())
        TT.append(_token_times(n_tok, wt))
        LS.append(t)
        LE.append(t + end)
        DUR.append(clip)
        t += clip + GAP
    total = t + spec.get('tail', 1.4)
    chunks = chunks_for(lines, TT, LE, total)
    R = Renderer(spec, TT, LS, total, chunks)
    nfr = int(total * FPS)
    log(f"render: {nfr} frames ({total:.1f}s)")
    silent = os.path.join(workdir, 'video.mp4')
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-pix_fmt', 'yuv420p', silent],
                         stdin=subprocess.PIPE)
    thumb_t = spec.get('thumb_t')
    if thumb_t is None:
        thumb_t = LS[min(len(LS) - 1, spec.get('thumb_line', 2))] + 0.8
    thumb = os.path.join(workdir, 'thumb.jpg')
    for f in range(nfr):
        im = R.frame(f / FPS)
        if abs(f / FPS - thumb_t) < 0.5 / FPS:
            im.save(thumb, quality=85)
        p.stdin.write(im.tobytes())
        if f % 300 == 0 and f:
            log(f"  frame {f}/{nfr}")
    p.stdin.close()
    p.wait()
    if not os.path.exists(thumb):
        R.frame(min(thumb_t, total - 0.1)).save(thumb, quality=85)
    log("audio: mixing voice + music + sfx")
    wav = os.path.join(workdir, 'mix.wav')
    music_up = LS[min(len(LS) - 1, spec.get('music_up_line', 2))]
    audio.mix(wav, total, [(clips[i][0], LS[i], DUR[i]) for i in range(len(lines))], R.tl.sfx, music_up, seed=spec.get('seed', 0))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', silent, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-shortest',
                    '-movflags', '+faststart', out_mp4], check=True)
    log(f"done: {out_mp4} ({total:.1f}s) in {time.time() - t_start:.0f}s")
    return {'duration': round(total, 2), 'thumb': thumb, 'video': out_mp4}
