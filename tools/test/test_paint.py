import asyncio,base64
from playwright.async_api import async_playwright
B='http://localhost:8765/proto'
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch()
    ctx=await br.new_context(viewport={'width':390,'height':760},device_scale_factor=2,is_mobile=True,has_touch=True)
    pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    async def tos(x,y,o='__pb'): return await pg.evaluate(f'{o}.toScreen({x},{y})')
    await pg.goto('http://localhost:8765/paint/');await pg.wait_for_timeout(1800);await pg.screenshot(path='shots/p_title.png')
    await pg.click('#daily');await pg.wait_for_timeout(300)
    pts=[(110,230),(300,230),(490,230),(110,420),(300,420),(490,420),(110,610),(300,610),(490,610),(110,780),(300,780),(490,780),(205,330),(395,520),(205,700)]
    for i,(x,y) in enumerate(pts):
      q=await tos(x,y,"__pb");await pg.mouse.click(*q);await pg.wait_for_timeout(450)
      if i==7: await pg.screenshot(path='shots/p_play.png')
    await pg.wait_for_timeout(1800);await pg.screenshot(path='shots/p_res.png')
    src=await pg.get_attribute('#preview','src');open('shots/p_img.jpg','wb').write(base64.b64decode(src.split(',')[1]))
    print(await pg.evaluate("decodeURIComponent(document.getElementById('share').href)"))
    print('errors',errs);await br.close()
asyncio.run(main())
