const {chromium}=require("playwright");const path=require("path");
(async()=>{const b=await chromium.launch({args:["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--allow-file-access-from-files"]});
const U="file:///home/user/1122/sip_house/house_v.html";const O="/home/user/1122/reel_sip/frames/";
let p=await b.newPage({viewport:{width:1080,height:1920}});p.setDefaultTimeout(180000);
await p.goto(U+"?mode=hero");await p.waitForFunction(()=>window.ready,{timeout:90000});await p.screenshot({path:O+"hero.jpg",type:"jpeg",quality:94});
await p.goto(U+"?mode=detail");await p.waitForFunction(()=>window.ready,{timeout:90000});
for(let f=0;f<90;f++){await p.evaluate(t=>renderAt(t),f/30);await p.screenshot({path:O+`d_${String(f).padStart(4,"0")}.jpg`,type:"jpeg",quality:92});}
await p.goto(U+"?mode=build");await p.waitForFunction(()=>window.ready,{timeout:90000});
for(let f=0;f<375;f++){await p.evaluate(t=>renderAt(t),f/30);await p.screenshot({path:O+`b_${String(f).padStart(4,"0")}.jpg`,type:"jpeg",quality:92});if(f%75==0)console.log("frame",f);}
await b.close();console.log("done");})();
