import json,base64,numpy as np
T=json.load(open('/home/user/m2/project/build_it.tab.txt')); m=json.load(open('/home/user/model2.json')); H=json.load(open('/home/user/head.json'))
SKIP={'voron_gantry','yudx_head','tools','tpu_front','tpu_back','usb_mount','usb_screws','usb_sockets'}
D={'+x':[1,0,0],'-x':[-1,0,0],'+y':[0,1,0],'-y':[0,-1,0],'+z':[0,0,1],'-z':[0,0,-1]}
mm=lambda v:float(v.split()[0]) if isinstance(v,str) else float(v)
order={};k=0
for i,s in enumerate(T['steps']):
  for q in s.get('moves',[]):
    a=q['add']
    for n in (a if isinstance(a,list) else [a]):
      f=q['from']; order[n]=(i,k,D[f] if isinstance(f,str) else f,[mm(v) for v in q.get('slide',[0,0,0])]); k+=1
shapes={};items=[];mats={}
def shp(j,key,s):
  if key not in shapes: shapes[key]=dict(p=s['positions'],n=s['normals'],i=s['indices'])
for b in m['bodies']:
  n=b['id'].split('#')[1]; base=n.split('[')[0]; mats[n]=b['matrix']
  if base in SKIP: continue
  o=order.get(n) or order.get(base)
  if not o: print('no step',n); o=(99,999,[0,0,1],[0,0,0])
  shp(m,b['shape'],m['shapes'][b['shape']]); items.append(dict(n=n,b=base,c=b.get('color') or '#aab0b6',s=b['shape'],M=b['matrix'],step=o[0],k=o[1],f=o[2],sl=o[3]))
R=np.array([[-1,0,0,0],[0,-1,0,22.0],[0,0,1,284.0],[0,0,0,1.]])
for b in H['bodies']:
  n=b['id'].split('#')[1]; M=np.array(b['matrix']).reshape(4,4).T; key='h'+b['shape']; shp(H,key,H['shapes'][b['shape']])
  if n.startswith('tool_'): A=np.eye(4);A[2,3]=210;M=A@M;g='toolbody'
  else: M=R@M;g='head'
  items.append(dict(n=n,b=g,c={'part_fan_mount':'#3c4248','front_cover':'#30353a','carriage_mount':'#3c4248','back_cover':'#30353a'}.get(n,'#5d636b'),s=key,M=M.T.reshape(-1).tolist(),step=0,k=0,f=[0,-1,0],sl=[0,0,0]))
wires=[]
def pt(p):
  if isinstance(p[0],str) and p[0] in mats:
    M=np.array(mats[p[0]]).reshape(4,4).T; return (M@np.array([*map(mm,p[1:]),1]))[:3].round(2).tolist()
  return [mm(v) for v in p]
for i,s in enumerate(T['steps']):
  for w in s.get('wires',[]):
    if s['title'].startswith('Extra'): continue
    via=[pt(v) for v in w.get('via') or []]; many=isinstance(w['from'][0],list); cs=w['color'] if isinstance(w['color'],list) else [w['color']]; d=mm(w['d'])
    F=w['from'] if many else [w['from']]; E=w['to'] if many else [w['to']]
    n=len(cs)
    for a in range(n):
      u=a/(n-1) if n>1 else 0
      if many: p0=(np.array(pt(F[0]))*(1-u)+np.array(pt(F[-1]))*u).tolist(); p1=(np.array(pt(E[0]))*(1-u)+np.array(pt(E[-1]))*u).tolist()
      else: p0,p1=pt(F[0]),pt(E[0])
      dv=[(p0[0]-pt(F[0])[0])]*1
      wires.append(dict(step=9.5 if i==9 and p0[2]>480 else i,c=cs[a],d=d,p=[p0]+[[v[0]+dv[0],v[1],v[2]] for v in via]+[p1]))
json.dump(dict(shapes=shapes,items=items,wires=wires),open('data.json','w'))
print(len(items),len(wires),sum(len(base64.b64decode(shapes[i['s']]['i']))//12 for i in items))
