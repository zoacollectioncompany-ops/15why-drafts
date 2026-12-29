const TITLE=['NEVER STAND','CHOPSTICKS LIKE THIS'],KEY=/chopsticks|dead|drink|waiter|closer|bowl|standing|offering|funeral|altar|flat|rest|sleeve|dinner|follow/i;
// rice bowl; st: 'up' (k = how far the sticks have come down, 0..1), 'none'. Base of bowl at y.
function rice(x,y,s,st='up',k=1,steam=1){at(x,y,0,s,()=>{if(steam)for(let i=0;i<3;i++){const p=(T*.35+i/3)%1;g.globalAlpha=.35*S(p*PI);g.strokeStyle=W;g.lineWidth=8;g.beginPath();const X=-60+i*60;g.moveTo(X,-120-p*60);g.bezierCurveTo(X-22,-150-p*60,X+22,-170-p*60,X,-200-p*60);g.stroke();g.globalAlpha=1}
 g.fillStyle=W;g.beginPath();g.ellipse(0,-128,150,70,0,PI,0);g.fill();g.strokeStyle=K;g.lineWidth=6;g.stroke();
 if(st==='up'){const d=mix(-90,0,k);for(const q of[-22,22]){poly([[q-12,-480+d],[q+12,-480+d],[q+7,-120+d*.2],[q-7,-120+d*.2]],G,K,6)}}
 poly([[-180,-130],[180,-130],[130,-10],[60,0],[-60,0],[-130,-10]],D3,W,8);rr(-70,-8,140,22,8,D2,W,6);line([[-176,-130],[176,-130]],10,W)})}
function hand(x,y,s,r=0){at(x,y,r,s,()=>{line([[0,0],[220,40],[460,20]],34,W);circ(0,0,38,W,K,6)})}
function rest(x,y,s,sticks=1){at(x,y,0,s,()=>{if(sticks)for(const q of[-16,16])poly([[-300,q-10],[300,q-8],[300,q+8],[-300,q+10]],G,K,6);rr(-260,0,90,40,16,D4,K,6)})}
function sleeve(x,y,s,k){at(x,y,0,s,()=>{const w=mix(460,140,E(0,.6,k)),h=mix(70,46,k);rr(-w/2,-h/2,w,h,8,W,K,6);if(k>.5){line([[-w/2+20,0],[w/2-20,0]],5,D4)}})}
function mk(){const b=i=>L[i].s-.08,wd=(i,k)=>TM.words.filter(q=>q.line==i)[k].s-.06;
const seat=(o={})=>man(300,1420,1.3,{...LUMI(1),...o});
return[
// 0 the act, mid-motion
[0,(u,p)=>cam(p,1.02,1.08,()=>{bg();glow(540,1000,800,.22);desk(1330);const k=E(.05,.75,u);rice(540,1330,1.4,'up',k);hand(540,1330-1.4*mix(570,480,k),1.1)})],
// 1 something goes wrong: the waiter's face falls
[()=>wd(0,3),(u,p)=>cam(p,1,1.07,()=>{inn();man(700,1380,1.45,{out:'waiter',eyes:u<.25?'happy':'wide',mouth:u<.25?'smile':'o',brow:u<.25?0:-1,look:-.8,lookY:.6,aR:[110,-40],bR:1});lowtable(330,1330,460);rice(330,1300,.7,'up')})],
// 2 cost
[b(1),(u,p)=>cam(p,1,1.07,()=>{bg('#0b0c1c');glow(540,900,850,.24);man(400,1880,2.3,{...LUMI(1),nosh:1,eyes:'wide',mouth:'o',brow:-1,look:0,lookY:.6});desk(1345);rice(820,1345,.85,'up',1,0);tag('THE DEAD',540,420,E(.4,.6,u),110,900,W)})],
// 3 you just wanted a free hand
[b(2),(u,p)=>cam(p,1,1.05,()=>{inn();lowtable(560,1330,560);rice(470,1300,.7,'up');const a=E(.1,.5,u);rr(mix(640,560,a)-34,mix(1200,980,a),68,110,14,D4,W,6);seat({eyes:'happy',mouth:'grin',look:.6,aR:[mix(220,150,a),mix(-60,-280,a)],bR:1})})],
[()=>wd(2,9),(u,p)=>cam(p,1,1.06,()=>{inn();man(760,1380,1.4,{out:'waiter',flip:1,eyes:'closed',mouth:'flat',look:.9,aR:[60,120],aL:[-60,120]});lowtable(330,1330,460);rice(330,1300,.7,'up');man(160,1470,1.1,{...LUMI(1),eyes:'dot',mouth:'flat',look:.8})})],
// 4 look closer
[b(3),(u,p)=>cam(p,1,1.1,()=>{bg();glow(540,1000,800,.2);desk(1330);rice(540,1330,1.4,'up');const k=E(.1,.4,u);if(k>0){g.globalAlpha=k;circ(540,840,300,null,W,16);line([[750,1050],[900,1200]],40,W);g.globalAlpha=1}})],
// 5 the reveal (after 6 s)
[b(4),(u,p)=>cam(p,1,1.06,()=>{bg('#0b0c1c');glow(540,950,800,.22);desk(1330);rice(540,1330,1.4,'up');tag('STRAIGHT UP',540,380,E(.2,.4,u),100,900,W)})],
[()=>wd(4,11),(u,p)=>cam(p,1,1.05,()=>{bg('#0b0c1c');glow(540,900,850,.2);desk(1330);rice(540,1330,1.4,'up',1,0);for(let i=0;i<2;i++){const q=(u*.8+i*.5)%1;g.globalAlpha=.5*S(q*PI);line([[460+i*160,640-q*120],[440+i*160+S(q*7)*30,480-q*160]],8,D4);g.globalAlpha=1}tag('= OFFERING',540,330,E(.1,.3,u),100)})],
// 6 funeral altar, not a dinner table
[b(5),(u,p)=>cam(p,1.02,1.07,()=>{bg('#0b0c1c');glow(540,700,850,.2);floor(1230,D1,D3);altar(540,970,1.05,{});rice(540,975,.45,'up',1,0);tag('FUNERAL ALTAR',540,330,E(.1,.3,u),92,900,W)})],
[()=>wd(5,7),(u,p)=>cam(p,1,1.05,()=>{inn();lowtable(540,1300,620);rice(540,1270,.8,'up');const k=E(.1,.35,u);if(k>0){line([[540-180*k,1000-180*k],[540+180*k,1000+180*k]],30,G);line([[540+180*k,1000-180*k],[540-180*k,1000+180*k]],30,G)}tag('NOT DINNER',540,400,E(.2,.4,u),100)})],
// 7 the fix
[b(6),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,1000,800,.2);desk(1300);rice(290,1300,.9,'none',0,1);const k=E(.1,.6,u);rest(700,mix(920,1200,k),1.1,1);hand(1000,mix(910,1190,k),1.0);tag('FLAT ON THE REST',540,380,E(.05,.25,u),86)})],
[b(7),(u,p)=>cam(p,1,1.06,()=>{bg();glow(540,1000,800,.2);desk(1300);sleeve(540,1000,2.6,E(.2,.8,u));if(u>.8)rest(540,1060,.0001,0);tag('NO REST?',540,380,E(0,.2,u),96,900,W);tag('FOLD THE SLEEVE',540,560,E(.3,.5,u),86)})],
// 8 just dinner
[b(8),(u,p)=>cam(p,1,1.05,()=>{inn();lowtable(560,1330,560);rice(470,1300,.7,'none');rest(620,1230,.4);man(820,1380,1.4,{out:'waiter',flip:1,eyes:'happy',mouth:'smile',look:.8});seat({eyes:'happy',mouth:'grin',look:.6,nod:.05*S(u*6)});tag('JUST DINNER',540,400,E(.3,.5,u),100)})],
// 9 follow
[b(9),(u,p)=>cam(p,1,1.05,()=>{inn({nolamp:1});const sg=(s,y,k,n)=>at(735,y,0,k,()=>{poly([[-215,-62],[175,-62],[240,0],[175,62],[-215,62]],n?W:D2,n?K:W,8);fit(s,-18,4,50,340,n?K:W)});
  line([[735,1240],[735,640]],30);sg('CHOPSTICKS ✓',720,E(0,.2,u));sg('NEXT ?',880,E(.15,.35,u),1);
  man(mix(-100,290,E(0,.7,u)),1290,1.4,{...LUMI(1),...(u<.7?{walk:u*9}:{aR:[120,-20],bR:1}),eyes:u>.7?'happy':'dot',mouth:'grin',look:.6});
  at(540,390,0,E(.05,.3,u)*(1+.03*S(u*6)),()=>{rr(-300,-85,600,170,85,G,K,8);txt('FOLLOW',0,6,104,K)})})],
]}
