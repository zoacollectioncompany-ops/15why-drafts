// 15 WHY body series: x-ray bust, timer and logo. Load order: lib.js, body.js, ep.js (ep.js calls these)
G='#ff5a3c';GD='#a32512';GL='#ffc2b3';
function over(t){const n=Math.max(0,Math.ceil(TM.dur-t));circ(985,95,46,K,W,7);txt(String(n),985,98,46);rr(40,52,96,88,20,G);txt('15',88,82,44,K);txt('WHY?',88,118,22,K)}
// air dots along a path; u = time, n = count, k = 0..1 how far they reach
function air(P,n,u,r=15,k=1,sp=.55){const d=[0];for(let i=1;i<P.length;i++)d.push(d[i-1]+Math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]));const D=d[d.length-1];
 for(let i=0;i<n;i++){const q=((u*sp+i/n)%1)*k*D;let j=1;while(j<d.length-1&&d[j]<q)j++;const f=(q-d[j-1])/(d[j]-d[j-1]);circ(mix(P[j-1][0],P[j][0],f)+S(i*7+u*6)*7,mix(P[j-1][1],P[j][1],f)+S(i*5+u*5)*7,r*(.7+.3*S(i*3)),G)}}
// see-through head, neck and chest. o: pres 0..1 pressure, bulge neck swelling, leak 0..1 air outside the airway, pinch, eyes, mouth
function bust(x,y,s,o={}){const pr=o.pres||0,b=(o.bulge||0)*70,sh=pr>.6?S(T*40)*3*pr:0;at(x+sh,y,0,s,()=>{
 g.beginPath();g.moveTo(-84,190);g.bezierCurveTo(-84-b,250,-84-b,300,-96,350);g.bezierCurveTo(-150,400,-340,390,-390,520);g.lineTo(-460,1700);g.lineTo(460,1700);g.lineTo(390,520);g.bezierCurveTo(340,390,150,400,96,350);g.bezierCurveTo(84+b,300,84+b,250,84,190);g.closePath();g.fillStyle=D2;g.fill();g.strokeStyle=W;g.lineWidth=16;g.lineJoin='round';g.stroke();
 // lungs + airway
 const lung=q=>{g.beginPath();g.moveTo(q*50,480);g.bezierCurveTo(q*120,410,q*250,470,q*285,690);g.bezierCurveTo(q*300,800,q*180,800,q*70,760);g.bezierCurveTo(q*40,700,q*60,560,q*50,480);g.closePath();g.fillStyle=D3;g.fill();g.globalAlpha=.25+.65*(o.lung??pr);g.fillStyle=G;g.fill();g.globalAlpha=1;g.strokeStyle=W;g.lineWidth=9;g.stroke()};lung(-1);lung(1);
 circ(0,0,215*(1+.05*pr),D2,W,16);
 const pipe=[[0,540],[0,60]];line(pipe,64,W);line(pipe,46,K);line([[0,470],[-110,570]],44,W);line([[0,470],[110,570]],44,W);line([[0,470],[-110,570]],28,K);line([[0,470],[110,570]],28,K);
 if(pr>0){g.globalAlpha=.35+.65*pr;line([[0,540],[0,mix(540,70,Math.min(1,pr*1.3))]],40,G);line([[0,470],[-108,568]],24,G);line([[0,470],[108,568]],24,G);g.globalAlpha=1}
 if(o.flow)air([[-110,570],[0,470],[0,40]],8,T,13);if(o.flow)air([[110,570],[0,470],[0,40]],8,T+.3,13);
 // face
 const e=o.eyes||'dot';for(const q of[-1,1]){const X=q*82,Y=-46;if(e==='shut'){line([[X-34*q,Y-20],[X+22*q,Y],[X-34*q,Y+20]].map(p=>[p[0],p[1]]),14)}else if(e==='wide'){circ(X,Y,44,W);circ(X+(o.look||0)*14,Y+(o.lookY||0)*14,15,K)}else if(e==='happy'){g.strokeStyle=W;g.lineWidth=15;g.lineCap='round';g.beginPath();g.arc(X,Y+14,30,PI*1.1,PI*1.9);g.stroke()}else ell(X,Y,17,25,W);
  if(o.brow!=null)line([[X-q*34,Y-66+o.brow*18],[X+q*34,Y-66-o.brow*18]],14)}
 ell(0,22,30,24,D2,W,11);
 const m=o.mouth||'flat';if(m==='flat')line([[-44,112],[44,112]],15);if(m==='wavy')line([[-54,112],[-28,100],[0,114],[28,100],[54,112]],15);if(m==='o')ell(0,116,30,38,K,W,12);if(m==='smile'){g.strokeStyle=W;g.lineWidth=15;g.beginPath();g.arc(0,80,54,.3,PI-.3);g.stroke()}
 if(o.cheek)for(const q of[-1,1])circ(q*140,84,46*o.cheek,G);
 // leaked air: bubbles outside the pipe, neck first, then chest
 const lk=o.leak||0;if(lk>0){poly([[20,252],[62,226],[48,262],[84,284],[46,292],[52,326],[20,300]],G,W,6);for(let i=0;i<46;i++){const a=i/46;if(a>lk)continue;const z=E(a,a+.12,lk),X=a<.3?(i%2?1:-1)*(44+((i*37)%52)):(((i*83)%560)-280),Y=a<.3?205+((i*29)%150):400+((i*61)%330)*Math.min(1,(a-.2)*1.6);circ(X+S(T*3+i)*5,Y+S(T*2.6+i*2)*5,(11+(i*7)%13)*z,G,K,5)}}
 if(o.pinch){const k=o.pinch,hx=mix(300,0,k),hy=mix(380,0,k),A=[[500,860],[400,400],[hx+120,hy+120]],F=[[[hx+110,hy+110],[hx+92,hy+10],[hx+42,hy+18]],[[hx+110,hy+110],[hx-10,hy+96],[hx-42,hy+34]]];
  line(A,66,K);line(A,46,W);F.forEach(f=>line(f,50,K));circ(hx+112,hy+112,56,W,K,9);F.forEach(f=>line(f,34,W))}
 })}
function burst(x,y,r,k,s){if(k<=0)return;at(x,y,-.06,k,()=>{const P=[];for(let i=0;i<22;i++){const a=i/22*2*PI,R=i%2?r*.66:r;P.push([Math.cos(a)*R*1.25,S(a)*R])}poly(P,G,K,12);fit(s,0,6,r*.62,r*1.5,K)})}
// ---- E042 winter / tongue parts (added 27 Dec 2026)
function snow(u,n=60,a=.55){g.globalAlpha=a;for(let i=0;i<n;i++){const x=(i*137.5)%1100-10+S(u*1.3+i)*14,y=((i*263+u*(90+i%5*25))%2000)-40;circ(x,y,4+i%4*2,W)}g.globalAlpha=1}
// frosted lamp post; x centre, y0 top (lamp), y1 ground
function post(x,y0,y1,w=56){rr(x-w/2,y0,w,y1-y0,14,D3,W,10);for(let y=y0+60;y<y1-40;y+=95)line([[x-w/2+10,y],[x-w/2+22,y+26]],6,W);
 poly([[x-70,y0],[x+70,y0],[x+44,y0-80],[x-44,y0-80]],D2,W,9);glow(x,y0+20,140,.12);rr(x-w,y1-24,2*w,24,8,D3,W,8)}
// tongue sticking out of a mouth at (mx,my) towards +x, length len
function tongueOut(mx,my,len,th=46){g.beginPath();g.moveTo(mx,my-th/2);g.lineTo(mx+len-th/2,my-th/2);g.arc(mx+len-th/2,my,th/2,-PI/2,PI/2);g.lineTo(mx,my+th/2);g.closePath();g.fillStyle=G;g.fill();g.strokeStyle=K;g.lineWidth=8;g.stroke();line([[mx+10,my],[mx+len-th*.8,my]],5,GD)}
// metal slab close-up (top surface at y)
function slab(x,y,w,h=260,frost=1){rr(x-w/2,y,w,h,18,D3,W,12);for(let i=0;i<5;i++)line([[x-w/2+60+i*w/5,y+40],[x-w/2+120+i*w/5,y+h-40]],8,D4);if(frost>0){g.globalAlpha=frost;for(let i=0;i<14;i++){const fx=x-w/2+40+i*(w-80)/13;line([[fx,y+6],[fx+10,y+24]],5,W)}g.globalAlpha=1}}
// big tongue seen from the side, resting on a surface at y; lift raises it; tear marks a missing patch
function bigTongue(x,y,w,h,lift=0,o={}){const yb=y-lift;g.beginPath();g.moveTo(x-w/2,yb);g.lineTo(x+w/2-h/2,yb);g.quadraticCurveTo(x+w/2,yb,x+w/2,yb-h/2);g.quadraticCurveTo(x+w/2,yb-h,x+w/2-h/2,yb-h);g.lineTo(x-w/2,yb-h*.9);g.closePath();g.fillStyle=o.cold?mixc(o.cold):G;g.fill();g.strokeStyle=K;g.lineWidth=10;g.stroke();
 line([[x-w/2+30,yb-h*.55],[x+w/2-h*.7,yb-h*.6]],7,GD);for(let i=0;i<7;i++)circ(x-w/2+60+i*(w-140)/6,yb-h*.8+(i%2)*10,6,GL)}
function mixc(k){const a=[255,90,60],b=[200,210,225];return `rgb(${a.map((v,i)=>Math.round(mix(v,b[i],k))).join(',')})`}
// ice crystals along a line from x0 to x1 at y, k 0..1 grows
function ice(x0,x1,y,k){if(k<=0)return;const n=12;for(let i=0;i<n;i++){const z=E(i/n*.6,i/n*.6+.4,k);if(z<=0)continue;const cx=mix(x0,x1,(i+.5)/n),r=26*z;for(let a=0;a<3;a++){const an=a*PI/3;line([[cx-Math.cos(an)*r,y-S(an)*r],[cx+Math.cos(an)*r,y+S(an)*r]],7,W)}}
 g.globalAlpha=.7*k;rr(x0,y-10,x1-x0,20,8,W);g.globalAlpha=1}
// cup tilted by a (radians) pouring water from its lip when pour>0
function cup(x,y,a,pour,u){at(x,y,a,1,()=>{poly([[-60,-80],[60,-80],[46,80],[-46,80]],D2,W,10);ell(0,-80,60,16,D3,W,8);line([[60,-30],[96,-30],[96,30],[50,30]],12)});
 if(pour>0){const lx=x+Math.cos(a)*-60-S(a)*-80,ly=y+S(a)*-60+Math.cos(a)*-80;g.globalAlpha=.8*pour;for(let i=0;i<5;i++){const ph=(u*2.5+i/5)%1;circ(lx-8+S(i*3)*10,ly+ph*260,9-ph*3,W)}line([[lx,ly],[lx-6,ly+240*pour]],8,W);g.globalAlpha=1}}
// ---- E043 arm / radial nerve parts (added 28 Dec 2026)
// office chair side view: seat top at (x,y), back on the left side, backrest top at y-ht
function chair(x,y,s=1,ht=330){at(x,y,0,s,()=>{rr(-150,-10,300,40,14,D3,W,9);rr(-170,-ht,40,ht+20,14,D3,W,9);line([[0,30],[0,150]],18,W);line([[-110,170],[110,170]],14,W);circ(-110,182,14,D3,W,6);circ(110,182,14,D3,W,6)})}
// sleeper sitting on the chair above, facing right, right arm hung back over the backrest
// o.nerve 0..1 shows the red nerve on the upper arm, o.press glows the pressure point, o.z shows Zz
function sleeper(x,y,s=1,o={}){at(x,y,0,s,()=>{const hip=[-40,-40],sh=[-90,-300],hd=[-30,-400];
 const top=[-150,-330],el=[-205,-300],wr=[-215,-140],hn=[-200,-60];
 line([hip,[140,-40],[150,140],[190,140]],24);line([sh,top,el],24);line([el,wr],24);line([wr,hn],20);
 line([sh,hip],34);line([sh,[40,-200],[120,-170]],24);
 if(o.nerve>0){g.globalAlpha=o.nerve;line([sh,top,el,wr],9,G);g.globalAlpha=1;if(o.press>0){glow(top[0],top[1]+12,90*o.press,.25);circ(top[0],top[1]+12,16*o.press,G,K,4)}}
 at(hd[0],hd[1],.35,1,()=>{circ(0,0,98,W,K,7);g.strokeStyle=K;g.lineWidth=10;g.lineCap='round';for(const q of[-1,1]){g.beginPath();g.arc(q*34+10,-6,16,PI*.1,PI*.9);g.stroke()}line([[0,44],[34,40]],8,K)});
 if(o.z){g.globalAlpha=.85;for(let i=0;i<3;i++){const ph=(T*.6+i/3)%1;txt('z',70+ph*70,-470-ph*80,30+ph*26,W,'Dela','center',8)}g.globalAlpha=1}})}
// big arm close-up, shoulder at left (x0), elbow at right (x1), centre line y; nerve spiral drawn up to k (0..1)
function armXray(x0,x1,y,k=1,o={}){const h=150;rr(x0,y-h,x1-x0,2*h,h,D1,W,12);
 // humerus
 g.beginPath();g.moveTo(x0+70,y-38);g.lineTo(x1-90,y-30);g.quadraticCurveTo(x1-40,y-70,x1-30,y-20);g.quadraticCurveTo(x1-20,y+40,x1-70,y+44);g.lineTo(x0+70,y+38);g.quadraticCurveTo(x0+20,y+70,x0+20,y);g.quadraticCurveTo(x0+20,y-70,x0+70,y-38);g.fillStyle=W;g.fill();g.strokeStyle=K;g.lineWidth=7;g.stroke();
 const N=120,P=[];for(let i=0;i<=N;i++){const t=i/N,xx=mix(x0+30,x1-60,t),ph=E(.25,.75,t)*PI*2+PI/2,yy=y+Math.cos(ph)*70*(t>.25&&t<.75?1:.9)*(t<.2?t/.2:t>.85?(1-t)/.15:1);P.push([xx,yy,S(ph)])}
 const n=Math.floor(N*k);for(let i=1;i<=n;i++){const a=P[i-1],b=P[i],front=b[2]<=0||i<N*.25||i>N*.75;g.globalAlpha=front?1:.45;line([[a[0],a[1]],[b[0],b[1]]],front?16:12,front?G:GD)}g.globalAlpha=1;
 if(o.press>0){const px=mix(x0,x1,.5);rr(px-70,y-h-150+60*o.press,140,170,16,D3,W,9);glow(px,y-30,160*o.press,.2)}
 return P}
// signal dots travelling along path P (from arm close-up) blocked after fraction stop
function signals(P,u,stop=1,n=7){for(let i=0;i<n;i++){const f=((u*.55+i/n)%1);if(f>stop)continue;const q=P[Math.floor(f*(P.length-1))];circ(q[0],q[1],13,W,G,5)}}
// forearm + hand side view; wrist at (x,y); droop angle a (0 straight, ~1.2 hanging)
function hand(x,y,a,s=1){at(x,y,0,s,()=>{rr(-560,-46,560,92,46,D1,W,10);at(0,0,a,1,()=>{rr(-20,-50,190,100,44,D1,W,10);for(let i=0;i<3;i++)line([[150,-30+i*28],[230,-26+i*28+a*14]],26,W);line([[60,-44],[130,-86]],24,W)});circ(0,0,20,G,K,5)})}
// ---- E044 ear / cotton swab parts (added 29 Dec 2026)
// cotton swab, tip at (x,y), pointing left (angle a), length len
function swab(x,y,a=0,len=300,s=1){at(x,y,a,s,()=>{line([[30,0],[len,0]],12,W);ell(0,0,38,20,W,K,5);ell(len+20,0,38,20,W,K,5)})}
// ear on the side of a head at (x,y), facing right; red marks the canal
function earSide(x,y,s=1){at(x,y,0,s,()=>{g.beginPath();g.ellipse(14,0,34,58,0,-PI/2,PI/2);g.fillStyle=W;g.fill();g.strokeStyle=K;g.lineWidth=7;g.stroke();circ(10,4,11,G,K,4)})}
// x-ray ear canal: opening at x0 (left), eardrum at x1, centre y; o.wax x-position (null = none), o.swab tip x, o.bulge 0..1, o.arrows (out-flow 0..1)
function earXray(x0,x1,y,o={}){const h=110;rr(x0-120,y-330,x1-x0+300,660,90,D1,D3,8);
 g.beginPath();g.moveTo(x0-120,y-h);g.bezierCurveTo(mix(x0,x1,.3),y-h-30,mix(x0,x1,.7),y-h+30,x1,y-h*.7);g.lineTo(x1,y+h*.7);g.bezierCurveTo(mix(x0,x1,.7),y+h+20,mix(x0,x1,.3),y+h-30,x0-120,y+h);g.closePath();g.fillStyle=BG;g.fill();g.strokeStyle=W;g.lineWidth=10;g.stroke();
 const b=(o.bulge||0)*40;g.beginPath();g.moveTo(x1,y-h*.75);g.quadraticCurveTo(x1+b,y,x1,y+h*.75);g.lineWidth=18;g.strokeStyle=G;g.stroke();
 g.globalAlpha=.55;at(x1+150,y,0,1,()=>{g.beginPath();for(let i=0;i<60;i++){const t=i/59*PI*5,r=60-i*.9;g.lineTo(Math.cos(t)*r,S(t)*r)}g.strokeStyle=GD;g.lineWidth=12;g.stroke()});g.globalAlpha=1;
 if(o.arrows>0){g.globalAlpha=o.arrows;for(let i=0;i<3;i++){const ax=mix(x1-80,x0,((T*.5+i/3)%1));poly([[ax-34,y-h-50],[ax+10,y-h-74],[ax+10,y-h-26]],W)}g.globalAlpha=1}
 if(o.wax!=null){const wx=o.wax,sq=o.squash||0;for(let i=0;i<5;i++){ell(wx+(i%3-1)*26*(1-sq*.5),y+(i-2)*22,30-sq*6,28,D4,K,5)}}
 if(o.swab!=null)swab(o.swab,y,PI,520)}
// ---- E045 face / danger-triangle parts (added 30 Dec 2026)
// big front face, centre (x,y), radius R; o.wince, o.happy, o.xray (0..1 fades face to show inside), o.tri (0..1 draws triangle), o.pimple (size 0..1)
function bigFace(x,y,R,o={}){const s=R/300;at(x,y,0,s,()=>{
 circ(0,0,300,o.xray?mixc2(o.xray):W,K,12);
 const w=o.wince||0,hp=o.happy;
 for(const q of[-1,1]){const ex=q*105,ey=-40;
  if(w>.5){line([[ex-40,ey-10],[ex,ey+6],[ex+40,ey-10]].map(p=>[p[0],p[1]]),14,K);line([[ex-55*q*-1-0,ey-70],[ex+50*q*-1,ey-52]],14,K)}
  else if(hp){g.strokeStyle=K;g.lineWidth=14;g.lineCap='round';g.beginPath();g.arc(ex,ey+10,30,PI*1.1,PI*1.9);g.stroke()}
  else{circ(ex,ey,22,K);line([[ex-45,ey-70],[ex+40,ey-75]],12,K)}}
 line([[0,-10],[-22,90],[12,96]],12,K);
 if(w>.5)ell(0,170,40,30,K);else if(hp){g.strokeStyle=K;g.lineWidth=14;g.beginPath();g.arc(0,120,70,PI*.2,PI*.8);g.stroke()}else line([[-60,175],[60,175]],12,K);
 if(o.tri>0){const P=[[0,-70],[-95,185],[95,185]];g.setLineDash([26,18]);g.globalAlpha=o.tri;line([...P,P[0]],12,G);g.setLineDash([]);g.globalAlpha=1}
 if(o.pimple>0)circ(-62,95,22*o.pimple,G,K,6)})}
function mixc2(k){const v=Math.round(mix(246,40,k));return `rgb(${v},${v},${Math.round(mix(238,46,k))})`}
// finger tip (thick rounded line) from bottom ending at (x,y)
function finger(x,y,a,len=420,w=58){at(x,y,a,1,()=>{line([[0,0],[0,len]],w,W);line([[0,0],[0,len]],w-16,W);g.strokeStyle=K;g.lineWidth=6;g.beginPath();g.arc(0,0,w/2,PI,0);g.stroke();line([[-w/2,0],[-w/2,len]],6,K);line([[w/2,0],[w/2,len]],6,K)})}
// E046: side-view eyeball with red cornea dome (thin 0..1, cone 0..1), fist rubbing over a face eye
function eyeSide(x,y,R,o={}){const th=mix(32,16,o.thin||0),cn=o.cone||0,A=.8,h=mix(60,190,cn),N=40,out=[],inn=[];
 circ(x,y,R,D1,W,10);line([[x-R*.98,y],[x-R*1.7,y+R*.2]],26,W);line([[x-R*.98,y],[x-R*1.7,y+R*.2]],12,D3);
 for(let i=0;i<=N;i++){const t=i/N*2-1,a=t*A,f=mix(Math.cos(t*PI/2),1-Math.abs(t),cn),r=R+h*f;out.push([x+Math.cos(a)*r,y+S(a)*r]);const ri=r-th*(1-.5*cn*f);inn.push([x+Math.cos(a)*ri,y+S(a)*ri])}
 g.beginPath();out.forEach((q,i)=>i?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1]));for(let i=N;i>=0;i--)g.lineTo(inn[i][0],inn[i][1]);g.closePath();g.fillStyle=G;g.fill();g.strokeStyle=W;g.lineWidth=6;g.stroke();
 ell(x+R*.72,y,R*.13,R*.38,D3,W,7);line([[x+R*.82,y-R*.55],[x+R*.82,y-R*.25]],10,W);line([[x+R*.82,y+R*.25],[x+R*.82,y+R*.55]],10,W)}
function fist(x,y,s=1,a=0){at(x,y,a,s,()=>{line([[0,40],[60,420]],70,W);line([[0,40],[60,420]],54,D2);rr(-70,-60,140,130,50,W,K,8);for(let i=0;i<3;i++)line([[-40+i*40,-50],[-40+i*40,-5]],6,K)})}
// E047: side-view sitter with crossed legs (drop: top foot droops 0..1, wince, press glow), leg x-ray with fibula + peroneal nerve, big foot
function sitter(x,y,s=1,o={}){at(x,y,0,s,()=>{const dr=o.drop||0,cr=o.uncross||0;
 rr(-120,20,260,34,14,D3,W,8);rr(-150,-300,34,340,14,D3,W,8);line([[0,54],[0,200]],16,W);line([[-100,210],[100,210]],12,W);
 const hip=[0,0],sh=[-40,-300],hd=[-20,-410];
 line([hip,[200,10],[215,220],[275,225]],26,'#8f8f8f');
 const k2=[mix(205,205,cr),mix(-40,10,cr)],an=[mix(360,220,cr),mix(170,220,cr)],fa=mix(-.35+dr*1.25,0,cr);
 {const ft=[an[0]+Math.cos(fa)*70,an[1]+S(fa)*70];line([hip,k2,an],40,K);line([an,ft],38,K);line([hip,k2,an],26);line([an,ft],24)}
 if(o.press>0&&cr<.5){glow(k2[0]+5,k2[1]+30,110*o.press,.3);circ(k2[0]+5,k2[1]+30,16*o.press,G,K,4)}
 line([sh,hip],34);line([sh,[90,-200],[170,-110]],22);
 at(hd[0],hd[1],0,1,()=>{circ(0,0,92,W,K,7);const w=o.wince||0;
  if(w>.5){for(const q of[-1,1])line([[q*30+15,-20],[q*30+30,-8],[q*30+15,4]],9,K);ell(38,46,16,12,K)}
  else if(o.happy){g.strokeStyle=K;g.lineWidth=9;g.lineCap='round';for(const q of[-1,1]){g.beginPath();g.arc(q*30+20,-4,14,PI*1.1,PI*1.9);g.stroke()}g.beginPath();g.arc(28,30,26,PI*.2,PI*.8);g.stroke()}
  else{for(const q of[-1,1])circ(q*30+22,-10,10,K);line([[10,44],[46,42]],8,K)}})})}
function legX(x,y,s=1,o={}){at(x,y,0,s,()=>{const k=o.wrap==null?1:o.wrap,pr=o.press||0,fl=o.flat||0;
 rr(-170,-420,340,980,160,D1,W,12);
 rr(-40,-470,130,1000,50,D3,W,8);ell(25,-330,110,60,D3,W,8);
 rr(-150,-300,52,800,26,D3,W,7);ell(-124,-300,48,44,D3,W,7);
 const P=[[60,-470],[20,-420],[-90,-390],[-190,-340],[-190,-260],[-130,-220],[-60,-160],[-40,0],[-50,300],[-60,520]];
 const n=P.length-1,m=k*n,pts=[P[0]];for(let i=1;i<=n;i++){if(i<=m)pts.push(P[i]);else{const f=m-(i-1);if(f>0)pts.push([mix(P[i-1][0],P[i][0],f),mix(P[i-1][1],P[i][1],f)]);break}}
 if(pts.length>1)line(pts,mix(22,9,fl),G);
 if(pr>0){const kx=mix(-520,-260,pr);circ(kx,-300,150,D2,W,12);txt('KNEE',kx-10,-300,40,W,'Dela','center',8)}})}
function bigFoot(x,y,s=1,o={}){at(x,y,0,s,()=>{const d=o.drop||0;line([[0,-520],[0,0]],120,W);line([[0,-520],[0,0]],96,D1);
 at(0,0,d*.9,1,()=>{rr(-60,-50,360,110,55,D1,W,10);for(let i=0;i<4;i++)circ(300,-40+i*28,12,W);
  if(o.tingle>0){for(let i=0;i<7;i++){const a=E(0,.3,((T*1.7+i/7)%1));g.globalAlpha=o.tingle*(1-a);const px=20+i*40,py=-70-a*60;line([[px-12,py],[px+12,py]],6,G);line([[px,py-12],[px,py+12]],6,G)}g.globalAlpha=1}})})}
// closing card (from E048): the topic the NEXT episode really covers (tools/stickmoney/why/NEXT.json), e.g. tomorrow(u,['NECK','CRACKING'])
function tomorrow(u,L2){bg();glow(540,820,900,.16);at(540,560,0,E(0,.2,u),()=>{rr(-330,-75,660,150,75,W,K,8);txt('TOMORROW',0,6,74,K)});
 L2.forEach((s,i)=>at(540,800+i*170,0,E(.12+i*.12,.34+i*.12,u),()=>fit(s,0,0,150,940,i==L2.length-1?G:W)))}
// E048: front-view man twisting his own neck (tw -1..1), neck x-ray with vertebrae and two red vertebral arteries
function cracker(x,y,s=1,o={}){at(x,y,0,s,()=>{const tw=o.tw||0,a=tw*.45,hx=S(a)*60,hy=-330;
 line([[0,-200],[0,120]],34);line([[-150,-180],[150,-180]],30);line([[0,120],[-70,420]],28);line([[0,120],[70,420]],28);
 if(o.numb>0){g.globalAlpha=o.numb*.85;line([[150,-180],[210,-260]],34,G);line([[0,120],[70,420]],40,G);g.globalAlpha=1}
 line([[0,-200],[hx*.5,hy+70]],26);
 at(hx,hy,a,1,()=>{circ(0,0,110,W,K,8);const w=o.wince||0;
  if(w>.5){for(const q of[-1,1])line([[q*38-14,-16],[q*38,-4],[q*38-14,8]].map(p=>[q*(p[0]-q*38)+q*38,p[1]]),9,K);ell(0,52,18,14,K)}
  else if(o.happy){g.strokeStyle=K;g.lineWidth=9;g.lineCap='round';for(const q of[-1,1]){g.beginPath();g.arc(q*38,0,15,PI*1.1,PI*1.9);g.stroke()}g.beginPath();g.arc(0,34,28,PI*.2,PI*.8);g.stroke()}
  else{for(const q of[-1,1])circ(q*38,-6,11,K);line([[-22,48],[22,48]],8,K)}
  if(!o.noHands){for(const q of[-1,1]){rr(q*118-30,-40+q*20,60,80,28,W,K,7)}}});
 if(!o.noHands){const L=[hx+Math.cos(a)*-118,hy+S(a)*-118-10*0],R=[hx+Math.cos(a)*118,hy+S(a)*118];line([[-150,-180],[-210,-260],L],24);line([[150,-180],[210,-260],R],24)}
 else{line([[-150,-180],[-190,20],[-180,150]],24);line([[150,-180],[190,20],[180,150]],24)}})}
function neckX(x,y,s=1,o={}){at(x,y,0,s,()=>{const k=o.art==null?1:o.art,tw=o.tw||0;
 ell(0,-520,250,170,D1,W,10);txt('BRAIN',0,-540,54,W,'Dela','center',10);
 for(let i=0;i<6;i++){const yy=-300+i*130,sh=S(tw*2+i*.5)*tw*14;rr(-130+sh,yy-45,260,90,26,D3,W,7);circ(-95+sh,yy,18,K,W,4);circ(95+sh,yy,18,K,W,4)}
 for(const q of[-1,1]){const P=[[q*95,520],[q*95,-300+5*130],[q*95,-300],[q*80,-380],[q*40,-430]].map((p,i)=>[p[0]+(i>0&&i<3?S(tw*2)*tw*14:0),p[1]]);
  const n=P.length-1,m=k*n,pts=[P[0]];for(let i=1;i<=n;i++){if(i<=m)pts.push(P[i]);else{const f=m-(i-1);if(f>0)pts.push([mix(P[i-1][0],P[i][0],f),mix(P[i-1][1],P[i][1],f)]);break}}
  if(pts.length>1)line(pts,mix(18,12,Math.abs(tw)),G)}
 if(o.tear>0){const ty=-100;g.globalAlpha=o.tear;line([[-140,ty-60],[-55,ty-30],[-135,ty],[-55,ty+30],[-135,ty+60]],12,W);circ(-95,ty,30*o.tear,G,W,6);g.globalAlpha=1}
 if(o.clot>0){const cy=mix(-100,-400,o.clot);circ(mix(-95,-60,o.clot),cy,20,G,W,6)}})}
