# リール合成（どのゲームでも共通）
# frames/（1080x1920 のコマ）＋ events.json ＋ voice/z1.wav… ＋ 設定JSON → 字幕・効果音・声入りの mp4
# 使い方: 作業フォルダで  python3 /home/claude/games/tools/reel/compose.py hanabi.json
#         プレビューだけ: python3 compose.py hanabi.json 3 10 21   （その秒のコマを p_秒.jpg に保存）
import json, subprocess, os, random, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
FB = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
if not os.path.exists(FB): FB = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'   # Black が無い環境（apt の fonts-noto-cjk は Bold まで）
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # リポジトリの場所
def F(s): return ImageFont.truetype(FB, s, index=0)
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3

cfg = json.load(open(sys.argv[1]))
ev = json.load(open(cfg.get('events', 'events.json')))
T = {x[1].split(':')[0]: x[0] for x in ev if x[1] != 'boom'}   # 出来事の名前 → 秒
NF = len(os.listdir(cfg.get('frames', 'frames')))
LINES = cfg['lines']   # [{"text": "字幕（\nで改行）", "at": 秒 または "shot1+0.9"}]

def when(a):
    if isinstance(a, (int, float)): return float(a)
    name, _, off = a.partition('+'); return T[name] + float(off or 0)
def dur(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
D = [dur(f'voice/z{i + 1}.wav') for i in range(len(LINES))]
S = [when(l['at']) for l in LINES]
for i in range(1, len(S)): S[i] = max(S[i], S[i - 1] + D[i - 1] + 0.25)   # 声が重ならないようにずらす
END = max((NF + int(cfg.get('hold', 1.0) * FPS)) / FPS, S[-1] + D[-1] + 0.8)
print('声の開始', [round(s, 2) for s in S], '長さ', [round(d, 2) for d in D], '全体', round(END, 2))

GREEN = (126, 184, 88)
SUB_Y = cfg.get('sub_y', 1560)
def subtitle(img, text, a):
    if a <= 0: return
    lay = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(lay); f = F(50); lines = text.split('\n')
    tw = max(d.textlength(l, font=f) for l in lines); h = 74 * len(lines) + 44
    x0, y0 = (W - tw) / 2 - 44, SUB_Y
    d.rounded_rectangle((x0, y0, x0 + tw + 88, y0 + h), 36, fill=(255, 255, 255, 235), outline=GREEN + (255,), width=6)
    for i, l in enumerate(lines): d.text((W / 2, y0 + 22 + 37 + 74 * i), l, font=f, fill=(60, 110, 40, 255), anchor='mm')
    d.text((x0 + 20, y0 - 8), 'ずんだもん', font=F(30), fill=(255, 255, 255, 255), anchor='lm', stroke_width=6, stroke_fill=GREEN + (255,))
    lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a))); img.alpha_composite(lay)

def frame(i):
    t = i / FPS
    img = Image.open(f"{cfg.get('frames', 'frames')}/f{min(i, NF - 1):04d}.jpg").convert('RGBA')
    k = None; last = len(LINES) - 1
    for j in range(len(LINES)):
        if S[j] - 0.15 <= t <= S[j] + D[j] + 0.35: k = j
    if k is not None:
        a = ease((t - S[k] + 0.15) / 0.2)
        if k < last: a = min(a, 1 - ease((t - S[k] - D[k] - 0.15) / 0.2))
        subtitle(img, LINES[k]['text'], a)
    if cfg.get('cta') and t >= S[last] + D[last] + 0.1:   # 最後に「プロフィールのリンクから」
        a = ease((t - S[last] - D[last] - 0.1) / 0.3)
        lay = Image.new('RGBA', (W, H)); dl = ImageDraw.Draw(lay)
        dl.rectangle((0, 1780, W, H), fill=(8, 8, 28, 255))
        dl.text((W / 2, 1835), cfg['cta'], font=F(44), fill=(255, 230, 120, 255), anchor='mm')
        lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a))); img.alpha_composite(lay)
    ImageDraw.Draw(img).text((W - 30, 1898), 'VOICEVOX:ずんだもん', font=F(24), fill=(255, 255, 255, 200), anchor='rm')
    return img

if len(sys.argv) > 2:
    for t in sys.argv[2:]: frame(int(float(t) * FPS)).convert('RGB').save(f'p_{t}.jpg')
    sys.exit()

n = int(END * FPS)
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', 'v.mp4'], stdin=subprocess.PIPE)
for i in range(n): p.stdin.write(frame(i).convert('RGB').tobytes())
p.stdin.close(); assert p.wait() == 0

# 音：効果音（任意）＋声を numpy で重ねる
SR = 44100
def load(path):
    r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32)
mix = np.zeros(int((END + 2) * SR), np.float32)
def add(x, t, g):
    s = int(t * SR); e = min(len(mix), s + len(x))
    if s < len(mix): mix[s:e] += x[:e - s] * g
sfx = cfg.get('sfx')   # {"launch": "public/hanabi/launch.mp3", "booms": "public/hanabi/booms.mp3", "slice": 1.2, "n": 8}
if sfx:
    LA = load(os.path.join(ROOT, sfx['launch'])); BO = load(os.path.join(ROOT, sfx['booms'])); LD = len(LA) / SR
    sl, nsl = sfx.get('slice', 1.2), sfx.get('n', 8)
    random.seed(3); lastb = -1
    for x in ev:
        if x[1].startswith('shot'):
            add(LA, x[0], 0.5); add(BO[0:int((sl - .15) * SR)], x[0] + LD - 0.03, 0.55); lastb = x[0] + LD
        elif x[1] == 'boom' and x[0] - lastb >= 0.09:
            idx = random.randrange(nsl); add(BO[int(idx * sl * SR):int((idx * sl + sl - .15) * SR)], x[0], 0.28); lastb = x[0]
bgm = cfg.get('bgm')   # {"path": "game.wav", "gain": 0.5} ゲーム音を下に敷く（任意）
if bgm: add(load(bgm['path']), bgm.get('at', 0), bgm.get('gain', 0.5))
for i in range(len(LINES)): add(load(f'voice/z{i + 1}.wav'), S[i], 1.5)
pk = np.abs(mix).max()
if pk > 0.97: mix = mix / pk * 0.97
mix = mix[:int(END * SR)]
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'aac', '-b:a', '160k', 'a.m4a'], input=mix.tobytes(), check=True)
out = cfg.get('out', 'reel.mp4')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'v.mp4', '-i', 'a.m4a', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'copy',
                '-shortest', '-movflags', '+faststart', out], check=True)
print('できた', out, round(END, 2), '秒')
