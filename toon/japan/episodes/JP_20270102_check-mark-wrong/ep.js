const TITLE=['NEVER CHECK YOUR','ANSWERS LIKE THIS'],KEY=/check|answers|tick|wrong|quiz|correct|failed|paper|circle|ticks|mistakes|circles|petals|perfect|follow/i;
// marks drawn in the one accent colour; k = how much of the stroke is drawn
function tick(x,y,s,k=1,c=G){if(k<=0)return;at(x,y,0,s,()=>{const p=[[-40,0],[-10,32],[50,-40]],a=cl(k*2),b=cl(k*2-1);const q=[p[0],[mix(p[0][0],p[1][0],a),mix(p[0][1],p[1][1],a)]];if(b>0)q.push([mix(p[1][0],p[2][0],b),mix(p[1][1],p[2][1],b)]);line(q,20,K);line(q,12,c)})}
function ring(x,y,r,k=1,c=G,w=12){if(k<=0)return;g.strokeStyle=K;g.lineWidth=w+8;g.lineCap='round';g.beginPath();g.arc(x,y,r,-PI/2,-PI/2+k*2*PI);g.stroke();g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.arc(x,y,r,-PI/2,-PI/2+k*2*PI);g.stroke()}
function flower(x,y,r,k=1){ring(x,y,r,cl(k*2));const b=cl(k*2-1);if(b>0){g.strokeStyle=G;g.lineWidth=10;for(let i=0;i<Math.floor(b*8);i++){const a=i/8*2*PI;g.beginPath();g.arc(x+Math.cos(a)*(r+26),y+S(a)*(r+26),26,a-PI/2,a+PI/2);g.stroke()}}}
// quiz sheet: n answer rows, marks(i) draws the mark for row i at its right end
function sheet(x,y,s,n,marks){at(x,y,0,s,()=>{rr(-230,-300,460,600,16,W,K,8);txt('QUIZ',-150,-240,44,D3,'Dela','left');for(let i=0;i<n;i++){const ry=-150+i*110;txt((i+1)+'.',-180,ry,40,D3,'Dela','left');line([[-120,ry+16],[90,ry+16]],6,D4);if(marks)marks(i,150,ry)}})}
function pen(x,y,s){at(x,y,.5,s,()=>{rr(-14,-160,28,170,10,D3,K,5);poly([[-14,10],[14,10],[0,44]],G,K,4)})}
const pal=(x,y,s,o={})=>man(x,y,s,{...wear(1,o.flip,GRY),hair:'bun',...o});
function mk(){const b=i=>L[i].s-.08,wd=(i,k)=>TM.words.filter(q=>q.line==i)[k].s-.06;
const lumi=o=>({...LUMI(1),...o});
return[
// 0 the act: ticking every answer, mid-motion
[0,(u,p)=>cam(p,1.02,1.08,()=>{bg();glow(540,950,800,.22);sheet(540,1000,1.5,4,(i,mx,my)=>tick(mx,my,1,E(i*.22,i*.22+.2,u)));const i=Math.min(3,Math.floor(u/.22)),f=cl((u-i*.22)/.2);pen(540+1.5*(150+mix(-40,50,f)),1000+1.5*(-150+i*110)-20,1.3)})],
// 1 something goes wrong: the friend's face falls
[()=>wd(0,3),(u,p)=>cam(p,1,1.07,()=>{inn({nolamp:1});pal(680,1400,1.45,{eyes:u<.2?'happy':'wide',mouth:u<.2?'smile':'o',brow:u<.2?0:-1,look:-.6,lookY:.5,aL:[-150,-20],bL:-1});sheet(380,1050,.6,4,(i,mx,my)=>tick(mx,my,1,1))})],
// 2 cost
[b(1),(u,p)=>cam(p,1,1.07,()=>{bg('#0b0c1c');glow(540,900,850,.24);man(540,1880,2.3,lumi({nosh:1,eyes:'wide',mouth:'o',brow:-1,look:0}));desk(1345);tick(830,1200,1.6,1)})],
[()=>wd(1,4),(u,p)=>cam(p,1,1.06,()=>{bg('#0b0c1c');glow(540,850,850,.2);tick(540,820,5,1);tag('= WRONG?',540,1180,E(.15,.35,u),120,900,W)})],
// 3 you marked your friend's quiz
[b(2),(u,p)=>cam(p,1,1.05,()=>{inn({nolamp:1});lowtable(540,1360,700);man(260,1420,1.3,lumi({eyes:'happy',mouth:'grin',look:.8,aR:[160,-60],bR:1}));pal(830,1420,1.3,{flip:1,eyes:'happy',mouth:'smile',look:.8});sheet(mix(420,560,E(0,.5,u)),1020,.5,4,(i,mx,my)=>tick(mx,my,1,1))})],
[()=>wd(2,8),(u,p)=>cam(p,1,1.07,()=>{inn({nolamp:1});pal(560,1400,1.5,{eyes:'closed',mouth:'flat',brow:-1,look:0,tear:1,aL:[-120,-10],aR:[120,-10],bL:-1,bR:1});sheet(560,1120,.45,4,(i,mx,my)=>tick(mx,my,1,1));man(140,1460,1.1,lumi({eyes:'wide',mouth:'o',look:.8}))})],
// 4 look again
[b(3),(u,p)=>cam(p,1,1.08,()=>{bg();glow(540,950,800,.2);sheet(540,980,1.5,4,(i,mx,my)=>tick(mx,my,1,1));const k=E(.05,.35,u);if(k>0){g.globalAlpha=k;circ(720,840,200,null,W,16);line([[860,980],[970,1090]],36,W);g.globalAlpha=1}})],
// 5 the reveal (after 6 s): teachers mark right answers with a circle
[b(4),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,800,850,.2);rr(120,420,840,520,14,'#24402f',D4,14);ring(540,680,170,E(.5,.85,u),W,16);man(200,1430,1.3,{hair:'short',eyes:'dot',mouth:'smile',look:.8,aR:[160,-220],bR:1});tag('RIGHT',680,1120,E(.75,.95,u),100)})],
// 6 a check mark is often used for a wrong one
[b(5),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,850,850,.2);ring(300,780,110,1);tag('RIGHT',300,1020,1,70,900,W);tick(780,780,2.6,E(.05,.35,u));tag('WRONG',780,1020,E(.3,.5,u),70)})],
// 7 a page full of ticks
[b(6),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,950,800,.2);sheet(540,980,1.5,4,(i,mx,my)=>tick(mx,my,1,1));tag('= 4 MISTAKES?',540,380,E(.3,.5,u),96,900,W)})],
// 8 the fix: circles, petals for perfect
[b(7),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,950,800,.2);sheet(540,980,1.5,4,(i,mx,my)=>ring(mx,my,34,E(i*.12,i*.12+.12,u),G,10));flower(540,380,95,E(.55,.95,u));})],
// 9 follow
[b(8),(u,p)=>cam(p,1,1.05,()=>{inn({nolamp:1});const sg=(s,y,k,n)=>at(735,y,0,k,()=>{poly([[-215,-62],[175,-62],[240,0],[175,62],[-215,62]],n?W:D2,n?K:W,8);fit(s,-18,4,50,340,n?K:W)});
  line([[735,1240],[735,640]],30);sg('THE TICK ✓',720,E(0,.2,u));sg('NEXT ?',880,E(.15,.35,u),1);
  man(mix(-100,290,E(0,.7,u)),1290,1.4,lumi({...(u<.7?{walk:u*9}:{aR:[120,-20],bR:1}),eyes:u>.7?'happy':'dot',mouth:'grin',look:.6}));
  at(540,390,0,E(.05,.3,u)*(1+.03*S(u*6)),()=>{rr(-300,-85,600,170,85,G,K,8);txt('FOLLOW',0,6,104,K)})})],
]}
