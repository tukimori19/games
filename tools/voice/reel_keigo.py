import os, sys, subprocess, math
os.chdir('/home/claude/reel')
import render as R
from PIL import Image, ImageDraw

SD = '/home/claude/games/tools/stickers/stickers/'
R.ST = {os.path.splitext(f)[0]: Image.open(SD + f).convert('RGBA') for f in sorted(os.listdir(SD)) if f[0].isdigit()}
W, H, FPS = R.W, R.H, R.FPS
F = R.F
K2 = '/home/claude/vv/k2/'
DUR = [float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{K2}k{i}.wav'])) for i in range(1, 7)]
SUB = ['もちっこの、敬語スタンプが\nできたのだ！', '頼まれごとには、承知しました。', '予定が変わったら、確認します。',
       'あいさつは、お疲れさまです。', 'でも、たまには本音が、\nぷくっと出るのだ。', '全部で24種類。\nお仕事のおともに、どうぞなのだ！']
VO = [0.35, 1.25, 1.25, 1.25, 1.25, 0.35]   # 各場面で声が始まる時刻
SCN_D = [max(3.3, VO[i] + DUR[i] + 0.45) for i in range(6)]
SCN_D[-1] = VO[-1] + DUR[-1] + 1.6

def friend_msg(img, t, name, text, y=560):
    a = R.ease_out(t / 0.3)
    if a <= 0: return
    lay = R.layer(); d = ImageDraw.Draw(lay)
    R.avatar(d, 150, y + 60)
    d.text((225, y - 4), name, font=F('Medium', 32), fill=(60, 70, 100, 255), anchor='lm')
    f = F('Medium', 50); lines = text.split('\n')
    tw = max(d.textlength(l, font=f) for l in lines); bh = 70 * len(lines) + 50
    bx0, by0 = 225, y + 25
    R.rr(d, (bx0, by0, bx0 + tw + 70, by0 + bh), 44, (255, 255, 255, 255))
    d.polygon([(bx0 + 4, by0 + 30), (bx0 - 22, by0 + 22), (bx0 + 10, by0 + 60)], fill='white')
    for i, l in enumerate(lines):
        d.text((bx0 + 35, by0 + 25 + 70 * i + 35), l, font=f, fill=(40, 40, 50, 255), anchor='lm')
    img.alpha_composite(R.with_alpha(R.offset(lay, (1 - a) * 40), a))
    return by0 + bh

def subtitle(img, text, a):
    if a <= 0: return
    lay = R.layer(); d = ImageDraw.Draw(lay)
    f = F('Black', 48); lines = text.split('\n')
    tw = max(d.textlength(l, font=f) for l in lines); h = 70 * len(lines) + 40
    x0, y0 = (W - tw) / 2 - 44, 1420
    d.rounded_rectangle((x0, y0, x0 + tw + 88, y0 + h), 34, fill=(255, 255, 255, 235), outline=(126, 184, 88, 255), width=6)
    for i, l in enumerate(lines):
        d.text((W / 2, y0 + 20 + 35 + 70 * i), l, font=f, fill=(60, 110, 40, 255), anchor='mm')
    d.text((x0 + 20, y0 - 8), 'ずんだもん', font=F('Black', 30), fill=(255, 255, 255, 255), anchor='lm', stroke_width=6, stroke_fill=(126, 184, 88, 255))
    img.alpha_composite(R.with_alpha(lay, a))

CHATS = [('上司', 'この資料、明日までに\nお願いできる？', 'shouchi', '頼まれごとに'),
         ('チーム', '会議の時間が\n15時に変わりました', 'kakunin', '予定の変更に'),
         ('先輩', '今日もお疲れさま！', 'otsukare', '一日の終わりに'),
         ('上司', 'ごめん、これも急ぎで\nお願い！', 'shouchi_puku', '本音がもれるときに')]

def scene(i, t):
    img = R.BGIMG.copy()
    if i == 0:
        a = R.ease_out(t / .4); lay = R.layer(); d = ImageDraw.Draw(lay)
        d.text((W / 2, 430), 'もちっこ', font=F('Black', 120), fill='white', anchor='mm', stroke_width=14, stroke_fill=R.BROWN)
        d.text((W / 2, 590), '敬語スタンプ', font=F('Black', 96), fill=(240, 128, 70, 255), anchor='mm', stroke_width=12, stroke_fill=(255, 255, 255, 255))
        img.alpha_composite(R.with_alpha(R.offset(lay, (1 - a) * 50), a))
        s = R.pop((t - .4) / .5); bob = math.sin(max(0, t - .9) * 4) * 10
        R.paste_scaled(img, R.st('shouchi'), W / 2, 1010 + bob, 1.8 * s)
    elif i <= 4:
        name, msg, key, ti = CHATS[i - 1]
        R.header(img, t, i, 4, ti)
        bottom = friend_msg(img, t - .2, name, msg) or 800
        R.my_sticker(img, t - VO[i] + .1, key, max(bottom, 700) + 60, maxw=600)
    else:
        a = R.ease_out(t / .4); lay = R.layer(); d = ImageDraw.Draw(lay)
        d.text((W / 2, 300), '全24種類', font=F('Black', 110), fill='white', anchor='mm', stroke_width=14, stroke_fill=R.BROWN)
        img.alpha_composite(R.with_alpha(lay, a))
        keys = list(R.ST.keys()); cw, ch = 250, 168; x0 = (W - cw * 4) / 2; y0 = 392
        for n, k in enumerate(keys):
            r, c = divmod(n, 4); s0 = R.ST[k]
            sc = min((cw - 6) / s0.width, (ch - 6) / s0.height) * R.pop((t - .2 - n * .04) / .35)
            R.paste_scaled(img, s0, x0 + cw * c + cw / 2, y0 + ch * r + ch / 2, sc)
    # 字幕
    vs, ve = VO[i] - .15, VO[i] + DUR[i] + .25
    a = R.ease_out((t - vs) / .2) if t < ve else 1 - R.ease_out((t - ve) / .2)
    if i == 5: a = R.ease_out((t - vs) / .2)
    subtitle(img, SUB[i], a)
    ImageDraw.Draw(img).text((W - 40, 1880), 'VOICEVOX:ずんだもん', font=F('Bold', 26), fill=(255, 255, 255, 230), anchor='rm')
    return img

if __name__ == '__main__':
    if sys.argv[1:] and sys.argv[1] == 'still':
        i, t = int(sys.argv[2]), float(sys.argv[3]); scene(i, t).convert('RGB').save(f'k2_{i}.png'); sys.exit()
    files = []
    for i in range(6):
        out = f'k2s_{i}.mp4'; tmp = out + '.tmp.mp4'
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-f', 'mp4', tmp], stdin=subprocess.PIPE)
        for f in range(int(round(SCN_D[i] * FPS))): p.stdin.write(scene(i, f / FPS).convert('RGB').tobytes())
        p.stdin.close(); assert p.wait() == 0; os.replace(tmp, out); files.append(out)
    open('k2list.txt', 'w').write(''.join(f"file '{f}'\n" for f in files))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-i', 'k2list.txt', '-c', 'copy', 'k2v.mp4'], check=True)
    starts = []; acc = 0
    for i in range(6): starts.append(acc + VO[i]); acc += SCN_D[i]
    inp = []; flt = []
    for i in range(6):
        inp += ['-i', f'{K2}k{i + 1}.wav']; ms = int(starts[i] * 1000); flt.append(f'[{i}:a]adelay={ms}|{ms}[a{i}]')
    flt.append(''.join(f'[a{i}]' for i in range(6)) + f'amix=inputs=6:normalize=0,apad,atrim=0:{acc:.2f}[a]')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + inp + ['-filter_complex', ';'.join(flt), '-map', '[a]', '-ar', '44100', '-c:a', 'aac', '-b:a', '160k', 'k2a.m4a'], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'k2v.mp4', '-i', 'k2a.m4a', '-map', '0:v', '-map', '1:a', '-c', 'copy', '-shortest', '-movflags', '+faststart', 'reel_mochikko_keigo.mp4'], check=True)
    print('done', acc)
