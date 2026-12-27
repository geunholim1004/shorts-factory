// 장면 모듈. 하나를 더하려면 STAGES에 함수를 넣고 catalog.json에 설명을 적으면 된다.
// a = {p:0~1 진행, t:초, P:숫자 설정, L:[짧은 말 2개], pal, mood, hat}
const CX=540,CY=1090;
const STAGES={
 phone(a){const {p,t,P,pal}=a,h=P.heat,z=back(p*3.2);
  at(CX,CY,()=>{glow(0,0,620,h>.5?'#ff5a36':pal.a,.55);
   box(-250,-440,500,880,72,'#2a2450',13);box(-216,-396,432,792,44,mix(pal.b,'#ff6a3d',h*(.6+.3*sin(t*5))),8);box(-60,-420,120,16,8,INK,0);
   const spin=t*3;C.lineWidth=20;C.lineCap='round';C.strokeStyle='#ffffff55';C.beginPath();C.arc(0,-225,62,0,TAU);C.stroke();C.strokeStyle='#fff';C.beginPath();C.arc(0,-225,62,spin,spin+1.4+sin(t*2));C.stroke();
   bitty(0,110,1.55,{mood:a.mood,t,hat:a.hat,wave:h<.5});
   if(h>.3)for(let i=0;i<5;i++)flame(-250+i*125,452,.62+.25*h*abs(sin(t*3+i)),t+i)},z*(1+.02*sin(t*3)),sin(t*22)*.012*h)},
 switches(a){const {p,t,P,pal}=a,n=4,sp=lerp(P.speed0,P.speed1,eio(p));
  for(let r=0;r<n;r++)for(let c=0;c<n;c++){const i=r*n+c,x=CX+(c-1.5)*215,y=CY-60+(r-1.5)*205,ph=t*(1.2+sp*4.5)+rnd(i)*6,on=sin(ph)>0,ap=back(p*5-i*.05);
   at(x,y,()=>{box(-88,-52,176,104,52,on?pal.a:'#4a4475');circ(on?38:-38,0,38,'#fff');const f=(ph/Math.PI)%1;if(P.heat>0&&f<.55){C.globalAlpha=(1-f/.55)*P.heat;C.lineCap='round';for(const k of [-28,0,28])line([[k,-62-f*70],[k+12*sin(t*9+k),-88-f*78],[k,-112-f*86]],'#ff6a2b',11);C.globalAlpha=1}},ap)}
  bitty(CX+sin(t*1.7)*300,CY+430,.95,{mood:a.mood,t,run:1,flip:cos(t*1.7)<0,hat:a.hat})},
 heat(a){const {p,t,P,pal}=a,v=lerp(P.from,P.to,eio(seg(p,.05,.8)));
  chip(CX-130,CY-10,1.45*(1+.015*sin(t*14)*v),mix(pal.b,'#ff3b24',v),()=>bitty(0,-6,1.08,{mood:v>.55?'hot':a.mood,t,hat:a.hat}));
  C.globalAlpha=v;for(let i=0;i<4;i++)flame(CX-370+i*160,CY-285,.45+.7*v*abs(sin(t*2.6+i*1.9)),t+i);C.globalAlpha=1;
  at(CX+345,CY,()=>{box(-46,-370,92,620,46,'#fff');circ(0,285,92,'#fff');circ(0,285,64,'#ff3b24',0);const h=560*v+20;box(-22,250-h,44,h+30,22,'#ff3b24',0);for(let i=0;i<6;i++)line([[52,190-i*96],[86,190-i*96]],INK,9)});
  if(a.L[0])label(a.L[0],CX-130,CY+430,72,{pill:'#fff',max:640})},
 traffic(a){const {p,t,P,pal}=a,n=clamp(Math.round(P.lanes),1,6),sp=lerp(P.speed0,P.speed1,eio(seg(p,.1,.75)))*900+40,h=780/n,y0=CY-390;
  box(-30,y0-26,W+60,832,0,'#2c2750');
  for(let l=0;l<n;l++){const y=y0+h*(l+.5);if(l)for(let i=0;i<9;i++){const x=((i*150-t*sp*.6)%1350+1350)%1350-120;box(x,y0+h*l-6,80,12,6,'#ffffff66',0)}
   const ap=eo(clamp(p*4-l*.15));for(let i=0;i<4;i++){const x=((i*340+l*130+t*sp*(1+.12*rnd(l)))%1360)-140,s=min(1,h/210)*ap,c=[pal.a,'#ff5f7e','#57d0ff','#ffd23e'][(l+i)%4];
    at(x,y,()=>{box(-105,-52,210,92,28,c);C.beginPath();C.roundRect(-52,-100,112,66,24);ink('#cdf3ff');circ(-56,44,27,INK);circ(56,44,27,INK);circ(-56,44,10,'#fff',0);circ(56,44,10,'#fff',0);
     if(P.speed1<P.speed0&&p>.3){glow(-108,-8,70,'#ff2b2b',.95);circ(-104,-8,13,'#ff2b2b',5)}},s)}}
  bitty(CX+330,y0-60,.9,{mood:a.mood,t,hat:a.hat,flip:1,wave:1});if(a.L[0])label(a.L[0],CX-110,y0+870,72,{pill:pal.a,max:760})},
 buckets(a){const {p,t,P,pal}=a,n=3;for(let r=0;r<n;r++)for(let c=0;c<n;c++){const i=r*n+c,x=CX+(c-1)*290,y=CY-60+(r-1)*265,one=rnd(i+3)>.4,cyc=(p*P.refresh+i*.03)%1;
   let lv=one?(P.refresh>0?1-P.leak*cyc:1-P.leak*p):.06;at(x,y,()=>{C.save();C.beginPath();C.moveTo(-92,-86);C.lineTo(92,-86);C.lineTo(70,92);C.lineTo(-70,92);C.closePath();ink('#ffffffcc',0);C.clip();
    C.fillStyle=pal.w||'#35b8ff';const yy=92-172*lv;C.beginPath();C.moveTo(-100,100);for(let k=-100;k<=100;k+=20)C.lineTo(k,yy+sin(t*6+k*.05+i)*6);C.lineTo(100,100);C.fill();C.restore();
    C.beginPath();C.moveTo(-92,-86);C.lineTo(92,-86);C.lineTo(70,92);C.lineTo(-70,92);C.closePath();C.lineWidth=10;C.strokeStyle=INK;C.stroke();label(one&&lv>.45?'1':'0',0,8,84);
    if(one&&P.leak>.1){const q=(t*1.6+rnd(i))%1;C.globalAlpha=1-q;C.beginPath();C.ellipse(78,70+q*80,9,14,0,0,TAU);ink('#35b8ff',5);C.globalAlpha=1}},back(p*5-i*.08))}
  bitty(CX+sin(t*2.4)*330,CY+410,.92,{mood:a.mood,t,run:1,flip:cos(t*2.4)<0,hat:a.hat})},
 refresh(a){const {p,t,P,pal}=a,R=4,N=3,sw=max(1,Math.round(P.sweeps)),y0=CY-430,h=205,q=p*sw,pos=q%1,yb=y0-110+pos*(R*h+20);
  for(let r=0;r<R;r++)for(let c=0;c<N;c++){const x=CX+(c-1)*290,y=y0+r*h,at0=(r*h+110)/(R*h+20),age=pos>=at0?pos-at0:pos+1-at0,lv=clamp(1-age*(.5+.2*P.heat)),on=back(p*6-(r+c)*.08);
   at(x,y,()=>{const cup=()=>{C.beginPath();C.moveTo(-88,-76);C.lineTo(88,-76);C.lineTo(66,76);C.lineTo(-66,76);C.closePath()};C.save();cup();ink('#ffffffcc',0);C.clip();
    C.fillStyle=mix('#35b8ff','#ff7a2f',P.heat);const yy=76-146*lv;C.beginPath();C.moveTo(-100,90);for(let k=-100;k<=100;k+=20)C.lineTo(k,yy+sin(t*6+k*.05+r+c)*5);C.lineTo(100,90);C.fill();C.restore();
    cup();C.lineWidth=10;C.strokeStyle=INK;C.stroke();label('1',0,6,78)},on)}
  glow(CX,yb,420,pal.a,.55);box(50,yb-13,980,26,13,pal.a,7);bitty(1000,yb-34,.5,{mood:a.mood,t,hat:a.hat,flip:1});
  if(P.heat>.4)for(let i=0;i<6;i++)flame(130+i*165,y0+R*h+40,.55+.25*abs(sin(t*3+i)),t+i);
  if(a.L[0])label(a.L[0],CX,CY+505,72,{pill:'#fff',max:860})},
 stack(a){const {p,t,P,pal}=a,n=clamp(Math.round(P.layers),2,12),hh=min(95,640/n),bw=300;
  for(let i=0;i<n;i++){const q=back(seg(p,.05+i*.55/n,.22+i*.55/n)),y=CY+330-i*hh-(1-q)*900;if(q<=0)continue;at(CX-70,y,()=>{const d=105,th=hh*.62;
    C.beginPath();C.moveTo(-bw,0);C.lineTo(0,d);C.lineTo(0,d+th);C.lineTo(-bw,th);C.closePath();ink(mix([pal.a,'#57d0ff','#ff8fb0'][i%3],INK,.32));C.beginPath();C.moveTo(bw,0);C.lineTo(0,d);C.lineTo(0,d+th);C.lineTo(bw,th);C.closePath();ink(mix([pal.a,'#57d0ff','#ff8fb0'][i%3],INK,.15));
    C.beginPath();C.moveTo(0,-d);C.lineTo(bw,0);C.lineTo(0,d);C.lineTo(-bw,0);C.closePath();ink([pal.a,'#57d0ff','#ff8fb0'][i%3])})}
  const top=CY+330-min(n,floor(seg(p,.05,.72)*n+.6))*hh;bitty(CX-70,top-70,.95,{mood:a.mood,t,hat:a.hat});
  for(let i=0;i<5;i++){const q=(t*.9+i/5)%1;circ(CX+330,CY+400-q*700,17,'#ffe14a',7)}line([[CX+330,CY+430],[CX+330,CY-330]],'#ffffff44',10);if(a.L[0])label(a.L[0],CX,CY+505,72,{pill:'#fff',max:860})},
 versus(a){const {p,t,P,pal}=a;[[P.a,pal.a,a.L[0]],[P.b,'#ff5f7e',a.L[1]]].forEach(([v,col,s],k)=>{const y=CY-230+k*430,q=clamp(eo(p*1.25)*v+(1-v)*0,0,1);
   box(70,y+60,940,64,32,'#ffffff33');box(70,y+60,110+830*q,64,32,col);label(s,CX,y-128,76,{pill:col,max:900});bitty(180+810*q,y+2,.72,{mood:k==(P.a>P.b?0:1)?'happy':'hot',t:t+k,run:1,hat:k?'':a.hat})});
  box(1012,CY-300,20,800,6,'#fff')},
 gate(a){const {p,t,P,pal}=a,open=clamp((P.cycles<1.5?eio(seg(p,.3,.5)):sin(p*TAU*P.cycles)*3+.5));
  box(-30,CY+40,W+60,250,0,'#2c2750');box(CX-190,CY-420,380,180,34,open>.5?pal.a:'#5a5388');label(open>.5?'ON':'OFF',CX,CY-330,110);line([[CX,CY-240],[CX,CY-110]],'#ffd77a',22);
  for(let i=0;i<7;i++){const w=(t*.55+i/7)%1,x=open>.5?-100+w*1280:min(-100+w*1280,CX-170-(i%4)*95);bitty(x,CY+130,.5,{mood:open>.5?'happy':'sleep',t:t+i,run:open>.5})}
  box(CX-44,CY-110-open*170,88,390,20,'#ff5f7e');if(a.L[0])label(a.L[0],CX,CY+400,76,{pill:'#fff',max:900})},
 scale(a){const {p,t,P,pal}=a,z=eio(seg(p,.1,.85)),R=lerp(380,3400,z);C.globalAlpha=1-seg(z,.3,.75);circ(CX,CY,R,'#8a5a3a');for(let i=0;i<9;i++)line([[CX-R*.8,CY-R*.7+i*R*.17],[CX+R*.8,CY-R*.78+i*R*.17]],'#6b4229',R*.02);label(a.L[0],CX,CY,120);C.globalAlpha=1;
  const s=lerp(.02,1,eo(seg(z,.35,1)));at(CX,CY,()=>{for(let i=-2;i<=2;i++){box(i*165-46,-300,92,560,16,i%2?pal.a:'#57d0ff')}bitty(0,-20,1.5,{mood:a.mood,t,hat:a.hat});label(a.L[1],0,400,86,{pill:'#fff',max:860})},s)},
 fetch(a){const {p,t,P,pal}=a,tr=max(1,P.trips),far=lerp(330,900,P.distance),q=p*tr%1,go=q<.5,x=lerp(170,170+far,eio(go?q*2:2-q*2));
  box(-30,CY+190,W+60,46,0,'#2c2750');box(40,CY-110,250,300,24,pal.a);box(70,CY-70,190,120,14,'#cdf3ff');label(a.L[0],175,CY-190,60,{pill:'#fff',max:300});
  const X=min(170+far,900);box(X-140,CY-330,280,520,24,'#7a6bd6');for(let i=0;i<4;i++){box(X-110,CY-295+i*118,220,88,12,'#a99df0');box(X-26,CY-262+i*118,52,18,9,INK,0)}label(a.L[1],min(X,850),CY-415,60,{pill:'#fff',max:360});
  bitty(x,CY+70,1.05,{mood:a.mood,t,run:1,flip:!go,hat:a.hat});if(!go)box(x-34,CY-116,78,62,8,'#fff');if(P.distance>.6)for(let i=0;i<3;i++)line([[x-(go?1:-1)*(130+i*20),CY+20+i*48],[x-(go?1:-1)*(230+i*20),CY+20+i*48]],'#ffffffaa',9)},
 bits(a){const {p,t,P,pal}=a,hit=p>.28,fix=p>.68&&P.fix>.5;for(let i=0;i<8;i++){const bad=i===5,b=(0b01101001>>i&1)^(bad&&hit&&!fix?1:0),x=CX+(i%4-1.5)*225,y=CY-190+floor(i/4)*250;
   at(x,y,()=>{box(-92,-105,184,210,30,bad&&hit?(fix?'#5be08a':'#ff3d4f'):b?pal.a:'#57d0ff');label(String(b),0,0,140)},back(p*6-i*.1),bad&&hit&&!fix?sin(t*40)*.05:0)}
  if(p>.18&&p<.4){const q=seg(p,.18,.28);line([[1000,CY-640],[lerp(1000,CX-112,q),lerp(CY-640,CY+60,q)]],'#fff36b',20)}
  bitty(fix||p>.55?lerp(1200,CX+80,eo(seg(p,.5,.66))):CX-280,CY+330,1.05,{mood:fix?'smug':a.mood,t,hat:'helmet'});if(a.L[0])label(a.L[fix&&a.L[1]?1:0],CX,CY+525,70,{pill:'#fff',max:900})},
 light(a){const {p,t,P,pal}=a,sc=eio(seg(p,.12,.85)),x=lerp(-330,330,sc);circ(CX,CY+210,400,'#b9a7ff',12);C.save();C.beginPath();C.arc(CX,CY+210,394,0,TAU);C.clip();for(let r=0;r<8;r++)for(let c=0;c<8;c++){const xx=CX-360+c*92;if(xx<CX+x-10){box(xx,CY-140+r*92,74,74,8,[pal.a,'#57d0ff','#ff8fb0'][(r*3+c*5)%3],6);line([[xx+12,CY-120+r*92],[xx+50,CY-90+r*92]],INK,6)}}C.restore();
  C.beginPath();C.moveTo(CX+x-24,CY-330);C.lineTo(CX+x+24,CY-330);C.lineTo(CX+x+64,CY+600);C.lineTo(CX+x-64,CY+600);C.fillStyle='#c36bffaa';C.fill();box(CX+x-130,CY-420,260,120,26,'#4a4475');bitty(CX+x,CY-490,.6,{mood:a.mood,t,hat:a.hat})},
 puzzle(a){const {p,t,P,pal}=a,q=back(seg(p,.1,.6)),col=[pal.a,'#57d0ff','#ff8fb0','#ffd23e'];for(let i=0;i<4;i++){const sx=i%2?1:-1,sy=i<2?-1:1,d=lerp(620,165,q);at(CX+sx*d,CY-40+sy*d,()=>{box(-150,-150,300,300,34,col[i]);line([[-80,-60],[0,-60],[40,-10],[90,-10]],INK,9);line([[-80,50],[20,50],[60,90]],INK,9)},1,(1-clamp(q))*sx*1.2)}
  if(p>.5){glow(CX,CY-40,360,'#ffffff',.5*(1-seg(p,.5,.8)));bitty(CX,CY-40,1.15*back(seg(p,.5,.66)),{mood:a.mood,t,hat:a.hat})}if(a.L[0])label(a.L[0],CX,CY+420,72,{pill:'#fff',max:900})},
 punch(a){const {p,t,pal}=a,z=back(p*4);burst(CX,CY-30,455*z*(1+.02*sin(t*9)),pal.a,t);burst(CX,CY-30,375*z,'#fff',-t);
  for(let i=0;i<26;i++){const q=(p*1.6+rnd(i))%1,an=rnd(i+9)*TAU;at(CX+cos(an)*q*700,CY+sin(an)*q*620+q*q*250,()=>box(-13,-20,26,40,6,['#ff5f7e','#57d0ff','#ffd23e','#5be08a'][i%4],5),1,t*3+i)}bitty(CX,CY-20,2.05*z,{mood:a.mood,t,wave:1,hat:a.hat});if(a.L[0])label(a.L[0],CX,CY+480,88,{pill:pal.a,max:900})},
};
