const {chromium}=require("playwright");const O="/home/user/1122/reel_drone/";
(async()=>{const b=await chromium.launch({args:["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--allow-file-access-from-files"]});
const p=await b.newPage({viewport:{width:1080,height:1920}});p.setDefaultTimeout(240000);p.on("pageerror",e=>console.log("ERR",e.message));
await p.goto("file://"+O+"barn_build.html");await p.waitForFunction(()=>window.ready,{timeout:180000});
for(const t of [1.0,3.5,5.6,7.0,9.0,11.0,14.5]){await p.evaluate(t=>renderAt(t),t);await p.screenshot({path:O+"t_"+t+".jpg",type:"jpeg",quality:85});}
await b.close();console.log("ok");})();
