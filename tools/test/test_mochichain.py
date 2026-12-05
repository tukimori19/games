# もちっこ ぷにぷに連鎖：自動プレイ＋OGP用スクショ
import asyncio
from playwright.async_api import async_playwright
U='http://localhost:8765/mochichain/?notrack=1'
TAP="""()=>{const m=__mochi.mochis;let best=null,bc=-1;for(const a of m){let c=0;for(const b of m){const d=Math.hypot(a.x-b.x,a.y-b.y);if(d<140)c++}if(c>bc){bc=c;best=a}}
const cv=document.getElementById('c'),r=cv.getBoundingClientRect(),sx=r.width/cv.width*(devicePixelRatio>1?1:1);
return [best.x,best.y]}"""
async def play(br,vp,name,shots,og=False):
  ctx=await br.new_context(viewport=vp,device_scale_factor=1 if og else 2,has_touch=not og)
  pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:m.type=='error' and errs.append(m.text))
  await pg.goto(U);await pg.wait_for_timeout(800)
  if not og: await pg.screenshot(path=f'/home/claude/shots/{name}_title.png')
  await pg.click('#startBtn');await pg.wait_for_timeout(500)
  x,y=await pg.evaluate(TAP)
  await pg.mouse.click(x,y)
  for t in shots:
    await pg.wait_for_timeout(t);await pg.screenshot(path=f'/home/claude/shots/{name}_{t}.png')
  for i in range(40):
    if await pg.evaluate("!document.getElementById('result').classList.contains('hidden')"):break
    await pg.wait_for_timeout(500)
  await pg.wait_for_timeout(300)
  if not og: await pg.screenshot(path=f'/home/claude/shots/{name}_res.png')
  st=await pg.evaluate("__mochi.stats");print(name,st,'errors',errs);await ctx.close()
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch()
    await play(br,{'width':390,'height':760},'phone',[700,1500])
    await play(br,{'width':1200,'height':630},'og',[500,800,1100,1400],og=True)
    await br.close()
asyncio.run(main())
