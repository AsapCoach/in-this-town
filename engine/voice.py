"""Free, local voiceover for every episode (Kokoro TTS, open-source, runs on CPU).

Usage:  python3 engine/voice.py episodes/epNNN
Reads   episodes/epNNN/narration.txt  (one narration line per row; "..." = pause)
        Optional emotion tag at the start of a line (owner 2026-12-20): [excited] [angry] [loud]
        [sad] [whisper] [suspense] [confused] [neutral]. Untagged lines ending in "!" count as excited.
        A line that is exactly {helly} is the gag: an extremely deep, slowed "What the helly, bruv?"
        with a hard cut (owner 2026-12-20: once in every episode, right after the most absurd moment).
        Noodle the hamster has his own voice (owner 2026-12-21): the same deep, slowed voice as the gag.
        Write his speech as its own line starting with [noodle], e.g.  [noodle] Just one clap.
        Noodle is also the one who drops {helly} out of nowhere in every episode.
        A line that is exactly {huss}, {patryk} or {papa_fritas} plays the ORIGINAL meme sound from
        sounds/<name>.mp3 at that spot (owner's decision 2026-12-20) and adds its caption words.
Writes  episodes/epNNN/out/voice.mp3  and  episodes/epNNN/words.py  (WORDS + VO_END)

The channel voice is fixed: am_puck, made high and fast like helium (owner 2026-12-20:
+8 semitones, ~28 % faster; HELIUM below). Never change it (consistency is the brand).
Model files (~350 MB) are downloaded from GitHub on first use into ~/.cache/kokoro.
"""
import os, re, sys, subprocess, urllib.request
import numpy as np, soundfile as sf

VOICE = 'am_puck'
SPEED = 1.0
# pauses cut by ~40 % on 2026-12-22: episodes had 9-16 s of silence in 70-80 s, @synelite1 only pauses 0.2-0.5 s around a punchline
LINE_GAP = 0.17      # silence between narration lines
DOTS_GAP = 0.28      # silence for "..."
DEEP_GAP = 0.20      # silence after Noodle / {helly}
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

# Helium voice approved by the owner 2026-12-20. Applied per chunk so word timings stay exact.
HELIUM = 'asetrate=24000*1.6,aresample=24000,atempo=0.8,highpass=f=120'
# speed = Kokoro speed, pitch = extra pitch factor, gain = dB, extra = ffmpeg filters, gap = pause after
EMO = {
    'neutral':  dict(speed=1.05, pitch=1.00, gain=0,  extra='', gap=None),
    'excited':  dict(speed=1.20, pitch=1.06, gain=2,  extra='', gap=0.12),
    'angry':    dict(speed=1.15, pitch=0.97, gain=4,  extra='acompressor=threshold=-24dB:ratio=6:attack=2,'
                                                       'equalizer=f=2500:t=q:w=1:g=5,asoftclip=type=tanh', gap=0.15),
    'loud':     dict(speed=1.10, pitch=1.04, gain=5,  extra='acompressor=threshold=-22dB:ratio=5,asoftclip=type=tanh', gap=0.15),
    'sad':      dict(speed=0.85, pitch=0.95, gain=-5, extra='lowpass=f=6000,vibrato=f=5:d=0.08', gap=0.28),
    'whisper':  dict(speed=0.92, pitch=1.00, gain=-9, extra='highpass=f=400,lowpass=f=7000', gap=0.22),
    'suspense': dict(speed=0.90, pitch=0.98, gain=-3, extra='', gap=0.30),
    'confused': dict(speed=1.00, pitch=1.04, gain=0,  extra='', gap=0.18),
}
ALIASES = {'aufgeregt': 'excited', 'wütend': 'angry', 'laut': 'loud', 'traurig': 'sad', 'flüstern': 'whisper',
           'spannend': 'suspense', 'verwirrt': 'confused', 'shout': 'loud', 'happy': 'excited', 'scared': 'whisper'}
HELLY_TEXT = 'What the helly, bruv?'
HELLY_FX = ('asetrate=24000*0.55,aresample=24000,atempo=0.85,bass=g=10:f=90,lowpass=f=3500,'
            'aecho=0.8:0.6:60|120:0.3|0.2,acompressor=threshold=-20dB:ratio=4')

NOODLE_FX = ('asetrate=24000*0.58,aresample=24000,atempo=0.95,bass=g=8:f=90,lowpass=f=4000,'
             'aecho=0.8:0.5:50:0.25,acompressor=threshold=-20dB:ratio=4')

def fx(a, sr, chain):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-',
                          '-af', chain, '-ar', str(sr), '-ac', '1', '-f', 'f32le', '-'],
                         input=np.asarray(a, np.float32).tobytes(), check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def voice_chunk(k, text, emo):
    e = EMO[emo]
    a, sr = k.create(text, voice=VOICE, speed=e['speed'], lang='en-us')
    chain = [f"asetrate={sr}*{e['pitch']}", f'aresample={sr}', f"atempo={1 / e['pitch']:.4f}"]
    if e['extra']: chain.append(e['extra'])
    chain += [HELIUM, f"volume={e['gain']}dB"]
    out = fx(a, sr, ','.join(chain))
    if not np.all(np.isfinite(out)) or np.abs(out).max() > 1.5:
        # ep18 bug (2026-12-21): the 'sad' filter chain blew up on one chunk (peak 6160), the final
        # normalization then made the WHOLE narration silent. Redo that chunk without the extra filters.
        print(f'warning: unstable filter on {text[:30]!r} ({emo}), redoing without extra filters', flush=True)
        chain = [c for c in chain if c != e['extra']]
        out = fx(a, sr, ','.join(chain))
    out = np.clip(np.nan_to_num(out), -1.2, 1.2)
    return trim(out, sr), sr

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
    sr = 24000; t = 0.02; audio = [np.zeros(int(sr * t))]; words = []
    for li, line in enumerate(lines):
        m = re.fullmatch(r'\{(\w+)\}', line)
        if m and m.group(1) in MEMES:
            a = meme_clip(m.group(1), sr); d = len(a) / sr; caps = MEMES[m.group(1)]
            for ki, w in enumerate(caps):
                words.append((w, round(t + d * ki / len(caps), 3), round(t + d * (ki + 1) / len(caps) * 0.95, 3)))
            audio.append(a); audio.append(np.zeros(int(sr * LINE_GAP))); t += d + LINE_GAP
            continue
        if line == '{helly}':   # deep slowed gag with a hard cut, NO helium
            audio.append(np.zeros(int(sr * 0.18))); t += 0.18
            a, sr = k.create(HELLY_TEXT, voice=VOICE, speed=0.85, lang='en-us')
            a = trim(fx(a, sr, HELLY_FX), sr, thr=0.005); a = a / (np.max(np.abs(a)) + 1e-9) * 0.85
            d = len(a) / sr; ws = HELLY_TEXT.split()
            for wi, w in enumerate(ws):
                words.append((w, round(t + d * wi / len(ws), 3), round(t + d * (wi + 1) / len(ws) * 0.95, 3)))
            audio.append(a); audio.append(np.zeros(int(sr * DEEP_GAP))); t += d + DEEP_GAP
            continue
        if line.lower().startswith('[noodle]'):   # Noodle's own deep, slowed voice, no helium
            text = line[8:].strip().strip('"')
            a, sr = k.create(text.replace('...', '.'), voice=VOICE, speed=0.9, lang='en-us')
            a = trim(fx(a, sr, NOODLE_FX), sr, thr=0.005); a = a / (np.max(np.abs(a)) + 1e-9) * 0.85
            d = len(a) / sr; ws = text.split(); L = [len(w) + 2 for w in ws]; tot = sum(L); x = t
            for w, l in zip(ws, L):
                dd = d * l / tot; words.append((w, round(x, 3), round(x + dd * 0.9, 3))); x += dd
            audio.append(a); audio.append(np.zeros(int(sr * DEEP_GAP))); t += d + DEEP_GAP
            continue
        tm = re.match(r'\[(\w+)\]\s*', line)
        emo = ALIASES.get(tm.group(1).lower(), tm.group(1).lower()) if tm else None
        line = re.sub(r'\[[^\]]*\]\s*', '', line).strip()
        if emo not in EMO:
            emo = 'excited' if line.rstrip('"').endswith('!') else 'neutral'
        chunks = [c.strip() for c in re.split(r'(?<=\.\.\.)\s+', line) if c.strip()]
        for ci, ch in enumerate(chunks):
            spoken = ch.replace('...', '.') if ch.endswith('...') else ch
            a, sr = voice_chunk(k, spoken, emo)
            d = len(a) / sr
            ws = ch.split(); L = [len(w) + 2 for w in ws]; tot = sum(L); x = t
            for w, l in zip(ws, L):
                dd = d * l / tot; words.append((w, round(x, 3), round(x + dd * 0.9, 3))); x += dd
            audio.append(a); t += d
            last = ci == len(chunks) - 1
            gap = DOTS_GAP if ch.endswith('...') else ((EMO[emo]['gap'] or LINE_GAP) if last else 0.10)
            audio.append(np.zeros(int(sr * gap))); t += gap
    full = np.concatenate(audio)
    full = full / (np.max(np.abs(full)) + 1e-9) * 0.9
    rms_db = 20 * np.log10(np.sqrt(np.mean(full ** 2)) + 1e-12)
    if rms_db < -35:   # guard: never ship a silent voiceover again (ep18)
        raise SystemExit(f'voice.py: narration is far too quiet ({rms_db:.1f} dB RMS) - a chunk has a huge spike, check the log')
    os.makedirs(os.path.join(ep, 'out'), exist_ok=True)
    wav = os.path.join(ep, 'out', 'voice.wav')
    sf.write(wav, full, sr)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', wav, '-b:a', '192k', os.path.join(ep, 'out', 'voice.mp3')], check=True)
    with open(os.path.join(ep, 'words.py'), 'w') as f:
        f.write('WORDS = [\n' + ''.join(f'({w!r},{a},{b}),\n' for w, a, b in words) + ']\n')
        f.write(f'VO_END = {words[-1][2]}\n')
    print(f'ok: {len(lines)} lines, {len(words)} words, VO_END {words[-1][2]:.2f}s, voice {VOICE} + helium')

if __name__ == '__main__':
    main(sys.argv[1])
