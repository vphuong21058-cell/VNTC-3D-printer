const D='/home/user/site/',S=require(D+'sim.js'),G=require(D+'gcode.js'),fs=require('fs');let bad=0;const ok=(n,c,x='')=>{if(!c)bad++;console.log(c?'ok  ':'FAIL',n,x)};
(async()=>{
const go=async(f,o)=>{const t0=Date.now(),b=fs.readFileSync(f),x=await G.open(b.buffer.slice(b.byteOffset,b.byteOffset+b.length),f),r=await G.parse(x),t1=Date.now(),P=G.plan(r,o),t2=Date.now();
 let w={d:99},jump=0,pv=null;const N=6000;for(let i=0;i<=N;i++){const t=P.length*i/N,s=P.state(t),g=S.gap(s);if(g.d<w.d)w={...g,t,p:[s.x,s.y,s.z,s.tool]};if(![s.x,s.y,s.z].every(Number.isFinite))jump++}
 let j=0;for(let i=1;i<P.parts.length;i++){const t=P.parts[i].t0,a=P.state(t-1e-6),c=P.state(t+1e-6);if(Math.hypot(a.x-c.x,a.y-c.y,a.z-c.z)>.05||a.tool!==c.tool)j++}
 let c=0,q=null;for(let i=0;i<4000;i++){const t=P.parts[0].P.length+3+i*.01,s=P.state(t);if(q&&Math.hypot(s.x-q.x,s.y-q.y)>3.2)c++;q=s}
 console.log(f.split('/').pop(),'parse',t1-t0,'plan',t2-t1,'ms; moves',r.n,'strokes',P.segs.n,'layers',P.layers,'tools',P.tools,'changes',P.changes||0,'print',(( P.printEnd-P.parts[0].P.length)/60).toFixed(1),'min, bed',P.bed,'heat',JSON.stringify(r.heat),'box',Object.values(P.box).map(v=>+v.toFixed(1)).join(' '),'mm fil',JSON.stringify(P.used));for(const m of P.warn)console.log('   !',m);
 ok('no hit',w.d>0,w.d.toFixed(2)+' '+w.a+'/'+w.b);ok('continuous',!j&&!c&&!jump,[j,c,jump]);return P};
const A=process.argv.slice(2);for(const f of A)await go(f);
if(!A.length){
const H='/home/user/gc/';const p=await go(H+'badge.gcode');ok('three tools',p.tools.length===3);await go(H+'arcs.gcode');await go(H+'old.gcode',{tool:5});
const bad2=async(n,t,re)=>{try{G.plan(await G.parse(t));ok(n,0,'accepted')}catch(e){ok(n,e.friendly&&re.test(e.message),e.message)}};
await bad2('empty','hello',/No moves/);await bad2('travel only','G28\nG1 X10 Y10\nG1 X20',/never lays/);await bad2('big','G1 X0 Y0 Z.2\nG1 X260 E5\nG1 Y200 E9',/room for/);await bad2('T9','T9',/T9/);
for(const [n,b,re]of[['bgcode',Buffer.from('GCDE\1\0\0'),/binary/],['stl',Buffer.from('solid x'),/3D model/],['zip',Buffer.from('PK\3\4zz'),/damaged/]])try{await G.open(new Uint8Array(b).buffer,n);ok(n,0)}catch(e){ok(n,re.test(e.message),e.message)}
// Cura and Bambu style by hand; relative/absolute; arc radius; no spaces
let r=await G.parse('G28\nM190 S60\nM109 S205\nG1 X5 Y2 Z.3 F3000\nG1 X100 E10\nG92 E0\n;LAYER:0\n;TYPE:WALL-OUTER\nG0F6000X100Y100Z.2\nG1F1500X120E1\nG1Y120E2\nG1X100E3\nG1Y100E4\n;LAYER:1\nG0Z.4\nG1X120E5\n;TIME\nG91\nG1 E-2\nG1 Z10\nG90\nG1 X0 Y230\nM104 S0\n');let q=G.plan(r);ok('cura',q.layers===2&&q.segs.n===5&&q.bed===60&&r.heat[0]===205&&q.box.y0===100,q.segs.n);
r=await G.parse('; FEATURE: Custom\nG1 X0 Y0 Z.3 E9\nG1 X50 E9\n; CHANGE_LAYER\n; FEATURE: Outer wall\nM83\nG1 X100 Y100 F9000 Z.2\nT1000\nG3 X120 Y100 R10 E.5\nG2 X120 Y100 I-10 J0 E1\n');q=G.plan(r);let L=0;for(let i=1;i<r.n;i++)L+=Math.hypot(r.X[i]-r.X[i-1],r.Y[i]-r.Y[i-1]);ok('arcs',Math.abs(L-Math.PI*30)<.7,L);
}
console.log('bad',bad)})().catch(e=>{console.log(e);process.exit(1)});
