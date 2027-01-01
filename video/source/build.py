import sys, os, subprocess, hashlib, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import SCENES
from render import draw
from PIL import Image
from kokoro_onnx import Kokoro
FPS = 25; SR = 24000
VOICE = os.environ.get("VOICE", "af_heart"); SPEED = float(os.environ.get("SPEED", "1.05"))
OUT = sys.argv[1]
os.makedirs("tts", exist_ok=True)
k = Kokoro("models/kokoro-v1.0.onnx", "models/voices-v1.0.bin")
SUB = [("G P T", "GPT"), ("D C S", "DCS"), ("Open A I A P I", "OpenAI API"), ("L L M", "LLM"), ("Karma Cascade", "CARMA-Cascade"), ("A P I", "API")]
beats = []
for s in SCENES:
    for i, b in enumerate(s["beats"]):
        fn = f"tts/{s['id']}_{i}_{VOICE}_{SPEED}_{hashlib.sha1(b.encode()).hexdigest()[:10]}.wav"  # keyed by text
        if not os.path.exists(fn):
            a, sr = k.create(b, voice=VOICE, speed=SPEED, lang="en-us"); sf.write(fn, a, sr)
        a, sr = sf.read(fn); assert sr == SR
        lead, tail = 0.3, 0.45 + (0.6 if i == len(s["beats"]) - 1 else 0)
        nfr = int(np.ceil((lead + len(a) / SR + tail) * FPS))
        beats.append((s, i, a, lead, nfr))
# audio track
audio = []; subs = []; t = 0.0
for s, i, a, lead, nfr in beats:
    seg = np.zeros(int(round(nfr / FPS * SR))); st = int(lead * SR); seg[st:st + len(a)] = a[:len(seg) - st]
    audio.append(seg)
    txt = [b for b in [s["beats"][i]]][0]
    for x, y in SUB: txt = txt.replace(x, y)
    subs.append((t + lead, t + lead + len(a) / SR, txt)); t += nfr / FPS
sf.write("narration.wav", np.concatenate(audio), SR)
def ts(x): h = int(x // 3600); m = int(x % 3600 // 60); s_ = x % 60; return f"{h:02d}:{m:02d}:{s_:06.3f}".replace(".", ",")
with open("subtitles.srt", "w") as f:
    for n, (a_, b_, txt) in enumerate(subs, 1): f.write(f"{n}\n{ts(a_)} --> {ts(b_)}\n{txt}\n\n")
print(f"total {t/60:.2f} min, {len(beats)} beats", flush=True)
# video frames piped to ffmpeg
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", str(FPS), "-i", "-",
                       "-i", "narration.wav", "-i", "subtitles.srt",
                       "-c:v", "libx264", "-preset", "medium", "-tune", "stillimage", "-crf", "20", "-pix_fmt", "yuv420p",
                       "-c:a", "aac", "-b:a", "160k", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng",
                       "-movflags", "+faststart", "-shortest", OUT], stdin=subprocess.PIPE)
prev = None; ANIM = 22
for n, (s, i, a, lead, nfr) in enumerate(beats):
    final = draw(s, i, 1.0)
    if prev is None: prev = Image.new("RGB", final.size, (14, 23, 38))
    for f in range(nfr):
        if f < ANIM:
            p = (f + 1) / ANIM
            fr = draw(s, i, p)
            fr = Image.blend(prev, fr, min(1.0, p * 1.6)) if (i == 0 or f < ANIM // 2) else fr
            ff.stdin.write(fr.tobytes())
        else:
            if f == ANIM: fb = final.tobytes()
            ff.stdin.write(fb)
    prev = final
    if n % 10 == 0: print("beat", n, flush=True)
ff.stdin.close(); ff.wait(); print("done", ff.returncode)
