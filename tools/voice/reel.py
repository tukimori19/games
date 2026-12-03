import subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageSequence, ImageFilter

W, H, FPS = 1080, 1920, 30
A = '/home/claude/games/tools/stickers/anime16/'
FB = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
def F(s): return ImageFont.truetype(FB, s, index=0)
BROWN = (92, 64, 51); BG = (155, 181, 214)

def frames(path):
    im = Image.open(path)
    return [f.convert('RGBA').copy() for f in ImageSequence.Iterator(im)]
ST = {i: frames(f'{A}{i:02d}.png') for i in range(1, 17)}
MAIN = frames(A + 'main.png')

def bg():
    img = Image.new('RGBA', (W, H), BG + (255,)); d = ImageDraw.Draw(img)
    for i in range(0, W, 90):
        for j in range(0, H, 90):
            if (i // 90 + j // 90) % 2 == 0: d.ellipse((i + 40, j + 40, i + 48, j + 48), fill=(170, 194, 224, 255))
    return img
BGI = bg()

def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def pop(x):
    x = max(0, min(1, x))
    if x == 0: return 0
    return 1 + 2.9 * (x - 1) ** 3 + 1.9 * (x - 1) ** 2

def put(img, fr, cx, cy, s, a=1.0):
    if s <= .01 or a <= 0: return
    im = fr.resize((max(1, int(fr.width * s)), max(1, int(fr.height * s))), Image.LANCZOS)
    if a < 1: im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    img.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def fi(seq, t): return seq[int(t / (1 / 6)) % len(seq)]

def title(img, text, y, size, col=(255, 255, 255), stroke=BROWN, sw=12, a=1):
    lay = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(lay)
    d.text((W / 2, y), text, font=F(size), fill=col + (255,), anchor='mm', stroke_width=sw, stroke_fill=stroke + (255,))
    if a < 1: lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a)))
    img.alpha_composite(lay)

def subtitle(img, text, a):
    if a <= 0: return
    lay = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(lay)
    f = F(50); lines = text.split('\n')
    tw = max(d.textlength(l, font=f) for l in lines); h = 74 * len(lines) + 44
    x0, y0 = (W - tw) / 2 - 44, 1380
    d.rounded_rectangle((x0, y0, x0 + tw + 88, y0 + h), 36, fill=(255, 255, 255, 235), outline=(126, 184, 88, 255), width=6)
    for i, l in enumerate(lines):
        d.text((W / 2, y0 + 22 + 37 + 74 * i), l, font=f, fill=(60, 110, 40, 255), anchor='mm')
    d.text((x0 + 20, y0 - 8), 'ずんだもん', font=F(30), fill=(255, 255, 255, 255), anchor='lm', stroke_width=6, stroke_fill=(126, 184, 88, 255))
    lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a)))
    img.alpha_composite(lay)

# 台本と開始時刻
DUR = [2.890667, 5.173333, 4.480000, 4.832000]
SUB = ['もちっこの、動くスタンプが\nできたのだ！', 'ごくらく〜、すやぁ…、ほっこり。\n見てるだけで、力が抜けるのだ。',
       'サウナも、こたつも、ハンモックも、\nぜんぶもちもちなのだ。', '全部で16種類。ゆる〜い毎日の\nおともに、どうぞなのだ！']
ST0 = [0.3]
for d in DUR[:-1]: ST0.append(ST0[-1] + d + 0.35)
END = ST0[-1] + DUR[-1] + 1.6

def frame(t):
    img = BGI.copy()
    k = max(i for i in range(4) if t >= ST0[i] - 0.15) if t >= ST0[0] - 0.15 else 0
    lt = t - ST0[k]
    if k == 0:
        title(img, 'もちっこ', 330, 130, a=ease(t / .4))
        title(img, '動くスタンプ', 480, 96, col=(240, 128, 70), stroke=(255, 255, 255), sw=12, a=ease((t - .2) / .4))
        put(img, fi(MAIN, t), W / 2, 930, 3.0 * pop((t - .3) / .5))
    elif k in (1, 2):
        ids = [1, 2, 3] if k == 1 else [5, 7, 8]
        seg = (DUR[k] + 0.35) / 3
        j = min(2, int(max(0, lt) / seg)); jt = lt - j * seg
        title(img, 'もちっこ 動くスタンプ', 300, 72, a=1)
        put(img, fi(ST[ids[j]], jt), W / 2, 880, 2.9 * pop(jt / .4))
        # 小さく次の予告ドット
        d = ImageDraw.Draw(img)
        for n in range(3):
            c = (255, 255, 255, 255) if n == j else (255, 255, 255, 110)
            d.ellipse((W / 2 - 50 + n * 40 - 9, 1290 - 9, W / 2 - 50 + n * 40 + 9, 1290 + 9), fill=c)
    else:
        title(img, '全16種類', 300, 110, a=ease(lt / .4))
        cw, ch = 250, 211; x0 = (W - cw * 4) / 2; y0 = 410
        for i in range(16):
            r, c = divmod(i, 4)
            p = pop((lt - .1 - i * .05) / .35)
            put(img, fi(ST[i + 1], t + i * .07), x0 + cw * c + cw / 2, y0 + ch * r + ch / 2, (cw - 10) / 320 * p)
    a = ease((t - (ST0[k] - .15)) / .2) if t < ST0[k] + DUR[k] + .2 else 1 - ease((t - ST0[k] - DUR[k] - .2) / .2)
    if k == 3: a = ease((t - (ST0[k] - .15)) / .2)
    subtitle(img, SUB[k], a)
    d = ImageDraw.Draw(img)
    d.text((W - 40, 1880), 'VOICEVOX:ずんだもん', font=F(26), fill=(255, 255, 255, 230), anchor='rm')
    return img

if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1:
        for t in sys.argv[1:]: frame(float(t)).convert('RGB').save(f'f_{t}.png')
        sys.exit()
    n = int(END * FPS)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', 'v.tmp.mp4'], stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(frame(i / FPS).convert('RGB').tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace('v.tmp.mp4', 'v.mp4')
    # 音声
    inp = []; flt = []
    for i in range(4):
        inp += ['-i', f'z{i + 1:02d}.wav']; ms = int(ST0[i] * 1000); flt.append(f'[{i}:a]adelay={ms}|{ms}[a{i}]')
    flt.append(''.join(f'[a{i}]' for i in range(4)) + f'amix=inputs=4:normalize=0,apad,atrim=0:{END:.2f}[a]')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + inp + ['-filter_complex', ';'.join(flt), '-map', '[a]', '-ar', '44100', '-c:a', 'aac', '-b:a', '160k', 'a.m4a'], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'v.mp4', '-i', 'a.m4a', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'copy', '-shortest', '-movflags', '+faststart', 'reel_mochikko_anime.mp4'], check=True)
    print('done', END)
