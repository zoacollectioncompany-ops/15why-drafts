const TITLE=['NEVER CUT YOUR NAILS','AT NIGHT IN JAPAN'],KEY=/nails|night|shortens|life|host|horrified|words|yozume|shortened|parents|knives|dark|daylight|relax|follow/i;
// nail clippers, closed by k (0 open, 1 shut); orange is the topic object
function clip(x,y,s,k=1,r=0){at(x,y,r,s,()=>{rr(-150,-18,240,36,14,G,K,6);at(-130,-20,-.25*(1-k),1,()=>{rr(0,-34,230,30,12,G,K,6)});circ(70,-10,16,GD,K,4);rr(70,-70,120,22,10,GD,K,5)})}
function finger(x,y,s){at(x,y,0,s,()=>{rr(0,-34,260,68,34,W,K,6);rr(200,-26,48,52,14,D4,K,4)})}
function windowNight(x,y,w,h,day){rr(x,y,w,h,10,day?'#7fb6e8':'#0b0c1c',D3,12);if(day){circ(x+w*.7,y+h*.35,50,'#ffd36a')}else{circ(x+w*.68,y+h*.35,42,W);circ(x+w*.68+18,y+h*.35-10,38,'#0b0c1c')}line([[x+w/2,y],[x+w/2,y+h]],8,D3)}
function room(day){bg(day?'#2b2f55':undefined);glow(540,700,900,day?.2:.12);windowNight(690,420,300,300,day);tatami(1210)}
function card(x,y,top,big,k,col=W){if(k>0)at(x,y,0,k,()=>{rr(-220,-170,440,340,26,col,K,8);fit(top,0,-100,46,380,D3);txt(big,0,30,150,K,'Yusei')})}
const host=(x,y,s,o={})=>man(x,y,s,{...wear(1,o.flip,GRY),hair:'old',...o});
function mk(){const b=i=>L[i].s-.08,wd=(i,k)=>TM.words.filter(q=>q.line==i)[k].s-.06;
const lumi=o=>({...LUMI(1),...o});
return[
// 0 the act: clip, at night
[0,(u,p)=>cam(p,1.02,1.08,()=>{bg('#0b0c1c');glow(540,950,800,.2);windowNight(640,430,300,260);finger(160,1020,1.5);const k=(u*3)%1<.5?0:1;clip(700,1060,1.6,k,-.15);if(u>.35){const q=E(.35,.7,u);rr(560+q*120,1000-q*160,34,14,7,D4,K,3)}})],
// 1 something goes wrong: the host's face falls
[()=>wd(0,3),(u,p)=>cam(p,1,1.07,()=>{room();rr(120,430,300,780,8,D1,D3,10);host(270,1300,1.35,{eyes:u<.2?'dot':'wide',mouth:u<.2?'smile':'o',brow:u<.2?0:-1,look:.8,lookY:.4,aL:[-60,-160],aR:[60,-160],bL:-1,bR:1});man(700,1440,1.2,lumi({eyes:'happy',mouth:'smile',look:.6,lookY:1,aR:[30,60]}));clip(760,1270,.5)})],
// 2 cost
[b(1),(u,p)=>cam(p,1,1.07,()=>{bg('#0b0c1c');glow(540,900,850,.24);man(540,1880,2.3,lumi({nosh:1,eyes:'wide',mouth:'o',brow:-1,look:0}));desk(1345);clip(800,1270,.7)})],
[()=>wd(1,3),(u,p)=>cam(p,1,1.05,()=>{bg('#0b0c1c');glow(540,900,850,.2);tag('LIFE',540,560,1,90,900,W);const w=mix(760,330,E(.05,.7,u));rr(160,760,760,90,45,D2,W,8);rr(170,770,w-20,70,35,G);tag('SHORTER?',540,1100,E(.4,.6,u),110)})],
// 3 you were just tidying up
[b(2),(u,p)=>cam(p,1,1.05,()=>{room();man(540,1440,1.35,lumi({eyes:'happy',mouth:'smile',look:.3,lookY:1,aR:[mix(40,60,(u*4)%1),60],aL:[-40,60]}));clip(600,1270,.55,(u*4)%1<.5?0:1);rr(160,300,180,70,14,D2,W,6);txt('11 PM',250,338,44,W)})],
[()=>wd(2,7),(u,p)=>cam(p,1.02,1.08,()=>{room();rr(120,430,300,780,8,D1,D3,10);host(270,1300,1.35,{eyes:'wide',mouth:'o',brow:-1,look:.8,lookY:.4,aL:[-40,-220],aR:[40,-220],bL:-1,bR:1});man(700,1440,1.2,lumi({eyes:'wide',mouth:'flat',look:-.7}));tag('HORRIFIED',540,380,E(.2,.4,u),96,900,W)})],
// 4 listen to the words
[b(3),(u,p)=>cam(p,1,1.08,()=>{bg();glow(540,900,850,.22);ell(470,900,120,170,W,K,8);ell(490,900,55,95,D4);for(let i=0;i<3;i++){const q=(u*1.3+i/3)%1;g.globalAlpha=S(q*PI);g.strokeStyle=G;g.lineWidth=14;g.beginPath();g.arc(470,900,220+q*260,-.6,.6);g.stroke();g.globalAlpha=1}})],
// 5 the reveal (after 6 s): one sound, two meanings
[b(4),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,900,850,.2);card(540,720,'NIGHT NAILS','夜爪',E(.1,.3,u));card(540,1130,'SHORTENED LIFE','世詰め',E(.45,.65,u))})],
[()=>wd(4,14),(u,p)=>cam(p,1,1.06,()=>{bg();glow(540,900,850,.2);card(290,800,'NIGHT NAILS','夜爪',1);card(790,800,'SHORT LIFE','世詰め',1);at(540,800,0,.5,()=>{});tag('BOTH = YOZUME',540,1150,E(.05,.25,u),100)})],
// 6 the saying
[b(5),(u,p)=>cam(p,1,1.05,()=>{room();host(300,1380,1.2,{eyes:'happy',mouth:'smile',look:.5});host(560,1380,1.2,{hair:'bun',eyes:'happy',mouth:'smile',look:-.2});rr(760,900,200,380,30,null,D4,8);txt('?',860,1100,150,D4);tag('THE SAYING',540,380,E(.1,.3,u),100,900,W)})],
// 7 the likely real reason
[b(6),(u,p)=>cam(p,1,1.05,()=>{bg('#07081a');const fl=.18+.04*S(T*9);glow(720,1000,420,fl);rr(700,1060,40,120,8,W,K,5);ell(720,1030,14,26,G);tatami(1210);man(420,1440,1.3,{hair:'short',eyes:'dot',mouth:'flat',look:.6,lookY:1});tag('LONG AGO',540,380,E(.1,.3,u),96,900,W)})],
[()=>wd(6,9),(u,p)=>cam(p,1,1.07,()=>{bg('#07081a');glow(560,950,500,.14);finger(120,1020,1.5);at(700,960,-.2,1.4,()=>{poly([[-10,-16],[200,-6],[230,10],[-10,14]],D4,K,6);rr(-150,-20,150,40,12,D1,K,6)});tag('KNIVES + DARK',540,380,E(.1,.3,u),96)})],
// 8 the fix
[b(7),(u,p)=>cam(p,1,1.05,()=>{room(1);host(230,1380,1.2,{eyes:'happy',mouth:'grin',look:.8,aR:[120,-100],bR:1});man(700,1440,1.2,lumi({eyes:'happy',mouth:'grin',look:.3,lookY:1,aR:[40,60]}));clip(760,1270,.5,(u*4)%1<.5?0:1);tag('IN DAYLIGHT',540,380,E(.2,.4,u),100)})],
// 9 follow
[b(8),(u,p)=>cam(p,1,1.05,()=>{inn({nolamp:1});const sg=(s,y,k,n)=>at(735,y,0,k,()=>{poly([[-215,-62],[175,-62],[240,0],[175,62],[-215,62]],n?W:D2,n?K:W,8);fit(s,-18,4,50,340,n?K:W)});
  line([[735,1240],[735,640]],30);sg('NIGHT NAILS ✓',720,E(0,.2,u));sg('NEXT ?',880,E(.15,.35,u),1);
  man(mix(-100,290,E(0,.7,u)),1290,1.4,lumi({...(u<.7?{walk:u*9}:{aR:[120,-20],bR:1}),eyes:u>.7?'happy':'dot',mouth:'grin',look:.6}));
  at(540,390,0,E(.05,.3,u)*(1+.03*S(u*6)),()=>{rr(-300,-85,600,170,85,G,K,8);txt('FOLLOW',0,6,104,K)})})],
]}
