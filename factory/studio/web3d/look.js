// 3D 화면. load(show) 후 frame(t) 를 부르면 JPEG 한 장을 돌려준다. 모든 그림은 시간 t만으로 결정된다.
const W=1080,H=1920,T3=THREE,INK='#15171f',CREAM='#f4efe4',COBALT='#2f56f5',CORAL='#ff5a3c',GOLD='#e8b04a',LIME='#c9f24b';
const {sin,cos,abs,min,max,PI,floor}=Math;
const clamp=(v,a=0,b=1)=>max(a,min(b,v)),lerp=(a,b,t)=>a+(b-a)*t,seg=(t,a,b)=>clamp((t-a)/(b-a));
const eo=t=>1-Math.pow(1-clamp(t),4),eio=t=>{t=clamp(t);return t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2};
const spring=t=>t<=0?0:1-Math.exp(-6.5*t)*cos(11*t);           // 부드럽게 튀어 멈춤
const out=document.getElementById('c'),C=out.getContext('2d',{alpha:false});
let S,R,cam,scene,nano,key,floorM,SC=[];
const font=(s,L=S.lang)=>L==='HI'?`700 ${s}px Pop,Pre`:`800 ${s}px Pre`;

/* ---------- 재료 ---------- */
const mat=(color,rough=.5,metal=0,o={})=>new T3.MeshStandardMaterial({color,roughness:rough,metalness:metal,...o});
const mesh=(g,m,x=0,y=0,z=0)=>{const q=new T3.Mesh(g,m);q.position.set(x,y,z);q.castShadow=q.receiveShadow=true;return q};
const rbox=(w,h,d,r,m,x,y,z)=>mesh(new T3.RoundedBoxGeometry(w,h,d,5,min(r,w/2,h/2,d/2)),m,x,y,z);
const ball=(r,m,x,y,z)=>mesh(new T3.SphereGeometry(r,40,28),m,x,y,z);
const group=(...k)=>{const g=new T3.Group();k.forEach(q=>g.add(q));return g};
function plate(w,h,r,d,m){const s=new T3.Shape(),x=-w/2,y=-h/2;s.moveTo(x+r,y);s.lineTo(x+w-r,y);s.absarc(x+w-r,y+r,r,-PI/2,0);s.lineTo(x+w,y+h-r);s.absarc(x+w-r,y+h-r,r,0,PI/2);s.lineTo(x+r,y+h);s.absarc(x+r,y+h-r,r,PI/2,PI);s.lineTo(x,y+r);s.absarc(x+r,y+r,r,PI,PI*1.5);
  return mesh(new T3.ExtrudeGeometry(s,{depth:d,bevelEnabled:true,bevelSize:.04,bevelThickness:.04,bevelSegments:5,curveSegments:20}),m)}
// 그림을 붙이는 판. draw(ctx,w,h) 를 부를 때마다 새로 그린다
function panel(w,h,px,lit){const c=document.createElement('canvas');c.width=px;c.height=Math.round(px*h/w);const x=c.getContext('2d'),tx=new T3.CanvasTexture(c);tx.colorSpace=T3.SRGBColorSpace;tx.anisotropy=8;
  const m=lit?mat('#fff',.6,0,{map:tx,transparent:true}):new T3.MeshBasicMaterial({map:tx,transparent:true,toneMapped:false});
  const q=new T3.Mesh(new T3.PlaneGeometry(w,h),m);q.draw=f=>{x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,c.width,c.height);f(x,c.width,c.height);tx.needsUpdate=true};return q}
function words(x,s,cx,cy,size,col,mx){x.font=font(size);const w=x.measureText(s).width;if(mx&&w>mx)x.font=font(size*mx/w);x.textAlign='center';x.textBaseline='middle';x.fillStyle=col;x.fillText(s,cx,cy+size*.04)}

/* ---------- 주인공 나노: 칩 몸통, 검은 유리 얼굴, 금색 핀 ---------- */
function makeNano(col=COBALT,name='3nm'){
  const body=new T3.MeshPhysicalMaterial({color:col,roughness:.38,clearcoat:.7,clearcoatRoughness:.22}),gold=mat(GOLD,.26,1),glass=mat('#090b12',.09,.2),soft=mat(CREAM,.5);
  const g=new T3.Group(),b=new T3.Group();g.add(b);
  b.add(rbox(2.05,2.0,1.35,.52,body));
  const visor=plate(1.56,.98,.4,.12,glass);visor.position.set(0,.24,.6);b.add(visor);
  const face=panel(1.56,.98,640);face.position.set(0,.24,.768);b.add(face);
  const tag=panel(.9,.34,360);tag.position.set(0,-.6,.682);b.add(tag);g.badge=n=>tag.draw((x,w,h)=>n&&words(x,n,w/2,h/2,h*.92,CREAM,w*.96));g.badge(name);
  for(const k of [-1,1])for(let i=0;i<3;i++)b.add(rbox(.3,.15,.34,.06,gold,k*1.09,.42-i*.36,0));
  const hand=k=>{const h=group(ball(.235,soft));const th=ball(.095,soft,-k*.2,.03,.1);h.add(th);h.children[0].scale.set(.92,1.08,.8);g.add(h);return h};
  const hl=hand(-1),hr=hand(1),fl=rbox(.56,.3,.74,.15,soft,-.46,.15,.08),fr=rbox(.56,.3,.74,.15,soft,.46,.15,.08);g.add(fl,fr);
  // mood: happy wow flat wink · hands: [왼x,왼y,오x,오y]
  g.pose=(t,o={})=>{const hop=o.hop||0,br=sin(t*2.6)*.018;b.position.y=1.32+br;b.scale.set(1-br*.5-(o.sq||0)*.12,1+br*.6+(o.sq||0)*.16,1);
    b.rotation.set(o.pitch||0,o.yaw||0,(o.roll||0)+sin(t*1.7)*.018);
    const H4=o.hands||[-1.42,.95,1.42,.95];hl.position.set(H4[0],H4[1]+sin(t*2.6+.6)*.035,.42);hr.position.set(H4[2],H4[3]+sin(t*2.6+1.4)*.035,.42);
    hl.rotation.z=o.lr||0;hr.rotation.z=o.rr||0;fl.rotation.x=fr.rotation.x=hop*.5;fl.position.y=fr.position.y=.15-hop*.06;
    face.draw((x,w,h)=>drawFace(x,w,h,t,o))};
  g.body=b;return g}
function drawFace(x,w,h,t,o){const m=o.mood||'happy',lx=(o.look||0)*46,ly=(o.lookY||0)*30,cy=h*.45+ly,blink=(t%2.9)<.11&&m!=='wow'?.08:1;x.lineCap='round';x.lineJoin='round';
  x.fillStyle=x.strokeStyle='#fdf6e6';x.shadowColor='#9db4ff';x.shadowBlur=26;
  for(const k of [-1,1]){const ex=w/2+k*118+lx;x.lineWidth=26;
    if(m==='happy'||(m==='wink'&&k>0)){x.beginPath();x.arc(ex,cy+26,44,PI*1.12,PI*1.88);x.stroke();continue}
    const r=m==='wow'?50:35,e=m==='wow'?56:(m==='flat'?40:56);x.beginPath();x.ellipse(ex,cy,r,e*blink,0,0,PI*2);x.fill();
    if(m==='flat'){x.save();x.shadowBlur=0;x.globalCompositeOperation='destination-out';x.fillRect(ex-70,cy-80,140,62);x.restore()}}
  x.lineWidth=17;x.beginPath();const mx=w/2+lx*1.1,my=h*.75+ly*.8;
  if(m==='wow'){x.ellipse(mx,my,19,23,0,0,PI*2);x.fill()}
  else if(m==='flat'){x.moveTo(mx-30,my+2);x.lineTo(mx+30,my-6);x.stroke()}
  else{x.arc(mx,my-24,36,PI*.18,PI*.82);x.stroke()}
  x.shadowBlur=0}

/* ---------- 장면 ---------- */
let TH={};
const THEMES={cream:{bg:['#fbf7ee','#e9dfcb'],ink:INK,hi:CORAL,dark:0},sand:{bg:['#fbe9c9','#efc98c'],ink:INK,hi:'#d8401f',dark:0},sky:{bg:['#e6edff','#b9ccfb'],ink:INK,hi:COBALT,dark:0},mint:{bg:['#e6f7ec','#a9dfc2'],ink:INK,hi:'#07804f',dark:0},blush:{bg:['#ffece5','#ffc2ae'],ink:INK,hi:'#d8401f',dark:0},dark:{bg:['#0d1020','#1b2242'],ink:CREAM,hi:LIME,dark:1}};
const V=(x,y,z)=>new T3.Vector3(x,y,z);
const place=(x,y,z,s,ry=0)=>{nano.position.set(x,y,z);nano.scale.setScalar(s);nano.rotation.set(0,ry,0)};
const look=(x,y,z,tx,ty,tz)=>{cam.position.set(x,y,z);cam.lookAt(tx,ty,tz)};
const BUILD={
 // 1. 캘리퍼스로 숫자 3을 재 보지만 잴 수 없다
 measure(){const steel=mat('#cfd3da',.24,1),dark=mat('#23262f',.45,.1),red=mat('#ff4326',.35),num=new T3.MeshPhysicalMaterial({color:'#ffb01f',roughness:.3,clearcoat:.8,clearcoatRoughness:.15});
  const three=new T3.Group(),r=.33,arc=(cy,R0,a,b)=>{const pts=[],mid=V(-.24,.06,0);if(a===PI/2)pts.push(mid);for(let i=0;i<=40;i++){const q=lerp(a,b,i/40);pts.push(V(cos(q)*R0,cy+sin(q)*R0,0))}if(b===-PI/2)pts.push(mid);three.add(mesh(new T3.TubeGeometry(new T3.CatmullRomCurve3(pts),90,r,26),num));for(const q of [pts[0],pts[41]])three.add(ball(r,num,q.x,q.y,0))};
  arc(.82,.76,PI*.78,-PI/2);arc(-.86,.92,PI/2,-PI*.76);
  const beam=rbox(9,.62,.2,.05,steel,1.2,4.55,0),ticks=panel(9,.62,2700,1);ticks.position.set(1.2,4.55,.102);
  ticks.draw((x,w,h)=>{x.fillStyle='#2a2d36';for(let i=0;i<150;i++){const l=i%10===0?.62:i%5===0?.46:.3;x.fillRect(i*18+6,h-h*l,i%10?3:5,h*l)}});
  const jaw=k=>{const s=new T3.Shape();s.moveTo(0,.45);s.lineTo(k*.62,.45);s.lineTo(k*.62,-1.1);s.lineTo(0,-3.05);s.closePath();const m=mesh(new T3.ExtrudeGeometry(s,{depth:.16,bevelEnabled:true,bevelSize:.03,bevelThickness:.03,bevelSegments:3}),steel,0,4.5,-.08);return m};
  const jl=jaw(-1),jr=group(jaw(1));const box=rbox(1.5,1.02,.42,.12,dark,.62,4.55,.06),lcd=panel(1.2,.62,480);lcd.position.set(.62,4.57,.285);jr.add(box,lcd);
  const disc=mesh(new T3.CylinderGeometry(.74,.74,.26,64),red);disc.rotation.x=PI/2;const X=group(rbox(.86,.2,.12,.06,mat('#fff',.4),0,0,.17),rbox(.86,.2,.12,.06,mat('#fff',.4),0,0,.17),disc);X.children[0].rotation.z=PI/4;X.children[1].rotation.z=-PI/4;
  const g=group(three,beam,ticks,jl,jr,X);g.scale.setScalar(.88);g.position.x=-.1;
  return {g,bg:['#fbf7ee','#e9dfcb'],ink:INK,hi:CORAL,up(t,d){
    const c=eo(seg(t,.15,.95)),cx=.3,no=t-1.25,sh=no>0?Math.exp(-no*7)*sin(no*46)*.1:0;
    three.position.set(cx+sh,2.35,0);three.scale.setScalar(.92+.08*spring(t*1.6));three.rotation.y=sin(t*.9)*.1;
    jl.position.x=cx-1.2;jr.position.x=lerp(3.4,cx+1.34,c);
    lcd.draw((x,w,h)=>{x.fillStyle=no>0?'#ffd9d0':'#c8d6c0';x.beginPath();x.roundRect(0,0,w,h,26);x.fill();words(x,no>0?'?? nm':(9-c*6+(c<1?abs(sin(t*40))*.8:0)).toFixed(1)+' nm',w/2,h/2,128,no>0?'#d3290f':'#1d2420',w*.88)});
    const xs=spring(no*1.3);X.visible=no>0;X.scale.setScalar(max(.001,xs*.86));X.position.set(cx+1.2,1.0,.9);X.rotation.z=(1-min(1,xs))*.8;
    place(-1.1,0,1.7,.74,.24);const shake=no>.15?sin((no-.15)*9)*.24*Math.exp(-(no-.15)*.9):0;
    nano.pose(t,{mood:no>0?'flat':'wow',yaw:shake,look:no>0?0:.7,lookY:no>0?0:-.6,hands:no>.1?[-1.32,1.42,1.45,1.42]:[-1.36,.95,1.42,.95],lr:no>.1?.7:0,rr:no>.1?-.7:0,sq:no>0?Math.exp(-no*6)*.6:0});
    look(lerp(1.3,.2,eio(t/d)),3.0,lerp(16.2,15.4,t/d),0,2.55,0)}}},
 // 2. 옛날 트랜지스터: 문(게이트)의 길이가 곧 공정 숫자였다
 gate(){const si=mat('#8f9bb8',.42,.15),sd=mat('#5169d9',.4),ox=mat('#fffdf6',.35),gateM=new T3.MeshPhysicalMaterial({color:CORAL,roughness:.34,clearcoat:.6}),el=new T3.MeshBasicMaterial({color:'#e9ff9a',toneMapped:false});
  const D=2.3,g=group(rbox(4.7,1.15,D,.12,si,0,.575,0),rbox(1.5,.5,D+.03,.1,sd,-1.55,.93,.01),rbox(1.5,.5,D+.03,.1,sd,1.55,.93,.01),rbox(1.62,.1,D-.1,.03,ox,0,1.21,0)),gt=rbox(1.6,1.15,D-.1,.14,gateM,0,1.84,0);g.add(gt);
  const es=[];for(let i=0;i<16;i++){const e=ball(.085,el);e.castShadow=false;es.push(e);g.add(e)}
  g.scale.setScalar(.92);
  return {g,bg:['#fbe9c9','#efc98c'],ink:INK,hi:'#d8401f',up(t,d){
    g.rotation.y=lerp(-.42,-.2,eio(t/d));g.position.y=.35;const press=spring((t-.45)*1.2);gt.position.y=1.84+(1-press)*1.3;
    const on=t>.75;es.forEach((e,i)=>{const go=on?(t-.75)*1.15:0,q=((i/16)*4.4+go)%4.4,free=i/16*1.25;const x=on?q-2.2:-2.2+free;e.position.set(x,1.02+(abs(x)>.8?-.1*sin(i*2.1):.03),D/2+.05);e.visible=on||i<16});
    gateM.emissive.set('#ff5a3c');gateM.emissiveIntensity=on?.22:0;
    const a=V(-.8,2.42,1.1),b=V(.8,2.42,1.1);g.updateMatrixWorld();this.a=g.localToWorld(a);this.b=g.localToWorld(b);
    place(1.52,1.44,.35,.52,-.5);nano.pose(t,{mood:'happy',look:-.7,hands:[-1.62,1.75+sin(t*5)*.08,1.42,.95],lr:1.2,yaw:-.1});
    look(lerp(-1,.4,eio(t/d)),4.6,15.2,0,2.35,0)},
   over(t,L){measure2(this.a,this.b,seg(t,.95,1.45),70,L[0],INK,CREAM);pill(L[1],540,1500,seg(t,1.7,2.1),INK,CREAM,54)}}},
 // 3. 구리 배선 클로즈업: 이웃한 선 가운데끼리 약 24나노, 3나노는 그 8분의 1
 pitch(){const cu=mat('#f59a63',.3,.82),base=mat('#171b2b',.6,.1),bar=new T3.MeshBasicMaterial({color:LIME,toneMapped:false}),P=2.1,g=new T3.Group();
  g.add(mesh(new T3.BoxGeometry(24,2,40),base,0,-1,-17.2));
  for(let i=-3;i<=3;i++)g.add(rbox(1.0,1.25,34,.09,cu,(i+.5)*P,.62,-15));
  const b3=rbox(P/8,.16,.1,.05,bar,0,.6,2.02);b3.castShadow=false;g.add(b3);
  return {g,dark:1,bg:['#0d1020','#1b2242'],ink:CREAM,hi:LIME,up(t,d){
    this.a=V(-P/2,1.27,1.9);this.b=V(P/2,1.27,1.9);const s=spring((t-2.0)*1.3);b3.scale.setScalar(max(.001,s));
    place(P/2+.1,1.25,-2.6,.74,-.3);const hop=max(0,sin(clamp((t-.7)/.45)*PI));nano.position.y+=hop*.5;
    nano.pose(t,{mood:'wow',look:-.6,lookY:.7,hands:[-1.45,1.7,1.45,1.7],lr:.5,rr:-.5,hop});
    const e=eio(t/d*1.3);look(lerp(-2.4,-.5,e),lerp(4.6,5.4,e),lerp(12.6,14.4,e),0,lerp(2.0,1.75,e),0)},
   over(t,L){measure2(this.a,this.b,seg(t,.9,1.5),-1,L[0],LIME,INK,1);const q=proj(V(0,.5,2.05)),k=eo(seg(t,2.15,2.5));if(k>0){C.globalAlpha=k;C.strokeStyle=LIME;C.lineWidth=5;C.beginPath();C.moveTo(q.x,q.y+22);C.lineTo(q.x,q.y+22+86*k);C.stroke();C.globalAlpha=1;pill(L[1],q.x,q.y+158,k,CREAM,INK,48)}}}},
 // 4. 7·5·3은 차례로 붙은 세대 이름
 steps(){const g=new T3.Group(),cols=['#a9bdf0','#7291f5',CORAL],hs=[.85,1.6,2.35],xs=[-1.44,0,1.44],ps=[];
  hs.forEach((h,i)=>{const b=new T3.Group();b.add(rbox(1.4,h,1.7,.14,mat(cols[i],.42),0,h/2,0));const p=panel(1.26,.54,560,1);p.position.set(0,h-.46,.856);b.add(p);b.position.x=xs[i];ps.push([b,p,h]);g.add(b)});
  return {g,bg:['#e6edff','#b9ccfb'],ink:INK,hi:COBALT,init(L){ps.forEach(([,p],i)=>p.draw((x,w,h)=>words(x,L[i],w/2,h/2,h*.74,i<1?INK:'#fffaf0',w*.94)))},up(t,d){
    ps.forEach(([b],i)=>{const s=spring((t+.12-i*.13)*1.1);b.scale.set(1,max(.01,s),1)});
    const J=[.75,1.3],D=.42;let x=xs[0],y=hs[0],hop=0,sq=0;J.forEach((j,i)=>{const q=seg(t,j,j+D);if(q>0){x=lerp(xs[i],xs[i+1],q);y=lerp(hs[i],hs[i+1],eo(q))+sin(q*PI)*.65;if(q<1)hop=1;else sq=-Math.exp(-(t-j-D)*7)*cos((t-j-D)*18)*1.2}});
    const top=t>J[1]+D;place(x,y*(t<.3?spring((t+.12)*1.1):1),.05,.62,top?-.22:.35);nano.pose(t,{mood:top?'happy':'wow',look:top?-.2:.6,hop,sq:hop?.5:sq,hands:top?[-1.45,1.2,1.36,2.1+sin(t*7)*.1]:[-1.45,1.35,1.45,1.35],rr:top?-.2:0,roll:hop?-.1:0});
    look(lerp(-1.6,.3,eio(t/d)),3.7,15.4,0,2.6,0)},
   over(t,L){const a=eo(seg(t,2.05,2.4)),b=eo(seg(t,2.35,2.7));arrow(L[3],250,840,a,1);arrow(L[4],250,960,b,-1)}}},
 // 5. 이름표 대신 실제 속도와 배터리
 phone(){const metal=mat('#2a2e3a',.3,.8),p=new T3.Group(),sc=panel(2.28,4.38,820);p.add(plate(2.36,4.46,.38,.16,metal));const gl=plate(2.26,4.36,.34,.01,mat('#0c0f1a',.12,.1));gl.position.z=.17;p.add(gl);sc.position.z=.232;p.add(sc);const g=group(p);
  return {g,bg:['#fbf7ee','#e9dfcb'],ink:INK,hi:COBALT,up(t,d){const L=this.L,s=spring(t*1.1);p.position.set(.7,2.42-(1-s)*2.5,0);p.rotation.set(-.04,lerp(-.75,-.24,eo(t/1.2))+sin(t*.9)*.03,.03);
    const v=eo(seg(t,.45,1.7)),q=eo(seg(t,.8,2.1));
    sc.draw((x,w,h)=>{const card=(y,hh)=>{x.fillStyle='#1b2136';x.beginPath();x.roundRect(50,y,w-100,hh,70);x.fill()};x.lineCap='round';card(150,690);card(890,540);x.fillStyle='#05070d';x.beginPath();x.roundRect(w/2-110,46,220,54,27);x.fill();
      const cx=w/2,cy=520,r=235,a0=PI*.8,a1=PI*2.2;x.lineWidth=54;x.strokeStyle='#323b5c';x.beginPath();x.arc(cx,cy,r,a0,a1);x.stroke();x.strokeStyle='#6f8dff';x.beginPath();x.arc(cx,cy,r,a0,lerp(a0,a1,.04+.82*v));x.stroke();
      const an=lerp(a0,a1,.04+.82*v+(v>.99?sin(t*8)*.006:0));x.strokeStyle='#fff';x.lineWidth=22;x.beginPath();x.moveTo(cx,cy);x.lineTo(cx+cos(an)*160,cy+sin(an)*160);x.stroke();x.fillStyle='#fff';x.beginPath();x.arc(cx,cy,30,0,PI*2);x.fill();words(x,L[1],cx,740,92,'#fff',560);
      x.strokeStyle='#fff';x.lineWidth=16;x.beginPath();x.roundRect(170,985,440,190,50);x.stroke();x.fillStyle='#fff';x.beginPath();x.roundRect(628,1040,28,80,14);x.fill();x.fillStyle=LIME;x.beginPath();x.roundRect(196,1011,max(60,388*(.12+.8*q)),138,30);x.fill();words(x,L[2],cx,1310,92,'#fff',620)});
    place(-1.05,0,1.6,.82,.3);nano.pose(t,{mood:t>1.9?'wink':'happy',look:t>1.9?0:.5,hands:[-1.28,lerp(.95,2.15,eo(seg(t,1,1.4)))+(t>1.2?sin(t*8)*.1:0),1.36,.8],lr:t>1.2?sin(t*8)*.25:0});
    look(lerp(1.2,0,eio(t/d)),2.9,15.6,0,2.45,0)},
   over(t,L){pill(L[0],620,1530,seg(t,1.5,1.9),INK,CREAM,60)}}}};

/* ---------- 글자와 치수선 (또렷하게 2D로 겹쳐 그림) ---------- */
function proj(v){const q=v.clone().project(cam);return {x:(q.x+1)*W/2,y:(1-q.y)*H/2}}
function pill(s,x,y,k,bg,fg,size=52){if(!s||k<=0)return;const e=spring(k*.9);C.save();C.font=font(size);let w=C.measureText(s).width;if(w>860){size*=860/w;C.font=font(size);w=C.measureText(s).width}const hw=w/2+size*.62;x=clamp(x,hw+36,W-hw-36);
  C.translate(x,y);C.scale(e,e);C.fillStyle=bg;C.beginPath();C.roundRect(-hw,-size*.86,hw*2,size*1.72,size*.86);C.fill();words(C,s,0,0,size,fg);C.restore()}
// 양방향 화살표. up>0 이면 그만큼 위로 띄우고 보조선을 긋는다
function measure2(a,b,k,up,s,col,fg,dots){if(k<=0)return;a=proj(a);b=proj(b);const lift=up<0?120:up,e=eo(k);const A={x:a.x,y:a.y-lift},B={x:b.x,y:b.y-lift},m={x:(A.x+B.x)/2,y:(A.y+B.y)/2},an=Math.atan2(B.y-A.y,B.x-A.x),L=Math.hypot(B.x-A.x,B.y-A.y)/2*e;
  C.strokeStyle=C.fillStyle=col;C.lineCap='round';C.lineJoin='round';C.lineWidth=4;C.setLineDash([3,13]);for(const [p,q] of [[a,A],[b,B]]){C.beginPath();C.moveTo(p.x,p.y);C.lineTo(q.x,lerp(p.y,q.y-26,e));C.stroke()}C.setLineDash([]);
  if(dots)for(const p of [a,b]){C.beginPath();C.arc(p.x,p.y,11,0,PI*2);C.fill()}
  C.save();C.translate(m.x,m.y);C.rotate(an);const n=min(26,L*.5);C.lineWidth=9;C.beginPath();C.moveTo(-L+8,0);C.lineTo(L-8,0);for(const q of [-1,1]){C.moveTo(q*(L-8-n),-n*.85);C.lineTo(q*(L-8),0);C.lineTo(q*(L-8-n),n*.85)}C.stroke();C.restore();
  pill(s,m.x,m.y-88,(k-.45)/.55,col,fg,58)}
function arrow(s,x,y,k,dir){if(k<=0)return;C.save();C.globalAlpha=k;C.translate(x-(1-k)*60,y);C.fillStyle=dir>0?COBALT:INK;C.beginPath();C.arc(-130,0,40,0,PI*2);C.fill();C.strokeStyle='#fff';C.lineWidth=9;C.lineCap=C.lineJoin='round';C.beginPath();C.moveTo(-130,18*dir);C.lineTo(-130,-18*dir);C.moveTo(-146,-3*dir);C.lineTo(-130,-19*dir);C.lineTo(-114,-3*dir);C.stroke();
  C.font=font(62);const w=C.measureText(s).width;if(w>300)C.font=font(62*300/w);C.textAlign='left';C.textBaseline='middle';C.fillStyle=INK;C.fillText(s,-70,3);C.restore()}
function wrap(s,size,mx){C.font=font(size);const o=[];let l='';for(const w of s.split(/\s+/)){const n=l?l+' '+w:w;if(C.measureText(n).width>mx&&l){o.push(l);l=w}else l=n}o.push(l);if(o.length===2){const ws=s.split(/\s+/);let bw=1e9,bo=o;for(let i=1;i<ws.length;i++){const q=[ws.slice(0,i).join(' '),ws.slice(i).join(' ')],m=max(...q.map(z=>C.measureText(z).width));if(m<bw){bw=m;bo=q}}return bo}return o}
// 자막: *별표* 로 감싼 말이 강조색
function caption(s,t,sc){const mark=s.includes('*'),raw=s.replace(/\*/g,'');let size=S.lang==='HI'?112:124,ls;do{ls=wrap(raw,size,930);size-=4}while((ls.length>2||ls.some(l=>C.measureText(l).width>940))&&size>60);size+=4;C.font=font(size);
  const lh=size*(S.lang==='HI'?1.32:1.16);let hot=[],on=false;if(mark)for(const w of s.split(/\s+/)){const k=w.split('*').length-1;hot.push(on||k>0);if(k%2)on=!on}
  else{const ws=raw.split(/\s+/),up=ws.findIndex(w=>/^[A-Z]{3,}\W*$/.test(w)&&!/^(RAM|SSD|HDD|USB|GPU|CPU|HBM|DDR|OFF)\W*$/.test(w)),h=up>=0?up:ws.reduce((m,w,i)=>w.length>=ws[m].length?i:m,0);hot=ws.map((w,i)=>i===h)}
  let n=0,y=345-(ls.length-1)*lh/2;C.textBaseline='middle';C.textAlign='left';
  for(const l of ls){let x=W/2-C.measureText(l).width/2;C.save();C.beginPath();C.rect(0,y-lh*.62,W,lh*1.2);C.clip();for(const w of l.split(' ')){const e=eo((t-.04-n*.06)*2.6);C.globalAlpha=min(1,e*1.6);C.fillStyle=hot[n]?sc.hi:sc.ink;C.fillText(w,x,y+(1-e)*lh);x+=C.measureText(w+' ').width;n++}C.restore();y+=lh}}
function secret(t,s){const b=S.secret.charCodeAt(0);for(let i=0;i<8;i++){const on=b>>(7-i)&1,k=eo((t-.5-i*.08)*4);if(k<=0)continue;C.globalAlpha=k;C.fillStyle=on?(s.dark?LIME:COBALT):s.ink+'2b';C.beginPath();C.arc(W/2+(i-3.5)*34,1626,9*k,0,PI*2);C.fill();C.globalAlpha=1}}

/* ---------- 재생 ---------- */
async function load(show){S=show;
  await Promise.all(['Pre','Pop'].map(f=>document.fonts.load(`${f==='Pop'?700:800} 80px ${f}`,'가Aअ')));await document.fonts.ready;
  if(!R){
   R=new T3.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});R.setSize(W,H,false);R.setPixelRatio(1.5);R.toneMapping=T3.NeutralToneMapping;R.shadowMap.enabled=true;R.shadowMap.type=T3.PCFShadowMap;
   scene=new T3.Scene();scene.environment=new T3.PMREMGenerator(R).fromScene(new T3.RoomEnvironment(),.04).texture;cam=new T3.PerspectiveCamera(33,W/H,.1,100);
   key=new T3.DirectionalLight('#fff4e2',2.6);key.position.set(-5,9,8);key.castShadow=true;key.shadow.mapSize.set(2048,2048);key.shadow.radius=7;key.shadow.bias=-.0004;key.shadow.normalBias=.03;Object.assign(key.shadow.camera,{left:-7,right:7,top:8,bottom:-4,near:1,far:32});
   const rim=new T3.DirectionalLight('#9fb6ff',1.4);rim.position.set(6,5,-6);scene.add(key,rim);
   floorM=new T3.Mesh(new T3.PlaneGeometry(60,60),new T3.ShadowMaterial({color:'#3b2a10',opacity:.26}));floorM.rotation.x=-PI/2;floorM.receiveShadow=true;scene.add(floorM);nano=makeNano();scene.add(nano)}
  nano.badge(S.badge||'nano');
  for(const s of SC){scene.remove(s.g);s.g.traverse(q=>{q.geometry&&q.geometry.dispose();q.material&&(q.material.map&&q.material.map.dispose(),q.material.dispose())})}
  SC=S.beats.map(b=>{const L=b.labels||[],s=BUILD[b.stage](b.params||{},L);Object.assign(s,THEMES[b.bg]||{});s.L=L;scene.add(s.g);s.g.visible=false;s.init&&s.init(L);return s})
  return document.fonts.check('800 80px Pre')&&document.fonts.check('700 80px Pop','अ')}
// 주인공이 화면 밖으로 잘리지 않게 안쪽으로 옮긴다
function keepIn(){const p=nano.position,w=nano.scale.x*1.62;for(let i=0;i<3;i++){const l=proj(V(p.x-w,p.y,p.z)).x,r=proj(V(p.x+w,p.y,p.z)).x,u=(r-l)/(2*w);if(r>W-14)p.x-=(r-W+14)/u;else if(l<14)p.x+=(14-l)/u}}
function draw(T){let k=S.beats.findIndex(b=>T<b.start+b.dur);if(k<0)k=S.beats.length-1;const b=S.beats[k],t=T-b.start,s=SC[k];
  for(const q of SC)q.g.visible=q===s;nano.visible=true;TH=s;s.up(t,b.dur);cam.setViewOffset(W,H,0,-(s.down||0),W,H);cam.updateMatrixWorld();cam.updateProjectionMatrix();keepIn();floorM.visible=!s.dark;scene.environmentIntensity=s.dark?.55:.62;key.intensity=s.dark?1.7:2.4;
  const g=C.createLinearGradient(0,0,0,H);g.addColorStop(0,s.bg[0]);g.addColorStop(1,s.bg[1]);C.fillStyle=g;C.fillRect(0,0,W,H);
  R.render(scene,cam);C.drawImage(R.domElement,0,0,W,H);
  if(s.dark){const f=C.createLinearGradient(0,430,0,680);f.addColorStop(0,s.bg[0]);f.addColorStop(1,s.bg[0]+'00');C.fillStyle=f;C.fillRect(0,0,W,680)}
  s.over&&s.over(t,s.L,b.dur);
  if(k===S.beats.length-1)secret(t,s);
  caption(b.caption,t,s);C.globalAlpha=.6;words(C,S.tag,W/2,156,S.lang==='HI'?34:32,s.ink);C.globalAlpha=1;
  const n=S.beats.length,w=52;for(let i=0;i<n;i++){const x=W/2+(i-n/2)*(w+10)+5;C.fillStyle=s.ink;C.globalAlpha=.18;C.beginPath();C.roundRect(x,98,w,7,4);C.fill();C.globalAlpha=1;const q=i<k?1:i>k?0:t/b.dur;if(q>0){C.beginPath();C.roundRect(x,98,max(7,w*q),7,4);C.fill()}}
  // 장면 전환: 다음 장면 색이 아래에서 부드럽게 덮고 위로 빠진다
  const nx=S.beats[k+1],end=b.start+b.dur-T;let y0,y1,col;if(nx&&end<.2){col=SC[k+1].hi;y0=H*(1-eio(1-end/.2));y1=H}else if(k&&t<.26){col=s.hi;y0=0;y1=H*(1-eio(t/.26))}
  if(col&&y1>y0){C.fillStyle=col;C.beginPath();C.roundRect(-40,y0-(y0?0:80),W+80,y1-y0+(y1<H?80:160),80);C.fill()}}
function frame(T){draw(T);return out.toDataURL('image/jpeg',.94).slice(23)}
