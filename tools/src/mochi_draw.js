// ---- もちっこ描画（底辺の中心が (x,y)）----
const MOL='#6b4a36';
function mochi(c,x,y,w,h,face,o){
  o=o||{};const lw=Math.max(2,w*.045);
  c.save();c.translate(x,y);if(o.rot)c.rotate(o.rot);
  c.lineJoin='round';c.lineCap='round';c.lineWidth=lw;c.strokeStyle=MOL;
  const fill=o.fill||'#fffdf5';
  if(o.arms){for(const s of [-1,1]){const up=o.arms==='up'?1:0;c.save();c.translate(s*w*.5,-h*(up?.62:.28));c.rotate(s*(up?-.9:.5));c.beginPath();c.ellipse(0,0,w*.075,w*.115,0,0,7);c.fillStyle=fill;c.fill();c.stroke();c.restore()}}
  c.beginPath();c.moveTo(-w*.5,-h*.07);
  c.bezierCurveTo(-w*.53,-h*.72,-w*.36,-h,0,-h);
  c.bezierCurveTo(w*.36,-h,w*.53,-h*.72,w*.5,-h*.07);
  c.quadraticCurveTo(w*.5,0,w*.43,0);c.lineTo(-w*.43,0);c.quadraticCurveTo(-w*.5,0,-w*.5,-h*.07);c.closePath();
  c.fillStyle=fill;c.fill();
  if(o.toast){c.save();c.clip();const g=c.createLinearGradient(0,-h,0,0);g.addColorStop(0,'rgba(150,80,20,'+(o.toast*.25)+')');g.addColorStop(1,'rgba(120,55,10,'+Math.min(.85,o.toast*.7)+')');c.fillStyle=g;c.fillRect(-w,-h*1.1,w*2,h*1.2);c.restore()}
  c.stroke();
  // 底の帯・ツヤ・焼き目
  c.strokeStyle='rgba(200,180,150,.6)';c.lineWidth=lw*1.1;c.beginPath();c.moveTo(-w*.34,-h*.09);c.quadraticCurveTo(0,-h*.05,w*.34,-h*.09);c.stroke();
  if(!o.burnt){c.fillStyle='rgba(255,255,255,.95)';c.beginPath();c.ellipse(-w*.17,-h*.82,w*.15,h*.05,-.35,0,7);c.fill()}
  c.fillStyle='#e9b56a';c.strokeStyle=MOL;c.lineWidth=lw*.55;c.beginPath();c.ellipse(w*.2,-h*.9,w*.065,h*.035,.15,0,7);c.fill();c.stroke();
  // ほっぺ
  const fy=-h*.45,ex=w*.17;
  if(!o.burnt){c.fillStyle='rgba(255,160,180,.75)';for(const s of [-1,1]){c.beginPath();c.ellipse(s*w*.255,fy+h*.07,w*.075,h*.04,0,0,7);c.fill()}}
  c.strokeStyle=MOL;c.fillStyle=MOL;c.lineWidth=lw*.85;
  const arcEye=(sx,dir)=>{c.beginPath();c.arc(sx,fy+(dir>0?w*.035:-w*.0),w*.062,dir>0?Math.PI*1.1:Math.PI*.1,dir>0?Math.PI*1.9:Math.PI*.9);c.stroke()};
  const dotEye=sx=>{c.beginPath();c.ellipse(sx,fy,w*.038,w*.048,0,0,7);c.fill();c.fillStyle='#fff';c.beginPath();c.arc(sx-w*.01,fy-w*.016,w*.013,0,7);c.fill();c.fillStyle=MOL};
  const openMouth=(my,s)=>{c.beginPath();c.moveTo(-w*.058*s,my);c.quadraticCurveTo(0,my+w*.095*s,w*.058*s,my);c.closePath();c.fill();c.fillStyle='#ff8a9a';c.beginPath();c.ellipse(0,my+w*.035*s,w*.022*s,w*.014*s,0,0,7);c.fill();c.fillStyle=MOL};
  const wMouth=my=>{c.beginPath();c.moveTo(-w*.05,my);c.quadraticCurveTo(-w*.025,my+w*.04,0,my);c.quadraticCurveTo(w*.025,my+w*.04,w*.05,my);c.stroke()};
  const my=fy+h*.06;
  switch(face){
    case 'happy':arcEye(-ex,1);arcEye(ex,1);openMouth(my,1);break;
    case 'smile':arcEye(-ex,1);arcEye(ex,1);wMouth(my);break;
    case 'x':for(const s of [-1,1]){c.beginPath();c.moveTo(s*ex+s*w*.045,fy-w*.045);c.lineTo(s*ex-s*w*.035,fy);c.lineTo(s*ex+s*w*.045,fy+w*.045);c.stroke()}wMouth(my);break;
    case 'wow':for(const s of [-1,1]){c.beginPath();c.arc(s*ex,fy,w*.048,0,7);c.stroke();c.beginPath();c.arc(s*ex,fy,w*.018,0,7);c.fill()}c.beginPath();c.ellipse(0,my+w*.02,w*.02,w*.03,0,0,7);c.fill();break;
    case 'sleep':for(const s of [-1,1]){c.beginPath();c.arc(s*ex,fy-w*.03,w*.05,Math.PI*.15,Math.PI*.85);c.stroke()}c.beginPath();c.arc(0,my-w*.01,w*.03,Math.PI*.15,Math.PI*.85);c.stroke();break;
    case 'heart':for(const s of [-1,1]){const hx=s*ex,hy=fy,r=w*.035;c.fillStyle='#ff5c7a';c.beginPath();c.moveTo(hx,hy+r*1.3);c.bezierCurveTo(hx-r*2,hy,hx-r*1.2,hy-r*1.6,hx,hy-r*.5);c.bezierCurveTo(hx+r*1.2,hy-r*1.6,hx+r*2,hy,hx,hy+r*1.3);c.fill();c.stroke()}c.fillStyle=MOL;c.beginPath();c.arc(0,my-w*.01,w*.035,Math.PI*.15,Math.PI*.85);c.stroke();break;
    case 'melt':for(const s of [-1,1]){c.beginPath();c.moveTo(s*ex-w*.04,fy);c.lineTo(s*ex+w*.04,fy);c.stroke()}c.beginPath();c.moveTo(-w*.05,my);for(let i=1;i<=4;i++)c.lineTo(-w*.05+i*w*.025,my+(i%2?w*.018:0));c.stroke();break;
    case 'angry':dotEye(-ex);dotEye(ex);for(const s of [-1,1]){c.beginPath();c.moveTo(s*ex-s*w*.06,fy-w*.08);c.lineTo(s*ex+s*w*.02,fy-w*.05);c.stroke()}c.beginPath();c.arc(0,my+w*.04,w*.035,Math.PI*1.15,Math.PI*1.85);c.stroke();break;
    case 'wink':arcEye(-ex,1);dotEye(ex);openMouth(my,.9);break;
    case 'ok':arcEye(-ex,1);arcEye(ex,1);wMouth(my);c.fillStyle=MOL;break;
    case 'cry':for(const s of [-1,1]){c.beginPath();c.moveTo(s*ex+s*w*.045,fy-w*.045);c.lineTo(s*ex-s*w*.035,fy);c.lineTo(s*ex+s*w*.045,fy+w*.045);c.stroke();c.fillStyle='#8fd3ff';c.beginPath();c.ellipse(s*ex,fy+w*.08,w*.018,w*.03,0,0,7);c.fill()}c.fillStyle=MOL;wMouth(my+w*.01);break;
    case 'sure':dotEye(-ex);dotEye(ex);c.beginPath();c.arc(0,my-w*.005,w*.035,Math.PI*.15,Math.PI*.85);c.stroke();break;
    default:dotEye(-ex);dotEye(ex);openMouth(my,.85);
  }
  if(o.prop)prop(c,o.prop,w,h,lw,o.t||0);
  if(o.sweat){c.fillStyle='#8fd3ff';c.strokeStyle=MOL;c.lineWidth=lw*.5;c.beginPath();c.moveTo(w*.42,-h*.85);c.quadraticCurveTo(w*.48,-h*.72,w*.42,-h*.7);c.quadraticCurveTo(w*.36,-h*.72,w*.42,-h*.85);c.fill();c.stroke()}
  c.restore();
}

function star4(c,x,y,r){c.beginPath();for(let i=0;i<8;i++){const rr=i%2?r*.35:r,a=i*Math.PI/4-Math.PI/2;c.lineTo(x+Math.cos(a)*rr,y+Math.sin(a)*rr)}c.closePath();c.fill();c.stroke()}
function heart(c,x,y,r){c.beginPath();c.moveTo(x,y+r);c.bezierCurveTo(x-r*1.6,y,x-r,y-r*1.3,x,y-r*.4);c.bezierCurveTo(x+r,y-r*1.3,x+r*1.6,y,x,y+r);c.fill();c.stroke()}
function prop(c,p,w,h,lw,t){
  c.save();c.lineWidth=lw*.6;c.strokeStyle=MOL;c.lineJoin='round';const bob=Math.sin(t*4)*w*.03;
  switch(p){
    case 'sparkle':c.fillStyle='#ffd23a';star4(c,-w*.55,-h*.95+bob,w*.1);star4(c,w*.55,-h*.75-bob,w*.07);break;
    case 'zzz':c.fillStyle='#fff';c.font='900 '+(w*.2)+'px sans-serif';c.lineWidth=lw*.9;['z','z','Z'].forEach((z,i)=>{const x=w*(.38+i*.12),y=-h*(.95+i*.15)+bob;c.strokeText(z,x,y);c.fillStyle='#7b8fd6';c.fillText(z,x,y)});break;
    case 'hearts':c.fillStyle='#ff6b8a';heart(c,-w*.5,-h*.95+bob,w*.07);heart(c,w*.52,-h*.85-bob,w*.085);break;
    case 'anger':c.strokeStyle='#e8412f';c.lineWidth=lw*1.1;const ax=w*.45,ay=-h*.95;for(let i=0;i<4;i++){c.save();c.translate(ax,ay+bob);c.rotate(i*Math.PI/2);c.beginPath();c.moveTo(w*.03,w*.09);c.quadraticCurveTo(w*.03,w*.03,w*.09,w*.03);c.stroke();c.restore()}break;
    case 'bulb':c.fillStyle='#ffe066';c.beginPath();c.arc(w*.5,-h*1.0+bob,w*.09,0,7);c.fill();c.stroke();c.fillStyle='#c9c9c9';c.fillRect(w*.46,-h*1.0+w*.08+bob,w*.08,w*.05);c.strokeRect(w*.46,-h*1.0+w*.08+bob,w*.08,w*.05);c.strokeStyle='#ffd23a';c.lineWidth=lw*.8;for(const a of [-2.4,-1.57,-.7]){c.beginPath();c.moveTo(w*.5+Math.cos(a)*w*.13,-h*1.0+bob+Math.sin(a)*w*.13);c.lineTo(w*.5+Math.cos(a)*w*.19,-h*1.0+bob+Math.sin(a)*w*.19);c.stroke()}break;
    case 'flag':c.strokeStyle=MOL;c.lineWidth=lw*.8;c.beginPath();c.moveTo(w*.55,-h*.2);c.lineTo(w*.55,-h*1.15);c.stroke();c.fillStyle='#ff6b6b';c.beginPath();c.moveTo(w*.55,-h*1.15);c.lineTo(w*.82,-h*1.05+bob*.5);c.lineTo(w*.55,-h*.95);c.closePath();c.fill();c.stroke();break;
    case 'circle':c.strokeStyle='#ff6b6b';c.lineWidth=lw*1.6;c.beginPath();c.arc(0,-h*1.22+bob,w*.14,0,7);c.stroke();break;
    case 'confetti':['#ff6b8a','#5bb8e8','#ffd23a','#7dd87d'].forEach((col,i)=>{c.save();c.fillStyle=col;c.translate((i-1.5)*w*.38,-h*(1.0+(i%2)*.18)+Math.sin(t*5+i)*w*.04);c.rotate(t*3+i);c.fillRect(-w*.04,-w*.015,w*.08,w*.03);c.restore()});break;
    case 'wave':c.strokeStyle=MOL;c.lineWidth=lw*.8;for(let i=0;i<2;i++){c.beginPath();c.arc(w*.5,-h*.85,w*(.12+i*.08),-1.2+Math.sin(t*6)*.15,.2);c.stroke()}break;
    case 'nobi':c.fillStyle='#ff8a3d';c.font='900 '+(w*.16)+'px sans-serif';c.lineWidth=lw;c.strokeStyle='#fff';c.strokeText('のび〜',w*.25,-h*1.0+bob);c.fillText('のび〜',w*.25,-h*1.0+bob);break;
    case 'drop':c.fillStyle='#8fd3ff';c.beginPath();c.moveTo(w*.45,-h*1.0);c.quadraticCurveTo(w*.52,-h*.86,w*.45,-h*.84);c.quadraticCurveTo(w*.38,-h*.86,w*.45,-h*1.0);c.fill();c.stroke();break;
    case 'question':c.fillStyle='#ff6b6b';c.font='900 '+(w*.24)+'px sans-serif';c.lineWidth=lw;c.strokeStyle='#fff';c.strokeText('!?',w*.38,-h*.95+bob);c.fillText('!?',w*.38,-h*.95+bob);break;
  }
  c.restore();
}
// スタンプ16種に対応したキャラ（顔・小物・腕）
const PERSONAS=[
 {id:'ohayo',face:'happy',prop:'nobi',arms:'up',name:'おはよ〜'},
 {id:'oyasumi',face:'sleep',prop:'zzz',name:'おやすみ'},
 {id:'arigato',face:'smile',prop:'hearts',name:'ありがと〜'},
 {id:'gomen',face:'cry',name:'ごめんね'},
 {id:'ryokai',face:'dot',prop:'sparkle',arms:true,name:'りょうかい！'},
 {id:'ok',face:'ok',prop:'circle',arms:'up',name:'OK〜！'},
 {id:'iine',face:'wink',prop:'sparkle',arms:true,name:'いいね！'},
 {id:'matte',face:'dot',prop:'drop',arms:true,name:'ちょっとまって'},
 {id:'e',face:'wow',prop:'question',arms:true,name:'えっ!?'},
 {id:'punpun',face:'angry',prop:'anger',arms:true,name:'ぷんぷん'},
 {id:'tokeso',face:'melt',prop:'drop',name:'とけそう…',flat:true},
 {id:'ganbare',face:'happy',prop:'flag',name:'がんばれ！'},
 {id:'suki',face:'heart',prop:'hearts',arms:true,name:'すき〜'},
 {id:'naruhodo',face:'sure',prop:'bulb',arms:true,name:'なるほど'},
 {id:'omedeto',face:'happy',prop:'confetti',arms:'up',name:'おめでと！'},
 {id:'matane',face:'smile',prop:'wave',arms:true,name:'またね〜'},
];
