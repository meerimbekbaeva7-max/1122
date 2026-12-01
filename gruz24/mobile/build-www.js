// Wraps the prototype page (../index.html) into a full document for the native WebView.
const fs = require('fs'), path = require('path');
const page = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const html = `<!doctype html><html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">
<meta name="theme-color" content="#16171a"><link rel="manifest" href="manifest.webmanifest">
<style>:root{padding-top:env(safe-area-inset-top,0px)}body{margin:0;-webkit-user-select:none;user-select:none;-webkit-tap-highlight-color:transparent}</style>
</head><body>${page}</body></html>`;
fs.mkdirSync(path.join(__dirname, 'www'), {recursive: true});
fs.writeFileSync(path.join(__dirname, 'www', 'index.html'), html);
fs.writeFileSync(path.join(__dirname, 'www', 'manifest.webmanifest'), JSON.stringify({name: 'ГРУЗ24', short_name: 'ГРУЗ24', start_url: '.', display: 'standalone', background_color: '#16171a', theme_color: '#d71920', icons: [{src: 'icon-512.png', sizes: '512x512', type: 'image/png'}]}, null, 1));
console.log('www/index.html', (html.length / 1024).toFixed(0), 'KB');
