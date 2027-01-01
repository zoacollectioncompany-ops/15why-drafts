const TITLE=['NEVER SHARE','YOUR FOOD LIKE THIS'],KEY=/share|food|funeral|dumpling|quiet|closer|pairs|piece|cremation|bones|chopsticks?|plate|sharing|follow|dinner/i;
// a pair of chopsticks: tips at (x,y), pointing along angle a (radians, 0 = tips point right), length l
function pair(x,y,a,l=520,c=G,w=14){for(const q of[-1,1]){const ox=-S(a)*q*w*.9,oy=Math.cos(a)*q*w*.9,bx=x-Math.cos(a)*l+ox*2.2,by=y-S(a)*l+oy*2.2;line([[bx,by],[x+ox,y+oy]],w+10,K);line([[bx,by],[x+ox,y+oy]],w,c)}}
function arm(x,y,a,l=300){line([[x-Math.cos(a)*l,y-S(a)*l],[x,y]],34,W);circ(x,y,36,W,K,6)}
function dumpling(x,y,s){at(x,y,0,s,()=>{g.beginPath();g.moveTo(-60,10);g.quadraticCurveTo(0,-70,60,10);g.closePath();g.fillStyle=W;g.fill();g.strokeStyle=K;g.lineWidth=6;g.stroke();for(const q of[-24,0,24])line([[q,-18],[q+6,-34]],5,D4)})}
function urn(x,y,s){at(x,y,0,s,()=>{poly([[-80,-190],[80,-190],[100,-160],[90,0],[-90,0],[-100,-160]],W,K,8);rr(-95,-215,190,34,12,D4,K,6);line([[-70,-90],[70,-90]],6,D4)})}
function bone(x,y,s){at(x,y,0,s,()=>{rr(-26,-9,52,18,9,W,K,4)})}
function mk(){const b=i=>L[i].s-.08,wd=(i,k)=>TM.words.filter(q=>q.line==i)[k].s-.06;
const lumi=o=>({...LUMI(1),...o});
return[
// 0 the act, mid-motion: your chopsticks hand a dumpling to theirs
[0,(u,p)=>cam(p,1.02,1.08,()=>{bg();glow(540,950,800,.22);desk(1330);plate(540,1260,1.3);const k=E(0,.7,u),mx=mix(300,510,k),my=mix(1180,1000,k);
 pair(mx,my,.45,470);arm(mx-Math.cos(.45)*470,my-S(.45)*470,-2.2,0);pair(570,1000,PI-.45,470,'#d8a070');arm(570+Math.cos(.45)*470,1000-S(.45)*470,-1,0);dumpling(mx+30,my+2,2.6)})],
// 1 something goes wrong: the friend's face falls
[()=>wd(0,3),(u,p)=>cam(p,1,1.07,()=>{inn();man(720,1400,1.45,{...wear(1,1,GRY),hair:'bun',eyes:u<.2?'happy':'wide',mouth:u<.2?'smile':'o',brow:u<.2?0:-1,look:-.7,lookY:.3});lowtable(460,1360,640);pair(560,1120,PI-.4,360,'#d8a070',11);pair(500,1120,.4,360,G,11);dumpling(530,1124,.8)})],
// 2 cost
[b(1),(u,p)=>cam(p,1,1.07,()=>{bg('#0b0c1c');glow(540,900,850,.24);man(540,1880,2.3,lumi({nosh:1,eyes:'wide',mouth:'o',brow:-1,look:0,lookY:.3}));desk(1345);tag('FUNERAL?',540,420,E(.5,.8,u),120,900,W)})],
[()=>wd(1,4),(u,p)=>cam(p,1.04,1.1,()=>{bg('#0b0c1c');glow(540,900,850,.24);man(560,1960,2.6,lumi({nosh:1,eyes:'wide',mouth:'flat',brow:-1,look:-.3,lookY:.3,tilt:-.08}));desk(1345);tag('FUNERAL?',540,420,1,120,900,W)})],
// 3 you only offered a dumpling
[b(2),(u,p)=>cam(p,1,1.05,()=>{inn();lowtable(540,1360,700);man(250,1420,1.3,lumi({eyes:'happy',mouth:'grin',look:.8,aR:[170,-40],bR:1}));man(840,1420,1.3,{...wear(1,1,GRY),hair:'bun',eyes:'happy',mouth:'smile',look:-.8,aL:[-170,-40],bL:-1});
 const k=E(.1,.6,u);pair(mix(420,520,k),1170,.4,300,G,10);pair(mix(660,580,k),1170,PI-.4,300,'#d8a070',10);dumpling(mix(440,548,k),1176,.7)})],
[()=>wd(2,8),(u,p)=>cam(p,1,1.06,()=>{inn();const e={eyes:'dot',mouth:'flat'};man(200,1420,1.2,{...wear(1,0,GRY),hair:'short',...e,look:.6});man(880,1420,1.2,{...wear(1,1,GRY),hair:'old',...e,look:-.6});man(540,1440,1.3,lumi({eyes:'wide',mouth:'flat',look:0}));lowtable(540,1360,820);say(540,520,300,180,540,760,'. . .',90,E(.2,.4,u))})],
// 4 look closer
[b(3),(u,p)=>cam(p,1,1.08,()=>{bg();glow(540,900,800,.22);desk(1330);pair(510,900,.45,470);pair(570,900,PI-.45,470,'#d8a070');dumpling(540,902,2.6);
 const k=E(.05,.3,u);if(k>0){g.globalAlpha=k;circ(540,880,250,null,W,16);line([[720,1060],[860,1200]],40,W);g.globalAlpha=1}tag('2 PAIRS',260,420,E(.4,.6,u),80,900,W);tag('1 PIECE',820,420,E(.6,.8,u),80)})],
// 5 the reveal (after 6 s), told quietly
[b(4),(u,p)=>cam(p,1,1.04,()=>{bg('#0b0c1c');glow(540,800,850,.18);floor(1230,D1,D3);urn(540,1180,1.1);man(200,1420,1.2,{out:'mourn',hair:'short',eyes:'closed',mouth:'flat',look:.5});man(880,1420,1.2,{out:'mourn',flip:1,hair:'bun',eyes:'closed',mouth:'flat',look:.5});tag('AFTER A CREMATION',540,380,E(.3,.5,u),80,960,W)})],
[()=>wd(4,9),(u,p)=>cam(p,1,1.06,()=>{bg('#0b0c1c');glow(540,850,850,.18);urn(540,1330,1.0);const y=mix(900,1000,E(.1,.8,u));pair(515,y,.5,520,W,12);pair(565,y,PI-.5,520,W,12);bone(540,y+4,1.4);tag('IN PAIRS',540,380,E(.1,.3,u),100,900,W)})],
// 6 that moment, not dinner
[b(5),(u,p)=>cam(p,1,1.05,()=>{bg('#0b0c1c');glow(540,850,850,.18);urn(540,1200,1.2);tag('THAT MOMENT',540,400,E(.1,.3,u),96,900,W)})],
[()=>wd(5,8),(u,p)=>cam(p,1,1.05,()=>{inn();lowtable(540,1300,620);pair(510,1090,.4,330,G,11);pair(570,1090,PI-.4,330,'#d8a070',11);dumpling(540,1096,.8);const k=E(.1,.35,u);if(k>0){line([[540-180*k,1060-180*k],[540+180*k,1060+180*k]],30,G);line([[540+180*k,1060-180*k],[540-180*k,1060+180*k]],30,G)}tag('NOT DINNER',540,400,E(.2,.4,u),100)})],
// 7 the fix
[b(6),(u,p)=>cam(p,1,1.06,()=>{bg();glow(540,950,800,.22);desk(1330);plate(600,1100,1.6);const k=E(.1,.7,u),y=mix(760,1060,k);pair(580,y,1.0,480);dumpling(612,y+6,2.4);tag('ON THEIR PLATE',540,400,E(.05,.25,u),90)})],
// 8 just sharing
[b(7),(u,p)=>cam(p,1,1.05,()=>{inn();lowtable(540,1360,700);plate(700,1300,.6);dumpling(700,1296,.5);man(250,1420,1.3,lumi({eyes:'happy',mouth:'grin',look:.8}));man(840,1420,1.3,{...wear(1,1,GRY),hair:'bun',eyes:'happy',mouth:'grin',look:-.8,nod:.05*S(u*6)});tag('JUST SHARING',540,420,E(.3,.5,u),100)})],
// 9 follow
[b(8),(u,p)=>cam(p,1,1.05,()=>{inn({nolamp:1});const sg=(s,y,k,n)=>at(735,y,0,k,()=>{poly([[-215,-62],[175,-62],[240,0],[175,62],[-215,62]],n?W:D2,n?K:W,8);fit(s,-18,4,50,340,n?K:W)});
  line([[735,1240],[735,640]],30);sg('THE BITE ✓',720,E(0,.2,u));sg('NEXT ?',880,E(.15,.35,u),1);
  man(mix(-100,290,E(0,.7,u)),1290,1.4,lumi({...(u<.7?{walk:u*9}:{aR:[120,-20],bR:1}),eyes:u>.7?'happy':'dot',mouth:'grin',look:.6}));
  at(540,390,0,E(.05,.3,u)*(1+.03*S(u*6)),()=>{rr(-300,-85,600,170,85,G,K,8);txt('FOLLOW',0,6,104,K)})})],
]}
