"""python3 tools/test/test_hanabixmas.py <保存先> [URL]（先に wrangler dev か public の http.server を起動）"""
import sys,base64
from playwright.sync_api import sync_playwright
D=sys.argv[1];U=sys.argv[2] if len(sys.argv)>2 else 'http://localhost:8765/hanabi/xmas/'
with sync_playwright() as p:
    br=p.chromium.launch();pg=br.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True).new_page();errs=[];ev=[]
    pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('response',lambda r:r.status>=400 and errs.append(r.url))
    pg.add_init_script("navigator.sendBeacon=(u,b)=>{b.text().then(t=>(window.__ev=window.__ev||[]).push(t));return true}")
    pg.goto(U);pg.wait_for_timeout(1200);pg.screenshot(path=D+'/0title.png');pg.click('#daily')
    for k in range(3):
        pg.wait_for_function("__hb.state=='play'",timeout=60000);pg.wait_for_timeout(300)
        x,y=pg.evaluate("""()=>{const o=__hb.orbs;let b=o[0],n=-1;for(const a of o){const m=o.filter(c=>Math.hypot(a.x-c.x,a.y-c.y)<130).length;if(m>n){n=m;b=a}}const s=Math.min(innerWidth/600,innerHeight/900);return[(innerWidth-600*s)/2+b.x*s,(innerHeight-900*s)/2+b.y*s]}""")
        pg.mouse.click(x,y);pg.wait_for_function("__hb.state!='play'",timeout=60000)
    pg.wait_for_function("__hb.state=='over'",timeout=60000);pg.wait_for_timeout(600);pg.screenshot(path=D+'/5result.png')
    print('total',pg.evaluate('__hb.total'),'tier',pg.evaluate('__hb.tier'),pg.inner_text('#shots').split());print('計測',pg.evaluate('window.__ev'));print('errors',errs);br.close()
