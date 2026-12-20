"""Free, local voiceover for every episode (Kokoro TTS, open-source, runs on CPU).

Usage:  python3 engine/voice.py episodes/epNNN
Reads   episodes/epNNN/narration.txt  (one narration line per row; "..." = pause; [tags] are dropped)
        A line that is exactly {huss}, {patryk} or {papa_fritas} plays the ORIGINAL meme sound from
        sounds/<name>.mp3 at that spot (owner's decision 2026-12-20) and adds its caption words.
Writes  episodes/epNNN/out/voice.mp3  and  episodes/epNNN/words.py  (WORDS + VO_END)

The channel voice is fixed: am_puck at speed 1.0. Never change it (consistency is the brand).
Model files (~350 MB) are downloaded from GitHub on first use into ~/.cache/kokoro.
"""
import os, re, sys, subprocess, urllib.request
import numpy as np, soundfile as sf

VOICE = 'am_puck'
SPEED = 1.0
LINE_GAP = 0.30      # silence between narration lines
DOTS_GAP = 0.45      # silence for "..."
CACHE = os.path.expanduser('~/.cache/kokoro')
URLS = {
    'kokoro-v1.0.onnx': 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx',
    'voices-v1.0.bin': 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin',
}

def ensure_models():
    os.makedirs(CACHE, exist_ok=True)
    for name, url in URLS.items():
        p = os.path.join(CACHE, name)
        if not os.path.exists(p) or os.path.getsize(p) < 1_000_000:
            print('downloading', name, flush=True)
            subprocess.run(['curl', '-sL', '-o', p, url], check=True)
    return [os.path.join(CACHE, n) for n in URLS]

def trim(a, sr, thr=0.01):
    idx = np.where(np.abs(a) > thr)[0]
    if len(idx) == 0: return a
    s = max(0, idx[0] - int(0.02 * sr)); e = min(len(a), idx[-1] + int(0.04 * sr))
    return a[s:e]

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEMES = {  # name: caption words spread over the clip
    'huss': ['Huss!', 'Huss!', 'Huss!'],
    'patryk': ['Patryk!'],
    'papa_fritas': ['Papa', 'fritas!'],
}

def meme_clip(name, sr):
    src = os.path.join(ROOT, 'sounds', name + '.mp3')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                         check=True, capture_output=True).stdout
    a = np.frombuffer(raw, np.float32).copy()
    return a / (np.max(np.abs(a)) + 1e-9) * 0.75

def main(ep):
    from kokoro_onnx import Kokoro
    model, voices = ensure_models()
    k = Kokoro(model, voices)
    lines = [l.strip() for l in open(os.path.join(ep, 'narration.txt')) if l.strip()]
    sr = 24000; t = 0.12; audio = [np.zeros(int(sr * t))]; words = []
    for li, line in enumerate(lines):
        m = re.fullmatch(r'\{(\w+)\}', line)
        if m and m.group(1) in MEMES:
            a = meme_clip(m.group(1), sr); d = len(a) / sr; caps = MEMES[m.group(1)]
            for ki, w in enumerate(caps):
                words.append((w, round(t + d * ki / len(caps), 3), round(t + d * (ki + 1) / len(caps) * 0.95, 3)))
            audio.append(a); audio.append(np.zeros(int(sr * LINE_GAP))); t += d + LINE_GAP
            continue
        line = re.sub(r'\[[^\]]*\]\s*', '', line).strip()
        chunks = [c.strip() for c in re.split(r'(?<=\.\.\.)\s+', line) if c.strip()]
        for ci, ch in enumerate(chunks):
            spoken = ch.replace('...', '.') if ch.endswith('...') else ch
            a, sr = k.create(spoken, voice=VOICE, speed=SPEED, lang='en-us')
            a = trim(np.asarray(a, dtype=np.float32), sr)
            d = len(a) / sr
            ws = ch.split(); L = [len(w) + 2 for w in ws]; tot = sum(L); x = t
            for w, l in zip(ws, L):
                dd = d * l / tot; words.append((w, round(x, 3), round(x + dd * 0.9, 3))); x += dd
            audio.append(a); t += d
            gap = DOTS_GAP if ch.endswith('...') else (LINE_GAP if ci == len(chunks) - 1 else 0.15)
            audio.append(np.zeros(int(sr * gap))); t += gap
    full = np.concatenate(audio)
    full = full / (np.max(np.abs(full)) + 1e-9) * 0.9
    os.makedirs(os.path.join(ep, 'out'), exist_ok=True)
    wav = os.path.join(ep, 'out', 'voice.wav')
    sf.write(wav, full, sr)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', wav, '-b:a', '192k', os.path.join(ep, 'out', 'voice.mp3')], check=True)
    with open(os.path.join(ep, 'words.py'), 'w') as f:
        f.write('WORDS = [\n' + ''.join(f'({w!r},{a},{b}),\n' for w, a, b in words) + ']\n')
        f.write(f'VO_END = {words[-1][2]}\n')
    print(f'ok: {len(lines)} lines, {len(words)} words, VO_END {words[-1][2]:.2f}s, voice {VOICE}')

if __name__ == '__main__':
    main(sys.argv[1])
