// run inside an episode folder: node ../../rend.js still [t ...] | node ../../rend.js FROM TO out.mp4
const {chromium}=require('playwright'),fs=require('fs'),{spawn}=require('child_process');
(async()=>{const b=await chromium.launch(),p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+__dirname+'/scene.html');if(process.env.THEME)await p.addScriptTag({path:__dirname+'/'+process.env.THEME+'.js'});if(fs.existsSync('../body.js'))await p.addScriptTag({path:'../body.js'});await p.addScriptTag({path:'ep.js'});
await p.evaluate(()=>Promise.all([document.fonts.load('80px Dela'),document.fonts.load('80px Yusei','酒寿')]));
const inf=await p.evaluate(t=>setup(t),JSON.parse(fs.readFileSync('vo/timing.json')));
const F=async(t,q)=>Buffer.from((await p.evaluate(([t,q])=>{render(t);return c.toDataURL('image/jpeg',q)},[t,q])).split(',')[1],'base64');
if(process.argv[2]=='still'){console.log(JSON.stringify(inf));fs.mkdirSync('st',{recursive:true});let ts=process.argv.slice(3).map(Number);if(!ts.length){inf.shots.forEach((s,i)=>{const e=inf.shots[i+1]||inf.dur;ts.push(s+(i?.25*(e-s):0),s+.85*(e-s))})}let n=0;for(const t of ts)fs.writeFileSync(`st/${String(n++).padStart(2,'0')}.jpg`,await F(t,.9))}
else{const[A,B,o]=process.argv.slice(2),ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',o]);for(let i=+A;i<+B;i++){if(!ff.stdin.write(await F(i/30,.95)))await new Promise(r=>ff.stdin.once('drain',r))}ff.stdin.end();await new Promise(r=>ff.on('close',r))}
await b.close()})()
