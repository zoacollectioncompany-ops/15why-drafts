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
