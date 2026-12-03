import asyncio,base64
from playwright.async_api import async_playwright
B='http://localhost:8765/proto'
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch()
    ctx=await br.new_context(viewport={'width':390,'height':760},device_scale_factor=2,is_mobile=True,has_touch=True)
    pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    # tower
    await pg.goto('http://localhost:8765/mochitower/');await pg.wait_for_timeout(1200);await pg.screenshot(path='shots/t_title.png')
    await pg.click('#daily');await pg.wait_for_timeout(200)
    await pg.evaluate("""setInterval(()=>{const c=__mt.cur,t=__mt.tower;if(!c||c.drop||__mt.state!=='play')return;const top=t[t.length-1];const tol=Math.random()<.85?5:60;if(Math.abs(c.x-top.x)<tol){const cv=document.getElementById('c');cv.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}))}},16)""")
    await pg.wait_for_timeout(15000);await pg.screenshot(path='shots/t_play.png')
    for i in range(60):
      if await pg.evaluate("__mt.state")=='over':break
      await pg.wait_for_timeout(500)
    await pg.wait_for_timeout(400);await pg.screenshot(path='shots/t_res.png')
    src=await pg.get_attribute('#preview','src');open('shots/t_img.jpg','wb').write(base64.b64decode(src.split(',')[1]))
    print(await pg.evaluate("decodeURIComponent(document.getElementById('share').href)"))
    print('errors',errs);await br.close()
asyncio.run(main())
