# out2x の2倍画像 → 余白10pxで370x320、main/tab、zip、一覧
from PIL import Image
import glob, zipfile, os, sys
name = sys.argv[1] if len(sys.argv) > 1 else 'mochikko_stamps'
main_src = sys.argv[2] if len(sys.argv) > 2 else None
os.makedirs('stickers', exist_ok=True)
for f in sorted(glob.glob('out2x/*.png')):
    im = Image.open(f).convert('RGBA'); im = im.crop(im.getbbox())
    sc = min(350 / im.width, 300 / im.height, 0.5)
    im = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
    out = Image.new('RGBA', (370, 320), (0, 0, 0, 0)); out.paste(im, ((370 - im.width) // 2, (320 - im.height) // 2), im)
    out.save('stickers/' + os.path.basename(f))
def fit(src, size):
    im = Image.open(src).convert('RGBA'); im = im.crop(im.getbbox())
    W, H = size; sc = min((W - 8) / im.width, (H - 8) / im.height)
    im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    out = Image.new('RGBA', size, (0, 0, 0, 0)); out.paste(im, ((W - im.width) // 2, (H - im.height) // 2), im); return out
fs = sorted(glob.glob('stickers/[0-9]*.png'))
src = main_src or fs[0]
fit(src, (240, 240)).save('main.png'); fit(src, (96, 74)).save('tab.png')
with zipfile.ZipFile(name + '.zip', 'w') as z:
    for i, f in enumerate(fs, 1): z.write(f, f'{i:02d}.png')
    z.write('main.png', 'main.png'); z.write('tab.png', 'tab.png')
cols = 6; rows = (len(fs) + cols - 1) // cols
W = Image.new('RGB', (cols * 380, rows * 330), (155, 181, 214))
for i, f in enumerate(fs):
    im = Image.open(f); r, c = divmod(i, cols); W.paste(im, (c * 380 + 5, r * 330 + 5), im)
W.save(name + '_preview.png'); print(len(fs), 'stickers')
