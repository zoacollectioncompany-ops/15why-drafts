const TITLE=['NEVER WHISTLE','AT NIGHT IN JAPAN'],KEY=/whistle|night|snakes?|street|staring|closer|thieves|signal|thief|neighbors|hum|inside|sleep|follow/i;
// night street of small houses; lit: window index -> 'face' | 'sleep' | 1
function night(o={}){bg('#0b0c1c');circ(880,330,70,'#f8f4ea');circ(905,315,62,'#0b0c1c');for(let i=0;i<12;i++)circ((i*263)%1080,120+(i*97)%420,4,D4);
 for(let i=0;i<4;i++){const x=-40+i*290,y=760;poly([[x,y],[x+135,y-110],[x+270,y]],D2,D3,8);rr(x+15,y,240,460,4,D1,D3,8);const w=o.lit?.[i];rr(x+70,y+90,130,120,8,w?'#ffcf8a':D2,D3,6);
  if(w==='face'){circ(x+135,y+170,34,W,K,5);circ(x+124,y+166,5,K);circ(x+146,y+166,5,K);line([[x+122,y+186],[x+148,y+186]],5,K)}
  if(w==='sleep'){g.fillStyle=D2;g.fillRect(x+70,y+90,130,120);txt('z',x+170,y+60-(T*40%30),44,D4)}}
 zebra0(o.y||1220)}
function zebra0(y){floor(y,D1,D3)}
function notes(x,y,u,k=1,s=1){for(let i=0;i<3;i++){const q=(u*1.6+i/3)%1;g.globalAlpha=k*S(q*PI);txt(i%2?'♪':'♫',x+q*170*s+S(q*6+i)*20,y-q*260*s,mix(60,90,q)*s,G,'Dela','center',10);g.globalAlpha=1}}
// snake: head at (x,y), body trails left; o.mask = bandit mask, o.sleep = coiled with closed eyes
function snake(x,y,s,o={}){at(x,y,0,s,()=>{const t=T*3;if(o.sleep){ell(-40,40,130,46,D3,K,6);ell(-40,10,90,34,D4,K,6);ell(0,-30,46,34,D4,K,6);line([[-14,-34],[2,-30]],5,K);line([[14,-34],[28,-30]],5,K);return}
 const pts=[];for(let i=0;i<=20;i++){const a=i/20;pts.push([-a*320,60+S(a*9-t)*26*(1-a*.3)+a*40])};line(pts,58,K);line(pts,44,D4);
 line([[0,60],[0,-10]],58,K);line([[0,60],[0,-10]],44,D4);ell(18,-34,56,40,D4,K,6);
 if(o.mask){rr(-26,-58,96,30,12,D1,K,4)}circ(30,-44,9,o.mask?W:K);circ(56,-44,9,o.mask?W:K);
 if(o.tongue)line([[70,-24],[96,-16],[108,-26]],5,'#e0574a')})}
const mask=R=>{rr(-R-4,-40,2*R+8,46,16,D1,K,6)};
const hood=R=>{g.save();g.beginPath();g.arc(0,0,R+3,PI*1.0,PI*2);g.lineTo(R+3,10);g.lineTo(-R-3,10);g.closePath();g.fillStyle=D1;g.fill();g.strokeStyle=K;g.lineWidth=7;g.stroke();g.restore();mask(R)};
function mk(){const b=i=>L[i].s-.08,wd=(i,k)=>TM.words.filter(q=>q.line==i)[k].s-.06;
const lumi=o=>({hat:lumiHat,...o});
return[
// 0 the act: Lumi whistling on a night street
[0,(u,p)=>cam(p,1.03,1.07,()=>{night();man(540,1420,1.5,lumi({walk:u*6,eyes:'happy',mouth:'o',look:.5}));notes(690,740,u)})],
// 1 something goes wrong: a snake rises behind
[()=>wd(0,2),(u,p)=>cam(p,1,1.06,()=>{night({lit:[0,0,1,0]});man(470,1420,1.45,lumi({walk:u*5,eyes:'happy',mouth:'o',look:.5}));notes(610,750,u);snake(mix(40,230,E(0,.6,u)),1330,1.5,{tongue:u>.5})})],
// 2 cost
[b(1),(u,p)=>cam(p,1,1.07,()=>{bg('#0b0c1c');glow(540,900,850,.22);man(400,1880,2.3,lumi({nosh:1,eyes:'wide',mouth:'o',brow:-1,look:.9}));desk(1345);snake(800,1180,1.3,{tongue:1});tag('SNAKES?',540,420,E(.35,.55,u),120,900,W)})],
// 3 the street stares
[b(2),(u,p)=>cam(p,1,1.05,()=>{night({lit:u>.3?['face',0,'face',0]:[0,0,0,0]});man(540,1450,1.3,lumi({eyes:'dot',mouth:'o',look:0}));notes(680,820,u,1-E(.2,.5,u))})],
[()=>wd(2,6),(u,p)=>cam(p,1.02,1.08,()=>{night({lit:['face','face','face','face']});man(540,1450,1.3,lumi({eyes:'wide',mouth:'flat',brow:-1,look:0}));tag('STARING',540,420,E(.2,.4,u),100,900,W)})],
// 4 look closer at the snake
[b(3),(u,p)=>cam(p,1,1.1,()=>{bg();glow(540,950,800,.2);desk(1330);snake(600,980,2.0,{mask:u>.55});const k=E(.05,.35,u);if(k>0){g.globalAlpha=k;circ(640,880,280,null,W,16);line([[840,1080],[980,1220]],40,W);g.globalAlpha=1}})],
// 5 the reveal (after 6 s): old Japan, thieves whistling
[b(4),(u,p)=>cam(p,1,1.05,()=>{night();lantern(130,250,.8,'夜');man(260,1420,1.25,{hat:hood,eyes:'dot',mouth:'o',look:.8});man(820,1420,1.25,{hat:hood,flip:1,eyes:'dot',mouth:'flat',look:.8});notes(320,860,u,1,.8);tag('OLD JAPAN',540,400,E(.1,.3,u),96,900,W)})],
[()=>wd(4,9),(u,p)=>cam(p,1,1.06,()=>{bg('#0b0c1c');glow(540,900,850,.2);man(540,1450,1.5,{hat:hood,eyes:'dot',mouth:'o',look:.3,aR:[90,40],bR:1,hold:sh=>{}});rr(700,1150,150,180,50,D3,W,8);line([[730,1160],[820,1160]],10,W);notes(620,820,u);tag('THIEVES',540,380,E(.1,.3,u),120)})],
// 6 snake = thief
[b(5),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,900,850,.22);snake(330,1050,1.2,{});man(780,1300,1.05,{hat:hood,eyes:'dot',mouth:'flat',look:-.5});txt('=',540,1000,160,G,'Dela','center',14);tag('SNAKE = THIEF',540,420,E(.3,.5,u),96,900,W)})],
// 7 today: don't bother the neighbors
[b(6),(u,p)=>cam(p,1,1.05,()=>{night({lit:['sleep',0,'sleep',0]});man(540,1450,1.3,lumi({eyes:'dot',mouth:'flat',look:0}));tag('NEIGHBORS ASLEEP',540,420,E(.2,.4,u),86)})],
// 8 the fix
[b(7),(u,p)=>cam(p,1,1.05,()=>{inn({nolamp:1});man(330,1380,1.35,{...LUMI(1),eyes:'happy',mouth:'smile',look:.5});notes(440,760,u,.8,.7);snake(800,1330,1.1,{sleep:1});txt('z',870,1170-(u*80%60),56,D4);tag('HUM INSIDE',540,400,E(.2,.4,u),104)})],
// 9 follow
[b(8),(u,p)=>cam(p,1,1.05,()=>{night();const sg=(s,y,k,n)=>at(735,y,0,k,()=>{poly([[-215,-62],[175,-62],[240,0],[175,62],[-215,62]],n?W:D2,n?K:W,8);fit(s,-18,4,50,340,n?K:W)});
  line([[735,1220],[735,640]],30);sg('NIGHT WHISTLE ✓',720,E(0,.2,u));sg('NEXT ?',880,E(.15,.35,u),1);
  man(mix(-100,290,E(0,.7,u)),1400,1.3,lumi({...(u<.7?{walk:u*9}:{aR:[120,-20],bR:1}),eyes:u>.7?'happy':'dot',mouth:'grin',look:.6}));
  at(540,390,0,E(.05,.3,u)*(1+.03*S(u*6)),()=>{rr(-300,-85,600,170,85,G,K,8);txt('FOLLOW',0,6,104,K)})})],
]}
