# 連鎖花火クリスマス版リール（結果ファースト：サンタ花火→1発目の全部→しめの案内）
# 作業フォルダ（rec_hanabixmas.py の frames/ と events.json がある所）で実行。voice/z1.wav〜z4.wav があれば声も入る
#   プレビュー: python3 compose_hanabixmas.py 1 3 8 12 → p_秒.jpg ／ 本番: 引数なし → reel_hanabi_xmas.mp4
import json,os,sys,subprocess,random,wave
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS,SR=1080,1920,30,44100
FB='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc';F=lambda s:ImageFont.truetype(FB,s)
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ev=json.load(open('events.json'));NF=len(os.listdir('frames'));T={e[1].split(':')[0]:e for e in ev if e[1]!='boom'}
shot,opn=T['shot1'][0],T['open'][0];SCORE=int(T['end1'][1].split(':')[1])
A0,A1=opn+.45,opn+2.15            # 結果ファースト
B0,B1=shot-.9,opn+2.2             # 1発目を通しで
LA,LB,LC=A1-A0,B1-B0,2.9;END=LA+LB+LC
src=lambda t:A0+t if t<LA else B0+t-LA   # リールの秒 → 録画の秒
at=lambda s:LA+s-B0                      # 録画の秒 → リールの秒（通し部分）
VOICE=all(os.path.exists(f'voice/z{i}.wav') for i in (1,2,3,4));VS=[]
if VOICE:   # 声の開始（重ならないようにずらす）。最後の声が終わるまで締めの画面を伸ばす
    c=0
    for i,t in enumerate([.05,LA+.2,at(shot)+1.6,LA+LB-.9],1):
        with wave.open(f'voice/z{i}.wav') as w:n=w.getnframes()/w.getframerate()
        t=max(t,c);VS.append(t);c=t+n+.12
    END=max(END,c+.4);print('声の開始',[round(v,2) for v in VS],'全体',round(END,2))
CAPS=[(0,LA,f'タップ1回で {SCORE}発！'),(LA+.15,at(shot)+.75,'ねらって、1回タップ'),(at(shot)+1.3,at(T['end1'][0])-.1,'つながるほど豪華に！'),(at(opn)-.1,LA+LB,'しめは もちっこサンタ！')]
ease=lambda x:1-(1-max(0,min(1,x)))**3
def cap(img,t):
    for a,b,s in CAPS:
        if not a<=t<b:continue
        k=1 if a==0 else ease((t-a)/.18);f=F(84);d=ImageDraw.Draw(img);w=d.textlength(s,font=f);lay=Image.new('RGBA',(W,H));l=ImageDraw.Draw(lay);y=270+int((1-k)*-40)
        l.rounded_rectangle((W/2-w/2-44,y-68,W/2+w/2+44,y+68),40,fill=(232,40,60,235),outline=(255,255,255,255),width=6);l.text((W/2,y-4),s,font=f,fill=(255,255,255,255),anchor='mm')
        lay.putalpha(lay.getchannel('A').point(lambda v:int(v*k)));img.alpha_composite(lay)
def center(d,y,s,size,fill,**k):d.text((W/2,y),s,font=F(size),fill=fill,anchor='mm',**k)
og=Image.open(os.path.join(ROOT,'public/hanabi/xmas/og.png')).convert('RGBA')
def endcard(t):
    img=Image.open(f'frames/f{min(NF-1,int(B1*FPS)):04d}.jpg').convert('RGBA').filter(ImageFilter.GaussianBlur(14));img.alpha_composite(Image.new('RGBA',(W,H),(5,8,34,150)))
    k=ease(t/.3);card=og.resize((960,504),Image.LANCZOS);m=Image.new('L',card.size,0);ImageDraw.Draw(m).rounded_rectangle((0,0,959,503),36,fill=int(255*k));img.paste(card,(60,int(300+(1-k)*60)),m)
    d=ImageDraw.Draw(img);center(d,930,'何発つながった？',100,(255,228,92,255));center(d,1060,'コメントで教えてね',72,(255,255,255,255))
    d.rounded_rectangle((90,1180,990,1310),65,fill=(255,228,92,255));center(d,1240,'プロフィールのリンクから遊べるよ',50,(61,35,20,255));center(d,1380,'無料・登録なし',44,(220,230,255,255));return img
def frame(i):
    t=i/FPS
    if t>=LA+LB:img=endcard(t-LA-LB)
    else:
        img=Image.open(f'frames/f{min(NF-1,int(src(t)*FPS)):04d}.jpg').convert('RGBA');cap(img,t)
        if 0<=t-LA<.12:img.alpha_composite(Image.new('RGBA',(W,H),(255,255,255,int(200*(1-(t-LA)/.12)))))
    if VOICE:ImageDraw.Draw(img).text((W-30,1898),'VOICEVOX:ずんだもん',font=F(24),fill=(255,255,255,230) if t>=LA+LB else (40,60,120,230),anchor='rm')
    return img.convert('RGB')
if len(sys.argv)>1:
    for t in sys.argv[1:]:frame(int(float(t)*FPS)).save(f'p_{t}.jpg')
    print('LA',LA,'LB',LB,'END',END);sys.exit()
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','19','-preset','medium','-pix_fmt','yuv420p','v.mp4'],stdin=subprocess.PIPE)
for i in range(int(END*FPS)):p.stdin.write(frame(i).tobytes())
p.stdin.close();assert p.wait()==0
def load(q):return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',q,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32)
mix=np.zeros(int((END+3)*SR),np.float32)
def add(x,t,g):
    s=int(max(0,t)*SR);e=min(len(mix),s+len(x));mix[s:e]+=x[:e-s]*g
P=lambda q:os.path.join(ROOT,'public',q);L,BO,BE=load(P('hanabi/launch.mp3')),load(P('hanabi/booms.mp3')),load(P('sounds/xmas_bell.mp3'));boom=lambda i:BO[int(i*1.2*SR):int((i*1.2+1.05)*SR)]
g=.42 if VOICE else 1;random.seed(3);last=-1
add(boom(0),0,.7*g);add(boom(4),.12,.5*g);add(BE,.1,.3*g)
add(L,at(shot),.6*g);add(boom(0),at(shot)+len(L)/SR-.03,.7*g)
for e in ev:
    if e[1]=='boom' and e[0]-last>=.08:add(boom(random.randrange(8)),at(e[0]),.36*g);last=e[0]
add(L,at(T['fin'][0]),.55*g);add(boom(4),at(opn),.8*g);add(BE,at(opn),.35*g)
if VOICE:
    for i,t in enumerate(VS,1):add(load(f'voice/z{i}.wav'),t,1.9)
mix=mix[:int(END*SR)];mix[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR));mix=np.tanh(mix*1.1);mix=mix/np.abs(mix).max()*.95
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','v.mp4','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:v','copy','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart','reel_hanabi_xmas.mp4'],input=mix.astype(np.float32).tobytes(),check=True);print('できた',round(END,2),'秒','声あり' if VOICE else '声なし')
