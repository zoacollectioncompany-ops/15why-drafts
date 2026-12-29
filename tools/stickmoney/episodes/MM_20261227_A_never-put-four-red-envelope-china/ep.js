const TITLE=['NEVER PUT THIS','IN CHINA'],KEY=/never|red|envelope|400|four|death|bad|luck|eight|lucky|800|888|blessing|follow|number|yuan/i;
CUR={s:'¥',n:'100'};
const TOUR={out:'tourist',flip:1,look:.4},HOST={out:'suit',hair:'short',look:.4};
function street(){bg();glow(540,620,850,.15);floor(1210,D1,D4);line([[-100,300],[1180,300]],5,D3);for(const x of[140,400,680,940])lantern(x,470+((x/260)%2?30:0),.9,'福')}
// envelope with n green bills peeking out of the top
function packet(x,y,s,n,r=0,o={}){at(x,y,r,s,()=>{for(let i=0;i<n;i++){const k=n>1?(i-(n-1)/2)/(n-1):0;bill(k*70*(o.spread??1),-150-(o.up??0)-Math.abs(k)*-10,230,k*.35+PI/2,{cur:o.cur})}env(0,0,1,'福')})}
function mk(){const b=i=>L[i].s-.08,wd=(i,k)=>TM.words.filter(q=>q.line==i)[k].s-.06;W0=wd;
return[
// 0 envelope already full of 4 notes, host reaching for it
[0,(u,p)=>cam(p,1.04,1,()=>{street();
  man(240,1250,1.2,{...HOST,mouth:'smile',eyes:'happy',aR:[150,40],aL:[-55,135]});
  man(860,1250,1.2,{...TOUR,eyes:'happy',mouth:'grin',aR:[160,30],aL:[-55,135]});
  packet(560,930+S(u*4)*6,1.15,4,-.06);at(560,720,0,1,()=>txt('×4',0,0,90,G,'Dela','center',18))})],
[()=>W0(0,3),(u,p)=>cam(p,1,1.06,()=>{bg();glow(540,880,850,.2);txt('4',540,900,560,G,'Dela','center',30);strike(540,840,520,E(.15,.45,u),220)})],
// 1 New Year visit
[b(1),(u,p)=>cam(p,1,1.04,()=>{street();at(540,250,0,1,()=>txt('NEW YEAR',0,0,110,W,'Dela','center',20));
  man(230,1250,1.25,{...HOST,mouth:'smile',eyes:'happy',aR:[100,90]});man(420,1250,.8,{out:'suit',hair:'short',look:.5,mouth:'grin',eyes:'happy'});
  man(mix(1180,820,E(0,.7,u)),1250,1.25,{...TOUR,walk:u<.7?u*9:null,mouth:'smile',aR:[110,60],top:e=>env(e[0]+20,e[1]-10,.5,'福',.2)})})],
[()=>W0(1,13),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,900,850,.2);const n=Math.min(4,Math.floor(E(0,.12,u)*4.99));
  packet(540,1080,1.5,n,0,{spread:1.2});txt('¥'+(n*100||0),540,420,150,G,'Dela','center',24)})],
// 2 the smile freezes
[b(2),(u,p)=>cam(p,1,1.06,()=>{street();const k=E(.35,.6,u);
  man(330,1250,1.35,{...HOST,eyes:k>.5?'wide':'happy',mouth:k>.5?'flat':'grin',brow:k>.5?-1:null,aR:[150,30],aL:[-30,150],top:e=>packet(e[0]+30,e[1]-60,.6,4,.1)});
  man(860,1250,1.3,{...TOUR,eyes:'happy',mouth:'grin',aR:[90,90]})})],
// 3 four sounds like death
[b(3),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,820,850,.18);say(540,580,700,400,540,880,'四',190,E(0,.2,u),'four');
  const k=E(W0(3,11)-b(3)-.15,W0(3,11)-b(3)+.15,u);if(k>0){txt('≈',540,950,150);at(540,1180,0,k,()=>{rr(-330,-150,660,300,40,D2,W,8);txt('死',0,-30,180,W);txt('death',0,100,70,W)})}})],
// 4 reads like bad luck
[b(4),(u,p)=>cam(p,1,1.06,()=>{bg();glow(540,1000,850,.2);man(560,1880,2.25,{out:'tourist',nosh:1,look:-.2,eyes:'wide',brow:-1,mouth:'sad',tear:u>.6});desk();
  at(540,520,0,E(.3,.55,u),()=>{rr(-330,-90,660,180,40,W,K,8);fit('BAD LUCK?',0,6,96,580,K)})})],
// 5 eight is lucky
[b(5),(u,p)=>cam(p,1,1.06,()=>{bg();glow(540,880,850,.2);txt('8',540,900,560,G,'Dela','center',30);for(let i=0;i<5;i++)spark(200+i*170,450+(i%2)*120,.8,T+i)})],
[()=>W0(5,7),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,900,850,.2);const k=E(W0(5,10)-W0(5,7)-.1,W0(5,10)-W0(5,7)+.2,u);
  packet(540,1100,1.45,8,0,{spread:2.2});txt(k>.5?'¥888':'¥800',540,420,170,G,'Dela','center',24)})],
// 6 blessing
[b(6),(u,p)=>cam(p,1,1.05,()=>{street();const k=E(.1,.5,u);
  man(300,1250,1.3,{...HOST,eyes:'happy',mouth:'grin',lean:.1*k,aR:[150,30],aL:[-30,150],top:e=>packet(e[0]+30,e[1]-60,.6,8,.1,{spread:2})});
  man(830,1250,.8,{out:'suit',hair:'short',look:-.3,eyes:'happy',mouth:'grin',nod:.1*S(u*6)});
  man(1000,1250,1.25,{...TOUR,eyes:'happy',mouth:'grin',aR:[160,20]});for(let i=0;i<3;i++)spark(250+i*260,620+(i%2)*80,.6*k,T+i)})],
[b(7),(u,p)=>follow(u,p,['POLAND','CHINA'])],
]}
