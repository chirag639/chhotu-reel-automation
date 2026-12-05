"""Hindi voiceover with word timings (Microsoft Edge neural voices via edge-tts, free)."""
import asyncio, json, os, subprocess

VOICE = os.environ.get('TTS_VOICE', 'hi-IN-MadhurNeural')
RATE = os.environ.get('TTS_RATE', '+22%')
PITCH = os.environ.get('TTS_PITCH', '+2Hz')


async def _one(text, path):
    import edge_tts
    c = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH, boundary='WordBoundary')
    words = []
    with open(path, 'wb') as f:
        async for ch in c.stream():
            if ch['type'] == 'audio':
                f.write(ch['data'])
            elif ch['type'] == 'WordBoundary':
                words.append([ch['offset'] / 1e7, ch['duration'] / 1e7, ch['text']])
    return words


async def _all(texts, workdir, retries=3):
    out = []
    for i, t in enumerate(texts):
        p = os.path.join(workdir, f'l{i:02d}.mp3')
        last = None
        for k in range(retries):
            try:
                w = await _one(t, p)
                if w:
                    out.append((p, w))
                    break
            except Exception as e:  # network hiccup
                last = e
                await asyncio.sleep(2 + 3 * k)
        else:
            raise RuntimeError(f'TTS failed for line {i}: {last}')
    return out


def _fake(texts, workdir):
    """Offline stand-in: silent clips with evenly spaced word times (for local tests)."""
    out = []
    for i, t in enumerate(texts):
        n = len(t.split())
        dur = 0.32 * n + 0.6
        p = os.path.join(workdir, f'l{i:02d}.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=mono', '-t', str(dur), p], check=True)
        out.append((p, [[0.09 + k * 0.32, 0.28, w] for k, w in enumerate(t.split())]))
    return out


def synth_lines(texts, workdir, fake=False):
    os.makedirs(workdir, exist_ok=True)
    if fake:
        return _fake(texts, workdir)
    return asyncio.run(_all(texts, workdir))
