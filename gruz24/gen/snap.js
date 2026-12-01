const {chromium}=require("playwright");const D="/home/user/1122/gruz24/gen/";
(async()=>{const b=await chromium.launch({args:["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--allow-file-access-from-files"]});
const p=await b.newPage({viewport:{width:512,height:512}});p.on("pageerror",e=>console.log("ERR",e.message));p.setDefaultTimeout(120000);
await p.goto("file://"+D+"render3d.html");await p.waitForFunction(()=>window.ready);
const M=[["sheb",4,.95,3,["#6f747b","#8a9097","#585c62"]],["pesok",.6,.95,0,[]],["otsev",1.5,.9,1,[]],["pgs",2,.9,2,["#8d8478","#a39a8c","#6f675d"]],["grunt",2,.9,0,[]],["glina",1.5,.9,1.5,["#b5653a","#c97447"]],["vyvoz",3,.8,3,["#a1442e","#b55a3e","#9a9a96","#7c7c78"]]];
for(const [n,ro,pk,lu,lc] of M){await p.evaluate(a=>tray(...a),["tex_"+n+".jpg",ro,pk,lu,lc]);await p.screenshot({path:D+"m3d_"+n+".png",omitBackground:true});}
const T=[["mini","#f2b31b",2.2,.6],["t10","#8f969e",2.8,.75],["t15","#d71920",3.4,.9],["t25","#6d747c",4.4,1.0]];
for(const [n,c,l,h] of T){await p.evaluate(a=>truck(...a),[c,l,h]);await p.screenshot({path:D+"k3d_"+n+".png",omitBackground:true});}
await b.close();console.log("ok")})();
