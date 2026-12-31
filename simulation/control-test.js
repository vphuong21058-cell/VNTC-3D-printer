const D=process.argv[2]||'/home/user/site/';const S=require(D+'sim.js');const {Control}=require(D+'control.js');
let bad=0;const ok=(n,c,x='')=>{if(!c)bad++;console.log(c?'ok  ':'FAIL',n,x)};
const mk=()=>new Control();let worst={d:9};
const run=(c,cap=20000)=>{let n=0;while(c.busy&&n++<cap){c.tick(.05);const s=c.state();const g=S.gap(s);if(c.moving&&g.d<worst.d)worst={d:g.d,a:g.a,b:g.b,x:s.x,y:s.y,z:s.z,tool:s.tool}}if(n>=cap)ok('stuck',0)};
const near=(a,b)=>Math.abs(a-b)<.02;
let c=mk();c.send('G1 X100');ok('unhomed move refused',/home first/.test(c.error));c.send('T0');ok('unhomed tool',/Home/.test(c.error));
c.send('G28');run(c);let s=c.state();ok('home',s.homed&&near(s.z,10));
c.send('T0');ok('cold tool refused',/Heat T0/.test(c.error));
c.send('G1 X300');ok('range',/out of range/.test(c.error));c.send('G1 X100 Y100 Z20 F6000');run(c);s=c.state();ok('move',near(s.x,100)&&near(s.y,100)&&near(s.z,20));
c.send('G1 E5');ok('no tool extrude',/Pick up/.test(c.error));
c.send('M104 T0 S240\nT0');run(c);s=c.state();ok('pick T0',s.tool===0&&near(s.x,100)&&near(s.y,100),JSON.stringify([s.x,s.y,s.z,c.error]));
c.send('G1 Y0');ok('dock hit refused',/would hit/.test(c.error),c.error);
c.send('G1 Y25');run(c);ok('Y25 allowed',near(c.state().y,25));
c.send('G1 Y120 Z.6');run(c);c.send('G1 X150',{lay:0});run(c);c.send('G1 X20',{jog:1,lay:1});run(c);ok('lays line',c.lines.length===1,c.error);
c.send('G1 X240 Z.3');run(c);c.send('G1 X10 Y60',{jog:1});run(c);console.log('   near fork:',c.error,c.state().x,c.state().y);
c.send('G1 Z-2');ok('bed',/bed/.test(c.error));
c.send('CLEAN_NOZZLE');run(c);ok('clean',!c.error,c.error);
c.send('T3');ok('T3 cold',/Heat T3/.test(c.error));
for(const i of[1,2,3,4,5])c.send(`M104 T${i} S${S.TOOLS[i].temp}`);ok('power limit waits',!!c.block,c.block&&c.block.text);run(c);ok('all targets',[1,2,3,4,5].every(i=>c.goal['T'+i]>0));
for(const i of[5,1,4,2,3])c.send('T'+i);run(c);ok('5 changes',c.state().tool===3,c.error);
c.send('G1 E-5');ok('gear note',c.log.some(l=>/opens the gears/.test(l.text)));run(c);ok('gear open',c.state().c.gear===1);c.send('G91\nG1 E6\nG90');run(c);ok('gear closed',c.state().c.gear===0,c.error);
c.send('BED_LEVEL');run(c);ok('level',c.state().tool===-1&&!c.error,c.error);
c.send('M141 S70');ok('chamber cap',c.goal.chamber===45&&c.air==='HEAT');c.send('AIR_MODE MODE=COOL');ok('cool',c.goal.chamber===0);
c.send('M104 T0 S400');ok('hot cap',/265/.test(c.error));c.send('FOO');ok('unknown',/Unknown/.test(c.error));c.send('G1 Xabc');ok('garbage',!!c.error,c.error);
// stop in the middle of a dock move, every tool state
c.send('T5');let hits=0;for(let k=0;k<400&&!(c.state().y<0);k++)c.tick(.05);c.send('M112');s=c.state();ok('stop in dock',c.stopped&&s.y<0&&c.goal.T0===0,s.y+' tool '+s.tool);c.send('G28');ok('stopped refuses',/Restart/.test(c.error));
c.send('FIRMWARE_RESTART\nM104 T5 S225\nG28');run(c);ok('home after stop',c.state().homed&&c.state().tool===-1,c.error);
// restore, clear
c.send('T5');run(c);const c2=new Control(JSON.parse(JSON.stringify(c.save())));ok('restore',c2.state().tool===5&&c2.state().homed);c.clearBed();ok('clear',c.P.lines.length===0);
// random jogging never overlaps
let r=7;const rnd=()=>(r=(r*16807)%2147483647)/2147483647;let ref=0;for(let i=0;i<400;i++){const a='XYZ'[Math.floor(rnd()*3)],d=[1,10,50][Math.floor(rnd()*3)]*(rnd()<.5?-1:1);c.error='';c.send(`G1 ${a}${d} F6000`,{jog:1});if(/hit/.test(c.error))ref++;run(c)}
ok('400 random jogs',worst.d>0,JSON.stringify(worst)+' refused '+ref);console.log('bad',bad);
