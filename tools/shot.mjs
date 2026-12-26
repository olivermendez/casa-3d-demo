// node shot.mjs <carpeta> <ancho>x<alto> set:zona ...
import {chromium} from 'playwright-core'; import http from 'http'; import fs from 'fs'; import path from 'path'
const T={'.html':'text/html','.js':'text/javascript','.json':'application/json','.webp':'image/webp','.glb':'model/gltf-binary'}
const web=path.resolve('../web'); const srv=http.createServer((q,r)=>{const f=path.join(web,q.url.split('?')[0]==='/'?'index.html':q.url.split('?')[0]);if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':T[path.extname(f)]||'',"content-length":fs.statSync(f).size});fs.createReadStream(f).pipe(r)}).listen(0)
const [,,out,sz,...v]=process.argv,[w,h]=sz.split('x').map(Number); fs.mkdirSync(out,{recursive:true})
const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=metal','--enable-gpu','--ignore-gpu-blocklist']})
const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:1,hasTouch:w<600,isMobile:w<600}); p.on('console',m=>/error|warn/.test(m.type())&&console.log(m.type(),m.text().slice(0,900))); p.on('pageerror',e=>console.log('PAGEERR',e.message)); p.on('requestfailed',r=>console.log('REQFAIL',r.url()))
await p.addInitScript(()=>window.__test=1); const t=Date.now(); await p.goto('http://localhost:'+srv.address().port); await p.waitForFunction('window.__ready',null,{timeout:25000}); console.log('carga',Date.now()-t,'ms'); await p.waitForTimeout(1100)
for(const x of v){const[s,z]=x.split(':'); await p.evaluate(([s,z])=>{const c=window.__casa;if(c.s.cur!==z)c.go(z);c.setTime(s,true)},[s,z]); await p.waitForFunction('!window.__casa.s.fly',null,{timeout:15000}); await p.evaluate(s=>window.__casa.setTime(s,true),s); await p.waitForTimeout(1300); await p.screenshot({path:`${out}/${s}_${z}.png`}); }
console.log(JSON.stringify(await p.evaluate(()=>window.__casa.s))); await b.close(); srv.close()
