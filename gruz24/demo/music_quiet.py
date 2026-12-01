"""Quiet background music for the GRUZ24 demo: soft pads + gentle plucks, no transition effects."""
import json, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR = 48000; T = json.load(open('tl.json'))['total']; n = int(T * SR); t = np.arange(n) / SR
BPM = 84; beat = 60 / BPM; bar = 4 * beat
f = lambda m: 440 * 2 ** ((m - 69) / 12)
prog = [[57, 60, 64, 67], [53, 57, 60, 64], [48, 52, 55, 59], [55, 59, 62, 66]]   # Am7 Fmaj7 Cmaj7 G
L = np.zeros(n); R = np.zeros(n); rng = np.random.default_rng(3)
def env(m, a, r):
    e = np.ones(m); a = min(int(a * SR), m // 2); r = min(int(r * SR), m - a)
    e[:a] = np.linspace(0, 1, a); e[m - r:] *= np.linspace(1, 0, r); return e
nb = int(np.ceil(T / bar))
for b in range(nb):
    ch = prog[b % 4]; s0 = int(b * bar * SR); m = min(int((bar + 1.5) * SR), n - s0)
    if m <= 0: break
    tt = np.arange(m) / SR; e = env(m, 1.2, 1.6)
    for k, note in enumerate(ch):
        for dt, pan in ((-0.07, .3), (0.07, .7)):           # detuned pad voices
            v = np.sin(2 * np.pi * f(note) * (1 + dt / 100) * tt + rng.uniform(0, 6)) * .055 * e
            L[s0:s0 + m] += v * (1 - pan); R[s0:s0 + m] += v * pan
    bass = np.sin(2 * np.pi * f(ch[0] - 12) * tt) * .07 * e; L[s0:s0 + m] += bass; R[s0:s0 + m] += bass
    for i in range(8):                                    # soft plucked arpeggio
        if (b * 8 + i) % 3 == 2: continue
        s = s0 + int(i * beat / 2 * SR); mm = min(int(1.4 * SR), n - s)
        if mm <= 0: continue
        nt = ch[[0, 2, 3, 1, 2, 3, 1, 2][i]] + 12; ttt = np.arange(mm) / SR
        v = (np.sin(2 * np.pi * f(nt) * ttt) + .3 * np.sin(4 * np.pi * f(nt) * ttt)) * np.exp(-ttt * 3.2) * .05
        v[:200] *= np.linspace(0, 1, 200); pan = .5 + .25 * np.sin(i)
        L[s:s + mm] += v * (1 - pan); R[s:s + mm] += v * pan
x = np.stack([L, R], 1)
x = sosfilt(butter(2, 5000, 'low', fs=SR, output='sos'), x, axis=0)
d = int(.23 * SR); y = x.copy(); y[d:] += .25 * x[:-d, ::-1]; x = y           # light stereo echo
x *= np.minimum(1, t / 2.0)[:, None] * np.minimum(1, (T - t) / 3.0)[:, None]  # fade in / out
x /= np.abs(x).max() + 1e-9; x *= .5
wavfile.write('mix.wav', SR, (x * 32767).astype(np.int16)); print('ok', round(T, 2))
