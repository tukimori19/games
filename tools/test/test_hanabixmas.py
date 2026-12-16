"""python3 tools/test/test_hanabixmas.py <スクショ保存先>（先に public で http.server 8765）"""
import sys,base64
from playwright.sync_api import sync_playwright
D=sys.argv[1]
with sync_playwright() as p:
    br=p.chromium.launch();pg=br.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True).new_page();errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('response',lambda r:r.status>=400 and errs.append(r.url))
    pg.goto('http://localhost:8765/proto/hanabixmas/');pg.wait_for_timeout(1200);pg.screenshot(path=D+'/0title.png')
    for k in (1,2,3):
        pg.click(f'[data-p="{k}"]');pg.wait_for_function('__hb.fin&&__hb.fin.t>1.9',timeout=30000);pg.screenshot(path=f'{D}/{k}peek.png');pg.wait_for_function("__hb.state=='title'",timeout=30000)
    pg.click('#daily')
    for k in range(3):
        pg.wait_for_function("__hb.state=='play'",timeout=60000);pg.wait_for_timeout(300)
        x,y=pg.evaluate("""()=>{const o=__hb.orbs;let b=o[0],n=-1;for(const a of o){const m=o.filter(c=>Math.hypot(a.x-c.x,a.y-c.y)<130).length;if(m>n){n=m;b=a}}const s=Math.min(innerWidth/600,innerHeight/900);return[(innerWidth-600*s)/2+b.x*s,(innerHeight-900*s)/2+b.y*s]}""")
        pg.mouse.click(x,y);pg.wait_for_timeout(2500);k or pg.screenshot(path=D+'/4play.png')
        pg.wait_for_function("__hb.state!='play'",timeout=60000)
    pg.wait_for_function("__hb.state=='over'",timeout=60000);pg.wait_for_timeout(600);pg.screenshot(path=D+'/5result.png')
    open(D+'/6img.jpg','wb').write(base64.b64decode(pg.get_attribute('#preview','src').split(',')[1]))
    print('total',pg.evaluate('__hb.total'),'tier',pg.evaluate('__hb.tier'),pg.inner_text('#shots').split());print('errors',errs);br.close()
