const TITLE=['NEVER TAP THIS'],COUNTRY='AMERICA',KEY=/never|tap|tip|button|extra|notice|number|fifty|four|tax|food|twenty|ten|eighty|before|price|subtotal|custom|follow|country|rule|france/i;
CUR={s:'$',n:'10'};
const TOUR={out:'tourist',look:.5},CASH={out:'server',hair:'bun',flip:1,look:.3};
// payment tablet. o: top = text above the buttons, press 0..1 on 20%, hl = ring round the top number, cust = CUSTOM lit
function tab(x,y,s,o={}){at(x,y,o.r||0,s,()=>{rr(-330,-350,660,700,46,D2,W,14);rr(-296,-316,592,632,26,K,D3,6);
 txt(o.lab||'ADD A TIP?',0,-274,40,D4);if(o.top)fit(o.top,0,-174,92,480,o.tc||W);
 ['18%','20%','25%'].forEach((t,i)=>{const on=i==1,q=on?(o.press||0):0;at(-192+i*192,-10,0,1-.07*q,()=>{rr(-86,-90,172,180,24,on?(q>.5?GD:G):D3,on?W:D4,on?10:6);txt(t,0,o.amt?-24:4,62,on?K:W);if(o.amt)txt(o.amt[i],0,42,36,on?K:W)})});
 rr(-278,122,556,76,20,o.cust?G:D2,o.cust?W:D4,o.cust?9:6);txt('CUSTOM',0,163,44,o.cust?K:W);rr(-278,214,556,76,20,D2,D4,6);txt('NO TIP',0,255,44,W);
 if(o.hl>0){g.globalAlpha=o.hl;ell(0,-178,255,62,null,W,12);g.globalAlpha=1}})}
function finger(x,y,s=1){at(x,y,-.5,s,()=>{line([[0,0],[0,300]],84,K);line([[0,0],[0,300]],64,W);line([[0,250],[60,620]],150,K);line([[0,250],[60,620]],128,W);line([[-14,-10],[14,-10]],12,D4)})}
const low=f=>at(0,210,0,1,f);
// counter scene: guest left, cashier right, tablet between; k = the tap has landed
function shop(u,k){room({win:200});man(150,1030,1.25,{...TOUR,eyes:k>.5?'wide':'dot',mouth:k>.5?'flat':'smile',brow:k>.5?.4:null,aR:[150,10],aL:[-50,140]});
 man(945,1030,1.25,{...CASH,eyes:'happy',mouth:'smile',aR:[56,130],aL:[-50,130]})}
function open(u,z){const k=E(.5,.62,u);low(()=>{shop(u,k);rr(-60,1060,1300,1500,0,D2,W,8);tab(555,800,.72,{press:k});finger(mix(590,566,k),mix(880,800,k),.8);wrong(556,792,96,E(.66,.82,u))})}
function mk(){const b=i=>L[i].s-.08,wd=(i,k)=>TM.words.filter(q=>q.line==i)[k].s-.06;W0=wd;const w=(i,k)=>wd(i,k)-b(i);
return[
// 0 the finger is already on its way to 20%; X lands at ~0.7 s
[0,(u,p)=>cam(p,1.05,1,()=>open(u),540,1000)],
[.9,(u,p)=>cam(p,1.32,1.4,()=>open(u+.9),555,1010)],
// 1 money slips away, guest does not notice
[b(1),(u,p)=>cam(p,1,1.05,()=>{bg();glow(520,900,850,.2);const k=E(w(1,3),w(1,3)+.8,u);man(360,1820,2.3,{...TOUR,nosh:1,eyes:'happy',mouth:'smile',aL:[-80,130],aR:[90,110]});desk();
  bill(mix(560,930,k),mix(1120,640,k),300,mix(-.1,.35,k),{sh:1})})],
[()=>wd(1,5)-.1,(u,p)=>cam(p,1.02,1.1,()=>{bg();glow(540,820,850,.2);const e=E(0,.16,u);at(540,470,0,e,()=>fit('+ EXTRA',0,0,150,760,G));
  for(let i=0;i<3;i++){const k=E(.1+i*.12,.9+i*.12,u);bill(mix(300,760+i*60,k),mix(1000,720-i*40,k)+S(u*3+i)*10,300,mix(-.3,.25,k)+i*.06,{sh:1})}})],
// 2 the number above the button
[b(2),(u,p)=>{const k=E(w(2,3)-.2,w(2,3)+.3,u);cam(p,1,1.12,()=>{bg();glow(540,860,850,.2);tab(540,860,1.35,{top:'$ ? ?',hl:k})},540,640)}],
// 3 fifty meal, fifty-four on the screen
[b(3),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,820,850,.18);at(540,800,-.03,E(0,.25,u),()=>{rr(-330,-330,660,620,18,W,K,8);txt('DINNER',0,-240,72,D3);line([[-260,-170],[260,-170]],6,D4);[['BURGERS','$32'],['DRINKS','$18']].forEach((r,i)=>{txt(r[0],-260,-95+i*85,50,D3,'Dela','left');txt(r[1],260,-95+i*85,50,D3,'Dela','right')});line([[-260,60],[260,60]],6,D4);txt('$50',0,165,150,K)})})],
[()=>wd(3,5),(u,p)=>cam(p,1.02,1.1,()=>{bg();glow(540,860,850,.2);const k=E(w(3,7)-w(3,5)-.1,w(3,7)-w(3,5)+.15,u);tab(540,860,1.35,{top:k>0?'$54':'$ ? ?',tc:k>0?G:W,hl:k})},540,640)],
// 4 reveal: tax was added first
[b(4),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,820,850,.18);const k=E(w(4,6)-.1,w(4,6)+.15,u);at(540,560,0,1,()=>{rr(-400,-105,800,210,36,D2,W,8);txt('FOOD',-350,6,84,W,'Dela','left');txt('$50',350,6,96,W,'Dela','right')});
  if(k>0)at(540,810,0,k,()=>{rr(-400,-105,800,210,36,G,W,10);txt('+ TAX',-350,6,84,K,'Dela','left');txt('$4',350,6,96,K,'Dela','right')});
  const e=E(w(4,7),w(4,7)+.25,u);if(e>0)at(540,1100,0,e,()=>{line([[-400,-130],[400,-130]],10);txt('$54',0,0,170,W)})})],
// 5 tip on the food and on the tax
[b(5),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,820,850,.18);const a=E(w(5,2)-.1,w(5,2)+.15,u),c=E(w(5,7)-.1,w(5,7)+.15,u);txt('YOUR TIP ON...',540,380,84,W);
  at(300,820,0,.01+a,()=>{rr(-210,-260,420,520,40,D2,W,9);plate(0,-40,1.15);txt('FOOD',0,170,92,W)});
  at(780,820,0,.01+c,()=>{rr(-210,-260,420,520,40,G,W,11);txt('%',0,-50,230,K);txt('TAX?!',0,170,92,K)})})],
// 6 the two tips
[b(6),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,820,850,.18);txt('20% TIP',540,370,110,W);const a=E(.05,.3,u),c=E(w(6,7)-.1,w(6,7)+.15,u);
  at(540,660,0,a,()=>{rr(-430,-130,860,260,40,D2,W,9);txt('OF $50',-380,6,74,D4,'Dela','left');if(u>w(6,5)-.1)txt('$10',380,6,130,W,'Dela','right')});
  if(c>0)at(540,990,0,c,()=>{rr(-430,-130,860,260,40,D2,G,12);txt('OF $54',-380,6,74,D4,'Dela','left');if(u>w(6,10)-.1)fit('$10.80',200,6,130,390,G)})})],
// 7 tip on the price before tax
[b(7),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,900,850,.2);man(540,1820,2.1,{out:'suit',nosh:1,eyes:'dot',mouth:'talk',look:0,aL:[-90,90],aR:[120,-40]});desk();
  at(540,440,0,E(w(7,7)-.1,w(7,7)+.15,u),()=>fit('BEFORE TAX',0,0,130,900,G))})],
// 8 subtotal, then custom
[b(8),(u,p)=>cam(p,1,1.06,()=>{bg();glow(540,860,850,.2);const c=u>w(8,4)-.1;tab(540,860,1.35,{lab:'SUBTOTAL',top:'$50',hl:c?0:E(w(8,3)-.2,w(8,3)+.1,u),cust:c});if(c){const k=E(w(8,4)-.1,w(8,5)+.1,u);finger(mix(800,700,k),mix(1340,1085,k),.85)}},540,860)],
[b(9),(u,p)=>follow(u,p,['GERMANY','JAPAN'],'FRANCE')],
]}
