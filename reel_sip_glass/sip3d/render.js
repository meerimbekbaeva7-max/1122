// usage: node render.js <fogc hex> [w h fps dur start end]  -> fr/c_####.jpg (color), fr/m_####.png (mask), fr/cam.json
const {chromium}=require("playwright");const fs=require('fs');const O="/home/user/1122/reel_sip_glass/sip3d/";
(async()=>{const fogc=process.argv[2]||'bfcfe0',w=+(process.argv[3]||1080),h=+(process.argv[4]||1920),fps=+(process.argv[5]||30),dur=+(process.argv[6]||16);
const N=Math.round(fps*dur),a=+(process.argv[7]||0),z=+(process.argv[8]||N);
const b=await chromium.launch({args:["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--allow-file-access-from-files"]});
const p=await b.newPage({viewport:{width:w,height:h}});p.setDefaultTimeout(900000);p.on("pageerror",e=>console.log("ERR",e.message));
await p.goto(`file://${O}build.html?w=${w}&h=${h}&plate=1&fogc=${fogc}`);await p.waitForFunction(()=>window.ready,{timeout:900000});
const camf=O+'fr/cam.json';const cam=fs.existsSync(camf)?JSON.parse(fs.readFileSync(camf)):{};
for(let f=a;f<z;f++){const t=f/fps,n=String(f).padStart(4,'0');
 await p.evaluate(t=>{window.MASK=false;renderAt(t)},t);await p.screenshot({path:O+'fr/c_'+n+'.jpg',type:'jpeg',quality:93});
 cam[f]=await p.evaluate(()=>window.CAM);
 await p.evaluate(t=>{window.MASK=true;renderAt(t);window.MASK=false},t);await p.screenshot({path:O+'fr/m_'+n+'.png'});
 if(f%30==0){fs.writeFileSync(camf,JSON.stringify(cam));console.log('frame',f,new Date().toISOString())}}
fs.writeFileSync(camf,JSON.stringify(cam));await b.close();console.log('done')})();
