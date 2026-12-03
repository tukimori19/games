import asyncio,base64,math,random,time
from playwright.async_api import async_playwright
B='http://localhost:8765/proto'
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch()
    ctx=await br.new_context(viewport={'width':390,'height':760},device_scale_factor=2,is_mobile=True,has_touch=True)
    pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    async def tos(o,x,y): return await pg.evaluate(f"{o}.toScreen({x},{y})")
    async def save(name):
      src=await pg.get_attribute('#preview','src');open(f'shots/{name}_img.jpg','wb').write(base64.b64decode(src.split(',')[1]))
      print(name,(await pg.evaluate("decodeURIComponent(document.getElementById('share').href)")).split('\n')[0])
    async def waitover(o):
      for i in range(40):
        if await pg.evaluate(f"{o}.state")=='over':break
        await pg.wait_for_timeout(300)
      await pg.wait_for_timeout(500)
    # neon
    await pg.goto(B+'/neon/');await pg.wait_for_timeout(1200);await pg.screenshot(path='shots/n_title.png')
    await pg.click('#daily');t0=time.time();shot=False
    while await pg.evaluate("__ns.state")=='play':
      its=await pg.evaluate("__ns.items.filter(i=>!i.dead&&i.y<850&&i.y>60).map(i=>[i.x,i.y])")
      if its:
        its.sort();pts=[(its[0][0]-60,its[0][1])]+[tuple(i) for i in its]+[(its[-1][0]+60,its[-1][1])]
        q=await tos('__ns',*pts[0]);await pg.mouse.move(*q);await pg.mouse.down()
        for pt in pts[1:]:
          q=await tos('__ns',*pt);await pg.mouse.move(*q,steps=3)
        await pg.mouse.up()
        if not shot and time.time()-t0>8:await pg.screenshot(path='shots/n_play.png');shot=True
      await pg.wait_for_timeout(60)
    await waitover('__ns');await pg.screenshot(path='shots/n_res.png');await save('n')
    # kaleido
    await pg.goto(B+'/kaleido/');await pg.wait_for_timeout(1200);await pg.screenshot(path='shots/k_title.png')
    await pg.click('#daily');await pg.wait_for_timeout(300)
    q=await tos('__kl',300,450);await pg.mouse.move(*q);await pg.mouse.down();t0=time.time();shot=False;a=0
    while await pg.evaluate("__kl.state")=='play' and time.time()-t0<25:
      a+=0.25;r=40+130*(1+math.sin(a*0.37))+20*math.sin(a*1.7);x=300+r*math.cos(a);y=450+r*math.sin(a*1.13)
      q=await tos('__kl',x,y);await pg.mouse.move(*q,steps=2)
      if not shot and time.time()-t0>7:await pg.screenshot(path='shots/k_play.png');shot=True
    await pg.mouse.up();await waitover('__kl');await pg.screenshot(path='shots/k_res.png');await save('k')
    # seiza
    await pg.goto(B+'/seiza/');await pg.wait_for_timeout(1200);await pg.screenshot(path='shots/s_title.png')
    await pg.click('#daily');t0=time.time();shot=False
    while await pg.evaluate("__sz.state")=='play':
      st=await pg.evaluate("__sz.stars.filter(s=>!s.used).map(s=>[s.x,s.y])")
      if len(st)<3:break
      cur=random.choice(st);ch=[cur];rest=[s for s in st if s!=cur]
      for k in range(random.randint(3,7)):
        rest.sort(key=lambda s:math.hypot(s[0]-cur[0],s[1]-cur[1]))
        if not rest or math.hypot(rest[0][0]-cur[0],rest[0][1]-cur[1])>170:break
        cur=rest.pop(0);ch.append(cur)
      q=await tos('__sz',*ch[0]);await pg.mouse.move(*q);await pg.mouse.down()
      for s in ch[1:]:
        q=await tos('__sz',*s);await pg.mouse.move(*q,steps=8)
      if not shot and time.time()-t0>6:await pg.screenshot(path='shots/s_play.png');shot=True
      await pg.mouse.up();await pg.wait_for_timeout(150)
    await waitover('__sz');await pg.screenshot(path='shots/s_res.png');await save('s')
    print('errors',errs);await br.close()
asyncio.run(main())
