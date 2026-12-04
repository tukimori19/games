import asyncio,os,json,time
from playwright.async_api import async_playwright
FPS=30
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch()
    ctx=await br.new_context(viewport={'width':432,'height':648},device_scale_factor=2.5,is_mobile=True,has_touch=True)
    pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.clock.install()
    await pg.goto('http://localhost:8765/xmastree/?notrack=1')
    await pg.clock.pause_at(int(time.time()*1000)+1500)
    await pg.add_style_tag(content='#mute,#undo,#back{display:none!important}#tap{position:fixed;z-index:99;width:44px;height:44px;margin:-22px 0 0 -22px;border-radius:50%;background:rgba(255,255,255,.45);border:3px solid #fff;pointer-events:none;opacity:0;transition:opacity .15s}')
    await pg.evaluate("const d=document.createElement('div');d.id='tap';document.body.appendChild(d)")
    n=[0];ev={};os.makedirs('frames_xm',exist_ok=True)
    async def adv(ms):
      for _ in range(max(1,round(ms/1000*FPS))):
        await pg.clock.run_for(1000//FPS);await pg.screenshot(path=f'frames_xm/f{n[0]:04d}.jpg',type='jpeg',quality=92);n[0]+=1
    async def tap(sel_or_el,key=None):
      el=await pg.query_selector(sel_or_el) if isinstance(sel_or_el,str) else sel_or_el
      b=await el.bounding_box();x,y=b['x']+b['width']/2,b['y']+b['height']/2
      await pg.evaluate(f"(()=>{{const t=document.getElementById('tap');t.style.left='{x}px';t.style.top='{y}px';t.style.opacity=1;setTimeout(()=>t.style.opacity=0,180)}})()")
      if key:ev.setdefault(key,[]).append(n[0]/FPS)
      await el.click()
    await adv(1500)
    await tap('#start','start');await adv(400)
    btns=await pg.query_selector_all('#tools button')
    for k in range(18):await tap(btns[k%6],'throw');await adv(240)
    for k in range(4):await tap(btns[6],'lite');await adv(480)
    await adv(300);await tap('#go','go');await adv(6900)
    await tap('#watch','watch');await adv(600)
    box=await (await pg.query_selector('#c')).bounding_box()
    for k in range(3):
      ev.setdefault('shake',[]).append(n[0]/FPS)
      cxp,cyp=box['width']/2,box['height']*.45
      await pg.mouse.move(cxp-80,cyp);await pg.mouse.down()
      for i in range(6):await pg.mouse.move(cxp+(80 if i%2==0 else -80),cyp);await adv(60)
      await pg.mouse.up();await adv(900)
    await adv(800)
    ev['end']=n[0]/FPS;json.dump(ev,open('xm_events.json','w'));print(errs,n[0],ev)
    await br.close()
asyncio.run(main())
