import asyncio,base64,math,os,sys,json
from playwright.async_api import async_playwright
R=520;H=math.pi/12
def P(r,a):return(math.sin(a)*r,-math.cos(a)*r)
# 切り方（紙の座標）：ふちからの枝の切り込み＋軸の穴
def strokes():
  S=[];t=math.tan(H)
  # ふちから三角の切り欠き（広げるとひし形の穴になる）
  for r,sd,w in [(120,-1,34),(190,1,40),(265,-1,48),(345,1,52),(420,-1,52)]:
    tip=(sd*t*(r+w/2)*.2,-(r+w/2))
    for k in range(5):
      rr=r+w*k/4;S.append([(sd*(t*rr+18),-rr),tip])
  S.append([(0,-28)])
  for r in [160,305]:S.append([(0,-r)])
  # 外側のふちから深い切り込み（とげとげの枝）
  for x in (-55,55):
    for k in range(3):S.append([(x*(1+k*.08),-475-k*6),(x*.15,-405)])
  return S
FPS=30
async def run(color_idx,reel=False,seed_flake=None):
  async with async_playwright() as p:
    br=await p.chromium.launch()
    vp={'width':432,'height':648}
    ctx=await br.new_context(viewport=vp,device_scale_factor=2.5,is_mobile=True,has_touch=True)
    if seed_flake:await ctx.add_init_script("try{localStorage.setItem('sf_last',%s)}catch(e){}"%json.dumps(seed_flake))
    pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.clock.install()
    await pg.goto('http://localhost:8765/snowflake/?notrack=1')
    import time as _t
    await pg.clock.pause_at(int(_t.time()*1000)+1500)
    await pg.add_style_tag(content='#mute,#undo,#back{display:none!important}')
    n=[0];os.makedirs('frames',exist_ok=True)
    async def adv(ms):
      steps=max(1,round(ms/1000*FPS))
      for _ in range(steps):
        await pg.clock.run_for(1000//FPS)
        if reel:
          await pg.screenshot(path=f'frames/f{n[0]:04d}.jpg',type='jpeg',quality=92);n[0]+=1
    await adv(1800)
    await pg.click(f'#swT button:nth-child({color_idx+1})');await adv(400)
    async def ts(x,y):return await pg.evaluate(f'__sf.toScreen({x},{y})')
    print('cutting',flush=True)
    for st in strokes():
      if len(st)==1:
        q=await ts(*st[0]);await pg.mouse.click(*q);await adv(130)
      else:
        a,b=st;qa=await ts(*a);await pg.mouse.move(*qa);await pg.mouse.down()
        for t in range(1,9):
          q=await ts(a[0]+(b[0]-a[0])*t/8,a[1]+(b[1]-a[1])*t/8);await pg.mouse.move(*q)
          if (reel and t%2==0) or t%4==0: await adv(34)
        await pg.mouse.up();await adv(66 if reel else 100)
    await adv(400)
    print('state',await pg.evaluate('__sf.state'),await pg.inner_text('#tV'),await pg.inner_text('#nV'))
    await pg.click('#done');await adv(6600)
    res=await pg.evaluate('JSON.stringify(__sf.result)')
    fl=await pg.evaluate('__sf.flake()')
    if reel:
      await pg.click('#watch');await adv(5000)
    await br.close();return res,fl,errs,n[0]
if __name__=='__main__':
  r,fl,e,n=asyncio.run(run(int(sys.argv[1]) if len(sys.argv)>1 else 0))
  print(r,e);open('flake.png','wb').write(base64.b64decode(fl.split(',')[1]))
