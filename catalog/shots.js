const {chromium}=require("playwright");
const S="/home/user/1122/catalog/src/",O="/home/user/1122/catalog/img/";
const plan=[["house75",[["facade",null],["plan","m-plan"]]],["house100",[["facade",null],["plan","m-plan"]]],["house150",[["facade",null],["night","#night"],["plan","m-plan"]]],
 ["barnhouse",[["facade",null],["night","#night"],["f1","m-f1"],["f2","m-f2"]]],["frame3d",[["facade",null],["sip","m-sip"],["frame","m-frame"]]]];
(async()=>{const b=await chromium.launch({args:["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--allow-file-access-from-files"]});
for(const [n,list] of plan){const p=await b.newPage({viewport:{width:1500,height:1000},deviceScaleFactor:2});p.setDefaultTimeout(240000);p.on("pageerror",e=>console.log(n,"ERR",e.message));
 await p.goto("file://"+S+n+".html");await p.evaluate(()=>{const s=document.getElementById("spin");if(s&&s.getAttribute("aria-pressed")==="true")s.click();});await p.waitForTimeout(6000);
 let nightOn=false;
 for(const [tag,btn] of list){if(btn==="#night"){await p.evaluate(()=>document.getElementById("night").click());nightOn=true;await p.waitForTimeout(3000);}
  else if(btn){if(nightOn){await p.evaluate(()=>document.getElementById("night").click());nightOn=false;}await p.evaluate(id=>document.getElementById(id).click(),btn);await p.waitForTimeout(4500);}
  await p.screenshot({path:O+n+"_"+tag+".jpg",type:"jpeg",quality:93});console.log("shot",n,tag);}
 await p.close();}
const p=await b.newPage({viewport:{width:1500,height:1000},deviceScaleFactor:2});p.setDefaultTimeout(240000);
await p.goto("file://"+S+"house_build.html?mode=build");await p.waitForFunction(()=>window.ready,{timeout:120000});
for(const t of [0.7,3.6,7.6,9.8,13]){await p.evaluate(t=>renderAt(t),t);await p.screenshot({path:O+"build_"+t+".jpg",type:"jpeg",quality:93});console.log("build",t);}
await b.close();})();
