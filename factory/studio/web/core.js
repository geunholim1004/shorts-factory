// 공통 그리기 도구. 모든 그림은 시간 t만으로 결정된다(같은 입력 → 같은 영상).
const W=1080,H=1920,INK='#17132e',PAPER='#fff6e3';
const TAU=Math.PI*2,sin=Math.sin,cos=Math.cos,abs=Math.abs,min=Math.min,max=Math.max,floor=Math.floor;
const clamp=(v,a=0,b=1)=>max(a,min(b,v)),lerp=(a,b,t)=>a+(b-a)*t;
const seg=(p,a,b)=>clamp((p-a)/(b-a));
const eio=t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2,eo=t=>1-Math.pow(1-t,3);
const back=t=>{t=clamp(t);const c=1.9;return 1+(c+1)*Math.pow(t-1,3)+c*Math.pow(t-1,2)};
const rnd=n=>{const x=sin(n*127.1+311.7)*43758.5453;return x-floor(x)};
function hex(h){return [1,3,5].map(i=>parseInt(h.substr(i,2),16))}
function mix(a,b,t){a=hex(a);b=hex(b);return '#'+a.map((v,i)=>Math.round(lerp(v,b[i],clamp(t))).toString(16).padStart(2,'0')).join('')}
let C,LANG='EN';
const font=s=>LANG==='KO'?`${s}px JuaS`:`800 ${s}px BalooS`;
function at(x,y,f,s=1,r=0){C.save();C.translate(x,y);C.rotate(r);C.scale(s,s);f();C.restore()}
function ink(fill,w=9){C.fillStyle=fill;C.fill();if(w){C.lineWidth=w;C.strokeStyle=INK;C.lineJoin='round';C.stroke()}}
function box(x,y,w,h,r,fill,lw=9){C.beginPath();C.roundRect(x,y,w,h,r);ink(fill,lw)}
function circ(x,y,r,fill,lw=9){C.beginPath();C.arc(x,y,r,0,TAU);ink(fill,lw)}
function line(pts,col,w){C.beginPath();pts.forEach((q,i)=>i?C.lineTo(...q):C.moveTo(...q));C.strokeStyle=col;C.lineWidth=w;C.lineCap=C.lineJoin='round';C.stroke()}
function fit(s,mx,size){C.font=font(size);const w=C.measureText(s).width;return w>mx?size*mx/w:size}
function label(s,x,y,size,o={}){ if(!s)return; size=fit(s,o.max||900,size);C.font=font(size);C.textAlign='center';C.textBaseline='middle';
  if(o.pill){const w=C.measureText(s).width+size*.9;box(x-w/2,y-size*.72,w,size*1.44,size*.5,o.pill,8)}
  if(o.stroke!==0&&!o.pill){C.lineJoin='round';C.lineWidth=size*.22;C.strokeStyle=INK;C.strokeText(s,x,y+size*.06)}
  C.fillStyle=o.fill||(o.pill?INK:'#fff');C.fillText(s,x,y+size*.06)}
function glow(x,y,r,col,a=.6){const g=C.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,col+Math.round(clamp(a)*255).toString(16).padStart(2,'0'));g.addColorStop(1,col+'00');C.fillStyle=g;C.fillRect(x-r,y-r,2*r,2*r)}
function flame(x,y,s,t,col='#ff6a2b'){at(x,y,()=>{for(const [k,c] of [[1,col],[.6,'#ffd23e']]){C.beginPath();C.moveTo(-60*k,0);
  C.quadraticCurveTo(-85*k,-70*k,-25*k+sin(t*9+x)*8,-120*k);C.quadraticCurveTo(-10*k,-75*k,8*k,-165*k+sin(t*11+x)*14);C.quadraticCurveTo(80*k,-80*k,60*k,0);C.closePath();ink(c,k==1?9:0)}},s)}
function burst(x,y,r,col,t,n=14){C.beginPath();for(let i=0;i<n*2;i++){const a=i*Math.PI/n+t*.25,q=i%2?r*.72:r;C.lineTo(x+cos(a)*q,y+sin(a)*q)}C.closePath();ink(col)}
function chip(x,y,s,col,face){at(x,y,()=>{for(let i=-2;i<=2;i++)for(const k of [-1,1]){box(i*62-14,k>0?170:-205,28,40,6,'#ffd77a',7);box(k>0?170:-205,i*62-14,40,28,6,'#ffd77a',7)}
  box(-180,-180,360,360,44,col);C.globalAlpha=.25;box(-140,-140,280,280,26,'#ffffff',0);C.globalAlpha=1;face&&face()},s)}
