// ==== クリスマスの夜空（hanabi に足す部分。tools/gen_hanabi_xmas.py が差し込む）====
// 1発の連鎖数でしめの花火が変わる：10=雪の結晶 / 20=ツリー / 35=もちっこサンタ
const TIERS=[{n:10,id:'snow',ic:'❄️',name:'雪の結晶花火'},{n:20,id:'tree',ic:'🎄',name:'ツリー花火'},{n:35,id:'santa',ic:'🎅',name:'もちっこサンタ花火'}];
const tierOf=n=>{let t=0;TIERS.forEach((x,i)=>{if(n>=x.n)t=i+1});return t};
let bestTier=0,fin=null,santaFace='smile',santaJump=0,bellBuf=null;
function santaHat(c,w,h){
  const lw=Math.max(1.5,w*.04);c.save();c.translate(0,-h*.86);c.rotate(-.06);c.lineJoin='round';c.lineWidth=lw;c.strokeStyle=MOL;
  c.fillStyle='#e8283c';c.beginPath();c.moveTo(-w*.33,0);c.quadraticCurveTo(-w*.2,-h*.5,w*.12,-h*.52);c.quadraticCurveTo(w*.42,-h*.5,w*.5,-h*.2);c.quadraticCurveTo(w*.34,-h*.32,w*.22,-h*.26);c.quadraticCurveTo(w*.32,-h*.12,w*.33,0);c.closePath();c.fill();c.stroke();
  c.fillStyle='#fff';c.beginPath();c.arc(w*.5,-h*.15,w*.095,0,7);c.fill();c.stroke();
  c.beginPath();c.roundRect(-w*.39,-h*.07,w*.78,h*.16,h*.08);c.fill();c.stroke();c.restore();
}
function santaMochi(c,x,y,w,face,arms,t){mochi(c,x,y,w,w*.92,face,{arms,t});c.save();c.translate(x,y);santaHat(c,w,w*.92);c.restore()}
// もちっこトナカイ（角・耳・赤い鼻）
function deerMochi(c,x,y,w,face,arms,t){
  const h=w*.92,lw=Math.max(1.5,w*.04),F='#e2b386';c.save();c.translate(x,y);c.lineCap=c.lineJoin='round';
  for(const s of [-1,1]){c.save();c.scale(s,1);const ant=()=>{c.beginPath();c.moveTo(w*.17,-h*.9);c.quadraticCurveTo(w*.2,-h*1.18,w*.36,-h*1.36);c.moveTo(w*.2,-h*1.1);c.quadraticCurveTo(w*.34,-h*1.1,w*.45,-h*1.18);c.moveTo(w*.25,-h*1.22);c.lineTo(w*.17,-h*1.38);c.stroke()};
    c.strokeStyle=MOL;c.lineWidth=w*.11;ant();c.strokeStyle='#b5793f';c.lineWidth=w*.05;ant();
    c.translate(w*.4,-h*.8);c.rotate(-.45);c.beginPath();c.ellipse(0,0,w*.15,w*.075,0,0,7);c.fillStyle=F;c.fill();c.strokeStyle=MOL;c.lineWidth=lw;c.stroke();c.restore()}
  c.restore();mochi(c,x,y,w,h,face,{arms,t,fill:F});
  c.save();c.translate(x,y-h*.44);c.fillStyle='#ff2f45';c.strokeStyle=MOL;c.lineWidth=lw*.8;c.beginPath();c.arc(0,0,w*.065,0,7);c.fill();c.stroke();c.fillStyle='rgba(255,255,255,.9)';c.beginPath();c.arc(-w*.02,-w*.022,w*.017,0,7);c.fill();c.restore();
}
// 光の粒（色ごとに1回だけ描いて使い回す）
const GL={};function glow(col){if(GL[col])return GL[col];const k=document.createElement('canvas');k.width=k.height=32;const x=k.getContext('2d'),g=x.createRadialGradient(16,16,0,16,16,16);g.addColorStop(0,'#fff');g.addColorStop(.22,col);g.addColorStop(.5,col+'55');g.addColorStop(1,col+'00');x.fillStyle=g;x.fillRect(0,0,32,32);return GL[col]=k}
// しめの花火の形（中心 0,0・半径だいたい200）
const SHAPES=(()=>{
  const r=rng('xmas-shape'),S={snow:[],tree:[],santa:[]};
  const line=(a,x1,y1,x2,y2,c,s,d)=>{const L=Math.hypot(x2-x1,y2-y1),n=Math.max(1,Math.round(L/d));for(let i=0;i<=n;i++)a.push({x:x1+(x2-x1)*i/n,y:y1+(y2-y1)*i/n,c,s})};
  for(let k=0;k<6;k++){const a=k*Math.PI/3-Math.PI/2,p=(d,o)=>[Math.cos(a)*d-Math.sin(a)*o,Math.sin(a)*d+Math.cos(a)*o];
    line(S.snow,...p(16,0),...p(205,0),'#bfefff',13,11);
    [[62,34],[112,52],[160,32]].forEach(([d,l],i)=>{for(const s of [-1,1])line(S.snow,...p(d,0),...p(d+l*.75,s*l),i===1?'#ffffff':'#6fcfff',12,11)});
    line(S.snow,...p(34,0),Math.cos(a+Math.PI/3)*34,Math.sin(a+Math.PI/3)*34,'#ffffff',11,12)}
  // ツリー：3段の葉＋ガーランド＋飾り＋星
  [[-165,-50,78],[-95,45,118],[-10,150,158]].forEach(([y0,y1,hw])=>{
    line(S.tree,0,y0,-hw,y1,'#3dff8a',13,10);line(S.tree,0,y0,hw,y1,'#3dff8a',13,10);line(S.tree,-hw,y1,hw,y1,'#3dff8a',12,11);
    for(let i=0;i<hw*.62;i++){const q=Math.sqrt(r()),y=y0+(y1-y0)*q;S.tree.push({x:(r()*2-1)*hw*q*.92,y,c:r()<.6?'#16c060':'#7dffae',s:9})}});
  [[-72,56],[18,86],[112,122]].forEach(([y,hw],j)=>{for(let i=0;i<=8+j*2;i++){const q=i/(8+j*2)*2-1;S.tree.push({x:q*hw,y:y+18*(1-q*q)+q*8,c:['#ff4d5e','#ffd84d','#5cc8ff','#ff8ae0'][i%4],s:23,tw:1})}});
  line(S.tree,-18,158,-18,196,'#d08a4a',12,10);line(S.tree,18,158,18,196,'#d08a4a',12,10);line(S.tree,-18,196,18,196,'#d08a4a',12,9);
  for(let i=0;i<10;i++){const p=j=>{const R=j%2?14:34,a=j*Math.PI/5-Math.PI/2;return[Math.cos(a)*R,-186+Math.sin(a)*R]};line(S.tree,...p(i),...p(i+1),'#ffe45c',15,7)}
  // もちっこサンタ：ツリーと同じく光の線で描く（ぼうし・顔・からだ）
  const A=S.santa,bz=(p,c,s,d)=>{const q=[];for(let i=0;i<=60;i++){const t=i/60,u=1-t;q.push(p.length===4?[0,1].map(j=>u*u*u*p[0][j]+3*u*u*t*p[1][j]+3*u*t*t*p[2][j]+t*t*t*p[3][j]):[0,1].map(j=>u*u*p[0][j]+2*u*t*p[1][j]+t*t*p[2][j]))}
    let acc=d;for(let i=1;i<q.length;i++){const L=Math.hypot(q[i][0]-q[i-1][0],q[i][1]-q[i-1][1]);acc+=L;if(acc>=d){acc-=d;A.push({x:q[i][0],y:q[i][1],c,s})}}};
  const ring=(x,y,rx,ry,c,s,n,a0=0,a1=Math.PI*2)=>{for(let i=0;i<n;i++){const t=a0+(a1-a0)*i/(a1-a0>6?n:n-1);A.push({x:x+Math.cos(t)*rx,y:y+Math.sin(t)*ry,c,s})}};
  const W='#fff3d6',RD='#ff3048',BR='#ffffff';
  for(const m of [-1,1]){bz([[m*132,-42],[m*152,20],[m*154,90],[m*150,160]],W,14,10);bz([[m*150,160],[m*150,182],[m*126,182]],W,14,10);
    ring(m*52,52,20,20,'#ffd84d',13,8,Math.PI*1.08,Math.PI*1.92);ring(m*88,78,13,7,'#ff7fae',15,7);ring(m*88,78,4,2,'#ff7fae',15,2)}
  line(A,-126,182,126,182,W,14,10);
  bz([[-20,76],[0,104],[20,76]],'#ffd84d',13,8);line(A,-20,76,20,76,'#ffd84d',11,9);
  line(A,-128,-72,128,-82,BR,16,10);line(A,-128,-46,128,-56,BR,16,10);ring(-130,-59,9,13,BR,14,5,Math.PI/2,Math.PI*1.5);ring(130,-69,9,13,BR,14,5,-Math.PI/2,Math.PI/2);
  const H=[[[-112,-84],[-74,-196],[28,-200]],[[28,-200],[112,-200],[146,-122]],[[146,-122],[112,-150],[78,-142]],[[78,-142],[104,-118],[108,-94]]];H.forEach(q=>bz(q,RD,15,9));
  ring(158,-104,19,19,BR,16,13);ring(158,-104,8,8,BR,14,5);
  for(let i=0;i<75;i++){const q=r(),y=-180+q*86,hw=Math.sqrt(q)*88;A.push({x:-2+(r()*2-1)*hw,y,c:r()<.75?'#ff3048':'#ff8a6a',s:9})}
  for(const s of Object.values(S))for(const p of s){p.d=r()*.12;p.ph=r()*7}
  return S})();
function drawShape(c,id,x,y,k,t,a){
  c.save();c.translate(x,y);c.globalCompositeOperation='lighter';
  for(const p of SHAPES[id]){const tw=p.tw?.6+.4*Math.sin(t*5+p.ph):.8+.2*Math.sin(t*9+p.ph),s=p.s*k*1.25;c.globalAlpha=a*tw;c.drawImage(glow(p.c),p.x*k-s/2,p.y*k-s/2,s,s)}
  c.restore();
}
function bell(){const a=ac();if(!a||muted||!bellBuf||!bus())return;const s=a.createBufferSource(),g=a.createGain();s.buffer=bellBuf;g.gain.value=.3;s.connect(g).connect(COMP);s.start()}
// しめの花火：打ち上げ .7秒 → 開く → 見せる → 散る
const FIN_UP=.7,FIN_HOLD=2.5,FIN_END=3.4,FX=300,FY=385;
function startFinale(tier,cb){fin={tier,id:TIERS[tier-1].id,t:0,cb,open:false};if(!playLaunch())whistle(FIN_UP)}
function stepFinale(dt){
  if(!fin)return;const f=fin;f.t+=dt;
  if(f.t<FIN_UP){const q=f.t/FIN_UP,y=FH-70+(FY-FH+70)*(1-Math.pow(1-q,1.8));parts.push({x:FX+(Math.random()-.5)*4,y,px:FX,py:y+8,vx:(Math.random()-.5)*24,vy:40+Math.random()*30,l:0,L:.45,c:'#ffd9a0'});return}
  if(!f.open){f.open=true;boom(0,true);bell();burst(FX,FY,'#ffffff',14,true);$('msg').style.top='64%';flash(TIERS[f.tier-1].ic+' '+TIERS[f.tier-1].name+'！',1900);santaJump=1.6;santaFace='happy'}
  if(f.t>FIN_END){fin=null;$('msg').style.top='';f.cb&&f.cb()}
}
function drawFinale(c){
  if(!fin||!fin.open)return;const t=fin.t-FIN_UP,hold=FIN_HOLD-FIN_UP,out=Math.max(0,(fin.t-FIN_HOLD)/(FIN_END-FIN_HOLD)),k=1.12;
  c.save();c.globalCompositeOperation='lighter';
  const g=c.createRadialGradient(FX,FY,0,FX,FY,320);g.addColorStop(0,'rgba(255,240,200,'+(.22*(1-out)*Math.max(.4,1-t))+')');g.addColorStop(1,'rgba(255,240,200,0)');c.fillStyle=g;c.fillRect(0,0,FW,FH);
  for(const p of SHAPES[fin.id]){const q=Math.max(0,Math.min(1,(t-p.d)/.6)),e=1-Math.pow(1-q,3),tw=p.tw?.6+.4*Math.sin(t*9+p.ph):.8+.2*Math.sin(t*14+p.ph),s=p.s*k*1.25*(1-out*.4);
    const x=FX+p.x*k*e*(1+out*.12),y=FY+p.y*k*e+out*out*110+out*Math.sin(p.ph*9)*18;c.globalAlpha=(1-out)*tw;c.drawImage(glow(p.c),x-s/2,y-s/2,s,s)}
  c.restore();
}
// 雪
const FL=Array.from({length:80},()=>({x:Math.random(),y:Math.random(),r:1+Math.random()*2.6,v:.035+Math.random()*.06,p:Math.random()*7}));
function drawSnow(c,tm,dt){c.fillStyle='#fff';const W=innerWidth,H=innerHeight;for(const f of FL){f.y+=f.v*dt;if(f.y>1.02){f.y=-.02;f.x=Math.random()}c.globalAlpha=.35+f.r*.14;c.beginPath();c.arc(f.x*W+Math.sin(tm*.8+f.p)*14,f.y*H,f.r,0,7);c.fill()}c.globalAlpha=1}
// 雪の積もった街＋地面
function drawTown(c,x0,x1,y1){
  const r=rng('city');let x=0;while(x<FW){const w=24+r()*40,h=30+r()*70,w2=Math.min(w,FW-x);c.fillStyle='#0a0d22';c.fillRect(x,FH-h,w2-3,h);c.fillStyle='#e8f2ff';c.beginPath();c.roundRect(x-2,FH-h-5,w2+1,8,4);c.fill();
    for(let yy=FH-h+12;yy<FH-18;yy+=14)for(let xx=x+6;xx<x+w2-10;xx+=11)if(((xx*7+yy*13|0)%5)<2){c.fillStyle='#ffd27a';c.fillRect(xx,yy,5,6)}x+=w}
  const g=c.createLinearGradient(0,FH-20,0,FH+120);g.addColorStop(0,'#f4f9ff');g.addColorStop(1,'#9fb6e0');c.fillStyle=g;c.beginPath();c.moveTo(x0,y1);c.lineTo(x0,FH-12);c.quadraticCurveTo(90,FH-34,230,FH-16);c.quadraticCurveTo(400,FH+2,x1,FH-20);c.lineTo(x1,y1);c.closePath();c.fill();
}
function drawSanta(c,tm){if(state==='over')return;const j=santaJump>0?Math.abs(Math.sin(santaJump*8))*16:0;santaMochi(c,78,FH-14-j,92,santaFace,santaJump>0?'up':true,tm);const j2=santaJump>0?Math.abs(Math.sin(santaJump*8+1))*16:0;deerMochi(c,520,FH-12-j2,92,santaFace,santaJump>0?'up':true,tm)}
function goals(){const t=Math.max(bestTier,tierOf(shotScore));$('goals').replaceChildren(...TIERS.map((x,i)=>{const e=document.createElement('span');e.className=i<t?'on':'';e.textContent=x.ic+x.n;return e}))}
