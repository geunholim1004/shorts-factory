"""음악과 효과음을 코드로 직접 만든다(저작권 걱정 없음). 장면이 바뀌는 순간에 맞춘다."""
import wave
import numpy as np
SR = 44100
rng = np.random.default_rng(7)


def _env(n, d):
    return np.exp(-np.arange(n) / (SR * d))


def _tone(f, sec, d, kind="tri"):
    n = int(sec * SR); ph = np.arange(n) * f / SR
    w = 2 * np.abs(2 * (ph % 1) - 1) - 1 if kind == "tri" else np.sin(2 * np.pi * ph)
    return w * _env(n, d) * np.minimum(1, np.arange(n) / 200)


def _sweep(f0, f1, sec, d):
    n = int(sec * SR); return np.sin(2 * np.pi * np.cumsum(np.geomspace(f0, f1, n)) / SR) * _env(n, d)


def _whoosh(sec=.34):
    n = int(sec * SR); x = np.convolve(rng.standard_normal(n), np.ones(14) / 14, "same"); return x * np.sin(np.linspace(0, np.pi, n)) ** 2 * 1.6


def _noise(sec, d, smooth=1):
    n = int(sec * SR); return np.convolve(rng.standard_normal(n), np.ones(smooth) / smooth, "same") * _env(n, d)


FX = {"measure": lambda: np.concatenate([_sweep(300, 900, .8, .6) * .4, np.pad(_noise(.05, .01), (0, 9000)), _tone(196, .35, .16), _tone(147, .5, .25)]),
      "pitch": lambda: _sweep(180, 1700, .7, .5) * .6, "steps": lambda: np.concatenate([np.zeros(int(.65 * SR))] + [np.pad(_sweep(320 + 160 * i, 760 + 260 * i, .16, .08), (0, int(.39 * SR))) for i in range(2)]),
      "phone": lambda: _sweep(260, 780, .25, .12), "switches": lambda: np.concatenate([np.pad(_noise(.03, .006), (0, 2600)) for _ in range(9)]),
      "heat": lambda: _noise(1.0, .5, 5) * .7, "traffic": lambda: _sweep(1500, 420, .5, .28) * .5, "buckets": lambda: _sweep(420, 1100, .13, .06),
      "refresh": lambda: np.concatenate([np.pad(_sweep(500 + 120 * i, 900 + 160 * i, .16, .08), (0, 4000)) for i in range(4)]) * .7,
      "stack": lambda: np.concatenate([np.pad(_sweep(170, 60, .15, .05), (0, 5000)) for _ in range(6)]), "versus": lambda: _tone(880, .5, .3),
      "gate": lambda: _sweep(200, 70, .3, .1), "scale": lambda: _sweep(180, 1700, .7, .5) * .6, "fetch": lambda: np.concatenate([np.pad(_noise(.04, .012, 4), (0, 5000)) for _ in range(8)]),
      "bits": lambda: np.pad(_noise(.35, .09), (int(.7 * SR), 0)), "light": lambda: _sweep(1300, 1700, .9, .6) * .4, "puzzle": lambda: _sweep(300, 900, .2, .08),
      "punch": lambda: np.concatenate([_tone(f, .1, .12) for f in (523, 659, 784)] + [_tone(1047, .7, .35)])}

# 3D 장면의 효과음. 비슷한 옛 장면의 소리를 함께 쓴다
FX |= {new: FX[old] for new, old in {
    "cups": "buckets", "fet": "gate", "trap": "gate", "road": "traffic", "race": "versus", "hotphone": "heat", "storephone": "phone", "pixels": "switches",
    "desk": "stack", "car": "phone", "laptop": "stack", "slot": "puzzle", "disk": "fetch", "crew": "fetch", "usb": "puzzle", "litho": "light", "rooms": "scale",
    "airflow": "heat", "sand": "scale", "furnace": "heat", "purify": "puzzle", "ingot": "scale", "hero": "punch"}.items()}


def make(show, fmt, path):
    total, bpm = show["total"], fmt["bpm"]
    out = np.zeros(int((total + 1.5) * SR))

    def put(x, t, g):
        i = int(t * SR); j = min(len(out), i + len(x))
        if j > i >= 0:
            out[i:j] += x[: j - i] * g
    scale = [0, 3, 7, 10] if fmt["minor"] else [0, 4, 7, 9]
    prog = [0, -4, 3, -2] if fmt["minor"] else [0, 5, -3, 7]
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    step, n, last = 60 / bpm / 2, 0, show["beats"][-1]["start"]
    while n * step < total:
        t, root = n * step, fmt["root"] + prog[(n // 8) % 4]
        if n % 2 == 0:
            put(_tone(hz(root), .28, .16), t, .34)
        put(_tone(hz(root + 24 + scale[(n * 3 + n // 4) % 4]), .22, .09), t, .13)
        if n % 4 == 0:
            put(_sweep(140, 45, .16, .06), t, .55)
        if n % 2:
            put(_noise(.05, .012), t, .06 if t < last else .1)
        n += 1
    for i, b in enumerate(show["beats"]):
        if i:
            put(_whoosh(), b["start"] - .12, .5)
        put(FX[b["stage"]](), b["start"] + .1, .3)
    out[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR))
    out = np.tanh(out[: int(total * SR)] * .9) * .8
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype("<i2").tobytes())
