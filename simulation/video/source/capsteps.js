module.exports=async(p,shot,ok)=>{
const cold=async(o={})=>p.evaluate(o=>{for(const k in P.st){const v=P.st[k];if(v&&typeof v.temperature==='number'&&'target'in v){v.target=o[k]?.[1]??0;v.temperature=o[k]?.[0]??26+Math.random()*.6}}draw()},o);
const V=o=>p.evaluate(o=>{Object.assign(P.st.save_variables.variables,o);draw()},o);
await p.evaluate(()=>go("ctl","cal"));await p.waitForTimeout(300);await ok('Practise');await p.waitForTimeout(2500);
await p.evaluate(()=>{const m=P.st.bed_mesh;if(m){m.probed_matrix=[[]];m.mesh_matrix=[[]]}const s=document.createElement('style');s.textContent='#cDemo,#toast,.toast{display:none!important}';document.head.append(s)});await cold();
const S=async(n,o)=>{await cold(o);await shot(n)};
await S('list0');
await p.evaluate(()=>go("ctl","check"));await S('mot0');
let i=1;for(const n of['X (back left)','Y (back right)','Z','Z1','Z2','Z3','Extruder']){await ok(n);await S('mot'+i++)}
await V({ok_motors:1});await p.evaluate(()=>{sub_="s";sw={x:"open",y:"open",z:"open"};draw()});await S('sw0');
await p.evaluate(()=>{sw={x:"TRIGGERED",y:"open",z:"open"};draw()});await S('swx');
await p.evaluate(()=>{sw={x:"open",y:"TRIGGERED",z:"open"};draw()});await S('swy');
await p.evaluate(()=>{sw={x:"open",y:"open",z:"TRIGGERED"};draw()});await S('swz');
await V({ok_switches:1});await p.evaluate(()=>{sub_="h";draw()});await S('heat0');
await S('heat1',{heater_bed:[33,40]});await V({ok_bed:1});await S('heat2',{heater_bed:[39,0],extruder:[34,40]});
await V({ok_t0:1,ok_t1:1,ok_t2:1});await S('heat3',{extruder3:[36,40]});
await V({ok_t3:1,ok_t4:1,ok_t5:1,ok_chamber:1,ok_dryer:1});await S('heat4');
await p.evaluate(()=>go("ctl","cal"));await S('list1');
await p.evaluate(()=>go("ctl","belt"));await S('belt');
await V({ok_belts:1});await p.evaluate(()=>go("ctl","heat"));await S('pid0');
await S('pid1',{heater_bed:[71,80]});await V({pid_heater_bed:1});await S('pid2',{extruder:[198,230]});
await V({pid_extruder:1,pid_extruder1:1,pid_extruder2:1,pid_extruder3:1,pid_extruder4:1,pid_extruder5:1});
await p.evaluate(()=>{sub_="T0";go("ctl","dock")});await S('dock0');
await p.evaluate(()=>{sub_="T0";jog=.1;draw()});await S('dock1');
await V({t0_dock_x:1,t0_dock_y:1});await p.evaluate(()=>{sub_="T1";jog=1;draw()});await S('dock2');
await V(Object.fromEntries([0,1,2,3,4,5].map(i=>[`t${i}_dock_x`,1])));await p.evaluate(()=>{P.st["gcode_macro _VNTC"].docks_calibrated=true;sub_="T5";draw()});await S('dock3');
await p.evaluate(()=>{sub_="T0";P.st["gcode_macro _TOOL"].current=0;go("ctl","height");sub_="T0";draw()});const hot={extruder:[220,220]};await S('hgt0',hot);
await V({ok_height:1});await p.evaluate(()=>{sub_="T1";P.st["gcode_macro _TOOL"].current=1;draw()});await S('hgt1',{extruder1:[220,220]});
await V(Object.fromEntries([1,2,3,4,5].map(i=>[`t${i}_offset_z`,1])));await p.evaluate(()=>{P.st["gcode_macro _TOOL"].current=-1;go("ctl","cal")});await S('list2');
await p.evaluate(()=>go("ctl","ext"));await S('ext');await V({rotation_distance:22});
await p.evaluate(()=>{go("ctl","offs");P.st["gcode_macro _TOOL"].current=1;sub_="T1";draw()});await S('offs0',{extruder:[220,220],extruder1:[220,220],heater_bed:[60,60]});
await p.evaluate(()=>{vals.ox=3;vals.oy=-2;draw()});await S('offs1',{extruder1:[220,0]});
await V(Object.fromEntries([1,2,3,4,5].map(i=>[`t${i}_offset_x`,1])));await p.evaluate(()=>{P.st["gcode_macro _TOOL"].current=-1;go("ctl","cal")});await S('list3');await p.evaluate(()=>{P.st.configfile.settings.vntc_touch={};go('ctl','height');sub_='T0';draw();document.querySelector('#stB').parentElement.scrollTop=1e4});await S('tch0',{extruder:[200,200],heater_bed:[60,60]});await V(Object.fromEntries([0,1,2,3,4,5].map(i=>[`t${i}_touch`,.6])));await p.evaluate(()=>{document.querySelector('#stB').parentElement.scrollTop=1e4});await S('tch1');
}
