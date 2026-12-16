"""連鎖花火クリスマス版の og.png / thumb.jpg を作る（public で http.server 8765 を起動してから）"""
import os,base64,io
from playwright.sync_api import sync_playwright
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));O=os.path.join(R,'public/hanabi/xmas')
src=open(os.path.join(O,'index.html'),encoding='utf-8').read().replace('window.__hb={','window.__og={drawShape,santaMochi,deerMochi,drawTown,FL};window.__hb={')
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':1200,'height':630})
    g.route('**/hanabi/xmas/',lambda r:r.fulfill(body=src,content_type='text/html'));g.goto('http://localhost:8765/hanabi/xmas/?notrack=1'.split('?')[0]);g.wait_for_timeout(500)
    d=g.evaluate("""()=>{const k=document.createElement('canvas');k.width=1200;k.height=630;const c=k.getContext('2d'),o=__og;
      const q=c.createLinearGradient(0,0,0,630);q.addColorStop(0,'#040720');q.addColorStop(.6,'#122058');q.addColorStop(1,'#3a3f86');c.fillStyle=q;c.fillRect(0,0,1200,630);
      for(const x0 of [0,600]){c.save();c.beginPath();c.rect(x0,0,600,630);c.clip();c.translate(x0,-290);o.drawTown(c,0,600,930);c.restore()}
      c.fillStyle='#fff';for(const f of o.FL){c.globalAlpha=.35+f.r*.14;c.beginPath();c.arc(f.x*1200,f.y*630,f.r*1.5,0,7);c.fill()}c.globalAlpha=1;
      o.drawShape(c,'snow',1050,130,.5,1,.75);o.drawShape(c,'snow',80,120,.36,1,.6);o.drawShape(c,'tree',330,290,1.18,1,1);
      o.santaMochi(c,130,606,190,'happy','up',0);o.deerMochi(c,530,606,180,'happy','up',0);
      c.textAlign='center';c.shadowColor='#ff5cf0';c.shadowBlur=26;c.fillStyle='#fff';c.font='900 118px "Noto Sans CJK JP"';c.fillText('連鎖花火',880,285);
      c.shadowColor='#ffb02e';c.fillStyle='#ffe45c';c.font='900 52px "Noto Sans CJK JP"';c.fillText('クリスマスの夜空',880,365);
      c.shadowBlur=8;c.shadowColor='#040720';c.fillStyle='#fff';c.font='900 34px "Noto Sans CJK JP"';c.fillText('1タップで花火が大連鎖！',880,430);
      c.shadowBlur=0;c.fillStyle='#e8283c';c.beginPath();c.roundRect(740,460,280,60,30);c.fill();c.fillStyle='#fff';c.font='900 34px "Noto Sans CJK JP"';c.fillText('12/25まで限定',880,502);
      return k.toDataURL('image/png')}""")
    b.close()
im=Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB');im.save(O+'/og.png',optimize=True);im.resize((480,252),Image.LANCZOS).save(O+'/thumb.jpg',quality=88);print('ok')
