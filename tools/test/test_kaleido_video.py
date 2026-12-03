import asyncio,math,time
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch()
    ctx=await br.new_context(viewport={'width':390,'height':760},device_scale_factor=2,accept_downloads=True)
    pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto('http://localhost:8765/kaleido/');await pg.wait_for_timeout(800);await pg.click('#daily');await pg.wait_for_timeout(300)
    tos=lambda x,y:pg.evaluate(f"__kl.toScreen({x},{y})")
    q=await tos(300,450);await pg.mouse.move(*q);await pg.mouse.down();a=0;t0=time.time()
    while await pg.evaluate("__kl.state")=='play' and time.time()-t0<25:
      a+=0.25;r=40+120*(1+math.sin(a*0.37));q=await tos(300+r*math.cos(a),450+r*math.sin(a*1.13));await pg.mouse.move(*q,steps=2)
    await pg.mouse.up();await pg.wait_for_timeout(1800);await pg.screenshot(path='shots/kal_show.png');await pg.wait_for_timeout(700);await pg.screenshot(path='shots/kal_show2.png')
    await pg.wait_for_timeout(2500);print('state',await pg.evaluate("__kl.state"));await pg.screenshot(path='shots/kal_res.png')
    vis=await pg.is_visible('#rec');print('rec visible',vis)
    if vis:
      async with pg.expect_download(timeout=15000) as d:
        await pg.click('#rec')
      dl=await d.value;await dl.save_as('shots/'+dl.suggested_filename);print('video',dl.suggested_filename)
    print('errors',errs);await br.close()
asyncio.run(main())
