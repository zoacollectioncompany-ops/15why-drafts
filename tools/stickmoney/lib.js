// stickmoney drawing library (canvas). An episode defines TITLE, KEY, CUR and mk(); see README.md
const c=document.getElementById('c'),g=c.getContext('2d',{alpha:false});
const BG='#101013',D1='#1b1b20',D2='#2a2a31',D3='#45454f',D4='#7a7a86',W='#f6f4ee',K='#101013';
let G='#35d07f',GD='#0f7a43',GL='#b9f5d3';   // the one accent colour; an episode may reassign it (15 WHY uses red)
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),E=(a,b,t)=>{t=cl((t-a)/(b-a));return t*t*(3-2*t)},mix=(a,b,p)=>a+(b-a)*p,S=Math.sin,PI=Math.PI;
function line(p,w=10,col=W,close){g.strokeStyle=col;g.lineWidth=w;g.lineCap=g.lineJoin='round';g.beginPath();p.forEach((q,i)=>i?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1]));if(close)g.closePath();g.stroke()}
function poly(p,f,st,w=8){g.beginPath();p.forEach((q,i)=>i?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1]));g.closePath();if(f){g.fillStyle=f;g.fill()}if(st){g.strokeStyle=st;g.lineWidth=w;g.lineJoin='round';g.stroke()}}
function rr(x,y,w,h,r,f,st,lw=8){g.beginPath();g.roundRect(x,y,w,h,r);if(f){g.fillStyle=f;g.fill()}if(st){g.strokeStyle=st;g.lineWidth=lw;g.stroke()}}
function circ(x,y,r,f,st,lw=8){g.beginPath();g.arc(x,y,r,0,7);if(f){g.fillStyle=f;g.fill()}if(st){g.strokeStyle=st;g.lineWidth=lw;g.stroke()}}
function ell(x,y,a,b,f,st,lw=8){g.beginPath();g.ellipse(x,y,a,b,0,0,7);if(f){g.fillStyle=f;g.fill()}if(st){g.strokeStyle=st;g.lineWidth=lw;g.stroke()}}
function txt(s,x,y,z,f=W,font='Dela',al='center',out){g.font=`${z}px ${font}`;g.textAlign=al;g.textBaseline='middle';g.lineJoin='round';if(out){g.strokeStyle=K;g.lineWidth=out;g.strokeText(s,x,y)}g.fillStyle=f;g.fillText(s,x,y)}
function at(x,y,r,s,f,sy){g.save();g.translate(x,y);g.rotate(r);g.scale(s,sy??s);f();g.restore()}
// ---- money: the only colour in the film
// CUR = {s: symbol, n: number printed on the notes}; an episode sets it, bill(...,{cur}) overrides one note
let CUR={s:'$',n:'100'};
function face(w,x0,x1,back,q=CUR){const h=w*.47;g.save();g.beginPath();g.rect(x0,-h/2-9,x1-x0,h+18);g.clip();
 rr(-w/2,-h/2,w,h,w*.03,back?'#27a865':G,K,w*.014);rr(-w/2+w*.035,-h/2+w*.035,w*.93,h-w*.07,w*.015,null,GD,w*.009);
 circ(0,0,h*.29,GL,GD,w*.01);txt(q.s,0,h*.02,h*(q.s.length>1?.3:.4),GD);
 txt(q.n,-w*.31,-h*.27,w*.075,GD);txt(q.n,w*.31,h*.29,w*.075,GD);
 for(let i=0;i<4;i++){line([[-w*.42,h*(.08+i*.09)],[-w*.24,h*(.08+i*.09)]],w*.007,GD);line([[w*.24,-h*(.08+i*.09)],[w*.42,-h*(.08+i*.09)]],w*.007,GD)}g.restore()}
function bill(x,y,w,r=0,o={}){at(x,y,r,1,()=>{const h=w*.47;if(o.mir)g.scale(-1,1);   // mir: use inside a flipped man()

 if(o.sh)rr(-w/2+w*.015,-h/2+w*.035,w,h,w*.03,'rgba(0,0,0,.4)');
 face(w,-w/2-9,w/2+9,0,o.cur);if(o.crease){g.globalAlpha=o.crease;g.fillStyle='rgba(0,40,20,.22)';g.fillRect(0,-h/2+2,w/2-3,h-4);line([[0,-h/2],[0,h/2]],w*.014,GD);line([[w*.012,-h/2],[w*.012,h/2]],w*.006,GL);g.globalAlpha=1}
 if(o.shine!=null&&o.shine>0&&o.shine<1){g.save();g.beginPath();g.roundRect(-w/2,-h/2,w,h,w*.03);g.clip();const s=mix(-w*.8,w*.8,o.shine);poly([[s,-h],[s+w*.13,-h],[s-w*.12,h],[s-w*.25,h]],'rgba(255,255,255,.6)');g.restore()}})}
function spark(x,y,s,t){const k=.55+.45*S(t*4+x);at(x,y,0,s*k,()=>poly([[0,-40],[9,-9],[40,0],[9,9],[0,40],[-9,9],[-40,0],[-9,-9]],W))}
// ---- stick people. y = feet. local units, head on top
function ik(a,b,l1,l2,bend){let dx=b[0]-a[0],dy=b[1]-a[1],d=Math.hypot(dx,dy)||1,m=(l1+l2)*.999;if(d>m){dx*=m/d;dy*=m/d;d=m}const A=Math.atan2(dy,dx),q=Math.acos(cl((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1));return[[a[0]+l1*Math.cos(A+bend*q),a[1]+l1*S(A+bend*q)],[a[0]+dx,a[1]+dy]]}
function man(x,y,s,o={}){const t=T;g.save();g.translate(x,y);g.scale(s*(o.flip?-1:1),s);
 const bob=o.walk!=null?Math.abs(S(o.walk))*12:S(t*2.2+x)*2.5,hip=[0,-150-(o.walk!=null?bob:0)],lean=o.lean||0,L=170;
 const sh=[hip[0]+S(lean)*L,hip[1]-Math.cos(lean)*L+ (o.walk!=null?0:bob)],hd=[sh[0]+S(lean+(o.nod||0))*100,sh[1]-Math.cos(lean+(o.nod||0))*100];
 const LW=24,col=o.col||W;
 if(!o.nosh)ell(0,4,95,14,'rgba(0,0,0,.35)');
 // back arm + legs
 const leg=(ph,side)=>{let f;if(o.walk!=null){const a=ph,st=o.stride||70;f=[Math.cos(a)*st,-Math.max(0,S(a))*(o.lift||45)]}else f=[side*42,0];const[k,e]=ik(hip,f,80,80,-1);line([hip,k,e],LW,col);line([e,[e[0]+26,e[1]]],LW,col)};
 const arm=(h,b)=>{const[k,e]=ik(sh,[sh[0]+h[0],sh[1]+h[1]],92,92,b);line([sh,k,e],LW,col);return e};
 const w=o.walk;let aL=o.aL||(w!=null?[Math.cos(w+PI)*70,110]:[-52,140]),aR=o.aR||(w!=null?[Math.cos(w)*70,110]:[52,140]);
 if(o.out==='tourist'){rr(sh[0]-92,sh[1]+4,78,130,24,D3,W,8);line([[sh[0]-80,sh[1]+70],[sh[0]-28,sh[1]+70]],6)}
 leg((w||0)+PI,-1);const eL=arm(aL,o.bL??1);
 leg(w||0,1);
 line([sh,hip],o.out==='mourn'||o.out==='kimono'?30:34,col);
 if(o.out==='waiter'||o.out==='server'){poly([[hip[0]-46,hip[1]-62],[hip[0]+46,hip[1]-62],[hip[0]+58,hip[1]+62],[hip[0]-58,hip[1]+62]],D3,W,8);line([[hip[0]-46,hip[1]-62],[hip[0]+46,hip[1]-62]],14)}
 if(o.out==='bride')poly([[sh[0]-24,sh[1]+12],[sh[0]+24,sh[1]+12],[hip[0]+36,hip[1]-40],[hip[0]+120,-4],[hip[0]-120,-4],[hip[0]-36,hip[1]-40]],W,D4,6);
 if(o.out==='mourn')poly([[sh[0]-34,sh[1]+6],[sh[0]+34,sh[1]+6],[hip[0]+66,hip[1]+66],[hip[0]-66,hip[1]+66]],D1,W,9);
 if(o.out==='suit'||o.out==='groom'){poly([[sh[0]-40,sh[1]+6],[sh[0]+40,sh[1]+6],[hip[0]+42,hip[1]+14],[hip[0]-42,hip[1]+14]],D2,W,9);poly([[sh[0]-16,sh[1]+4],[sh[0]+16,sh[1]+4],[sh[0],sh[1]+70]],W);if(o.out==='groom')poly([[sh[0]-24,sh[1]+4],[sh[0]+24,sh[1]+34],[sh[0]+24,sh[1]+4],[sh[0]-24,sh[1]+34]],K);else line([[sh[0],sh[1]+16],[sh[0],sh[1]+58]],12,K)}
 if(o.out==='server')poly([[sh[0]-26,sh[1]+2],[sh[0]+26,sh[1]+34],[sh[0]+26,sh[1]+2],[sh[0]-26,sh[1]+34]],D3,W,6);
 // head
 const R=98;if(o.out==='bride'){g.fillStyle='rgba(246,244,238,.28)';g.beginPath();g.moveTo(hd[0],hd[1]-R-14);g.quadraticCurveTo(hd[0]-190,hd[1]-20,hd[0]-150,hd[1]+250);g.lineTo(hd[0]+150,hd[1]+250);g.quadraticCurveTo(hd[0]+190,hd[1]-20,hd[0],hd[1]-R-14);g.fill()}
 g.save();g.translate(hd[0],hd[1]);g.rotate(lean*.5+(o.nod||0)*.8+(o.tilt||0));
 if(o.hair==='bun'){circ(-18,-R-22,36,D2,W,8)}
 if(o.hair==='long')rr(-R-14,-60,2*R+28,190,50,D2,W,8);
 circ(0,0,R,col,K,7);
 if(o.hair){g.save();g.beginPath();g.arc(0,0,R-3,0,7);g.clip();g.fillStyle=D2;g.beginPath();if(o.hair==='old'){g.rect(-R,-30,26,70);g.rect(R-26,-30,26,70)}else{g.moveTo(-R,-R);g.lineTo(R,-R);g.lineTo(R,-20);g.quadraticCurveTo(30,-30,o.hair==='short'?-10:10,-66);g.quadraticCurveTo(-40,-30,-R,-10)}g.fill();g.restore()}
 if(o.out==='tourist'){g.fillStyle=D3;g.beginPath();g.arc(0,-22,R-2,PI,0);g.closePath();g.fill();g.strokeStyle=K;g.lineWidth=7;g.stroke();rr(20,-34,R+42,20,10,D3,K,7)}
 if(o.out==='waiter'){rr(-R-4,-62,2*R+8,34,10,W,K,7);circ(0,-45,11,D3);poly([[-R,-50],[-R-52,-78],[-R-40,-44]],W,K,6);poly([[-R,-44],[-R-58,-30],[-R-34,-14]],W,K,6)}
 const lk=(o.look??.25)*30,ly=(o.lookY||0)*22,ey=2+ly,bl=((t*1+x*.013)%3.1)<.11&&o.eyes!=='happy'&&o.eyes!=='wide';
 for(const q of[-1,1]){const ex=q*34+lk,e=o.eyes||'dot';
  if(e==='happy'||e==='closed'){g.strokeStyle=K;g.lineWidth=10;g.lineCap='round';g.beginPath();if(e==='happy')g.arc(ex,ey+8,16,PI*1.1,PI*1.9);else g.arc(ex,ey-8,16,PI*.1,PI*.9);g.stroke()}
  else if(bl)line([[ex-14,ey],[ex+14,ey]],9,K);
  else if(e==='wide'){circ(ex,ey,25,'#fff',K,8);circ(ex+lk*.25,ey+ly*.4,9,K)}
  else ell(ex,ey,11,16,K);
  if(o.brow!=null){const b=o.brow;line([[ex-q*18,ey-36+b*12],[ex+q*18,ey-36-b*12]],10,K)}}
 const my=46+ly*.5,m=o.mouth||'smile';g.strokeStyle=K;g.lineWidth=9;g.lineCap='round';
 if(m==='smile'){g.beginPath();g.arc(lk,my-14,26,.25,PI-.25);g.stroke()}
 if(m==='sad'){g.beginPath();g.arc(lk,my+22,24,PI+.35,-.35);g.stroke()}
 if(m==='flat')line([[lk-20,my],[lk+20,my]],9,K);
 if(m==='o')ell(lk,my+4,11,15,K);
 if(m==='talk')ell(lk,my,22,5+15*Math.abs(S(t*13)),K);
 if(m==='grin'){g.beginPath();g.arc(lk,my-12,30,0,PI);g.closePath();g.fillStyle=K;g.fill()}
 if(o.tear){const k=(t*.6)%1;ell(-34+lk,ey+26+k*50,7,11,D4)}
 g.restore();
 if(o.hold)o.hold(sh);const eR=arm(aR,o.bR??-1);circ(eR[0],eR[1],17,col);circ(eL[0],eL[1],17,col);if(o.top)o.top(eR,eL);
 g.restore();return{}}
// ---- sets
function bg(col=BG){g.fillStyle=col;g.fillRect(-300,-300,1700,2600)}
function glow(x,y,r,a=.16){const k=g.createRadialGradient(x,y,0,x,y,r);k.addColorStop(0,`rgba(255,255,255,${a})`);k.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=k;g.fillRect(x-r,y-r,2*r,2*r)}
function lantern(x,y,s,ch){at(x,y,S(T*1.1+x)*.03,s,()=>{line([[0,-160],[0,-90]],6,D4);rr(-34,-100,68,18,6,D4);ell(0,0,78,88,D2,W,8);for(const k of[-44,0,44])line([[-70*Math.sqrt(1-(k/88)**2),k],[70*Math.sqrt(1-(k/88)**2),k]],3,D3);txt(ch,0,4,74,W,'Yusei');rr(-34,84,68,16,6,D4)})}
function floor(y,c=D1,l=D3){g.fillStyle=c;g.fillRect(-300,y,1700,1400);line([[-300,y],[1400,y]],6,l)}
function resto(){bg();glow(540,560,800,.13);g.fillStyle=D1;g.fillRect(-300,1000,1700,1200);for(let i=0;i<7;i++){const x=-60+i*190;poly([[x,470],[x+176,470],[x+170,690+S(T+i)*4],[x+8,690]],D2,D3,6)}line([[-300,470],[1400,470]],16,D4);['ら','ー','め','ん'].forEach((k,i)=>txt(k,218+i*190+28,585,96,D4,'Yusei'))}
function bowl(x,y,s){at(x,y,0,s,()=>{for(let i=0;i<3;i++){const p=(T*.35+i/3)%1;g.globalAlpha=.4*S(p*PI);g.strokeStyle=W;g.lineWidth=8;g.beginPath();const X=-40+i*40;g.moveTo(X,-40-p*70);g.bezierCurveTo(X-22,-70-p*70,X+22,-90-p*70,X,-120-p*70);g.stroke();g.globalAlpha=1}ell(0,-20,120,30,D3,W,8);g.fillStyle=D2;g.beginPath();g.moveTo(-120,-16);g.quadraticCurveTo(-100,90,-40,92);g.lineTo(40,92);g.quadraticCurveTo(100,90,120,-16);g.closePath();g.fill();g.strokeStyle=W;g.lineWidth=8;g.stroke();line([[30,-30],[150,-110]],9);line([[52,-26],[168,-88]],9)})}
function env(x,y,s,ch,r=0,black){at(x,y,r,s,()=>{rr(-95,-160,190,320,10,W,K,6);line([[-30,-158],[-30,158]],3,D4);line([[30,-158],[30,158]],3,D4);for(const k of[-8,6,20])line([[-95,k],[95,k]],6,black?K:D4);if(black)line([[-34,-20],[34,34]],8,K),line([[34,-20],[-34,34]],8,K);else{g.strokeStyle=D3;g.lineWidth=8;for(const q of[-1,1]){g.beginPath();g.ellipse(q*32,6,30,17,q*.4,0,7);g.stroke()}}txt(ch,0,-94,ch.length>1?44:84,K,'Yusei')})}
function heart(x,y,s,f=W){at(x,y,0,s,()=>{g.beginPath();g.moveTo(0,34);g.bezierCurveTo(-70,-14,-36,-62,0,-24);g.bezierCurveTo(36,-62,70,-14,0,34);g.fillStyle=f;g.fill()})}
function bubble(x,y,w,h,tx,ty){poly([[tx,ty],[x-50,y+h/2-20],[x+50,y+h/2-20]],W);rr(x-w/2,y-h/2,w,h,50,W)}
function altar(x,y,s,o={}){at(x,y,0,s,()=>{poly([[-330,0],[330,0],[330,260],[-330,260]],D2,D4,8);poly([[-240,-120],[240,-120],[240,0],[-240,0]],D2,D4,8);
 for(const q of[-1,1])for(let i=0;i<5;i++){const X=q*(150+i*36),Y=-150-(i%2)*52-i*8;line([[X,Y],[X-q*10,-20]],6,D4);for(let k=0;k<6;k++)ell(X+Math.cos(k*1.05)*17,Y+S(k*1.05)*17,12,12,W);circ(X,Y,9,D4)}
 rr(-112,-420,224,280,8,K,W,12);circ(0,-290,72,W);poly([[-84,-146],[84,-146],[46,-214],[-46,-214]],D3);line([[-70,-300],[-70,-270]],16,D3);line([[70,-300],[70,-270]],16,D3);
 const a=o.look||0;for(const q of[-1,1]){if(a>.01){circ(q*24+6*a,-296,16,'#fff',K,5);circ(q*24+13*a,-290,6,K)}else ell(q*24,-296,7,10,K);line([[q*24-13,-326-a*12+q*0],[q*24+13,-326-a*12]],6,K)}g.strokeStyle=K;g.lineWidth=6;g.beginPath();if(a>.5)g.ellipse(4,-252,9,12,0,0,7);else g.arc(0,-268,20,.3,PI-.3);g.stroke();
 poly([[-124,-440],[-60,-440],[-124,-370]],K);poly([[124,-440],[60,-440],[124,-370]],K);
 rr(-44,20,88,50,10,D4);for(const q of[-1,0,1]){line([[q*16,20],[q*16,-50]],5,W);const X=q*16;g.globalAlpha=.35;g.strokeStyle=W;g.lineWidth=5;g.beginPath();g.moveTo(X,-56);g.bezierCurveTo(X-24+S(T+q)*12,-90,X+24,-120,X+S(T*.8+q)*18,-165);g.stroke();g.globalAlpha=1}})}
// ---- shared pieces for the country series
function fit(s,x,y,z,w,col=W){g.font=z+'px Dela';txt(s,x,y,Math.min(z,z*w/g.measureText(s).width),col)}
function desk(y=1330){poly([[-300,y],[1400,y],[1400,2300],[-300,2300]],D3);line([[-300,y],[1400,y]],12)}   // hides legs, keeps captions readable on close-ups
function say(x,y,w,h,tx,ty,s,z=76,k=1,sub){if(k>0)at(x,y,0,k,()=>{bubble(0,0,w,h,tx-x,ty-y);fit(s,0,sub?-h*.14:4,z,w-90,K);if(sub)txt(sub,0,h*.25,z*.55,D3)})}
function strike(x,y,w,k,h=60){if(k>0){const a=[x-w/2,y+h],b=[x-w/2+w*k,y+h-2*h*k];line([a,b],56,K);line([a,b],32)}}
function room(o={}){bg();glow(540,620,850,.15);const w=o.win??250;rr(w-170,470,340,430,16,D1,D3,10);line([[w,470],[w,900]],8,D3);line([[w-170,680],[w+170,680]],8,D3);floor(1210,D1,D4);
 for(const x of[300,800]){line([[x,-200],[x,o.lampY||430]],6,D3);poly([[x-20,o.lampY||430],[x+20,o.lampY||430],[x+70,(o.lampY||430)+60],[x-70,(o.lampY||430)+60]],D2,D4,7)}}
function table(x,y,w,h=230){line([[x-w*.38,y],[x-w*.38,y+h]],16);line([[x+w*.38,y],[x+w*.38,y+h]],16);poly([[x-w/2+34,y-34],[x+w/2-34,y-34],[x+w/2,y+20],[x-w/2,y+20]],D3,W,9)}
function plate(x,y,s){at(x,y,0,s,()=>{ell(0,0,120,30,W,K,6);ell(0,-4,78,17,D4);line([[-160,-20],[-160,22]],8);line([[160,-20],[160,22]],8)})}
// end card: signpost + FOLLOW pill. done = countries already covered, last arm is always "NEXT ?"
// next = country the next episode really covers (mm/NEXT.json): draws the channel line and a green "NEXT: X" arm
function follow(u,p,done,next){if(next)return followNext(u,p,done,next);cam(p,1,1.05,()=>{bg();glow(540,760,850,.18);floor(1230,D1,D4);
 line([[760,1230],[760,560]],30);const A=[...done,'NEXT ?'];A.forEach((s,i)=>{const k=E(i*.12,.25+i*.12,u),y=640+i*135,n=i==A.length-1;at(760,y,(i%2?1:-1)*.03,k,()=>{poly([[-185,-50],[150,-50],[205,0],[150,50],[-185,50]],n?W:D2,n?K:W,8);txt(s,-14,2,s.length>7?42:50,n?K:W)})});
 man(mix(-120,310,E(0,.8,u)),1245,1.35,{out:'tourist',...(u<.8?{walk:u*9}:{}),eyes:u>.8?'happy':'dot',mouth:'grin',look:.6,aR:u>.8?[165,20]:[90,90],bR:-1});
 const z=E(.05,.3,u)*(1+.03*S(u*6));at(540,370,0,z,()=>{rr(-300,-85,600,170,85,W,K,8);txt('FOLLOW',0,6,104,K)})})}
function followNext(u,p,done,next){cam(p,1,1.03,()=>{bg();glow(540,760,850,.18);floor(1230,D1,D4);
 line([[760,1230],[760,620]],30);done.slice(-2).forEach((s,i)=>{const k=E(i*.1,.2+i*.1,u);at(760,700+i*125,(i%2?1:-1)*.03,k,()=>{poly([[-185,-48],[150,-48],[205,0],[150,48],[-185,48]],D2,W,8);fit(s,-14,2,48,300)})});
 man(mix(-120,270,E(0,.7,u)),1245,1.12,{out:'tourist',...(u<.7?{walk:u*9}:{}),eyes:u>.7?'happy':'dot',mouth:'grin',look:.6,aR:u>.7?[165,20]:[90,90],bR:-1});
 const n=E(.25,.5,u)*(1+.03*S(u*6));at(700,985,0,n,()=>{poly([[-290,-85],[250,-85],[330,0],[250,85],[-290,85]],G,K,10);txt('NEXT',-20,-46,46,K);fit(next,-20,26,86,480,K)});
 at(540,265,0,E(0,.25,u),()=>{rr(-300,-80,600,160,80,W,K,8);txt('FOLLOW',0,6,100,K)});
 ['ONE COUNTRY.','ONE MONEY RULE.','EVERY DAY.'].forEach((s,i)=>at(540,410+i*74,0,E(.05+i*.1,.25+i*.1,u),()=>txt(s,0,0,58,i==2?G:W,'Dela','center',16)))})}
// white X on the mistake in the first shot (k = 0..1)
function wrong(x,y,r,k=1){if(k>0)at(x,y,0,k,()=>{for(const[w,c]of[[r*.62,K],[r*.34,W]])for(const q of[-1,1])line([[-r*.7,-r*.7*q],[r*.7,r*.7*q]],w,c)})}
// opening title; COUNTRY (optional, set by the episode) goes on a big green plate under TITLE
function title(){const C=typeof COUNTRY=='string'&&COUNTRY;g.font='100px Dela';TITLE.forEach((s,i)=>{g.font='100px Dela';const z=Math.min(102,100*990/g.measureText(s).width);txt(s,540,(C?225:255)+i*123,z,i&&!C?G:W,'Dela','center',30)});
 if(C){g.font='150px Dela';const z=Math.min(150,150*880/g.measureText(C).width);g.font=z+'px Dela';const w=g.measureText(C).width+90,y=245+TITLE.length*123;rr(540-w/2,y-88,w,176,30,G,K,12);txt(C,540,y+8,z,K)}}
let T=0,TM,L,W0;
const cam=(p,z0,z1,f,x=540,y=900)=>{const z=mix(z0,z1,p*p*(3-2*p));g.save();g.translate(x,y);g.scale(z,z);g.translate(-x,-y);f();g.restore()};
let SH,CAP;
function setup(tm){TM=tm;L=tm.lines;SH=mk().map(a=>[typeof a[0]=='function'?null:a[0],a]);SH=SH.map(([x,a])=>[x??a[0](),a[1]]);
 CAP=[];for(const l of L){if(!l.i)continue;const ws=TM.words.filter(w=>w.line==l.i);let cur=[];const fl=()=>{if(cur.length)CAP.push({s:cur[0].s,e:cur[cur.length-1].e,w:cur});cur=[]};for(const w of ws){if((cur.map(q=>q.w).join(' ')+' '+w.w).length>17)fl();cur.push(w);if(/[.,:]$/.test(w.w)||cur.length==3)fl()}fl()}
 CAP.forEach((k,i)=>{k.end=i<CAP.length-1?Math.min(CAP[i+1].s,k.e+.35):k.e+.5});return{shots:SH.map(s=>+s[0].toFixed(2)),dur:tm.dur}}
function render(t){T=t;let i=SH.length-1;while(i&&t<SH[i][0])i--;const a=SH[i][0],b=i<SH.length-1?SH[i+1][0]:TM.dur;
 g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;SH[i][1](t-a,cl((t-a)/(b-a)));
 g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;
 if(t<L[1].s-.08)title();
 const k=CAP.find(q=>t>=q.s-.03&&t<q.end-.03);
 if(k){g.font='84px Dela';const tx=k.w.map(w=>w.w.replace(/[.,:]$/,'')),sp=26,wd=tx.map(q=>g.measureText(q).width),tot=wd.reduce((a,b)=>a+b)+sp*(tx.length-1),z=Math.min(1,960/tot)*mix(.94,1,E(k.s-.03,k.s+.09,t));at(540,1440,0,z,()=>{let x=-tot/2;tx.forEach((q,j)=>{txt(q,x,0,84,KEY.test(q)?G:W,'Dela','left',24);x+=wd[j]+sp})})}
 if(typeof over==='function')over(t)}
