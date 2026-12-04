import asyncio,base64,io
from playwright.async_api import async_playwright
from PIL import Image,ImageDraw,ImageFont,ImageFilter
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch();pg=await br.new_page(viewport={'width':390,'height':760});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto('http://localhost:8765/xmastree/?notrack=1');await pg.wait_for_timeout(500);await pg.click('#start')
    b=await pg.query_selector_all('#tools button')
    for k in range(20):await b[k%6].click();await pg.wait_for_timeout(110)
    for k in range(4):await b[6].click();await pg.wait_for_timeout(350)
    await pg.wait_for_timeout(800);await pg.click('#go');await pg.wait_for_timeout(8000)
    d=await pg.evaluate('__xm.snap(1200,1800)');print(errs,await pg.evaluate('__xm.score'))
    await br.close();return Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB')
im=asyncio.run(main());im.save('xm_scene.png')
W,H=1200,630;og=Image.new('RGB',(W,H))
bg=im.crop((0,0,1200,630)).resize((W,H));og.paste(bg.filter(ImageFilter.GaussianBlur(2)),(0,0))
dome=im.crop((60,240,1140,1560))  # ドームと台座
dh=600;dw=int(dome.width*dh/dome.height);og.paste(dome.resize((dw,dh),Image.LANCZOS),(30,15))
d=ImageDraw.Draw(og);F='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
def txt(t,y,size,fill,glow=None,cx=840):
  f=ImageFont.truetype(F,size);w=d.textlength(t,font=f);x=cx-w/2
  if glow:
    g=Image.new('RGBA',(W,H),(0,0,0,0));ImageDraw.Draw(g).text((x,y),t,font=f,fill=glow);g=g.filter(ImageFilter.GaussianBlur(12));o=og.convert('RGBA');o.alpha_composite(g);o.alpha_composite(g);og.paste(o.convert('RGB'))
  ImageDraw.Draw(og).text((x,y),t,font=f,fill=fill)
txt('ポンポン・',150,64,(255,243,196),(255,179,0))
txt('クリスマスツリー',235,64,(255,243,196),(255,179,0))
txt('押すだけで飾りがポン！',350,34,(255,255,255))
txt('点灯してスノードームに✦',400,34,(255,255,255))
txt('ひまつぶしゲーム広場',545,24,(220,225,240))
og.save('games/public/xmastree/og.png');og.resize((480,252),Image.LANCZOS).save('games/public/xmastree/thumb.jpg',quality=88)
