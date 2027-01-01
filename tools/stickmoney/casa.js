// Casa Lumi look on top of lib.js: night-blue world, warm orange is the only colour, hero = Lumi (bobble hat).
// Load with THEME=casa (rend.js / make.sh). MM episodes never load this file.
BG='#12142a';D1='#1c1f3b';D2='#2b2f55';D3='#474c7c';D4='#8287b4';W='#f8f4ea';K='#0e1022';G='#ff8f3f';GD='#a8480e';GL='#ffe0c2';
const RB=['#ff8f3f','#a8480e','#ffe0c2'],GRY=['#5a5f92','#2b2f55','#b9bde0'];
const lumiHat=R=>{g.save();g.beginPath();g.arc(0,0,R+1,PI*1.03,PI*1.97);g.closePath();g.fillStyle=D4;g.fill();g.strokeStyle=K;g.lineWidth=7;g.stroke();g.restore();circ(0,-R-14,26,W,K,7);rr(-R-8,-48,2*R+16,34,14,W,K,7)};
// robe: dir 1 = left over right (correct, reads as a "y" for the viewer), -1 = right over left (funeral). a, b = how far the first / second side is closed
function robe(sh,hip,dir,c=RB,a=1,b=1,belt=1){const t=sh[1]+2,w=hip[1]-14,h=hip[1]+112,x=sh[0];
 const side=(s,p)=>{const iw=mix(s*62,-s*50,p),ih=mix(s*92,-s*44,p);
  poly([[x+s*14,t],[x+s*48,t+8],[x+s*62,w],[x+s*84,h],[x+ih,h],[x+iw,w]],c[0],K,6);
  line([[x+s*15,t+4],[x+iw,w],[x+ih,h-4]],20,K);line([[x+s*15,t+4],[x+iw,w],[x+ih,h-4]],12,c[2])};
 side(-dir,a);side(dir,b);if(belt)rr(x-66,w-14,132,36,8,D1,K,6)}
const wear=(dir,flip,c=RB)=>({flip,slv:c[0],body:(sh,hip)=>robe(sh,hip,flip?-dir:dir,c)});
const LUMI=(dir,flip)=>({hat:lumiHat,...wear(dir,flip)});
// folded robe on a tray or table; bottom at y
function folded(x,y,k){at(x,y,0,k,()=>{rr(-150,-112,300,112,18,RB[0],K,8);line([[-52,-110],[0,-34],[52,-110]],24,K);line([[-52,-110],[0,-34],[52,-110]],14,RB[2]);rr(-150,-40,300,24,4,D1,K,5)})}
// white forehead triangle of Japanese ghost pictures, for the funeral shots
const ghostHat=R=>{line([[-R+6,-46],[R-6,-46]],14,D3);poly([[-40,-42],[40,-42],[0,-118]],W,D3,7)};
function tatami(y=1210){g.fillStyle=D1;g.fillRect(-300,y,1700,1400);line([[-300,y],[1400,y]],10,D4);for(const x of[-60,340,740,1140])line([[540+(x-540)*.9,y],[540+(x-540)*2.2,2200]],5,D2)}
function inn(o={}){bg();glow(540,640,900,.13);const y0=330,y1=1210;for(let i=0;i<4;i++){const x=-60+i*300;rr(x,y0,290,y1-y0,4,D1,D3,10);for(let k=1;k<4;k++)line([[x+k*72.5,y0],[x+k*72.5,y1-190]],4,D2);for(let k=1;k<5;k++)line([[x,y0+k*138],[x+290,y0+k*138]],4,D2)}line([[-300,y0],[1400,y0]],22,D3);tatami(y1);if(!o.nolamp){lantern(130,250,.8,'宿');lantern(950,250,.8,'宿')}}
function lowtable(x,y,w){poly([[x-w/2+30,y-26],[x+w/2-30,y-26],[x+w/2,y+18],[x-w/2,y+18]],D3,W,8);line([[x-w*.4,y+18],[x-w*.4,y+80]],16);line([[x+w*.4,y+18],[x+w*.4,y+80]],16)}
function tag(s,x,y,k,z=90,w=900,f=G,t=K){if(k>0)at(x,y,0,k,()=>{g.font=z+'px Dela';const q=Math.min(w,g.measureText(s).width+80);rr(-q/2,-z*.85,q,z*1.7,z*.35,f,K,8);fit(s,0,5,z,q-60,t)})}
