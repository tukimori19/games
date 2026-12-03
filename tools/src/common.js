// ---- 共通 ----
const $=id=>document.getElementById(id);
const FW=600,FH=900;
const cv=$('c'),cx=cv.getContext('2d');
let sc=1,ox=0,oy=0,dpr=1;
function resize(){dpr=Math.min(2,devicePixelRatio||1);cv.width=innerWidth*dpr;cv.height=innerHeight*dpr;sc=Math.min(innerWidth/FW,innerHeight/FH);ox=(innerWidth-FW*sc)/2;oy=(innerHeight-FH*sc)/2}
addEventListener('resize',resize);resize();
const today=()=>window.Kit?Kit.today():new Date(Date.now()+9*3600e3).toISOString().slice(0,10);
function rng(s){let h=2166136261;for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619)}return()=>{h=Math.imul(h^(h>>>15),2246822507);h=Math.imul(h^(h>>>13),3266489909);return((h^=h>>>16)>>>0)/4294967296}}
const toField=e=>[(e.clientX-ox)/sc,(e.clientY-oy)/sc];
let AC=null,muted=false,NB=null;try{muted=localStorage.getItem(MUTEKEY)==='1'}catch(e){}
$('mute').textContent=muted?'🔇':'🔊';
function ac(){if(!AC){try{AC=new(window.AudioContext||window.webkitAudioContext)()}catch(e){}}if(AC&&AC.state==='suspended')AC.resume();if(AC&&!NB){NB=AC.createBuffer(1,AC.sampleRate*2,AC.sampleRate);const d=NB.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1}return AC}
function tone(f,d,type,v,slide,delay){const a=ac();if(!a||muted)return;const t=a.currentTime+(delay||0),o=a.createOscillator(),g=a.createGain();o.type=type||'sine';o.frequency.setValueAtTime(f,t);if(slide)o.frequency.exponentialRampToValueAtTime(slide,t+d);g.gain.setValueAtTime(v||.15,t);g.gain.exponentialRampToValueAtTime(.001,t+d);o.connect(g).connect(a.destination);o.start(t);o.stop(t+d+.02)}
function noise(dur,type,f0,f1,v,q,delay){const a=ac();if(!a||muted)return;const t=a.currentTime+(delay||0),n=a.createBufferSource();n.buffer=NB;const f=a.createBiquadFilter();f.type=type;f.Q.value=q||.7;f.frequency.setValueAtTime(f0,t);if(f1)f.frequency.exponentialRampToValueAtTime(f1,t+dur);const g=a.createGain();g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.001,t+dur);n.connect(f).connect(g).connect(a.destination);n.start(t,Math.random());n.stop(t+dur+.05)}
const fanfare=()=>[523,659,784,1046].forEach((f,i)=>tone(f,.3,'triangle',.13,0,i*.1));
$('mute').onclick=e=>{muted=!muted;try{localStorage.setItem(MUTEKEY,muted?'1':'0')}catch(_){}$('mute').textContent=muted?'🔇':'🔊';if(window.onMute)onMute();e.stopPropagation()};
function flash(t,col){const m=$('msg');m.textContent=t;m.style.color=col||'#ff8a3d';m.style.opacity=1;clearTimeout(flash.h);flash.h=setTimeout(()=>m.style.opacity=0,700)}
function stats(list){$('rstat').replaceChildren(...list.map(s=>{const e=document.createElement('span');e.textContent=s[0]+' '+s[1];return e}))}
function dailyBest(key,v){let b=0;try{b=+localStorage.getItem(key)||0}catch(e){}if(v>b){try{localStorage.setItem(key,v)}catch(e){}return b?'（今日のベスト更新！）':''}return ''}
let imgBlob=null;
function setImage(c){$('preview').src=c.toDataURL('image/jpeg',.85);imgBlob=null;c.toBlob(b=>imgBlob=b,'image/png')}
$('save').onclick=async()=>{if(!imgBlob)return;const f=new File([imgBlob],SAVENAME,{type:'image/png'});
  try{if(navigator.canShare&&navigator.canShare({files:[f]})){await navigator.share({files:[f],text:SAVETAG});return}}catch(e){if(e&&e.name==='AbortError')return}
  const a=document.createElement('a');a.href=URL.createObjectURL(imgBlob);a.download=SAVENAME;document.body.appendChild(a);a.click();a.remove()};
function share(text){$('share').href='https://twitter.com/intent/tweet?text='+encodeURIComponent(text)+'&url='+encodeURIComponent(location.href.split('#')[0])}
function stroked(x,t,X,Y,size,col){x.font='900 '+size+'px "Hiragino Maru Gothic ProN",sans-serif';x.textAlign='center';x.lineJoin='round';x.lineWidth=size*.22;x.strokeStyle='#fff';x.strokeText(t,X,Y);x.fillStyle=col;x.fillText(t,X,Y)}
