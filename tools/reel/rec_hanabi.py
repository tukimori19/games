# 連鎖花火を自動プレイして 1080x1920 のコマ（frames/）と出来事の時刻（events.json）を作る
# 使い方: cd public && python3 -m http.server 8765 を起動 → 作業フォルダで python3 rec_hanabi.py
# 他のゲームはこのファイルをコピーして「遊び方」の部分だけ書き換える。page.clock.pause_at は秒（ミリ秒を渡すと日付が狂う）
import asyncio,os,json,time
from playwright.async_api import async_playwright
FPS=30
JS_HOOK="""(()=>{const d=document.createElement('div');d.id='tap';document.body.appendChild(d)})()"""
# ゲームの関数はIIFEの中で外から触れないので、爆発は「消えた玉の数」の増え方で数える
DENSE="""(()=>{const o=__hb.orbs.filter(o=>o.alive);let best=o[0],bn=-1;for(const a of o){let n=0;for(const b of o)if(Math.hypot(a.x-b.x,a.y-b.y)<130)n++;if(n>bn){bn=n;best=a}}const sc=Math.min(innerWidth/600,innerHeight/900);return[(innerWidth-600*sc)/2+best.x*sc,(innerHeight-900*sc)/2+best.y*sc]})()"""
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    ctx=await br.new_context(viewport={'width':432,'height':768},device_scale_factor=2.5,is_mobile=True,has_touch=True)
    pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.clock.install()
    await pg.goto('http://localhost:8765/hanabi/?notrack=1')
    await pg.clock.pause_at(time.time()+1.5)
    await pg.add_style_tag(content='#mute{display:none!important}#tap{position:fixed;z-index:99;width:44px;height:44px;margin:-22px 0 0 -22px;border-radius:50%;background:rgba(255,255,255,.45);border:3px solid #fff;pointer-events:none;opacity:0;transition:opacity .15s}')
    await pg.evaluate(JS_HOOK)
    n=[0];ev=[];last=[0];os.makedirs('frames',exist_ok=True)
    async def adv(ms):
      for _ in range(max(1,round(ms/1000*FPS))):
        await pg.clock.run_for(1000//FPS)
        dead=await pg.evaluate("__hb.orbs.filter(o=>!o.alive).length")
        if dead>last[0]: ev.append([n[0]/FPS,'boom',dead-last[0]])
        last[0]=dead
        await pg.screenshot(path=f'frames/f{n[0]:04d}.jpg',type='jpeg',quality=92);n[0]+=1
    async def showtap(x,y):
      await pg.evaluate(f"(()=>{{const t=document.getElementById('tap');t.style.left='{x}px';t.style.top='{y}px';t.style.opacity=1;setTimeout(()=>t.style.opacity=0,200)}})()")
    await adv(1800)
    b=await (await pg.query_selector('#daily')).bounding_box()
    await showtap(b['x']+b['width']/2,b['y']+b['height']/2);ev.append([n[0]/FPS,'start'])
    await pg.click('#daily');await adv(700)
    for k in range(3):
      x,y=await pg.evaluate(DENSE)
      await showtap(x,y);ev.append([n[0]/FPS,f'shot{k+1}'])
      await pg.mouse.click(x,y);last[0]=0
      await adv(600)
      for i in range(200):
        st=await pg.evaluate("__hb.state")
        if st!='play':break
        await adv(100)
      ev.append([n[0]/FPS,f'end{k+1}:'+str(await pg.evaluate("__hb.total"))])
      await adv(1500 if k<2 else 1200)
    await adv(2500)
    ev.append([n[0]/FPS,'final:'+str(await pg.evaluate("__hb.total"))])
    json.dump(ev,open('events.json','w'));print('errs',errs,'frames',n[0])
    await br.close()
asyncio.run(main())
