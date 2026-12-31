import json,base64,re,numpy as np
def load(f):
  m=json.load(open(f)); S={k:(np.frombuffer(base64.b64decode(s['positions']),'<f4').reshape(-1,3),np.frombuffer(base64.b64decode(s['normals']),'<f4').reshape(-1,3),np.frombuffer(base64.b64decode(s['indices']),'<u4')) for k,s in m['shapes'].items()}
  return [(b['id'].split('#')[1],b.get('color') or '#aab0b6',S[b['shape']],np.array(b['matrix']).reshape(4,4).T) for b in m['bodies']]
B=load('/home/user/model.json'); H=load('/home/user/head.json')
JUNK=('screw','thermostats','feet','voron_gantry','yudx_head','hinge_pins','camera_bolts','tpu_nut','tpu_lever_pin','screen_spacers','tilt_bolt')
def grp(n):
  b=n.split('[')[0]
  if any(j in n for j in JUNK) : return None
  if b in('dock_rail',): return 'gz'
  if b in('docks','dock_blocks','dock_knobs'): return 'dock' if n.endswith('[0]') else None
  if b=='tools': return None
  if b=='tube_holders': return 'holder' if n.endswith('[0]') else None
  if b in('tpu_front','tpu_back'): return None
  if b in('tpu_sink','tpu_block','tpu_nozzle','tpu_heater'): return 'tpuhot'
  if b=='right_door': return 'doorR'
  if b=='left_door': return 'doorL'
  if b=='waste_bin': return 'bin'
  if b in('air_flap','flap_pin'): return 'flap'
  if b=='shutter': return 'shutter'
  if b in('lid','visor_front','visor_right','visor_left','lid_handle') or b.startswith('hood_') or b=='hinge_leaves': return 'lid'
  if b in('dryer_lid','dryer_handle'): return 'dlid'
  if 'spools' in b: return 'spool' if n=='orange_spools[0]' else None
  if b in('right_pad','left_pad','right_window','left_window','riser_panels','riser_window','riser_left'): return 'panels'
  if b in('rack_front','rack_sides','front_trims','side_trims'): return 'rackwalls'
  if b=='chamber_heaters': return 'chheat'
  if b=='dryer_heater': return 'drheat'
  if b in('touchscreen',): return 'screen'
  if b=='light_strips': return 'lights'
  if b=='voron_bed': return 'bed'
  if b in('filter_back','filter_door','filter_top','filter_bottom','filter_ends','filter_baffle'): return 'filterbox'
  if b in('chamber_back','back_insulation','heater_jacket','heater_duct'): return 'back'
  return 'static'
GL={'#cfe3ea','#b9d3dc','#9fb4bd'}
METAL={'#5d636b','#c3c8cc','#6b7078','#aeb4ba','#aab0b6','#b9bdc2','#c9a24b','#8d9399','#8b9199'}
G={}
def add(g,c,sh,M):
  p,n,i=sh; clear='c' if c in GL else 'm' if c in METAL and g!='toolbody' else ''
  q=p@M[:3,:3].T+M[:3,3]; nn=n@M[:3,:3].T
  if np.linalg.det(M[:3,:3])<0: i=i.reshape(-1,3)[:,::-1].reshape(-1)
  G.setdefault((g,clear),[]).append((q,nn,i,c))
I=np.eye(4)
for n,c,sh,M in B:
  g=grp(n)
  if g is None: continue
  M=M.copy()
  if g=='dock': M[0,3]+=110         # unit: dock X 0
  if g=='holder': M[0,3]+=110; M[1,3]+=138
  if g=='tpuhot': M[0,3]-=110; M[1,3]+=138
  if g=='spool': M=I.copy()
  add(g,c,sh,M)
F=np.diag([1,-1,1,1.]) .astype(float); 
# head: assembly front is +Y; ours faces -Y.  Rotate 180 about Z (x symmetric), nozzle at 0,0,z202
R=np.array([[-1,0,0,0],[0,-1,0,22.0],[0,0,1,284.0],[0,0,0,1.]])
for n,c,sh,M in H:
  if n.startswith('tool_'):
    T=I.copy(); T[2,3]=210; add('toolbody','#5d636b',sh,T@M)
  else: add('head',{'part_fan_mount':'#3c4248','front_cover':'#30353a','carriage_mount':'#3c4248','back_cover':'#30353a'}[n],sh,R@M)
out=[];tot=0
for (g,clear),L in G.items():
  P=np.concatenate([l[0] for l in L]);N=np.concatenate([l[1] for l in L]);C=[];X=[];o=0
  for q,nn,i,c in L:
    X.append(i+o);o+=len(q);C.append(np.tile([int(c[k:k+2],16) for k in(1,3,5)],(len(q),1)))
  X=np.concatenate(X).astype('<u4');C=np.concatenate(C).astype('u1'); pal,ix=np.unique(C,axis=0,return_inverse=True); ix=ix.reshape(-1).astype('u1')
  lo,hi=P.min(0),P.max(0); s=(hi-lo).max()/65535
  Q=np.round((P-lo)/s).astype('<u2'); N8=np.clip(np.round(N*127),-127,127).astype('i1')
  e=lambda a:base64.b64encode(a.tobytes()).decode()
  small=len(P)<65536
  out.append(dict(g=g,clear=clear=='c',metal=clear=='m',n=len(P),lo=lo.round(3).tolist(),s=float(s),p=e(Q),nm=e(N8),pal=pal.reshape(-1).tolist(),c=e(ix),i=e(X.astype('<u2') if small else X),w=2 if small else 4)); tot+=len(X)//3
  print(g,clear,len(X)//3,lo.round(1).tolist(),hi.round(1).tolist())
import os
os.makedirs('/home/user/site',exist_ok=True)
json.dump(out,open('/home/user/site/machine.json','w'),separators=(',',':'))
print(tot,os.path.getsize('/home/user/site/machine.json'))
for n,c,sh,M in B:
  if 'spool' in n and 'm3' not in n: print(n,M[:3,3])

for n,c,sh,M in B:
  if n.startswith('touchscreen'):
    for p in ([-54,-7.95,32.4],[54,-7.95,32.4],[54,-7.95,-32.4],[-54,-7.95,-32.4]): print('screen',(M@np.array([*p,1]))[:3].round(2).tolist())
