const TITLE=['THIS ROBE SAYS',"YOU'RE DEAD"],KEY=/robe|dead|stares|side|top|funeral|alive|1,300|right|left|follow|free/i;
function diner(x,y,s,o={}){man(x,y,s,{...wear(1,o.flip,GRY),nosh:1,...o})}
function mk(){const b=i=>L[i].s-.08,wd=(i,k)=>TM.words.filter(q=>q.line==i)[k].s-.06;
const big=(dir,o)=>{man(540,1600,2.1,{...LUMI(dir),nosh:1,aL:[-50,120],aR:[50,120],...o});desk(1345)};
return[
// 0 the robe, worn wrong
[0,(u,p)=>cam(p,1.03,1,()=>{inn({nolamp:1});glow(540,900,700,.2);man(540,1365,1.6,{...LUMI(-1),eyes:'happy',mouth:'grin',look:.1,aL:[-60,80],aR:[60,80]})})],
[()=>wd(0,4),(u,p)=>cam(p,1,1.07,()=>{bg('#0b0c1c');glow(540,900,850,.28);const f=S(u*3)*14;
  for(let i=0;i<5;i++){const a=u*1.2+i*1.26;circ(540+Math.cos(a)*390,930+S(a)*120+f,13,W)}
  man(540,1370+f,1.6,{...LUMI(-1),hat:ghostHat,eyes:'wide',mouth:'o',brow:-1,look:0,aL:[-120,-60],aR:[120,-60],bL:-1,bR:1})})],
// 1 free robe
[b(1),(u,p)=>cam(p,1,1.06,()=>{inn();man(270,1270,1.35,{hat:lumiHat,eyes:'wide',mouth:'smile',look:.7,lookY:.6,aR:[130,40]});
  lowtable(740,1190,460);folded(740,1162,E(0,.25,u));0})],
[()=>wd(1,5),(u,p)=>cam(p,1,1.08,()=>{bg();glow(540,900,850,.24);desk(1180);folded(540,1190,2.1);tag('FREE',540,600,E(.1,.3,u),170,900,W)})],
[()=>wd(1,9),(u,p)=>cam(p,1,1.06,()=>{inn({nolamp:1});rr(200,360,680,985,30,D2,W,14);glow(540,900,480,.18);man(540,1305,1.5,{...LUMI(-1),eyes:'happy',mouth:'grin',look:0,nod:.06*S(u*5),aL:[-40,70],aR:[110,-60],bR:1});spark(270,560,1,u);spark(800,700,.8,u+1)})],
[()=>wd(1,13),(u,p)=>cam(p,1,1.03,()=>{inn();man(mix(180,760,p),1290,1.45,{...LUMI(-1),walk:u*8,eyes:'happy',mouth:'smile',look:.8})})],
// 2 stares
[b(2),(u,p)=>cam(p,1,1.08,()=>{inn();const e={eyes:'wide',mouth:'flat',brow:-1};
  man(540,1230,1.4,{...LUMI(-1),eyes:u>.45?'wide':'happy',mouth:u>.45?'o':'grin',look:0,aL:[-60,90],aR:[60,90]});
  diner(170,1420,1.3,{...e,hair:'short',look:1,lookY:-.4});diner(910,1420,1.3,{...e,flip:1,look:1,lookY:-.4,hair:'bun'});lowtable(200,1330,420);lowtable(880,1330,420);desk(1360)})],
// 3 which side is on top
[b(3),(u,p)=>cam(p,1,1.06,()=>{bg();glow(540,850,850,.2);man(540,1880,2.3,{...LUMI(-1),nosh:1,eyes:'dot',brow:-1,mouth:'flat',look:0,lookY:.8});desk();say(800,470,300,220,690,760,'?',150,E(.3,.5,u))})],
[()=>wd(3,6),(u,p)=>cam(p,1,1.07,()=>{bg();glow(540,1050,850,.2);big(-1,{eyes:'dot',lookY:1});
  tag('RIGHT',195,770,E(.25,.45,u),52);tag('LEFT',890,770,E(.5,.7,u),52,900,W);
  const k=E(.9,1.3,u);if(k>0){line([[505,925],[mix(505,640,k),mix(925,1230,k)]],22,W)}})],
// 4 funeral
[b(4),(u,p)=>cam(p,1.02,1.08,()=>{bg('#0b0c1c');glow(540,800,850,.2);man(540,1300,1.55,{...LUMI(-1),hat:ghostHat,eyes:'closed',mouth:'flat',look:0,nosh:1,aL:[-20,130],aR:[20,130]});tag('RIGHT ON TOP',540,350,E(.05,.25,u),86)})],
[()=>wd(4,7),(u,p)=>cam(p,1,1.06,()=>{bg('#0b0c1c');glow(540,700,850,.18);floor(1230,D1,D3);altar(690,970,1.05,{look:E(.8,1.1,u)});man(200,1290,1.3,{...LUMI(-1),eyes:'wide',mouth:'o',brow:-1,look:.7,aR:[mix(50,130,E(.6,.9,u)),mix(110,-20,E(.6,.9,u))]});tag('= FUNERAL',540,380,E(.35,.55,u),100,900,W)})],
// 5 everyone alive
[b(5),(u,p)=>cam(p,1,1.05,()=>{inn({nolamp:1});diner(210,1270,1.3,{eyes:'happy',mouth:'smile',hair:'short'});diner(870,1270,1.3,{eyes:'happy',mouth:'smile',hair:'bun'});diner(540,1290,1.45,{eyes:'happy',mouth:'grin',hair:'old',look:0});tag('LEFT ON TOP',540,400,E(.25,.45,u),92,900,W)})],
[()=>wd(5,6),(u,p)=>cam(p,1,1.06,()=>{bg();glow(540,850,850,.2);const k=E(0,.45,u);rr(540-330*k,560,660*k,620,10,W,K,8);for(const q of[-1,1])rr(540+q*330*k-26,520,52,700,20,D3,W,8);
  if(k>.95){txt('LAW OF',540,690,64,D3);txt('718',540,860,230,K);line([[330,1000],[750,1000]],8,D4);txt('LEFT OVER RIGHT',540,1080,50,GD)}})],
// 6 the fix
[b(6),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,1050,850,.2);const a=E(.15,.75,u);man(540,1600,2.1,{hat:lumiHat,slv:RB[0],nosh:1,eyes:'dot',look:-.3,lookY:1,aL:[mix(-80,60,a),130],aR:[70,120],body:(s,h)=>robe(s,h,1,RB,a,0,0)});desk(1345);tag('1  RIGHT IN',540,310,E(0,.2,u),86)})],
[()=>wd(6,5),(u,p)=>cam(p,1.02,1.07,()=>{bg();glow(540,1050,850,.2);const a=E(.15,.7,u);man(540,1600,2.1,{hat:lumiHat,slv:RB[0],nosh:1,eyes:a>.9?'happy':'dot',mouth:'smile',look:.3,lookY:a>.9?0:1,aL:[-50,130],aR:[mix(80,-60,a),mix(120,125,a)],body:(s,h)=>robe(s,h,1,RB,1,a,a>.95)});desk(1345);tag('2  LEFT OVER',540,310,E(0,.2,u),86,900,W)})],
// 7 alive
[b(7),(u,p)=>cam(p,1,1.06,()=>{inn();const j=Math.abs(S(u*5))*26;diner(190,1290-j*.6,1.25,{eyes:'happy',mouth:'grin',hair:'short',aL:[-120,-90],aR:[120,-90],bL:-1,bR:1});diner(890,1290-j*.6,1.25,{eyes:'happy',mouth:'grin',hair:'bun',aL:[-120,-90],aR:[120,-90],bL:-1,bR:1});
  man(540,1330-j,1.4,{...LUMI(1),eyes:'happy',mouth:'grin',look:0,aL:[-120,-90],aR:[120,-90],bL:-1,bR:1});tag('ALIVE',540,400,E(.75,.95,u),120)})],
// 8 follow
[b(8),(u,p)=>cam(p,1,1.05,()=>{inn({nolamp:1});const sg=(s,y,k,n)=>at(735,y,0,k,()=>{poly([[-215,-62],[175,-62],[240,0],[175,62],[-215,62]],n?W:D2,n?K:W,8);fit(s,-18,4,50,340,n?K:W)});
  line([[735,1240],[735,640]],30);sg('THE ROBE ✓',720,E(0,.2,u));sg('NEXT ?',880,E(.15,.35,u),1);
  man(mix(-100,290,E(0,.7,u)),1290,1.4,{...LUMI(1),...(u<.7?{walk:u*9}:{aR:[120,-20],bR:1}),eyes:u>.7?'happy':'dot',mouth:'grin',look:.6});
  at(540,390,0,E(.05,.3,u)*(1+.03*S(u*6)),()=>{rr(-300,-85,600,170,85,G,K,8);txt('FOLLOW',0,6,104,K)})})],
]}
