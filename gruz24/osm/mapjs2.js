// ---------- map of Kyrgyzstan (OpenStreetMap): 7 oblasts, cities, roads; Bishkek with buildings; canvas, 2GIS style ----------
const cvs=$('#map'),ctx=cvs.getContext('2d'),ovl=$('#ovl'),octx=ovl.getContext('2d');
let MD=null,GRID=null,GRIDC=null,ADJ=null,NODES=null,BLD=null,ADR=null;const CELL=400,CELLC=40000;
const LL=(lat,lon)=>({x:(lon-69.2)*111320*Math.cos(41.3*Math.PI/180),y:(43.3-lat)*110540});
const QUARRY=[['Карьер «Сокулук»',42.795,74.30],['Карьер «Кант»',42.86,74.86],['Склад «Аламедин»',42.842,74.672],['Карьер «Ош»',40.47,72.70],['Карьер «Джалал-Абад»',40.905,72.985],
 ['Карьер «Каракол»',42.47,78.30],['Карьер «Нарын»',41.425,75.90],['Карьер «Талас»',42.525,72.15],['Карьер «Баткен»',40.055,70.75],['Карьер «Токмок»',42.84,75.25]].map(([n,a,b])=>({n,...LL(a,b)}));
const OBLC=['#f6e7c8','#e6efd2','#e5e2f3','#f3dfe0','#d9ebf0','#efe8d8','#e4eedc','#f0e2cf','#dde6f2'];
const V={cx:450000,cy:60000,s:.28};let dirty=true,DPR=Math.min(2,devicePixelRatio||1),CW=1,CH=1;
const PROBE=document.createElement('i');PROBE.style.display='none';document.body.appendChild(PROBE);
const css=n=>{PROBE.style.color='var('+n+')';return getComputedStyle(PROBE).color};
let C={};function readColors(){C={land:css('--land')||'#f5f2ec',park:css('--park')||'#cfe8bd',water:css('--water')||'#a8d4f2',road:css('--road')||'#fff',road2:css('--road2')||'#ffd76a',case:css('--case')||'#d8d3c8',case2:css('--case2')||'#e8b94e',
 broof:css('--broof')||'#e2dccf',bside:css('--bside')||'#cfc7b8',bedge:css('--bedge')||'#d2cabb',lbl:css('--lbl')||'#5b5f66',wlbl:css('--wlbl')||'#3c78a8',ink:css('--ink')||'#111'};dirty=true}
function bboxOf(a,o){let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;for(let i=o;i<a.length;i+=2){const x=a[i],y=a[i+1];if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y}return[x0,y0,x1,y1]}
function index(){GRID=new Map();GRIDC=new Map();const put=(kind,i,bb)=>{const big=(bb[2]-bb[0])>4000||(bb[3]-bb[1])>4000,G=big?GRIDC:GRID,CS=big?CELLC:CELL;for(let gx=Math.floor(bb[0]/CS);gx<=Math.floor(bb[2]/CS);gx++)for(let gy=Math.floor(bb[1]/CS);gy<=Math.floor(bb[3]/CS);gy++){const k=gx+','+gy;let c=G.get(k);if(!c)G.set(k,c={r:[],b:[],w:[],g:[]});c[kind].push(i)}};
 MD.roads.forEach((r,i)=>put('r',i,r.bb=bboxOf(r,2)));MD.obl.forEach(o=>{o.bb=bboxOf(o,1);let sx=0,sy=0,n=0;for(let i=1;i<o.length;i+=2){sx+=o[i];sy+=o[i+1];n++}o.c=[sx/n,sy/n]});MD.water.forEach((w,i)=>put('w',i,w.bb=bboxOf(w,2)));MD.green.forEach((g,i)=>put('g',i,g.bb=bboxOf(g,0)));
 const n=MD.graph.n,e=MD.graph.e;NODES=n;ADJ=Array.from({length:n.length/2},()=>[]);for(let i=0;i<e.length;i+=4){ADJ[e[i]].push(e[i+1],e[i+2]);ADJ[e[i+1]].push(e[i],e[i+2])}}
function indexAddr(){const A=ADR.a;ADR.n=A.length/5;ADR.norm=ADR.s.map(normSt);for(let i=0;i<ADR.n;i++){const k=Math.floor(A[5*i]/CELL)+','+Math.floor(A[5*i+1]/CELL);let c=GRID.get(k);if(!c)GRID.set(k,c={r:[],b:[],w:[],g:[]});(c.a||(c.a=[])).push(i)}dirty=true}
const normSt=t=>(' '+t.toLowerCase().replace(/ё/g,'е')+' ').replace(/[.,]/g,' ').replace(/ (улица|ул|проспект|пр-т|пр|переулок|пер|бульвар|б-р|микрорайон|мкр|көчөсү|кочосу) /g,' ').replace(/\s+/g,' ').trim();
function addrAt(x,y){if(!ADR)return null;let best=-1,bd=60*60;const gx=Math.floor(x/CELL),gy=Math.floor(y/CELL),A=ADR.a;for(let a=gx-1;a<=gx+1;a++)for(let b=gy-1;b<=gy+1;b++){const c=GRID.get(a+','+b);if(!c||!c.a)continue;for(const i of c.a){const d=(A[5*i]-x)**2+(A[5*i+1]-y)**2;if(d<bd){bd=d;best=i}}}return best<0?null:best}
const addrName=i=>ADR.s[ADR.a[5*i+2]]+', '+(ADR.a[5*i+4]?'≈ ':'')+ADR.a[5*i+3];
function searchAddr(q){if(!ADR)return[];const t=normSt(q),m=t.match(/^(.*?)\s*(\d+[а-яa-z]?(?:\/\d+)?)?$/);const sq=(m&&m[1]||'').trim(),nq=(m&&m[2]||'').toLowerCase();if(sq.length<2)return[];
 const sts=new Set();ADR.norm.forEach((n,i)=>{if(n.includes(sq))sts.add(i)});const out=[],A=ADR.a;for(let i=0;i<ADR.n&&out.length<6;i++){if(!sts.has(A[5*i+2]))continue;const num=String(A[5*i+3]).toLowerCase();if(nq?num===nq:/^\d+$/.test(num)&&+num<=6)out.push(i)}
 if(out.length<6&&nq)for(let i=0;i<ADR.n&&out.length<6;i++){if(sts.has(A[5*i+2])&&String(A[5*i+3]).toLowerCase().startsWith(nq)&&!out.includes(i))out.push(i)}return out}
function indexBld(){BLD.forEach((b,i)=>{b.bb=bboxOf(b,1);for(let gx=Math.floor(b.bb[0]/CELL);gx<=Math.floor(b.bb[2]/CELL);gx++)for(let gy=Math.floor(b.bb[1]/CELL);gy<=Math.floor(b.bb[3]/CELL);gy++){const k=gx+','+gy;let c=GRID.get(k);if(!c)GRID.set(k,c={r:[],b:[],w:[],g:[]});c.b.push(i)}});dirty=true}
function visible(kind){const w2=CW/2/V.s,h2=CH/2/V.s,x0=V.cx-w2,x1=V.cx+w2,y0=V.cy-h2,y1=V.cy+h2,out=new Set();
 if(kind==='a'){for(let gx=Math.floor(x0/CELL);gx<=Math.floor(x1/CELL);gx++)for(let gy=Math.floor(y0/CELL);gy<=Math.floor(y1/CELL);gy++){const c=GRID.get(gx+','+gy);if(c&&c.a)for(const i of c.a)out.add(i)}return out}
 for(let gx=Math.floor(x0/CELLC);gx<=Math.floor(x1/CELLC);gx++)for(let gy=Math.floor(y0/CELLC);gy<=Math.floor(y1/CELLC);gy++){const c=GRIDC.get(gx+','+gy);if(c)for(const i of c[kind])out.add(i)}
 if(V.s>.012)for(let gx=Math.floor(x0/CELL);gx<=Math.floor(x1/CELL);gx++)for(let gy=Math.floor(y0/CELL);gy<=Math.floor(y1/CELL);gy++){const c=GRID.get(gx+','+gy);if(c)for(const i of c[kind])out.add(i)}return out}
const SX=x=>(x-V.cx)*V.s+CW/2,SY=y=>(y-V.cy)*V.s+CH/2;
function poly(a,o,close){ctx.beginPath();ctx.moveTo(SX(a[o]),SY(a[o+1]));for(let i=o+2;i<a.length;i+=2)ctx.lineTo(SX(a[i]),SY(a[i+1]));if(close)ctx.closePath()}
const RW=[0,26,18,13,9,6],MINW=[0,4,3,2.2,1.4,.8];
function drawBase(){ctx.setTransform(DPR,0,0,DPR,0,0);ctx.fillStyle=C.land;ctx.fillRect(0,0,CW,CH);if(!MD)return;const s=V.s;
 MD.obl.forEach((o,i)=>{if(o[0]==='город Бишкек'||o[0]==='Ош')return;ctx.fillStyle=OBLC[i%OBLC.length];ctx.globalAlpha=s<.02?.9:.35;poly(o,1,true);ctx.fill();ctx.globalAlpha=1});
 ctx.fillStyle=C.park;for(const i of visible('g')){poly(MD.green[i],0,true);ctx.fill()}
 for(const i of visible('w')){const w=MD.water[i];if(w[0]==='area'){ctx.fillStyle=C.water;poly(w,2,true);ctx.fill()}else{ctx.strokeStyle=C.water;ctx.lineWidth=Math.max(2,(/канал/i.test(w[1])?10:16)*s);ctx.lineCap='round';ctx.lineJoin='round';poly(w,2,false);ctx.stroke()}}
 if(s>.16&&BLD){const B=visible('b'),sh=Math.min(6,s*3);for(const i of B){const b=BLD[i];if(s>.5){ctx.fillStyle=C.bside;ctx.save();ctx.translate(sh*.6*b[0]/4,sh*b[0]/4);poly(b,1,true);ctx.fill();ctx.restore()}
   ctx.fillStyle=C.broof;poly(b,1,true);ctx.fill();if(s>.6){ctx.strokeStyle=C.bedge;ctx.lineWidth=1;ctx.stroke()}}}
 if(s>.7&&ADR){const A=ADR.a;ctx.font=(s>1.4?'600 11px':'600 10px')+' Onest, system-ui, sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';for(const i of visible('a')){const x=SX(A[5*i]),y=SY(A[5*i+1]);if(x<-10||y<-10||x>CW+10||y>CH+10)continue;ctx.fillStyle=C.lbl;ctx.globalAlpha=A[5*i+4]?.5:1;ctx.fillText(A[5*i+3],x,y)}ctx.globalAlpha=1}
 ctx.setLineDash([6,4]);ctx.strokeStyle='#9b7fb0';ctx.lineWidth=s<.02?1.6:2.2;MD.obl.forEach(o=>{poly(o,1,true);ctx.stroke()});ctx.setLineDash([]);
 const R=[...visible('r')].map(i=>MD.roads[i]).filter(r=>(s>.09||r[0]<=3)&&(s>.004||r[0]<=2)).sort((a,b)=>b[0]-a[0]);ctx.lineCap='round';ctx.lineJoin='round';
 const thin=s<.006;if(!thin)for(const r of R){const w=Math.max(MINW[r[0]],RW[r[0]]*s);ctx.strokeStyle=r[0]<=2?C.case2:C.case;ctx.lineWidth=w+(r[0]<=2?3:2);poly(r,2,false);ctx.stroke()}
 for(const r of R){const w=thin?(r[0]===1?1.8:1):Math.max(MINW[r[0]],RW[r[0]]*s);if(thin)ctx.strokeStyle=r[0]===1?'#e8a92e':'#f0c45a';else ctx.strokeStyle=r[0]<=2?C.road2:C.road;ctx.lineWidth=w;poly(r,2,false);ctx.stroke()}
 // labels
 const used=[];ctx.font='600 12px Onest, system-ui, sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';
 const free=(x,y,w)=>{for(const u of used)if(Math.abs(u[0]-x)<(u[2]+w)/2+10&&Math.abs(u[1]-y)<18)return false;return true};
 const lab=R.filter(r=>r[1]&&(r[0]<=2||(s>.3&&r[0]<=3)||(s>.55&&r[0]<=4))).sort((a,b)=>a[0]-b[0]);const seen=new Set();
 for(const r of lab){if(seen.has(r[1])&&s<.6)continue;let best=0,bi=2;for(let i=2;i<r.length-2;i+=2){const l=Math.hypot(r[i+2]-r[i],r[i+3]-r[i+1]);if(l>best){best=l;bi=i}}
  const t=r[1].replace(/^улица /,'ул. ').replace(/ улица$/,'').replace(/^проспект /,'пр. ').replace(/ проспект$/,''),tw=ctx.measureText(t).width;if(best*s<tw+16)continue;
  const x=SX((r[bi]+r[bi+2])/2),y=SY((r[bi+1]+r[bi+3])/2);if(x<0||y<0||x>CW||y>CH||!free(x,y,tw))continue;let a=Math.atan2(r[bi+3]-r[bi+1],r[bi+2]-r[bi]);if(a>Math.PI/2)a-=Math.PI;if(a<-Math.PI/2)a+=Math.PI;
  ctx.save();ctx.translate(x,y);ctx.rotate(a);ctx.lineWidth=3.5;ctx.strokeStyle=C.land;ctx.strokeText(t,0,0);ctx.fillStyle=C.lbl;ctx.fillText(t,0,0);ctx.restore();used.push([x,y,tw]);seen.add(r[1])}
 ctx.font='italic 600 13px Onest, system-ui, sans-serif';const ws=new Set();for(const i of visible('w')){const w=MD.water[i];if(!w[1]||ws.has(w[1])||w.length<8)continue;if(s<.01&&w[0]!=='area')continue;if(/[\u4e00-\u9fff]/.test(w[1]))continue;const k=2+2*Math.floor((w.length-2)/4);const x=SX(w[k]),y=SY(w[k+1]);
  if(x<20||y<20||x>CW-20||y>CH-20)continue;const tw=ctx.measureText(w[1]).width;if(!free(x,y,tw))continue;ctx.lineWidth=3.5;ctx.strokeStyle=C.land;ctx.strokeText(w[1],x,y);ctx.fillStyle=C.wlbl;ctx.fillText(w[1],x,y);used.push([x,y,tw]);ws.add(w[1])}
 if(s<.03)MD.obl.forEach(o=>{if(o[0]==='город Бишкек'||o[0]==='Ош')return;const x=SX(o.c[0]),y=SY(o.c[1]);ctx.font='800 '+(s<.004?13:16)+'px Onest, system-ui, sans-serif';const t=o[0].replace(' область',' обл.');const tw=ctx.measureText(t).width;
  if(x<0||y<0||x>CW||y>CH)return;ctx.lineWidth=4;ctx.strokeStyle='rgba(255,255,255,.85)';ctx.strokeText(t,x,y);ctx.fillStyle='#6b4f86';ctx.fillText(t,x,y);used.push([x,y,tw])});
 const P=MD.places.filter(p=>p[0]===1||(p[0]===2&&s>.004)||(p[0]===3&&s>.03)).sort((a,b)=>a[0]-b[0]||b[4]-a[4]);
 for(const p of P){const x=SX(p[2]),y=SY(p[3]);if(x<0||y<0||x>CW||y>CH)continue;if(s>.15&&p[0]===1)continue;ctx.font=(p[0]===1?'800 15px':p[0]===2?'700 13px':'500 11px')+' Onest, system-ui, sans-serif';const tw=ctx.measureText(p[1]).width;
  if(!free(x,y-12,tw))continue;ctx.fillStyle=p[0]===1?'#d71920':'#555';ctx.beginPath();ctx.arc(x,y,p[0]===1?4.5:p[0]===2?3.2:2.2,0,7);ctx.fill();ctx.lineWidth=3.5;ctx.strokeStyle='rgba(255,255,255,.9)';ctx.strokeText(p[1],x,y-12);ctx.fillStyle=C.ink;ctx.fillText(p[1],x,y-12);used.push([x,y-12,tw])}}
// ---------- routing over the real road graph (Dijkstra) ----------
function nearNode(x,y){let b=-1,bd=1e18;for(let i=0;i<NODES.length;i+=2){const d=(NODES[i]-x)**2+(NODES[i+1]-y)**2;if(d<bd){bd=d;b=i/2}}return b}
function dijkstra(a,b){const N=ADJ.length,dist=new Float64Array(N).fill(Infinity),prev=new Int32Array(N).fill(-1),H=[];dist[a]=0;H.push([0,a]);
 const push=(d,v)=>{H.push([d,v]);let i=H.length-1;while(i){const p=(i-1)>>1;if(H[p][0]<=H[i][0])break;[H[p],H[i]]=[H[i],H[p]];i=p}};
 const pop=()=>{const t=H[0],l=H.pop();if(H.length){H[0]=l;let i=0;for(;;){const L=2*i+1,R=L+1;let m=i;if(L<H.length&&H[L][0]<H[m][0])m=L;if(R<H.length&&H[R][0]<H[m][0])m=R;if(m===i)break;[H[m],H[i]]=[H[i],H[m]];i=m}}return t};
 while(H.length){const [d,u]=pop();if(u===b)break;if(d>dist[u])continue;const A=ADJ[u];for(let k=0;k<A.length;k+=2){const v=A[k],nd=d+A[k+1];if(nd<dist[v]){dist[v]=nd;prev[v]=u;push(nd,v)}}}
 if(prev[b]<0&&a!==b)return null;const path=[];for(let v=b;v>=0;v=prev[v]){path.push(v);if(v===a)break}return path.reverse()}
let ROUTE=null;
function nearest(){return QUARRY.reduce((a,q)=>Math.hypot(q.x-S.dest.x,q.y-S.dest.y)<Math.hypot(a.x-S.dest.x,a.y-S.dest.y)?q:a)}
function computeRoute(){if(!MD)return;const q=nearest();q.node=q.node??nearNode(q.x,q.y);const dn=nearNode(S.dest.x,S.dest.y);const p=dijkstra(q.node,dn);
 const pts=[[q.x,q.y]];if(p)p.forEach(v=>pts.push([NODES[2*v],NODES[2*v+1]]));pts.push([S.dest.x,S.dest.y]);let L=0;for(let i=1;i<pts.length;i++)L+=Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]);ROUTE={pts,len:L}}
function routePts(){if(!ROUTE)computeRoute();return ROUTE?ROUTE.pts:[[S.dest.x,S.dest.y],[S.dest.x,S.dest.y]]}
const km=()=>{if(!ROUTE)computeRoute();return ROUTE?Math.max(1,ROUTE.len/1000):10};
function along(pts,f){const L=[];let T=0;for(let i=1;i<pts.length;i++){const l=Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]);L.push(l);T+=l}let d=f*T;for(let i=0;i<L.length;i++){if(d<=L[i]){const k=L[i]?d/L[i]:0;return[pts[i][0]+(pts[i+1][0]-pts[i][0])*k,pts[i][1]+(pts[i+1][1]-pts[i][1])*k,Math.atan2(pts[i+1][1]-pts[i][1],pts[i+1][0]-pts[i][0])]}d-=L[i]}return[...pts.at(-1),0]}
function streetAt(x,y){if(!GRID)return null;let best=null,bd=1e18;const gx=Math.floor(x/CELL),gy=Math.floor(y/CELL);for(let a=gx-1;a<=gx+1;a++)for(let b=gy-1;b<=gy+1;b++){const c=GRID.get(a+','+b);if(!c)continue;
 for(const i of c.r){const r=MD.roads[i];if(!r[1])continue;for(let k=2;k<r.length-2;k+=2){const ax=r[k],ay=r[k+1],bx=r[k+2],by=r[k+3],dx=bx-ax,dy=by-ay,t=Math.max(0,Math.min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy||1)));const d=(ax+t*dx-x)**2+(ay+t*dy-y)**2;if(d<bd){bd=d;best=r[1]}}}}return best}
// ---------- fleet on the graph ----------
let FLEET=[];function initFleet(){const pick=bb=>{for(let k=0;k<400;k++){const u=Math.floor(Math.random()*ADJ.length),x=NODES[2*u],y=NODES[2*u+1];if(x>bb[0]&&x<bb[2]&&y>bb[1]&&y<bb[3]&&ADJ[u].length)return u}return 0};
 FLEET=[];Object.entries(MD.cities).forEach(([n,bb])=>{for(let i=0;i<(n==='Бишкек'?14:3);i++){const u=pick(bb);FLEET.push({u,v:ADJ[u][0]??u,t:Math.random(),sp:6+Math.random()*6,red:i%5===2})}})}
function stepFleet(dt){for(const f of FLEET){const L=Math.max(1,Math.hypot(NODES[2*f.v]-NODES[2*f.u],NODES[2*f.v+1]-NODES[2*f.u+1]));f.t+=f.sp*dt*12/L;
 while(f.t>=1){f.t-=1;const A=ADJ[f.v];let k=2*Math.floor(Math.random()*(A.length/2));if(A.length>2&&A[k]===f.u)k=(k+2)%A.length;f.u=f.v;f.v=A[k]??f.u}}}
// ---------- overlay: route, quarries, trucks, pin ----------
function truckAt(x,y,a,col){octx.save();octx.translate(SX(x),SY(y));octx.rotate(a);octx.fillStyle='rgba(0,0,0,.25)';octx.fillRect(-12,-5,26,13);octx.fillStyle=col;octx.beginPath();octx.roundRect(-13,-7,17,14,2);octx.fill();
 octx.fillStyle='#16181c';octx.beginPath();octx.roundRect(5,-6.5,9,13,2);octx.fill();octx.fillStyle='#9fd3ff';octx.fillRect(10,-4,3,8);octx.restore()}
let SHOW={route:0,pin:true,my:false,me:false},MYPOS=null;
function drawOverlay(){octx.setTransform(DPR,0,0,DPR,0,0);octx.clearRect(0,0,CW,CH);if(!MD)return;
 if(SHOW.route){const p=routePts();octx.lineCap='round';octx.lineJoin='round';octx.strokeStyle='#fff';octx.lineWidth=10;octx.globalAlpha=SHOW.route;octx.beginPath();p.forEach(([x,y],i)=>i?octx.lineTo(SX(x),SY(y)):octx.moveTo(SX(x),SY(y)));octx.stroke();
  octx.strokeStyle='#d71920';octx.lineWidth=6;octx.stroke();octx.globalAlpha=1}
 for(const q of QUARRY){if(V.s<.003)continue;const x=SX(q.x),y=SY(q.y);if(x<-80||y<-40||x>CW+80||y>CH+40)continue;octx.fillStyle='#e2b86b';octx.strokeStyle='#8a6428';octx.lineWidth=2;octx.beginPath();octx.moveTo(x-18,y+8);octx.lineTo(x-8,y-9);octx.lineTo(x-1,y);octx.lineTo(x+7,y-13);octx.lineTo(x+18,y+8);octx.closePath();octx.fill();octx.stroke();
  octx.font='700 12px Onest, system-ui, sans-serif';octx.textAlign='center';octx.lineWidth=4;octx.strokeStyle=C.land;octx.strokeText(q.n,x,y+22);octx.fillStyle=C.ink;octx.fillText(q.n,x,y+22)}
 if(V.s>.05)for(const f of FLEET){const ax=NODES[2*f.u],ay=NODES[2*f.u+1],bx=NODES[2*f.v],by=NODES[2*f.v+1];const x=ax+(bx-ax)*f.t,y=ay+(by-ay)*f.t;const sx=SX(x),sy=SY(y);if(sx<-20||sy<-20||sx>CW+20||sy>CH+20)continue;truckAt(x,y,Math.atan2(by-ay,bx-ax),f.red?'#d71920':'#3b4048')}
 if(SHOW.me){const x=SX(S.dest.x),y=SY(S.dest.y);octx.fillStyle='rgba(47,125,224,.2)';octx.beginPath();octx.arc(x,y,22,0,7);octx.fill();octx.fillStyle='#2f7de0';octx.strokeStyle='#fff';octx.lineWidth=3;octx.beginPath();octx.arc(x,y,8,0,7);octx.fill();octx.stroke()}
 if(SHOW.my&&MYPOS)truckAt(MYPOS[0],MYPOS[1],MYPOS[2],'#d71920');
 if(SHOW.pin){const x=SX(S.dest.x),y=SY(S.dest.y);octx.fillStyle='rgba(0,0,0,.25)';octx.beginPath();octx.ellipse(x,y+2,8,3.5,0,0,7);octx.fill();octx.fillStyle='#111';octx.beginPath();octx.moveTo(x,y);octx.bezierCurveTo(x-15,y-20,x-15,y-40,x,y-41);octx.bezierCurveTo(x+15,y-40,x+15,y-20,x,y);octx.fill();octx.fillStyle='#fff';octx.beginPath();octx.arc(x,y-27,6,0,7);octx.fill()}}
// ---------- view, pan, pinch, wheel; a short tap picks the address ----------
function resize(){const r=cvs.getBoundingClientRect();CW=Math.max(1,r.width);CH=Math.max(1,r.height);for(const c of[cvs,ovl]){c.width=Math.round(CW*DPR);c.height=Math.round(CH*DPR)}dirty=true}
function clampV(){V.s=Math.max(.0004,Math.min(2.5,V.s));const W2=MD?MD.size[0]:930000,H2=MD?MD.size[1]:465000;V.cx=Math.max(0,Math.min(W2,V.cx));V.cy=Math.max(-H2*.2,Math.min(H2*2.2,V.cy));dirty=true}
const toWorld=(x,y)=>{const r=cvs.getBoundingClientRect();return{x:(x-r.left-CW/2)/V.s+V.cx,y:(y-r.top-CH/2)/V.s+V.cy}};
const ptrs=new Map();let tap=null,pinch=null;
cvs.addEventListener('pointerdown',e=>{cvs.setPointerCapture(e.pointerId);ptrs.set(e.pointerId,{x:e.clientX,y:e.clientY});if(ptrs.size===1)tap={x:e.clientX,y:e.clientY,t:performance.now(),moved:false};
 else{tap=null;const [a,b]=[...ptrs.values()];pinch={d:Math.hypot(a.x-b.x,a.y-b.y),s:V.s}}});
cvs.addEventListener('pointermove',e=>{if(!ptrs.has(e.pointerId))return;const prev=ptrs.get(e.pointerId);ptrs.set(e.pointerId,{x:e.clientX,y:e.clientY});
 if(ptrs.size===2&&pinch){const [a,b]=[...ptrs.values()];V.s=pinch.s*Math.hypot(a.x-b.x,a.y-b.y)/Math.max(20,pinch.d);clampV();return}
 if(tap&&Math.hypot(e.clientX-tap.x,e.clientY-tap.y)>6)tap.moved=true;if(!tap||tap.moved){V.cx-=(e.clientX-prev.x)/V.s;V.cy-=(e.clientY-prev.y)/V.s;clampV()}});
const endP=e=>{ptrs.delete(e.pointerId);if(ptrs.size<2)pinch=null;if(tap&&!tap.moved&&performance.now()-tap.t<450&&e.type==='pointerup')setDest(toWorld(e.clientX,e.clientY));if(!ptrs.size)tap=null};
cvs.addEventListener('pointerup',endP);cvs.addEventListener('pointercancel',endP);
cvs.addEventListener('wheel',e=>{e.preventDefault();const p=toWorld(e.clientX,e.clientY),f=Math.exp(-e.deltaY*.0015);V.s*=f;V.cx=p.x-(p.x-V.cx)/f;V.cy=p.y-(p.y-V.cy)/f;clampV()},{passive:false});
addEventListener('resize',resize);matchMedia('(prefers-color-scheme: dark)').addEventListener?.('change',readColors);
function setDest(p,label){if(S.phase!=='form'||S.tab!=='order'||!MD)return;const ai=label?null:addrAt(p.x,p.y);if(ai!==null)p={x:ADR.a[5*ai],y:ADR.a[5*ai+1]};S.dest={x:p.x,y:p.y};
 const st=label||(ai!==null?addrName(ai):streetAt(p.x,p.y));S.addr=st?(ai!==null||label?st:st+' · номер дома не указан'):'Точка на карте';ROUTE=null;render()}
function pickAddr(i){setDest({x:ADR.a[5*i],y:ADR.a[5*i+1]},addrName(i));V.s=1.1;V.cx=S.dest.x;const r=cvs.getBoundingClientRect(),st=$('#sheet').getBoundingClientRect().top-r.top;V.cy=S.dest.y+(CH/2-Math.max(60,st/2))/V.s;clampV()}
function zoom(f){const r=cvs.getBoundingClientRect(),st=$('#sheet').getBoundingClientRect().top-r.top,ay=Math.max(60,Math.min(CH,st)/2),ax=CW/2;const wx=(ax-CW/2)/V.s+V.cx,wy=(ay-CH/2)/V.s+V.cy;V.s/=f;V.cx=wx-(ax-CW/2)/V.s;V.cy=wy-(ay-CH/2)/V.s;clampV()}
function locate(){const fb=()=>{toast('Геолокация в прототипе недоступна — коснитесь карты, чтобы указать адрес');V.cx=S.dest.x;V.cy=S.dest.y;V.s=.5;clampV()};
 if(!navigator.geolocation)return fb();let done=false;const to=setTimeout(()=>{if(!done){done=true;fb()}},3500);
 try{navigator.geolocation.getCurrentPosition(pos=>{if(done)return;done=true;clearTimeout(to);const [S0,W0,N0,E0]=MD.bbox,la=pos.coords.latitude,lo=pos.coords.longitude;
  if(la>S0&&la<N0&&lo>W0&&lo<E0){const {x,y}=LL(la,lo);SHOW.me=true;setDest({x,y});V.cx=x;V.cy=y;V.s=.6;clampV();toast('Вы здесь · адрес доставки — ваше местоположение')}else{fb()}},
  ()=>{if(!done){done=true;clearTimeout(to);fb()}},{timeout:3000})}catch(e){if(!done){done=true;clearTimeout(to);fb()}}}
function drawMap(){readColors();resize();fetch('kg.json').then(r=>{if(!r.ok)throw 0;return r.json()}).then(d=>{MD=d;index();initFleet();
 fetch('kg_bld.json').then(r=>r.ok?r.json():null).then(b=>{if(b){for(const a of b)for(let i=3;i<a.length;i++)a[i]+=a[i-2];BLD=b;indexBld()}}).catch(()=>{});
 fetch('kg_addr.json').then(r=>r.ok?r.json():null).then(a=>{if(a){ADR=a;indexAddr()}}).catch(()=>{});
 const ah=MD.roads.find(r=>/Ахунбаева/.test(r[1])&&r.length>12)||MD.roads[0];const k=2+2*Math.floor((ah.length-2)/4);S.dest={x:ah[k],y:ah[k+1]};S.addr='улица Ахунбаева · точка на карте';
 V.s=Math.max(.2,CW/1700);V.cx=S.dest.x+CW*.15/V.s;V.cy=S.dest.y+(CH/2-Math.min(170,CH*.2))/V.s;ROUTE=null;clampV();render()}).catch(()=>toast('Не удалось загрузить карту'))}
function goCity(n){if(n==='kg'){const top=Math.max(160,CH*.33);V.s=Math.min(CW/MD.size[0],(top-50)/MD.size[1])*.98;V.cx=MD.size[0]/2;V.cy=MD.size[1]/2+(CH/2-(50+top)/2)/V.s;clampV();return}
 const bb=MD.cities[n];if(!bb)return;V.cx=(bb[0]+bb[2])/2;V.cy=(bb[1]+bb[3])/2;V.s=Math.min(CW/(bb[2]-bb[0]),CH*.45/(bb[3]-bb[1]))*1.1;V.cy+=CH*.2/V.s;clampV()}
