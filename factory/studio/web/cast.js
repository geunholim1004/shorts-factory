// 출연진. bitty = 칩 시티에 사는 전자(전자는 음전하라 배에 '−' 표시).
function bitty(x,y,s,o={}){const m=o.mood||'happy',t=o.t||0,run=o.run||0,bob=run?abs(sin(t*13))*-26:sin(t*4)*8,sq=1+sin(t*(run?26:8))*.025;
 at(x,y+bob*s,()=>{ if(o.flip)C.scale(-1,1);
  const body=m==='hot'?mix('#ffe14a','#ff5a36',.62+.2*sin(t*7)):m==='cold'?'#8fe3ff':'#ffe14a';
  glow(0,0,240,body,.5);
  const sw=run?sin(t*13)*46:0; line([[-38,82],[-42-sw*.6,142]],INK,17);line([[38,82],[42+sw*.6,142]],INK,17);
  line([[-50-sw*.6,144],[-26-sw*.6,144]],INK,20);line([[34+sw*.6,144],[62+sw*.6,144]],INK,20);
  const up=m==='wow'||m==='scared'||m==='hot'?-78:m==='smug'?26:14+sin(t*6)*14;
  line([[-88,10],[-138,up+(run?sw:0)]],INK,17);line([[88,10],[138,(o.wave?-90+sin(t*12)*22:up)-(run?sw:0)]],INK,17);
  C.save();C.scale(sq,2-sq);circ(0,0,98,body,11);C.restore();
  C.globalAlpha=.55;C.beginPath();C.ellipse(-38,-56,24,13,-.6,0,TAU);C.fillStyle='#fff';C.fill();C.globalAlpha=1;
  const bl=(t%2.7)<.12&&m!=='scared',lx=(o.look||0)*9,big=m==='wow'||m==='scared';
  for(const k of [-1,1]){const ex=k*34; if(bl||m==='sleep'){line([[ex-17,-10],[ex+17,-10]],INK,9);continue}
   C.beginPath();C.ellipse(ex,-12,big?29:24,big?34:29,0,0,TAU);ink('#fff',7);circ(ex+lx,-8,big?10:14,INK,0);circ(ex+lx+5,-14,4.5,'#fff',0);
   if(m==='smug'||m==='angry'){line([[ex-26*k,m==='angry'?-34:-52],[ex+24*k,-50]],INK,10)}}
  C.beginPath(); if(m==='scared'||m==='hot'){for(let i=0;i<=6;i++)C.lineTo(-27+i*9,36+(i%2?8:-3));C.strokeStyle=INK;C.lineWidth=8;C.stroke()}
  else if(m==='wow'){C.ellipse(0,38,15,20,0,0,TAU);ink('#7a1f3a',7)}
  else if(m==='smug'){C.moveTo(-14,38);C.quadraticCurveTo(14,46,30,26);C.strokeStyle=INK;C.lineWidth=8;C.stroke()}
  else if(m==='sleep'||m==='angry'){C.moveTo(-14,38);C.lineTo(14,38);C.strokeStyle=INK;C.lineWidth=8;C.stroke()}
  else{C.arc(0,24,24,.15,Math.PI-.15);C.closePath();ink('#7a1f3a',7)}
  C.globalAlpha=.8;line([[-17,72],[17,72]],INK,11);C.globalAlpha=1;
  if(m==='hot'||m==='scared')for(let i=0;i<4;i++){const q=(t*1.4+i*.27)%1,k=i%2?1:-1;C.globalAlpha=1-q;C.beginPath();C.ellipse(k*(88+q*55),-72+q*q*130-i*12,8,13,0,0,TAU);ink('#7fd8ff',5);C.globalAlpha=1}
  if(o.hat==='sherlock'){box(-86,-104,172,24,12,'#8a5a3a');C.beginPath();C.arc(0,-104,62,Math.PI,0);C.closePath();ink('#a9714a')}
  if(o.hat==='helmet'){C.beginPath();C.arc(0,-46,92,Math.PI,0);C.closePath();ink('#ff5a4d');box(-108,-54,216,20,10,'#ffd23e')}
  if(o.hat==='chef'){box(-54,-132,108,46,8,'#fff');for(const k of [-42,0,42])circ(k,-146,34,'#fff',8);box(-50,-134,100,34,4,'#fff',0)}
  if(o.hat==='band'){box(-94,-62,188,26,10,'#ff3d6e',8)}
  if(o.hat==='wizard'){C.beginPath();C.moveTo(-88,-78);C.lineTo(8,-228);C.lineTo(88,-78);C.closePath();ink('#6a4bff');circ(4,-134,11,'#ffd23e',0)}
 },s,o.r||0)}
function blaze(x,y,s,t){at(x,y,()=>{flame(0,95,1.55,t);for(const k of [-1,1]){C.beginPath();C.ellipse(k*30,10,17,23,0,0,TAU);ink('#fff',7);circ(k*27,14,9,INK,0);line([[k*52,-26],[k*14,-10]],INK,10)}
  C.beginPath();C.arc(0,48,24,.1,Math.PI-.1);C.closePath();ink('#7a1f3a',7)},s)}
