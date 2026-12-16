# 連鎖花火クリスマス版の録画（結果ファースト用：1発目だけ録る）。作業フォルダで実行 → frames/ と events.json
# 1発で35連鎖以上になる日付・押す場所は先に計算しておき、引数で渡す： rec_hanabixmas.py 2026-12-17 375 440 2.0
import sys,os,json,datetime
from playwright.sync_api import sync_playwright
DAY,TX,TY,WAIT=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]);FPS=30
with sync_playwright() as p:
    br=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    pg=br.new_context(viewport={'width':432,'height':768},device_scale_factor=2.5,is_mobile=True,has_touch=True).new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    t0=datetime.datetime.fromisoformat(DAY+'T12:00:00+09:00').timestamp();pg.clock.install(time=t0)
    pg.goto('http://localhost:8765/hanabi/xmas/?notrack=1');pg.clock.pause_at(t0+3)
    pg.add_style_tag(content='#mute{display:none!important}#tap{position:fixed;z-index:99;width:52px;height:52px;margin:-26px 0 0 -26px;border-radius:50%;background:rgba(255,255,255,.45);border:3px solid #fff;pointer-events:none;opacity:0;transition:opacity .15s}')
    pg.evaluate("(()=>{const d=document.createElement('div');d.id='tap';document.body.appendChild(d)})()")
    n=0;ev=[];last=0;os.makedirs('frames',exist_ok=True);[os.remove('frames/'+f) for f in os.listdir('frames')]
    def adv(sec):
        global n,last
        for _ in range(max(1,round(sec*FPS))):
            pg.clock.run_for(1000//FPS);dead=pg.evaluate("__hb.orbs.filter(o=>!o.alive).length")
            if dead>last:ev.append([n/FPS,'boom',dead-last])
            last=dead;pg.screenshot(path=f'frames/f{n:04d}.jpg',type='jpeg',quality=93);n+=1
    pg.click('#daily');pg.wait_for_timeout(700);adv(.5)
    s=min(432/600,768/900);x=(432-600*s)/2+TX*s;y=(768-900*s)/2+TY*s
    adv(max(0,WAIT-.5-.7))
    pg.evaluate(f"(()=>{{const t=document.getElementById('tap');t.style.left='{x}px';t.style.top='{y}px';t.style.opacity=1;setTimeout(()=>t.style.opacity=0,450)}})()")
    ev.append([n/FPS,'shot1']);pg.mouse.click(x,y)
    while pg.evaluate("__hb.state")=='play':adv(1/FPS)
    ev.append([n/FPS,'end1:'+str(pg.evaluate("__hb.total"))]);fin=False
    while pg.evaluate("__hb.state")!='play':
        adv(1/FPS)
        f=pg.evaluate("__hb.fin&&[__hb.fin.t,__hb.fin.open,__hb.fin.tier]")
        if f and 'fin' not in [e[1] for e in ev]:ev.append([n/FPS,'fin'])
        if f and f[1] and not fin:fin=True;ev.append([n/FPS,'open:'+str(f[2])])
    json.dump(ev,open('events.json','w'));print('errs',errs,'frames',n,[e for e in ev if e[1]!='boom']);br.close()
