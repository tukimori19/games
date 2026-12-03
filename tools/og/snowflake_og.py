import asyncio,base64,io
from rec import run
from PIL import Image,ImageDraw,ImageFont,ImageFilter
fl=[]
for ci in [0,1,2]:
  r,f,e,n=asyncio.run(run(ci));fl.append(Image.open(io.BytesIO(base64.b64decode(f.split(',')[1]))).convert('RGBA'));print(ci,r,e)
fl[0].save('flake_w.png')
W,H=1200,630
bg=Image.new('RGBA',(W,H));d=ImageDraw.Draw(bg)
for y in range(H):d.line([(0,y),(W,y)],fill=(7+int(20*y/H),16+int(32*y/H),48+int(54*y/H),255))
import random;random.seed(4)
for i in range(140):
  x,y,r=random.random()*W,random.random()*H,random.random()*2.4+.6;d.ellipse([x-r,y-r,x+r,y+r],fill=(255,255,255,int(90+random.random()*120)))
def put(img,cx,cy,size,rot):
  im=img.resize((size,size),Image.LANCZOS).rotate(rot,resample=Image.BICUBIC)
  glow=Image.new('RGBA',im.size,(170,215,255,0));glow.putalpha(im.getchannel('A').point(lambda a:a*0.8));glow=glow.filter(ImageFilter.GaussianBlur(size/40))
  bg.alpha_composite(glow,(cx-size//2,cy-size//2));bg.alpha_composite(im,(cx-size//2,cy-size//2))
put(fl[1],120,110,190,10);put(fl[2],505,520,200,20);put(fl[0],300,315,520,0)
F='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
d=ImageDraw.Draw(bg)
def txt(t,y,size,fill,glow=None):
  f=ImageFont.truetype(F,size);w=d.textlength(t,font=f);x=880-w/2
  if glow:
    g=Image.new('RGBA',(W,H),(0,0,0,0));ImageDraw.Draw(g).text((x,y),t,font=f,fill=glow);g=g.filter(ImageFilter.GaussianBlur(12));bg.alpha_composite(g);bg.alpha_composite(g)
  ImageDraw.Draw(bg).text((x,y),t,font=f,fill=fill)
txt('雪の結晶カット',190,84,(230,245,255,255),(122,200,255,255))
txt('折って、切って、広げたら',320,34,(255,255,255,255))
txt('世界にひとつの雪の結晶！',370,34,(255,255,255,255))
txt('ひまつぶしゲーム広場',545,24,(255,255,255,180))
bg=bg.convert('RGB');bg.save('games/public/snowflake/og.png');bg.resize((480,252),Image.LANCZOS).save('games/public/snowflake/thumb.jpg',quality=88)
