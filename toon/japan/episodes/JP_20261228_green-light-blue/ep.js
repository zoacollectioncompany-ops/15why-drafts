const TITLE=['THIS GREEN LIGHT','IS BLUE'],KEY=/green|blue|light|ao|wait|walks|word|1973|bluest|walk|follow|stuck/i;
// the go lamp is the one object that is not orange: its blue-green is the story
const AO='#1fc9b4',AOD='#0c6f66',GRN='#3fcf5a',BLU='#3f7fe6';
// Japanese car signal: horizontal box, lamps left to right go / amber / red. on: 0 go, 2 red, -1 none; hue: optional go colour
function signal(x,y,s,on=0,hue=AO){at(x,y,0,s,()=>{line([[0,60],[0,900]],34,D3);rr(-250,-90,500,180,40,D1,W,10);
 [hue,'#7a5a20','#8a2020'].forEach((c,i)=>{const lx=-155+i*155,lit=i===on;if(lit){glow(lx,0,170,.35)}circ(lx,0,58,lit?(i==0?hue:i==1?'#ffc43a':'#ff4a3a'):D2,K,7);if(lit)circ(lx-16,-16,14,'rgba(255,255,255,.55)')})})}
function zebra(y=1260){floor(y,D1,D3);for(let i=-3;i<8;i++){const x=i*170;poly([[x,y+30],[x+90,y+30],[x+150,y+330],[x+30,y+330]],D3)}}
function street(o={}){bg();glow(540,600,900,.12);for(let i=0;i<6;i++){const x=-80+i*220,h=360+((i*137)%5)*70;rr(x,1260-h-200,190,h+200,6,D1,D2,6);for(let r=0;r<4;r++)for(let k=0;k<2;k++)rr(x+30+k*80,1260-h-160+r*90,50,46,4,(i+r+k)%3?D2:'#3a3f6e')}zebra(o.y||1260)}
function chip(x,y,w,col,label,k){if(k>0)at(x,y,0,k,()=>{rr(-w/2,-w/2,w,w,30,col,K,9);txt(label,0,w/2+70,64,W,'Dela','center',14)})}
function sheet(k,top,big,low){const q=E(0,.45,k);rr(540-330*q,560,660*q,620,10,W,K,8);for(const s of[-1,1])rr(540+s*330*q-26,520,52,700,20,D3,W,8);
 if(q>.95){fit(top,540,690,56,540,D3);fit(big,540,860,210,560,K);line([[330,1000],[750,1000]],8,D4);fit(low,540,1080,50,560,GD)}}
function mk(){const b=i=>L[i].s-.08,wd=(i,k)=>TM.words.filter(q=>q.line==i)[k].s-.06;
const lumi=o=>({hat:lumiHat,...o});
const walker=(x0,x1,y,s,u,o={})=>man(mix(x0,x1,u),y,s,{walk:u*14,look:x1>x0?.8:-.8,flip:x1<x0,eyes:'dot',mouth:'smile',...o});
return[
// 0 hook: the light, its name
[0,(u,p)=>cam(p,1.03,1,()=>{street();signal(650,600,1.2,0);man(250,1520,1.2,lumi({eyes:'happy',mouth:'grin',look:.6,lookY:-.8,aR:[150,-170],bR:1}))})],
[()=>wd(0,3),(u,p)=>cam(p,1,1.08,()=>{bg('#0b0c1c');glow(540,900,850,.22);signal(540,720,2.0,0);tag('GREEN',540,1020,E(0,.2,u),110,900,AO,K);tag('= BLUE',540,1230,E(.45,.65,u),110,900,W)})],
// 1 the friend's tip
[b(1),(u,p)=>cam(p,1,1.06,()=>{street();man(330,1480,1.3,lumi({eyes:'dot',mouth:'smile',look:.8}));man(760,1480,1.3,{hair:'short',eyes:'happy',mouth:'grin',flip:1,look:.8,aR:[120,-60],bR:1});say(700,560,600,210,760,960,'WAIT FOR BLUE',64,E(.15,.35,u))})],
[()=>wd(1,5),(u,p)=>cam(p,1,1.07,()=>{street();signal(760,620,.8,2);man(540,1880,2.3,lumi({nosh:1,eyes:'wide',mouth:'flat',look:.5,lookY:-1}));desk(1345);say(250,500,260,200,380,830,'?',140,E(.3,.5,u))})],
// 2 waiting while everyone walks
[b(2),(u,p)=>cam(p,1,1.04,()=>{street();signal(880,560,.62,0);walker(-120,1200,1420,1.05,u,{hair:'short'});walker(1250,-150,1470,1.1,(u+.2)%1,{hair:'bun'});man(240,1520,1.3,lumi({eyes:'dot',mouth:'flat',look:-.2,lookY:-.6}));tag('WAIT...',300,430,E(.1,.3,u),90,900,W)})],
[()=>wd(2,5),(u,p)=>cam(p,1,1.06,()=>{street();signal(880,560,.62,0);for(let i=0;i<3;i++)walker(-150+i*80,1250,1400+i*40,1,(u*1.1+i*.3)%1,{hair:['short','bun','old'][i]});
 man(240,1520,1.3,lumi({eyes:'closed',mouth:'flat',look:0,tilt:.15}));for(let i=0;i<3;i++){const k=(u*1.4+i/3)%1;txt('z',300+k*120,1020-k*220,50+k*30,D4)}})],
// 3 the light is green, the word is the problem
[b(3),(u,p)=>cam(p,1,1.07,()=>{bg('#0b0c1c');glow(540,900,850,.22);signal(540,820,1.8,0);tag('IT IS GREEN',540,1250,E(.15,.35,u),96,900,AO,K)})],
[()=>wd(3,6),(u,p)=>cam(p,1,1.06,()=>{bg();glow(540,900,850,.2);tag('"BLUE"',540,800,E(0,.2,u),190,900,W);const k=E(.4,.65,u);if(k>0)line([[230,800],[mix(230,850,k),800]],26,G);tag('THE WORD',540,1150,E(.5,.7,u),90)})],
// 4 one old word for two colours
[b(4),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,850,850,.22);chip(330,960,260,BLU,'BLUE',E(.1,.3,u));chip(750,960,260,GRN,'GREEN',E(.2,.4,u));
 const k=E(.45,.7,u);if(k>0){line([[200,mix(760,700,k)],[200,640],[880,640],[880,mix(760,700,k)]],18,G);tag('AO',540,520,k,130)}})],
[()=>wd(4,7),(u,p)=>cam(p,1.02,1.07,()=>{bg();glow(540,880,800,.22);at(540,860,0,E(0,.3,u),()=>{circ(0,0,250,D2,W,10);txt('青',0,10,280,W,'Yusei')});tag('BLUE + GREEN',540,1250,E(.35,.55,u),86)})],
// 5 the name stuck
[b(5),(u,p)=>cam(p,1,1.06,()=>{street();signal(540,700,1.1,0);man(270,1500,1.2,{hair:'old',eyes:'happy',mouth:'smile',look:.6,lookY:-.6,aR:[120,-140],bR:1});say(800,1050,300,190,690,1290,'AO!',90,E(.2,.4,u))})],
[()=>wd(5,8),(u,p)=>cam(p,1,1.07,()=>{bg('#0b0c1c');glow(540,900,850,.2);signal(540,760,1.5,0);tag('GO = "BLUE"',540,1200,E(.1,.3,u),104,900,W)})],
// 6 1973: the bluest green
[b(6),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,850,850,.2);sheet(u,'GOVERNMENT ORDER','1973','BLUEST GREEN POSSIBLE')})],
[()=>wd(6,7),(u,p)=>cam(p,1,1.06,()=>{bg('#0b0c1c');glow(540,850,850,.2);const k=E(.1,.6,u),hue=k<.5?GRN:AO;
 signal(540,720,1.5,0,k<1?`hsl(${mix(130,174,k)},70%,52%)`:AO);rr(190,1180,700,40,20,'#1a1d38',W,6);const gr=g.createLinearGradient(195,0,885,0);gr.addColorStop(0,GRN);gr.addColorStop(1,BLU);rr(195,1185,690,30,15,gr);
 circ(mix(330,610,k),1200,34,W,K,8);txt('GREEN',230,1290,44,D4);txt('BLUE',850,1290,44,D4)})],
// 7 almost agree
[b(7),(u,p)=>cam(p,1,1.06,()=>{bg();glow(540,880,850,.22);signal(540,700,1.2,0);tag('WORD: BLUE',540,1080,E(.1,.3,u),80,900,W);tag('LIGHT: BLUE-GREEN',540,1260,E(.35,.55,u),72,960,AO,K)})],
// 8 just walk
[b(8),(u,p)=>cam(p,1,1.04,()=>{street();signal(880,560,.62,0);man(mix(120,640,E(.1,1,u)),1470,1.25,lumi({walk:u*10,eyes:'happy',mouth:'grin',look:.8}));man(mix(-80,420,E(.1,1,u)),1500,1.25,{hair:'short',walk:u*10+1,eyes:'happy',mouth:'smile',look:.8});tag('JUST WALK',540,400,E(.3,.5,u),110)})],
// 9 follow
[b(9),(u,p)=>cam(p,1,1.05,()=>{street();const sg=(s,y,k,n)=>at(735,y,0,k,()=>{poly([[-215,-62],[175,-62],[240,0],[175,62],[-215,62]],n?W:D2,n?K:W,8);fit(s,-18,4,50,340,n?K:W)});
  line([[735,1260],[735,640]],30);sg('THE LIGHT ✓',720,E(0,.2,u));sg('NEXT ?',880,E(.15,.35,u),1);
  man(mix(-100,290,E(0,.7,u)),1420,1.3,lumi({...(u<.7?{walk:u*9}:{aR:[120,-20],bR:1}),eyes:u>.7?'happy':'dot',mouth:'grin',look:.6}));
  at(540,390,0,E(.05,.3,u)*(1+.03*S(u*6)),()=>{rr(-300,-85,600,170,85,G,K,8);txt('FOLLOW',0,6,104,K)})})],
]}
