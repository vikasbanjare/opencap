"""Episode JSON -> dialogue, original music, original SFX, final mix and a frame-accurate timeline.
Everything is synthesised here (offline voice model + numpy), so there is nothing to license."""
import json, sys, os, math
import numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR, FPS = 48000, 30
VOICES = {  # voice, speaking speed, pitch factor (>1 = smaller, cuter)
    "hi": {"lolo": ("hf_beta", 1.08, 1.17), "tuk": ("hm_omega", 1.02, 1.10)},
    "en": {"lolo": ("af_heart", 1.06, 1.17), "tuk": ("am_puck", 1.0, 1.08)},
}
rng = np.random.default_rng(7)
T = lambda d: np.arange(int(d * SR)) / SR
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x)
def lp(x, f): return sosfilt(butter(2, f, "low", fs=SR, output="sos"), x)
def sweep(f0, f1, d, curve=1.0):
    t = T(d); f = f0 + (f1 - f0) * (t / d) ** curve
    return np.sin(2 * np.pi * np.cumsum(f) / SR)
def env(d, a=.005, k=6.): t = T(d); return np.minimum(1, t / a) * np.exp(-k * t / d)
def seq(parts, total):
    o = np.zeros(int(total * SR))
    for at, x in parts:
        i = int(at * SR); n = min(len(x), len(o) - i); o[i:i + n] += x[:n]
    return o
def bell(f, d=.9, g=1.): t = T(d); return g * np.exp(-5 * t / d) * (np.sin(2*np.pi*f*t) + .35*np.sin(2*np.pi*f*2.76*t)*np.exp(-9*t) + .15*np.sin(2*np.pi*f*5.4*t)*np.exp(-18*t))

SFX = {
    "pop":     lambda: sweep(420, 1100, .09) * env(.09, .003, 4) * .8,
    "boing":   lambda: np.sin(2*np.pi*np.cumsum(240 + 130*np.sin(2*np.pi*13*T(.55))*np.exp(-4*T(.55)) + 160*T(.55))/SR) * env(.55, .004, 4) * .6,
    "whoosh":  lambda: bp(rng.normal(size=len(T(.34))), 500, 3800) * np.sin(np.pi * T(.34) / .34) ** 2 * .55,
    "ding":    lambda: bell(1568, 1.1, .4) + seq([(.09, bell(2093, 1.0, .35))], 1.1),
    "sparkle": lambda: seq([(i*.055, bell(f, .6, .22)) for i, f in enumerate([1568, 1976, 2349, 2637, 3136])], 1.0),
    "crunch":  lambda: seq([(i*.055 + rng.random()*.02, bp(rng.normal(size=len(T(.05))), 1400, 7000) * env(.05, .001, 6) * .8) for i in range(4)], .32),
    "thud":    lambda: sweep(170, 48, .28, .5) * env(.28, .002, 6) * 1.1 + seq([(0, lp(rng.normal(size=len(T(.05))), 700)*env(.05)*.6)], .28),
    "bonk":    lambda: (sweep(620, 430, .16) + .4*sweep(1300, 900, .16)) * env(.16, .001, 6) * .6,
    "squeak":  lambda: sweep(1100, 1900, .13) * env(.13, .01, 3) * .35,
    "tick":    lambda: seq([(i*.25, bp(rng.normal(size=len(T(.03))), 2200 if i % 2 else 3000, 5200) * env(.03, .001, 7) * .9) for i in range(6)], 1.6),
    "sting":   lambda: seq([(0, sweep(311, 300, .22)*env(.22, .004, 3)), (.24, sweep(233, 214, .5)*env(.5, .004, 3))], .8) * .5 ,
    "heart":   lambda: seq([(0, sweep(95, 50, .16)*env(.16)), (.2, sweep(85, 45, .18)*env(.18)), (.75, sweep(95, 50, .16)*env(.16)), (.95, sweep(85, 45, .18)*env(.18))], 1.3) * 1.2,
    "steam":   lambda: bp(rng.normal(size=len(T(.7))), 2500, 9000) * np.minimum(1, T(.7)/.08) * np.exp(-3*T(.7)) * .45,
    "step":    lambda: sweep(300, 170, .06) * env(.06, .002, 5) * .35,
    "zip":     lambda: sweep(300, 2200, .2, 2) * env(.2, .01, 2) * .3 + bp(rng.normal(size=len(T(.2))), 2000, 7000)*.12,
    "phone":   lambda: seq([(i*.12, bell(f, .4, .3)) for i, f in enumerate([1319, 1760, 1319, 1760])], .9),
    "snore":   lambda: seq([(0, bp(np.sign(np.sin(2*np.pi*62*T(.8))), 90, 700)*np.sin(np.pi*T(.8)/.8)*.5), (1.0, sweep(700, 1050, .6)*np.sin(np.pi*T(.6)/.6)*.12)], 1.7),
    "sad":     lambda: seq([(i*.28, sweep(f, f*.97, .3)*env(.3, .02, 2.5)*.4) for i, f in enumerate([392, 370, 349, 311])], 1.3),
    "rain":    lambda: bp(rng.normal(size=len(T(2.0))), 900, 6000) * np.sin(np.pi*T(2.0)/2.0) * .10,
}

# --- music: plucked ukulele + glockenspiel + soft bass, generated from a seed ---------------------------------
def pluck(f, d=.8, bright=.5):
    n = int(SR / f); buf = rng.uniform(-1, 1, n); buf = bright*buf + (1-bright)*np.convolve(buf, np.ones(6)/6, "same")
    m = int(d*SR)
    # Karplus-Strong, one period at a time
    reps = m // n + 2; out = np.empty(reps*n)
    for r in range(reps):
        out[r*n:(r+1)*n] = buf; buf = .994 * .5 * (buf + np.roll(buf, 1))
    return out[:m] * np.minimum(1, np.arange(m)[::-1] / (0.03*SR))
MOODS = {  # chord roots (semitones from key) with quality, bpm, key
    "playful": ([(0,"M"),(9,"m"),(5,"M"),(7,"M")], 116, 60), "sweet": ([(0,"M"),(4,"m"),(5,"M"),(5,"m")], 92, 62),
    "sneaky":  ([(9,"m"),(5,"M"),(9,"m"),(4,"M")], 104, 57), "sleepy": ([(0,"M"),(5,"M"),(9,"m"),(7,"M")], 76, 60),
    "rainy":   ([(5,"M"),(7,"M"),(4,"m"),(9,"m")], 84, 58),  "bouncy": ([(0,"M"),(5,"M"),(2,"m"),(7,"M")], 126, 64) }
def music(mood, dur, seed):
    global rng
    r = np.random.default_rng(seed); keep, rng = rng, r
    prog, bpm, key = MOODS[mood]; bpm += int(r.integers(-4, 5)); key += int(r.integers(-2, 3)); beat = 60/bpm
    out = np.zeros(int((dur+3)*SR)); hz = lambda m: 440*2**((m-69)/12)
    def add(t, x, g):
        i = int(t*SR); n = min(len(x), len(out)-i)
        if n > 0: out[i:i+n] += g*x[:n]
    motif = [(float(r.choice([0, .5, 1, 1.5, 2, 2.5, 3, 3.5])), int(r.integers(0, 5))) for _ in range(5)]
    strum = r.choice([0, 1])
    for bar in range(int(dur/(4*beat))+1):
        root, q = prog[bar % 4]; tri = [0, 4 if q == "M" else 3, 7]; b0 = bar*4*beat
        for s in ([0, 1.5, 2, 3, 3.5] if strum else [0, 1, 2, 2.5, 3]):
            for j, n in enumerate(tri + [12]): add(b0+s*beat+j*.014, pluck(hz(key+root % 12+n), .55, .35), .16 if s else .2)
        for s in (0, 2): add(b0+s*beat, np.sin(2*np.pi*hz(key-24+root % 12+(7 if s else 0))*T(beat*1.5))*env(beat*1.5, .01, 4), .26)
        if bar % 4 != 3 or bar == 0:
            for s, n in motif: add(b0+s*beat, bell(hz(key+12+[0,2,4,7,9][n]), .7), .055)
        for s in range(8): add(b0+(s+.03*(s % 2))*beat/2, bp(r.normal(size=len(T(.04))), 5000, 11000)*env(.04, .001, 6), .035 if s % 2 else .02)
    rng = keep
    out = out[:int(dur*SR)]; f = int(.7*SR); out[-f:] *= np.linspace(1, 0, f)
    return out / (np.abs(out).max()+1e-9)

_k = None
def speak(text, who, lang, speed=1.0, pitch=1.0):
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro(f"{ROOT}/models/model.onnx", f"{ROOT}/models/voices.npz")
    v, s, p = VOICES[lang][who]; p *= pitch
    if len(text.split()) <= 2: s *= .86; p = 1 + (p-1)*.7   # one-word lines need room to be understood
    a, sr = _k.create(text, voice=v, speed=float(np.clip(s*speed/p, .5, 2)), lang="hi" if lang == "hi" else "en-us")
    a = resample_poly(a, 200, int(round(200*p*sr/SR)))
    loud = np.where(np.abs(a) > .02*np.abs(a).max())[0]
    a = a[max(0, loud[0]-600):loud[-1]+2400]
    a = sosfilt(butter(2, 110, "high", fs=SR, output="sos"), a)
    rms = np.sqrt(np.mean(a[np.abs(a) > .05*np.abs(a).max()]**2)); a = a*(.16/rms)
    return np.tanh(a*1.1)/1.1

def build(ep, lang, out):
    voice, fx, t, beats = [], [], 0.0, []
    for b in ep["beats"]:
        x = dict(b); x["start"] = t; line = b.get("line")
        if line:
            lead = b.get("lead", .12); a = speak(line[lang]["say"] if isinstance(line[lang], dict) else line[lang], b["who"], lang, b.get("speed", 1), b.get("pitch", 1))
            d = len(a)/SR; voice.append((t+lead, a*b.get("vol", 1)))
            n = int(d*FPS)+1; hop = SR//FPS; e = [float(np.sqrt(np.mean(a[i*hop:(i+1)*hop]**2))) if i*hop < len(a) else 0. for i in range(n)]
            w = [float(np.mean(np.abs(np.diff(np.sign(a[i*hop:(i+1)*hop]))))) if (i+1)*hop < len(a) else 0. for i in range(n)]
            cap = line[lang].get("cap", line[lang]["say"]) if isinstance(line[lang], dict) else line[lang]
            words = cap.split(); wt = np.cumsum([0]+[len(q)+1.5 for q in words]); wt = wt/wt[-1]*d
            x.update(voiceStart=t+lead, voiceDur=d, env=[round(min(1, q/.24), 3) for q in e], zc=[round(q, 3) for q in w],
                     words=[{"w": q, "t": round(t+lead+float(wt[i]), 3)} for i, q in enumerate(words)])
            dur = lead + d + b.get("gap", .22)
        else: dur = b.get("wait", .6)
        for s in ([b["sfx"]] if isinstance(b.get("sfx"), str) else b.get("sfx", [])):
            name, at = (s, 0) if isinstance(s, str) else s
            fx.append((t+at, name))
        x["dur"] = dur; t += dur; beats.append(x)
    total = round(t*FPS)/FPS; N = int(total*SR)
    dlg = seq(voice, total); eff = seq([(at, SFX[n]()) for at, n in fx if at < total], total)
    mus = music(ep.get("music", "playful"), total, ep.get("seed", abs(hash(ep["id"])) % 9999))
    k = int(.18*SR); duck = np.convolve(np.abs(dlg), np.ones(k)/k, "same"); duck = 1 - .62*np.clip(duck/.05, 0, 1)
    for m0, m1 in [(b["start"], b["start"]+b["dur"]) for b in beats if b.get("mute")]:
        i, j = int(m0*SR), int(m1*SR); duck[i:j] = 0; r = int(.05*SR); duck[j:j+r] *= np.linspace(0, 1, len(duck[j:j+r]))
    mix = dlg*1.0 + eff*.42 + mus[:N]*.2*duck
    # short room so voices sit in the scene
    ir = rng.normal(size=int(.14*SR))*np.exp(-np.arange(int(.14*SR))/(.03*SR)); from scipy.signal import fftconvolve
    mix += .012*fftconvolve(dlg, ir)[:N]
    pan = lambda x: x
    sf.write(f"{out}/mix.wav", np.tanh(np.stack([mix, pan(mix)], 1)*1.05), SR)
    json.dump({"id": ep["id"], "lang": lang, "fps": FPS, "dur": total, "hook": ep.get("hook", {}).get(lang), "beats": beats}, open(f"{out}/timeline.json", "w"), ensure_ascii=False)
    print(f"audio: {total:.1f}s, {len(voice)} lines, {len(fx)} sfx")
    return total

if __name__ == "__main__":
    ep = json.load(open(sys.argv[1])); os.makedirs(sys.argv[3], exist_ok=True); build(ep, sys.argv[2], sys.argv[3])
