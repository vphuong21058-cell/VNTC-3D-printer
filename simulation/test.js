const S=require('/home/user/site/sim.js');
const run=(n,P)=>{let w={},bad=0,t=0;
 for(const m of P.moves){const L=Math.hypot(m.b.x-m.a.x,m.b.y-m.a.y,m.b.z-m.a.z),k=Math.max(2,Math.ceil(L/2));
  for(let i=0;i<=k;i++){const f=i/k,p={x:m.a.x+(m.b.x-m.a.x)*f,y:m.a.y+(m.b.y-m.a.y)*f,z:m.a.z+(m.b.z-m.a.z)*f,tool:m.tool};const g=S.gap(p);const key=g.a+' | '+g.b;if(!w[key]||g.d<w[key].d)w[key]={d:+g.d.toFixed(2),at:[p.x,p.y,p.z].map(v=>+v.toFixed(1)).join(' '),tool:p.tool};
  if(p.x<-.01||p.x>250.01||p.y<-15||p.y>237.01||p.z<-12||p.z>210)bad++;
  if(p.tool>=0&&p.y<25-.01&&Math.abs(p.x-S.CFG.dockX[p.tool])>.01)bad++}}
 console.log(n,'real',(P.length/60).toFixed(1),'min; moves',P.moves.length,'lines',P.lines.length,'changes',P.tools.length,'bad',bad);
 console.log(Object.entries(w).sort((a,b)=>a[1].d-b[1].d).slice(0,6).map(e=>e[0]+' '+JSON.stringify(e[1])).join('\n'));};
run('print',S.print());run('sixth',S.sixth());for(const i of[0,1,2,3,4,5])run('load'+i,S.load(i));run('air',S.air());
const s=S.idle();run('swap',S.swap(s,3));
for(const P of [S.print(),S.sixth(),S.load(5),S.load(1),S.air()])console.log('playback at 1x incl. rush', (()=>{let t=0,w=0;while(t<P.length){t+=.05*P.factor(t);w+=.05}return (w/60).toFixed(1)})(), Object.entries(P.ch).filter(([k,a])=>a.some((q,i)=>!isFinite(q[0]+q[1])||i&&q[0]<a[i-1][0])).map(e=>e[0]));
const P=S.sixth();const i=P.says.findIndex(q=>q.title.startsWith('Drive'));
