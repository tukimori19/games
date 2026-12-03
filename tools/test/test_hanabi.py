import asyncio
from playwright.async_api import async_playwright
B='http://localhost:8765/proto'
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch()
    ctx=await br.new_context(viewport={'width':390,'height':760},device_scale_factor=2,is_mobile=True,has_touch=True)
    pg=await ctx.new_page();errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('response',lambda r:print('RESP',r.status,r.url) if 'launch' in r.url else None)
    await pg.goto('http://localhost:8765/hanabi/');await pg.wait_for_timeout(1500);await pg.screenshot(path='shots/h_title.png')
    await pg.click('#daily')
    for k in range(3):
      await pg.wait_for_timeout(500)
      # tap near densest orb
      pos=await pg.evaluate("""(()=>{const o=__hb.orbs.filter(o=>o.alive);let best=o[0],bn=-1;for(const a of o){let n=0;for(const b of o)if(Math.hypot(a.x-b.x,a.y-b.y)<130)n++;if(n>bn){bn=n;best=a}}const r=document.getElementById('c').getBoundingClientRect();const sc=Math.min(innerWidth/600,innerHeight/900);return[(innerWidth-600*sc)/2+best.x*sc,(innerHeight-900*sc)/2+best.y*sc]})()""")
      await pg.mouse.click(pos[0],pos[1])
      await pg.wait_for_timeout(1300)
      if k==0: await pg.screenshot(path='shots/h_play.png')
      for i in range(40):
        st=await pg.evaluate("__hb.state")
        if st!='play': break
        await pg.wait_for_timeout(300)
      await pg.wait_for_timeout(1600)
    await pg.wait_for_timeout(1500)
    print('hanabi',await pg.evaluate("__hb.state"),await pg.evaluate("__hb.total"))
    await pg.screenshot(path='shots/h_res.png')
    src=await pg.get_attribute('#preview','src')
    import base64;open('shots/h_img.jpg','wb').write(base64.b64decode(src.split(',')[1]))
    print(await pg.evaluate("decodeURIComponent(document.getElementById('share').href)"))
    print('errors',errs);await br.close()
asyncio.run(main())
