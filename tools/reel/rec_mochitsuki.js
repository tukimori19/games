// もちっこ もちつきを自動プレイして 1080x1920 のコマ（frames/）と出来事（events.json）を作る（Node版）
// 使い方: cd public && python3 -m http.server 8765 → 作業フォルダで node /path/to/rec_mochitsuki.js
const {chromium}=require('playwright');const fs=require('fs');
const FPS=30;
(async()=>{const br=await chromium.launch();
  const pg=await br.newPage({viewport:{width:432,height:768},deviceScaleFactor:2.5,isMobile:true,hasTouch:true});const errs=[];pg.on('pageerror',e=>errs.push(String(e)));
  await pg.clock.install();await pg.goto('http://localhost:8765/mochitsuki/?notrack=1');await pg.clock.pauseAt(Date.now()+1500);
  await pg.addStyleTag({content:'#mute{display:none!important}#tap{position:fixed;z-index:99;width:54px;height:54px;margin:-27px 0 0 -27px;border-radius:50%;background:rgba(255,255,255,.5);border:4px solid #fff;pointer-events:none;opacity:0;transition:opacity .12s}'});
  await pg.evaluate(()=>{const d=document.createElement('div');d.id='tap';document.body.appendChild(d)});
  fs.mkdirSync('frames',{recursive:true});let n=0;const ev=[];let lastStage=0,lastJ=0;
  const showtap=(x,y)=>pg.evaluate(([x,y])=>{const t=document.getElementById('tap');t.style.left=x+'px';t.style.top=y+'px';t.style.opacity=1;setTimeout(()=>t.style.opacity=0,150)},[x,y]);
  // 譜面どおりにタップ（たまに少しずらして GOOD も混ぜる）
  const tapper=async()=>{const r=await pg.evaluate(()=>{const m=__mt;if(m.state!=='play')return null;const n=m.notes.find(n=>!n.j);if(!n)return null;return [n.t,m.elapsed,m.notes.indexOf(n)]});
    if(!r)return;const [t,el,idx]=r;const off=(idx%7===5)?0.1:0;
    if(el>=t+off-0.017){const sc=Math.min(432/600,768/900),x=216,y=(768-900*sc)/2+640*sc;await showtap(x,y);
      await pg.evaluate(([x,y])=>document.getElementById('c').dispatchEvent(new PointerEvent('pointerdown',{clientX:x,clientY:y,bubbles:true})),[x,y]);ev.push([n/FPS,off?'good':'hit'])}};
  const adv=async(ms)=>{for(let i=0;i<Math.max(1,Math.round(ms/1000*FPS));i++){await tapper();await pg.clock.runFor(Math.round(1000/FPS));
    const st=await pg.evaluate('__mt.stage');if(st>lastStage){ev.push([n/FPS,'stage'+st]);lastStage=st}
    await pg.screenshot({path:`frames/f${String(n).padStart(4,'0')}.jpg`,type:'jpeg',quality:92});n++}};
  await adv(1800);
  const b=await (await pg.$('#daily')).boundingBox();await showtap(b.x+b.width/2,b.y+b.height/2);ev.push([n/FPS,'start']);
  await pg.click('#daily');
  for(let i=0;i<400;i++){await adv(100);if(await pg.evaluate('__mt.state')!=='play')break}
  ev.push([n/FPS,'end:'+await pg.evaluate('__mt.score')]);
  await adv(2400);ev.push([n/FPS,'result']);await adv(1200);
  // 結果画面を少しスクロールして成長図鑑を見せる
  for(let i=0;i<20;i++){await pg.evaluate(()=>document.getElementById('result').scrollBy(0,6));await adv(33)}
  await adv(1800);ev.push([n/FPS,'final']);
  fs.writeFileSync('events.json',JSON.stringify(ev));console.log('errs',errs,'frames',n);await br.close()})();
