"""連鎖花火のクリスマス版（試作）を public/hanabi/index.html から作る。
使い方: python3 tools/gen_hanabi_xmas.py  → public/proto/hanabixmas/index.html
元の連鎖花火は変更しない。差し込む部分は tools/src/hanabi_xmas.js
"""
import os,re
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rd=lambda p:open(os.path.join(R,p),encoding='utf-8').read()
s=rd('public/hanabi/index.html')
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:70]);s=s.replace(a,b)
# 見出し・計測なし・noindex
rep('<title>連鎖花火 | ひまつぶしゲーム広場</title>','<title>連鎖花火 クリスマスの夜空（試作） | ひまつぶしゲーム広場</title>\n<meta name="robots" content="noindex">')
rep('<script>window.__trackManual=true;</script>\n<script src="/track.js" defer></script>\n','')
s=re.sub(r'<meta (property="og:|name="twitter:)[^>]*>\n','',s)
rep('</style>','''#goals{position:fixed;top:64px;left:0;right:0;display:flex;justify-content:center;gap:6px;z-index:2;pointer-events:none}
#goals span{font-size:13px;font-weight:800;padding:2px 9px;border-radius:99px;background:rgba(255,255,255,.1);opacity:.5}#goals span.on{opacity:1;background:#ffe45c;color:#3d2314}
#tcv{width:min(64vw,250px);aspect-ratio:1/1.08}
.tiers{display:flex;gap:8px;justify-content:center;font-size:13px;font-weight:800}.tiers span{background:rgba(255,255,255,.12);border-radius:10px;padding:6px 9px;line-height:1.5}
.peek{font-size:12px;opacity:.9}.peek button{font:inherit;color:#fff;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.35);border-radius:10px;padding:8px 13px;margin:5px 3px 0;font-size:16px;cursor:pointer}
#rTier{font-weight:900;font-size:17px;color:#ffe45c}
</style>''')
rep('background:rgba(5,8,24,.86);','background:rgba(5,8,30,.72);')
rep('<div id="msg"></div>','<div id="goals" class="hide"></div>\n<div id="msg"></div>')
a=s.index('    <h1>連鎖花火</h1>');b=s.index('<button class="btn" id="daily">')
s=s[:a]+'''  <canvas id="tcv" width="500" height="540"></canvas>
  <h1>連鎖花火</h1>
  <div class="sub"><b>🎄 クリスマスの夜空（試作版）</b><br>夜空を<b>1回タップ</b>で花火が連鎖！<br>たくさんつなぐと、しめの花火が豪華に。</div>
  <div class="tiers"><span>❄️<br>10発</span><span>🎄<br>20発</span><span>🎅<br>35発</span></div>
  '''+s[b:]
rep('<div class="links"><a href="/">ほかのゲーム</a></div>','<div class="peek">試作用：しめの花火を見る<br><button data-p="1">❄️</button><button data-p="2">🎄</button><button data-p="3">🎅</button></div>\n  <div class="links"><a href="/">ほかのゲーム</a></div>')
rep('<div class="sub">発の花火が開いた！</div>','<div class="sub">発の花火が開いた！</div>\n  <div id="rTier"></div>')
# 色・音・保存キー
rep("['#ff4d6d','#ffb02e','#ffe45c','#7dff6b','#4df3ff','#6b8bff','#c86bff','#ff5cf0']","['#ff3b4e','#ff3b4e','#3dff7a','#3dff7a','#ffd84d','#ffffff','#8fe3ff','#ff8ab8']")
rep("get('launch.mp3')","get('/sounds/xmas_bell.mp3').then(b=>bellBuf=b).catch(()=>{});get('/hanabi/launch.mp3')")
rep("get('booms.mp3')","get('/hanabi/booms.mp3')")
rep("'hb_best_'","'hbx_best_'")
rep('// ---- game state ----',rd('tools/src/mochi_draw.js')+'\n'+rd('tools/src/hanabi_xmas.js')+'\n// ---- game state ----')
# 進行
rep("$('hint').classList.remove('hide');\n}","$('hint').classList.remove('hide');santaFace='smile';goals();\n}")
rep("maxDepth=0;parts=[];","maxDepth=0;parts=[];bestTier=0;fin=null;")
rep("$('hud').classList.remove('hide');","$('hud').classList.remove('hide');$('goals').classList.remove('hide');")
rep("tapped=true;","tapped=true;santaFace='wow';")
rep("$('totV').textContent=total+shotScore;","$('totV').textContent=total+shotScore;if(TIERS.some(q=>q.n===shotScore))goals();")
rep("function flash(t){","function flash(t,ms){");rep("m.style.opacity=0,700)","m.style.opacity=0,ms||700)")
rep("burst(o.x,o.y,o.c,46,true)","burst(o.x,o.y,o.c,40,true)")
rep("""    flash(shotScore+' 発！');
    setTimeout(()=>{shot++;if(shot<SHOTS){state='play';newSky()}else finish()},1400);""","""    const tier=tierOf(shotScore),nx=TIERS[tier];bestTier=Math.max(bestTier,tier);goals();
    const go=()=>{if(state!=='between')return;shot++;if(shot<SHOTS){state='play';newSky()}else finish()};
    flash(shotScore+' 発！'+(!tier?' あと'+(nx.n-shotScore)+'で'+nx.ic:''),1100);
    if(tier)setTimeout(()=>startFinale(tier,()=>setTimeout(go,250)),650);else{santaFace='cry';setTimeout(go,1500)}""")
rep("function step(dt){\n","function step(dt){\n  stepFinale(dt);santaJump=Math.max(0,santaJump-dt);\n")
rep("||state==='title')step(dt);draw();","||state==='title'||state==='peek')step(dt);draw(dt);")
# 描画（しめの花火のあいだは残りの火の玉を薄くする）
rep("for(const o of orbs){if(!o.alive)continue;const gr","cx.globalAlpha=fin?.16:1;for(const o of orbs){if(!o.alive)continue;const gr")
rep("cx.arc(o.x,o.y,OR*2.4,0,7);cx.fill()}","cx.arc(o.x,o.y,OR*2.4,0,7);cx.fill()}cx.globalAlpha=1;")
rep("function draw(){","function draw(dt){")
rep("g.addColorStop(0,'#03040f');g.addColorStop(.7,'#0c1238');g.addColorStop(1,'#1b1440');cx.","g.addColorStop(0,'#040720');g.addColorStop(.6,'#122058');g.addColorStop(1,'#3a3f86');cx.")
a=s.index("  cx.fillStyle='#04050c';const r=rng('city');");b=s.index("  cx.globalCompositeOperation='lighter';\n  for(const e of exps)")
s=s[:a]+"  drawTown(cx,-ox/sc-5,FW+ox/sc+5,FH+oy/sc+5);\n"+s[b:]
rep("  // accumulate trails to art","  drawFinale(cx);drawSanta(cx,tm);\n  cx.setTransform(dpr,0,0,dpr,0,0);drawSnow(cx,tm,dt||0);cx.setTransform(dpr*sc,0,0,dpr*sc,dpr*ox,dpr*oy);\n  // accumulate trails to art")
rep("  if(ox>2||oy>2){cx.strokeStyle='rgba(255,255,255,.08)';cx.lineWidth=1/sc;cx.strokeRect(0,0,FW,FH)}\n","")
rep("setInterval(()=>{if(state==='title')","""$('goals').classList.add('hide');
{const k=$('tcv'),x=k.getContext('2d');(function tl(){if(state==='title'){const t=performance.now()/1000;x.clearRect(0,0,500,540);drawShape(x,'tree',290,258,1.12,t,1);santaMochi(x,92,515,150,'happy','up',t)}requestAnimationFrame(tl)})()}
document.querySelectorAll('.peek button').forEach(b=>b.onclick=()=>{ac();bus();loadSounds();state='peek';$('title').classList.add('hide');startFinale(+b.dataset.p,()=>{state='title';santaFace='smile';$('title').classList.remove('hide')})});
setInterval(()=>{if(state==='title')""")
# 結果
rep("s=Math.min(W/FW,(H-200)/FH),dw=FW*s,dh=FH*s,dx=(W-dw)/2,dy=150;","s=W/FW,dw=W,dh=FH*s,dx=0,dy=H-150-dh;")
rep("state='over';$('hud').classList.add('hide');","state='over';$('hud').classList.add('hide');$('goals').classList.add('hide');$('rTier').textContent=bestTier?TIERS[bestTier-1].ic+' '+TIERS[bestTier-1].name+'が咲いた！':'10発つなぐと ❄️雪の結晶花火！';")
rep("const txt='連鎖花火で '+total+' 発の花火を咲かせた！（'+shotScores.join(' / ')+'）#連鎖花火'","const txt='🎄クリスマスの夜空に '+total+' 発の花火を咲かせた！（'+shotScores.join(' / ')+'）'+(bestTier?'\\n'+TIERS[bestTier-1].ic+TIERS[bestTier-1].name+'も咲いた！':'')+' #連鎖花火'")
rep("game:'hanabi'","game:'hanabixmas'")
rep("g.addColorStop(0,'#03040f');g.addColorStop(.75,'#0c1238');g.addColorStop(1,'#1b1440');","g.addColorStop(0,'#040720');g.addColorStop(.6,'#122058');g.addColorStop(1,'#3a3f86');")
rep("for(let i=0;i<2;i++)x.drawImage(art,dx,dy,dw,dh);x.globalCompositeOperation='source-over';","x.globalAlpha=bestTier&&bestTier<3?.4:Math.min(1,45/Math.max(1,total));for(let i=0;i<2;i++)x.drawImage(art,dx,dy,dw,dh);x.globalAlpha=1;x.globalCompositeOperation='source-over';")
a=s.index("  x.fillStyle='#04050c';const r=rng('city');");b=s.index("  x.textAlign='center';x.fillStyle='#fff';x.font='900 64px")
s=s[:a]+"""  x.save();x.translate(dx,dy);x.scale(s,s);drawTown(x,-dx/s-5,FW+dx/s+5,H);if(bestTier&&bestTier<3)drawShape(x,TIERS[bestTier-1].id,FX,520,.95,1,1);santaMochi(x,78,FH+18,118,bestTier?'happy':'smile','up',0);deerMochi(x,522,FH+18,112,bestTier?'happy':'smile','up',0);
  x.fillStyle='#fff';for(const f of FL){x.globalAlpha=.4+f.r*.14;x.beginPath();x.arc(f.x*FW*1.3-90,f.y*FH,f.r*1.2,0,7);x.fill()}x.restore();x.globalAlpha=1;
"""+s[b:]
rep("x.fillText('連鎖花火',W/2,95)","x.fillText('🎄 連鎖花火',W/2,95)")
rep("  x.textAlign='center';x.fillStyle='#fff';x.font='900 64px","  {const g2=x.createLinearGradient(0,0,0,220);g2.addColorStop(0,'rgba(4,7,32,.92)');g2.addColorStop(.6,'rgba(4,7,32,.7)');g2.addColorStop(1,'rgba(4,7,32,0)');x.fillStyle=g2;x.fillRect(0,0,W,220)}\n  x.textAlign='center';x.fillStyle='#fff';x.font='900 64px")
rep("' の夜空':'練習'","' クリスマスの夜空':'クリスマスの夜空'")
rep("x.fillStyle='#ffe45c';x.shadowColor='#ff5cf0';x.shadowBlur=30;x.fillText(total+' 発',W/2,H-90)","x.fillStyle='#e8283c';x.shadowColor='#fff';x.shadowBlur=24;x.fillText(total+' 発',W/2,H-72)")
rep("x.fillStyle='rgba(255,255,255,.7)';x.fillText('games.","x.fillStyle='#24346e';x.fillText('games.")
rep("window.__hb={","window.__hb={get fin(){return fin},get tier(){return bestTier},")
o=os.path.join(R,'public/proto/hanabixmas');os.makedirs(o,exist_ok=True)
open(os.path.join(o,'index.html'),'w',encoding='utf-8').write(s);print('built proto/hanabixmas')
