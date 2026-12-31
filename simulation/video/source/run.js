// node run.js shot t1,t2,...   |  node run.js render from to
const {chromium}=require('/opt/node-tools/node_modules/playwright');const http=require('http'),fs=require('fs'),path=require('path');
const D='/home/user/film/',T={js:'text/javascript',html:'text/html',json:'application/json',png:'image/png',svg:'image/svg+xml',woff2:'font/woff2'};
const srv=http.createServer((q,r)=>{const u=q.url.split('?')[0];if(q.method==='POST'){const b=[];q.on('data',c=>b.push(c)).on('end',()=>{fs.writeFileSync(D+'frames/'+path.basename(u),Buffer.concat(b));r.end()});return}
 const f=D+(u==='/'?'index.html':u.slice(1));if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':T[f.split('.').pop()]||'text/plain'});fs.createReadStream(f).pipe(r)}).listen(0,async()=>{
const [,,mode,a,b]=process.argv;fs.mkdirSync(D+'frames',{recursive:true});fs.mkdirSync(D+'shots',{recursive:true});
const B=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await B.newPage({viewport:{width:1920,height:1080}});
p.on('console',m=>{if(m.type()=='error')console.log('ERR',m.text())});p.on('pageerror',e=>console.log('PAGEERR',e.message));
await p.goto('http://127.0.0.1:'+srv.address().port+'/?fps='+(process.env.FPS||30));await p.waitForFunction(()=>window.ready,null,{timeout:60000});
if(mode==='info')console.log(JSON.stringify(await p.evaluate(()=>({total,times}))));
if(mode==='shot')for(const t of a.split(',')){const s=Date.now();const d=await p.evaluate(async t=>{const b=await shotAt(t,.9);return new Promise(r=>{const f=new FileReader();f.onload=()=>r(f.result);f.readAsDataURL(b)})},+t);fs.writeFileSync(D+'shots/'+t+'.jpg',Buffer.from(d.split(',')[1],'base64'));console.log(t,Date.now()-s,'ms')}
if(mode==='render'){const S=Date.now();let n=0;for(let i=+a;i<+b;i++){if(fs.existsSync(D+'frames/'+String(i).padStart(5,'0')+'.jpg'))continue;await p.evaluate(i=>save(i),i);n++}console.log(a,b,n,((Date.now()-S)/1000).toFixed(0)+'s')}
await B.close();srv.close()});
