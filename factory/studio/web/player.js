// 재생기: load(show) 후 frame(t) 를 부르면 JPEG 한 장을 돌려준다.
C=document.getElementById('c').getContext('2d',{alpha:false});let S;
function city(t,pal,k){const g=C.createLinearGradient(0,0,0,H);g.addColorStop(0,pal.top);g.addColorStop(1,pal.bot);C.fillStyle=g;C.fillRect(0,0,W,H);
 for(const [d,al,hgt,bw] of [[14,.35,900,170],[34,.6,560,230]]){C.fillStyle=mix(pal.bot,INK,al);for(let i=-1;i<8;i++){const n=i+floor(t*d/bw),x=i*bw-(t*d)%bw,h=hgt*(.55+.45*rnd(n+d));C.fillRect(x,H-h-120,bw-22,h+200);
   C.save();C.globalAlpha=.5;for(let r=0;r<floor(h/95);r++)for(let c=0;c<3;c++)if(rnd(n*31+r*7+c+d)>.5){C.fillStyle=pal.a;C.fillRect(x+24+c*(bw-60)/3,H-h-80+r*95,24,34)}C.restore()}}
 C.fillStyle=mix(pal.bot,INK,.75);C.fillRect(0,H-150,W,150);for(let i=0;i<3;i++){const y=H-115+i*42;line([[0,y],[W,y]],pal.a+'55',5);const x=(t*(380+i*90)+k*200+i*300)%1300-100;glow(x,y,46,pal.a,.95)}}
function wrap(s,size,mx){C.font=font(size);const o=[];let l='';for(const w of s.split(/\s+/)){const n=l?l+' '+w:w;if(C.measureText(n).width>mx&&l){o.push(l);l=w}else l=n}o.push(l);return o}
function caption(s,t,pal,big){let size=big?118:98,ls;do{ls=wrap(s,size,940);size-=5}while((ls.length>2||ls.some(l=>C.measureText(l).width>950))&&size>54);size+=5;C.font=font(size);C.textBaseline='middle';C.textAlign='left';
 const lh=size*1.16;const all=ls.join(' ').split(' '),up=all.findIndex(w=>/^[A-Z]{3,}\W*$/.test(w)),hl=up>=0?up:all.reduce((m,w,i)=>w.length>=all[m].length?i:m,0);let n=0,y=390-(ls.length-1)*lh/2;for(const l of ls){let x=CX-C.measureText(l).width/2;for(const w of l.split(' ')){const ww=C.measureText(w+' ').width,q=back((t-.06-n*.075)*5),bare=C.measureText(w).width;
  if(q>0)at(x+bare/2,y,()=>{C.textAlign='center';C.lineJoin='round';C.lineWidth=size*.27;C.strokeStyle=INK;C.strokeText(w,0,size*.06);C.fillStyle=n===hl?pal.a:'#fff';C.fillText(w,0,size*.06)},q);C.textAlign='left';n++;x+=ww}y+=lh}}
function secret(t){const b=S.secret.charCodeAt(0);for(let i=0;i<8;i++){const on=b>>(7-i)&1,q=back((t-.5-i*.09)*6);if(q>0)at(CX+(i-3.5)*62,254,()=>{if(on)glow(0,0,46,'#ffe14a',.9);circ(0,0,19,on?'#ffe14a':'#3a3463',6)},q)}}
async function load(show){S=show;LANG=S.lang;await Promise.all([document.fonts.load(font(80),'가Aअ'),document.fonts.load(font(80),S.beats.map(b=>b.caption+(b.labels||[]).join('')).join(''))]);await document.fonts.ready;return document.fonts.check(font(80))}
function draw(T){let k=S.beats.findIndex(b=>T<b.start+b.dur);if(k<0)k=S.beats.length-1;const b=S.beats[k],t=T-b.start,p=clamp(t/b.dur),pal=S.pal;
 C.setTransform(1,0,0,1,0,0);city(T,pal,k);const sh=k||1?max(0,1-t*5)*16:0,z=1+.035*p;C.save();C.translate(CX+sin(t*70)*sh,CY+cos(t*61)*sh);C.scale(z,z);C.translate(-CX,-CY);
 STAGES[b.stage]({p,t:t+k*1.3,P:b.params,L:b.labels||[],pal,mood:b.mood,hat:S.hat});C.restore();
 caption(b.caption,t,pal,k===0);label(S.tag,CX,172,LANG==='HI'?46:40,{pill:pal.a,max:760});if(k===S.beats.length-1)secret(t);
 const pr=T/S.total;box(0,0,W*pr,10,0,pal.a,0);
 if(k&&t<.26){const q=t/.26;C.save();C.translate(lerp(0,W*1.7,eio(q)),0);C.fillStyle=pal.a;C.beginPath();C.moveTo(-200,0);C.lineTo(W+100,0);C.lineTo(W-150,H);C.lineTo(-450,H);C.fill();C.fillStyle=INK;C.beginPath();C.moveTo(-290,0);C.lineTo(-200,0);C.lineTo(-450,H);C.lineTo(-540,H);C.fill();C.restore()}}
function frame(T){draw(T);return document.getElementById('c').toDataURL('image/jpeg',.92).slice(23)}
