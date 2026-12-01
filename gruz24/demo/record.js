// Scripted walkthrough of the GRUZ24 prototype, recorded with Playwright; writes caption timings to marks.json
const {chromium}=require("playwright");const fs=require("fs");const OUT="/home/user/1122/gruz24/demo/";
(async()=>{const b=await chromium.launch();const ctx=await b.newContext({viewport:{width:540,height:1170},deviceScaleFactor:1,recordVideo:{dir:OUT+"raw",size:{width:540,height:1170}}});
const q=await ctx.newPage();const t0=Date.now();const M=[];const mark=(txt)=>M.push([ (Date.now()-t0)/1000, txt]);const W=ms=>q.waitForTimeout(ms);
await q.goto("http://127.0.0.1:8765/t.html");await W(5500);mark("start");
mark("Щебень, песок и грунт с доставкой");await W(2200);
mark("Настоящая карта Бишкека");
await q.mouse.move(270,300);await q.mouse.down();await q.mouse.move(150,360,{steps:25});await q.mouse.up();await W(400);
for(let i=0;i<4;i++){await q.click('[data-z="0.7"]');await W(450)}await W(1400);
mark("Поиск адреса до дома");
await q.click("#addr");await q.fill("#addr","");await q.type("#addr","Ахунбаева 120",{delay:110});await W(900);await q.click("#sugg button");await W(2200);
mark("Материал, объём и машина — цена сразу");
await q.click('[data-mat="1"]');await W(900);await q.click('[data-fr="0"]');await W(700);
for(let i=0;i<3;i++){await q.click('[data-q="1"]');await W(450)}
await q.$eval('#sheet',e=>e.scrollTo({top:e.scrollHeight,behavior:'smooth'}));await W(900);await q.click('[data-tr="3"]');await W(1500);
mark("Самосвал едет к вам по карте");
await q.click("#go");await W(2600);await q.click('[data-z="1.4"]');await W(300);await q.click('[data-z="1.4"]');await W(9500);
mark("Вся страна: 7 областей");
await q.click("#citybtn");await W(700);await q.click('[data-city="kg"]');await W(2600);await q.click("#citybtn");await W(500);await q.click('[data-city="Ош"]');await W(2500);
mark("Режим водителя: заявки рядом");
await q.click('[data-tab="drv"]');await W(2800);mark("end");
await ctx.close();await b.close();fs.writeFileSync(OUT+"marks.json",JSON.stringify(M));console.log(M)})();
