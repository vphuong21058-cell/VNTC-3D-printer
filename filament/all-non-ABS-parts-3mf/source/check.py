import zipfile,sys,json,re,numpy as np,trimesh,csv,os
from lxml import etree
from shapely.geometry import MultiPoint
z=zipfile.ZipFile(sys.argv[1]);assert z.testzip() is None
N='{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}'
r=etree.fromstring(z.read('3D/3dmodel.model'),etree.XMLParser(huge_tree=True));c=etree.fromstring(z.read('Metadata/model_settings.config'));cfg=json.loads(z.read('Metadata/project_settings.config'))
O={};W={}
for o in r.iter(N+'object'):
    m=o.find(N+'mesh')
    if m is not None:
        v=np.array([[float(a.get(k)) for k in'xyz'] for a in m.iter(N+'vertex')]);t=np.array([[int(a.get(k)) for k in('v1','v2','v3')] for a in m.iter(N+'triangle')]);O[o.get('id')]=trimesh.Trimesh(v,t,process=True)
    else: W[o.get('id')]=(o.get('name'),o.find('.//'+N+'component').get('objectid'))
inst={}
for i in r.iter(N+'item'): inst.setdefault(i.get('objectid'),[]).append(np.array([float(x) for x in i.get('transform').split()]).reshape(4,3))
md=lambda e:{m.get('key'):m.get('value') for m in e.findall('metadata')}
meta={o.get('id'):(md(o),md(o.find('part'))) for o in c.findall('object')}
rows=[x for x in csv.DictReader(open('/mnt/project-files/filament/filament-weights.csv')) if x['Material']=='PETG'];bad=0
bysrc={}
for x in rows: bysrc.setdefault(os.path.basename(x['File']),[]).append(x)
seen={};cnt={}
for i,(n,mid) in W.items():
    src=meta[i][1]['source_file'];stage=re.search(r'\((?:stage )?(\w+)',n)[1]
    x=[q for q in bysrc[src] if q['Stage'].startswith(stage.capitalize())];assert len(x)==1,(n,src);x=x[0];seen[x['File']]=x;cnt[x['File']]=cnt.get(x['File'],0)+1
    a=trimesh.load('/mnt/project-files/filament/'+x['File']);b=O[mid]
    ok=abs(a.volume-b.volume)<1e-3*abs(a.volume) and abs(a.area-b.area)<1e-3*a.area and len(inst[i])==1 and len(a.faces)==len(b.faces) and b.is_watertight==a.is_watertight and meta[i][0]['extruder']==('1' if x['Color']=='Black' else '2') and meta[i][0]['wall_loops']==('4' if x['Settings']=='Strong' else '3')
    if not ok: bad+=1;print('BAD',n,a.volume,b.volume,len(a.faces),len(b.faces),a.is_watertight,b.is_watertight)
assert all(cnt[k]==int(v['Copies']) for k,v in seen.items()) and len({n for n,_ in W.values()})==len(W)
print('objects',len(W),'files covered',len(seen),'of',len(rows),'pieces',sum(map(len,inst.values())),'mismatches',bad)
P=c.findall('plate');cols=5;os.makedirs('plates2',exist_ok=True);tot=0;mg=99;me=99
for k,p in enumerate(P):
    pm=md(p);ox,oy=(k%cols)*312,-(k//cols)*312;ms=[];hu=[]
    for a in p.findall('model_instance'):
        d=md(a);T=inst[d['object_id']][int(d['instance_id'])];m=O[W[d['object_id']][1]].copy();m.vertices=m.vertices@T[:3]+T[3]-[ox,oy,0];ms.append(m);hu.append(MultiPoint(m.vertices[:,:2]).convex_hull);tot+=1
    q=trimesh.util.concatenate(ms);b=q.bounds;me=min(me,b[0][0],b[0][1],260-b[1][0],260-b[1][1]);assert abs(b[0][2])<1e-3 and all(abs(m.bounds[0][2])<1e-3 for m in ms) and b[1][2]<250
    for i in range(len(hu)):
        for j in range(i): mg=min(mg,hu[i].distance(hu[j]))
    q.export(f'plates2/{k+1:02d}.stl')
print('plates',len(P),'placed',tot,'min edge margin %.1f min gap %.1f'%(me,mg));print(cfg['printer_settings_id'],cfg['filament_settings_id'],cfg['nozzle_temperature'],cfg['printable_area'],len(cfg))
