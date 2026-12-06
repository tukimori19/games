# もちつきのゲーム音（太鼓・三味線ふうBGM・ぺったん音・成長音）を events.json から合成して game.wav を作る
# ゲーム本体の Web Audio と同じ考え方を numpy で再現（録画は音が録れないため）
import json, sys, numpy as np, wave
SR = 44100
ev = json.load(open('events.json'))
T = {x[1].split(':')[0]: x[0] for x in ev}
END = ev[-1][0] + 3
mix = np.zeros(int(END * SR), np.float32)
rnd = np.random.default_rng(1)
def env(n, d): t = np.arange(n) / SR; return np.exp(-t / d * 6.9)  # d秒でほぼ0
def add(x, t, g=1.0):
    s = int(t * SR); e = min(len(mix), s + len(x))
    if 0 <= s < len(mix): mix[s:e] += x[:e - s] * g
def tone(f, d, kind='sine', slide=None):
    n = int(d * SR); t = np.arange(n) / SR
    fr = f * (slide / f) ** (t / d) if slide else np.full(n, f)
    ph = 2 * np.pi * np.cumsum(fr) / SR
    w = np.sin(ph) if kind == 'sine' else (2 / np.pi) * np.arcsin(np.sin(ph)) if kind == 'tri' else 2 * ((ph / (2 * np.pi)) % 1) - 1
    return (w * env(n, d)).astype(np.float32)
def noise(d, lp=None, hp=None):
    n = int(d * SR); x = rnd.standard_normal(n).astype(np.float32)
    if lp: a = np.exp(-2 * np.pi * lp / SR); y = np.zeros(n, np.float32); acc = 0.0
    if lp:
        for i in range(n): acc = (1 - a) * x[i] + a * acc; y[i] = acc
        x = y * 3
    if hp: x = np.diff(np.concatenate([[0], x])).astype(np.float32)
    return x * env(n, d)
def P(*xs):  # 長さの違う音を足す
    n = max(len(x) for x in xs); o = np.zeros(n, np.float32)
    for x in xs: o[:len(x)] += x
    return o
# 拍：ゲームと同じテンポ（経過 -1.2 秒から、BPM 100→170）。動画の秒 = start + 1.3 + 経過
sp = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
beats = []; t = -1.2
while t < 15.6: p = max(0, t) / 15; b = 60 / ((100 + p * 70) * sp); beats.append((t, b)); t += b
MEL = [587, 494, 440, 494, 587, 659, 587, 494, 440, 392, 440, 494, 440, 392, 330, 294]
MEL2 = [392, 0, 440, 0, 494, 0, 440, 392, 330, 0, 392, 0, 294, 0, 330, 0]
DON = P(tone(65, .16, 'sine', 40) * .5, noise(.07, lp=500) * .25)
KA = noise(.04, hp=1) * .12
def pluck(f, g): return P(tone(f, .3, 'tri'), tone(f * 2, .1, 'saw') * .25, tone(f * 3.01, .06) * .3) * g
end_t = T['end']
for i, (bt, b) in enumerate(beats):
    vt = T['start'] + 1.3 + bt
    if vt > end_t + .2: break
    add(DON, vt, .9); add(KA, vt + b / 2, 1)
    if i % 4 == 0: add(noise(.25, hp=1) * .05, vt)
    if bt >= 0:
        n = i % 16; add(pluck(MEL[n], .16), vt)
        if MEL2[n]: add(pluck(MEL2[n], .1), vt + b / 2)
THUD = P(noise(.17, lp=700) * .9, tone(95, .17, 'sine', 48) * .8)
CHIME = P(tone(1046, .14, 'tri') * .18, tone(1568, .12) * .1)
for x in ev:
    if x[1] in ('hit', 'good'): add(THUD, x[0] + .03, 1 if x[1] == 'hit' else .6); x[1] == 'hit' and add(CHIME, x[0] + .04)
    if x[1].startswith('stage'):
        for k, f in enumerate([784, 988, 1175, 1568, 1976]): add(tone(f, .25, 'tri') * .22, x[0] + .12 + k * .06)
for k, f in enumerate([523, 659, 784, 1046]): add(tone(f, .35, 'tri') * .3, end_t + k * .1)
mix = mix / max(1e-6, np.abs(mix).max()) * .9
with wave.open('game.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('game.wav', round(END, 2), 's')
