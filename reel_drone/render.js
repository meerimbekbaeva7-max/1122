const {chromium}=require("playwright");const O="/home/user/1122/reel_drone/";
(async()=>{const b=await chromium.launch({args:["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--allow-file-access-from-files"]});
const p=await b.newPage({viewport:{width:1080,height:1920}});p.setDefaultTimeout(240000);p.on("pageerror",e=>console.log("ERR",e.message));
await p.goto("file://"+O+"barn_build.html");await p.waitForFunction(()=>window.ready,{timeout:180000});
for(let f=0;f<450;f++){await p.evaluate(t=>renderAt(t),f/30);await p.screenshot({path:O+"fr/f_"+String(f).padStart(4,"0")+".jpg",type:"jpeg",quality:92});if(f%90==0)console.log("frame",f);}
await b.close();console.log("done");})();
