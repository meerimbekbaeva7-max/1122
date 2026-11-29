const {chromium} = require("playwright");
const SP = "/tmp/claude-0/-home-user-1122/baafca0a-3286-5745-8381-c2f1cff59929/scratchpad/";
(async () => {
  const b = await chromium.launch({args: ["--allow-file-access-from-files"]});
  const p = await b.newPage(); p.setDefaultTimeout(180000);
  await p.goto("file:///home/user/1122/catalog/catalog.html", {waitUntil: "load"});
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(1500);
  await p.pdf({path: "/home/user/1122/catalog/SIP_katalog_A4.pdf", format: "A4", printBackground: true, margin: {top: 0, right: 0, bottom: 0, left: 0}, preferCSSPageSize: true});
  await p.setViewportSize({width: 794, height: 1123});
  const els = await p.$$(".page"); console.log("pages", els.length);
  for (let i = 0; i < els.length; i++) await els[i].screenshot({path: SP + "pg_" + (i + 1) + ".png"});
  await b.close();
})();
