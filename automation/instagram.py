"""Minimal Instagram Graph API client: account stats, comments, Reel publishing (resumable upload)."""
import os, time
import requests


class IGError(RuntimeError):
    pass


class IG:
    def __init__(self, token, user_id=None, host=None, version=None):
        self.token = token.strip()
        self.ver = version or os.environ.get('IG_API_VERSION') or 'v23.0'
        if host:
            self.host = host
        else:
            # Facebook-login tokens start with "EAA"; Instagram-login tokens start with "IG"
            self.host = 'graph.facebook.com' if self.token.startswith('EAA') else 'graph.instagram.com'
        self.base = f'https://{self.host}/{self.ver}'
        self.user_id = user_id or self._discover_user_id()

    # ------------------------------------------------------------ http
    def _check(self, r):
        try:
            j = r.json()
        except Exception:
            raise IGError(f'HTTP {r.status_code}: {r.text[:300]}')
        if r.status_code >= 400 or 'error' in j:
            e = j.get('error', {})
            raise IGError(f"{e.get('type', 'Error')} {e.get('code', r.status_code)}: {e.get('message', r.text[:300])}")
        return j

    def get(self, path, **params):
        params['access_token'] = self.token
        url = path if path.startswith('http') else self.base + path
        for k in range(3):
            try:
                return self._check(requests.get(url, params=params, timeout=60))
            except requests.RequestException as e:
                if k == 2:
                    raise IGError(str(e))
                time.sleep(3 * (k + 1))

    def post(self, path, **data):
        data['access_token'] = self.token
        return self._check(requests.post(self.base + path, data=data, timeout=120))

    # ------------------------------------------------------------ account
    def _discover_user_id(self):
        if self.host == 'graph.instagram.com':
            me = self.get('/me', fields='user_id,username')
            return str(me.get('user_id') or me['id'])
        acc = self.get('/me/accounts', fields='instagram_business_account{id,username}')
        for p in acc.get('data', []):
            iba = p.get('instagram_business_account')
            if iba:
                return iba['id']
        raise IGError('No Instagram professional account linked to this Facebook token. Set IG_USER_ID.')

    def account(self):
        return self.get(f'/{self.user_id}', fields='username,followers_count,media_count')

    def recent_media(self, limit=40):
        j = self.get(f'/{self.user_id}/media', fields='id,caption,permalink,timestamp,like_count,comments_count,media_product_type', limit=limit)
        return j.get('data', [])

    def media_stats(self, media_id):
        return self.get(f'/{media_id}', fields='like_count,comments_count,permalink')

    def comments(self, media_id, max_pages=20):
        out = []
        j = self.get(f'/{media_id}/comments', fields='id,text,username,timestamp', limit=50)
        pages = 0
        while True:
            out += j.get('data', [])
            nxt = j.get('paging', {}).get('next')
            pages += 1
            if not nxt or pages >= max_pages:
                break
            j = self._check(requests.get(nxt, timeout=60))
        return out

    # ------------------------------------------------------------ publishing
    def publish_reel(self, path, caption, fallback_url=None, log=print, wait_s=900):
        size = os.path.getsize(path)
        cid = None
        try:
            r = self.post(f'/{self.user_id}/media', media_type='REELS', upload_type='resumable', caption=caption, share_to_feed='true')
            cid = r['id']
            uri = r.get('uri') or f'https://rupload.facebook.com/ig-api-upload/{self.ver}/{cid}'
            log(f'IG: container {cid} created, uploading {size / 1e6:.1f} MB')
            with open(path, 'rb') as f:
                up = requests.post(uri, headers={'Authorization': f'OAuth {self.token}', 'offset': '0', 'file_size': str(size)},
                                   data=f, timeout=900)
            if up.status_code >= 400:
                raise IGError(f'upload HTTP {up.status_code}: {up.text[:300]}')
        except IGError as e:
            if not fallback_url:
                raise
            log(f'IG: resumable upload failed ({e}); trying video_url')
            r = self.post(f'/{self.user_id}/media', media_type='REELS', video_url=fallback_url, caption=caption, share_to_feed='true')
            cid = r['id']
        t0 = time.time()
        while True:
            st = self.get(f'/{cid}', fields='status_code,status')
            code = st.get('status_code')
            if code == 'FINISHED':
                break
            if code in ('ERROR', 'EXPIRED'):
                raise IGError(f"processing {code}: {st.get('status')}")
            if time.time() - t0 > wait_s:
                raise IGError('processing timeout')
            time.sleep(10)
        log('IG: processing finished, publishing')
        pub = None
        for k in range(5):
            try:
                pub = self.post(f'/{self.user_id}/media_publish', creation_id=cid)
                break
            except IGError as e:
                if k == 4:
                    raise
                log(f'IG: publish retry ({e})')
                time.sleep(15)
        mid = pub['id']
        link = None
        try:
            link = self.get(f'/{mid}', fields='permalink').get('permalink')
        except IGError:
            pass
        return mid, link

    def refresh_token(self):
        if self.host != 'graph.instagram.com':
            return None
        j = self._check(requests.get('https://graph.instagram.com/refresh_access_token',
                                     params={'grant_type': 'ig_refresh_token', 'access_token': self.token}, timeout=60))
        return j
