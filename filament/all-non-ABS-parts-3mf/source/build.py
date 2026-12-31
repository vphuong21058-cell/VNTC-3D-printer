import trimesh,glob,os,csv,json,math,re,zipfile,sys,numpy as np
from xml.sax.saxutils import escape
from collections import OrderedDict,defaultdict
np.set_printoptions(suppress=True)
F='/mnt/project-files/filament/'; PR='/home/user/orcaslicer/orcaslicer/resources/profiles/Anycubic/'
OUT=sys.argv[1]
TR=trimesh.transformations.rotation_matrix
rx=lambda s:TR(s*np.pi/2,[1,0,0]); ry=lambda s:TR(s*np.pi/2,[0,1,0])
POSE={'yudx_401':rx(-1),'yudx_402':ry(-1),'yudx_403':rx(-1),'yudx_405':rx(1),'yudx_406':rx(-1),'yudx_407':rx(-1),'yudx_408':rx(-1),'yudx_409':rx(1),'yudx_411':rx(1),
 'upgrade_hinge_leaf':rx(-1),'upgrade_front_cable_tray':rx(1),'upgrade_waste_bin_rail':rx(1)}
SUP=['yudx_401','yudx_402','yudx_405','yudx_407','yudx_408','yudx_412','upgrade_hinge_base','upgrade_hinge_leaf','upgrade_camera_housing','upgrade_waste_bin_QTY','upgrade_vent_body','upgrade_usb_mount']
BRIM=['vntc_trim','upgrade_usb_mount','upgrade_air_flap','upgrade_lid_handle','upgrade_front_cable_tray','upgrade_chute']
HOT=['yudx_40','yudx_411','yudx_412','upgrade_dock_','upgrade_tube_holder','upgrade_tpu_extruder','upgrade_tpu_tool','upgrade_tpu_hand','upgrade_tpu_pressure','upgrade_nozzle_switch','upgrade_chute','upgrade_purge','vntc_trim_box','upgrade_camera_housing']
WAIT=['upgrade_screen_back_frame','upgrade_screen_front_frame','upgrade_screen_spacer','upgrade_camera_','upgrade_usb_mount']
has=lambda n,L:any(n.startswith(x) for x in L)
rows=[r for r in csv.DictReader(open(F+'filament-weights.csv')) if r['Material']=='PETG']
files={os.path.relpath(p,F) for p in glob.glob(F+'print-at-home-in-PETG/**/*.stl',recursive=True)}
assert {r['File'] for r in rows}==files and len(rows)==len(files),(files^{r['File'] for r in rows})
parts=[]
for r in rows:
    b=os.path.basename(r['File'])[:-4]; q=int(re.search(r'_QTY(\d+)$',b)[1]); assert q==int(r['Copies']),b
    m=trimesh.load(F+r['File']); vol=m.volume; ext=sorted(m.extents)
    for k,T in POSE.items():
        if b.startswith(k): m.apply_transform(T)
    if b.startswith('vntc_trim_side'): m.apply_transform(TR(np.pi/4,[0,0,1]))
    c=m.bounds.mean(0); m.apply_translation(-c); c=None
    st=r['Stage'].split()[0]; hot=st=='5' or has(b,HOT); wait=has(b,WAIT)
    base=re.sub(r'_QTY\d+$','',b)
    tag='ASA-LATER' if hot else 'PETG'
    parts.append(dict(b=b,base=base,q=q,m=m,st=st,hot=hot,wait=wait,color=r['Color'],strong=r['Settings']=='Strong',src=r['File'],vol=vol,ext=ext,
      name=f"{base} ({'extra' if st=='Extras' else 'stage '+st}, {q} pc{'s' if q>1 else ''})",g=float(r['Grams each'])))
# ---- packing (bottom-left over candidate points)
BED=260;AR=240;GAP=9
def pack(items):
    plates=[]
    for p,w,h in sorted(items,key=lambda t:(-max(t[1],t[2]),-t[1]*t[2],t[0]['b'])):
        best=None
        for pi,pl in enumerate(plates):
            xs={0}|{a[0]+a[2]+GAP for a in pl}; ys={0}|{a[1]+a[3]+GAP for a in pl}
            for ro in (0,1):
                W,H=(h,w) if ro else (w,h)
                for y in ys:
                    for x in xs:
                        if x+W>AR+1e-6 or y+H>AR+1e-6: continue
                        if any(x<a[0]+a[2]+GAP-1e-6 and a[0]<x+W+GAP-1e-6 and y<a[1]+a[3]+GAP-1e-6 and a[1]<y+H+GAP-1e-6 for a in pl): continue
                        s=(pi,y+H,x,ro)
                        if best is None or s<best[0]: best=(s,pi,(x,y,W,H,p,ro))
            if best: break
        if best: plates[best[1]].append(best[2])
        else:
            assert max(w,h)<=AR,p['b']; plates.append([(0,0,w,h,p,0)])
    out=[]
    for pl in plates:
        X=max(a[0]+a[2] for a in pl);Y=max(a[1]+a[3] for a in pl)
        out.append([(a[4],a[5],BED/2-X/2+a[0]+a[2]/2,BED/2-Y/2+a[1]+a[3]/2) for a in pl])
    return out
G=OrderedDict()
SN={'1':'Stage 1','2':'Stage 2 Rack','3':'Stage 3 Chute','5':'Stage 5 Dryer','6':'Stage 6 Tools 5-6','Extras':'Extra'}
for p in sorted(parts,key=lambda p:(p['st'],p['wait'],not p['hot'],p['color'])):
    k=(p['st'],p['wait'],p['hot'],p['color'],'diag' if p['b'].startswith('vntc_trim_side') else '')
    G.setdefault(k,[]).append(p)
plates=[]
for k,ps in G.items():
    st,wait,hot,col,d=k
    if d:
        p=ps[0];u=np.array([-1,1])/math.sqrt(2)
        res=[[(p,0,*(130+u*o)) for o in (-36,-12,12,36)]]
    else: res=pack([(p,p['m'].extents[0],p['m'].extents[1]) for p in ps for _ in range(p['q'])])
    for i,pl in enumerate(res):
        nm=f"{SN[st]} - {col}"+(" - ASA LATER" if hot else "")+(" - MEASURE FIRST" if wait else "")+(f" - {i+1} of {len(res)}" if len(res)>1 else "")+(" - long trims" if d else "")
        plates.append((nm,pl))
for i,(n,pl) in enumerate(plates): plates[i]=(f"{i+1:02d} {n}",pl)
assert len(plates)<=36
cols=math.ceil(math.sqrt(len(plates)));S=BED*1.2
if round(math.sqrt(len(plates)))>=math.sqrt(len(plates)): cols=round(math.sqrt(len(plates)))
num=defaultdict(int);objs=[]
idn=100;ps_x=[]
for pi,(n,pl) in enumerate(plates):
    ox,oy=(pi%cols)*S,-(pi//cols)*S;L=[]
    for p,ro,x,y in pl:
        t="0 1 0 -1 0 0 0 0 1" if ro else "1 0 0 0 1 0 0 0 1"
        idn+=1;num[p['src']]+=1;k=num[p['src']];sg='extra' if p['st']=='Extras' else 'stage '+p['st']
        nn=f"{p['base']} ({sg})" if p['q']==1 else f"{p['base']} {k} of {p['q']} ({sg})"
        o=dict(p,id=2*len(objs)+2,mid=2*len(objs)+1,name=nn,inst=[(t,x+ox,y+oy)]);objs.append(o);L.append((o['id'],0,idn))
    ps_x.append((n,L))
for p in parts: assert num[p['src']]==p['q']
srcparts=parts;parts=objs
# ---- xml
f=lambda v:('%.5f'%v).rstrip('0').rstrip('.') or '0'
X=['<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021">\n <metadata name="Application">BambuStudio-01.10.01.50</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <metadata name="Title">VNTC I - all non-ABS printed parts</metadata>\n <metadata name="License">GPL-3.0 (Voron and YUDX parts)</metadata>\n <resources>\n']
for p in parts:
    m=p['m']
    X.append(f'  <object id="{p["mid"]}" name="{escape(p["base"])}" type="model">\n   <mesh>\n    <vertices>\n')
    X+=[f'     <vertex x="{f(a)}" y="{f(b)}" z="{f(c)}"/>\n' for a,b,c in m.vertices]
    X.append('    </vertices>\n    <triangles>\n')
    X+=[f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>\n' for a,b,c in m.faces]
    X.append(f'    </triangles>\n   </mesh>\n  </object>\n  <object id="{p["id"]}" name="{escape(p["name"])}" type="model">\n   <components>\n    <component objectid="{p["mid"]}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n   </components>\n  </object>\n')
X.append(' </resources>\n <build>\n')
for p in parts:
    for t,x,y in p['inst']: X.append(f'  <item objectid="{p["id"]}" transform="{t} {f(x)} {f(y)} {f(p['m'].extents[2]/2)}" printable="1"/>\n')
X.append(' </build>\n</model>\n')
M=['<?xml version="1.0" encoding="UTF-8"?>\n<config>\n']
md=lambda k,v,i=4:' '*i+f'<metadata key="{k}" value="{escape(str(v),{chr(34):"&quot;"})}"/>\n'
for p in parts:
    s=dict(wall_loops=4,top_shell_layers=5,bottom_shell_layers=5,sparse_infill_density='40%') if p['strong'] else dict(wall_loops=3,top_shell_layers=4,bottom_shell_layers=4,sparse_infill_density='15%')
    if p['base']=='upgrade_cable_clip': s['sparse_infill_density']='100%'; s['sparse_infill_pattern']='zig-zag'
    if has(p['b'],SUP): s.update(enable_support=1,support_type='tree(auto)',support_on_build_plate_only=0)
    if has(p['b'],BRIM): s.update(brim_type='outer_only',brim_width=4)
    p['set']=s
    M.append(f'  <object id="{p["id"]}">\n'+md('name',p['name'])+md('extruder',1 if p['color']=='Black' else 2)+''.join(md(k,v) for k,v in s.items())
      +f'    <part id="{p["mid"]}" subtype="normal_part">\n'+md('name',p['base'],6)+md('matrix','1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1',6)+md('source_file',os.path.basename(p['src']),6)+md('source_object_id',0,6)+md('source_volume_id',0,6)+'    </part>\n  </object>\n')
for i,(n,L) in enumerate(ps_x):
    M.append('  <plate>\n'+md('plater_id',i+1)+md('plater_name',n)+md('locked','false')+''.join('    <model_instance>\n'+md('object_id',o,6)+md('instance_id',k,6)+md('identify_id',d,6)+'    </model_instance>\n' for o,k,d in L)+'  </plate>\n')
M.append('</config>\n')
# ---- project settings from the Kobra X profiles
idx={}
for d in('machine','process','filament'):
    for q in glob.glob(PR+d+'/**/*.json',recursive=True):
        j=json.load(open(q)); idx[(d,j['name'])]=j
def flat(d,n):
    j=idx.get((d,n))
    if j is None: raise KeyError((d,n))
    o=flat(d,j['inherits']) if j.get('inherits') else {}
    o.update(j); return o
SK={'type','name','inherits','from','setting_id','instantiation','compatible_printers','compatible_prints','compatible_printers_condition','compatible_prints_condition','filament_id','description','renamed_from','include','upward_compatible_machine','bed_type','wall_infill_order','default_filament_profile','default_print_profile'}
K='Anycubic Kobra X 0.4 nozzle';FN='Anycubic PETG @'+K
cfg={}
for k,v in {**flat('machine',K),**flat('process','0.20mm Standard @Anycubic Kobra X')}.items():
    if k not in SK: cfg[k]=v
for k,v in flat('filament',FN).items():
    if k in SK or k.endswith(('_BRASS','_HS')): continue
    cfg[k]=[v[0],v[0]] if isinstance(v,list) and v else v
cfg.update({'name':'project_settings','from':'project','version':'01.10.01.50','printer_settings_id':K,'printer_model':'Anycubic Kobra X','print_settings_id':'0.20mm Standard @Anycubic Kobra X','filament_settings_id':[FN,FN],
 'filament_colour':['#161616','#1FBF63'],'filament_ids':['OFo6n2pB']*2,'inherits_group':['','','',''],'different_settings_to_system':['','','',''],
 'curr_bed_type':'Textured PEI Plate','flush_volumes_matrix':['0','280','280','0'],'flush_volumes_vector':['140']*4,'flush_multiplier':'1'})
CT='<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n <Default Extension="config" ContentType="application/xml"/>\n</Types>\n'
RL='<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n'
with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    z.writestr('[Content_Types].xml',CT);z.writestr('_rels/.rels',RL);z.writestr('3D/3dmodel.model',''.join(X))
    z.writestr('Metadata/model_settings.config',''.join(M));z.writestr('Metadata/project_settings.config',json.dumps(cfg,indent=1,ensure_ascii=False))
json.dump(dict(cols=cols,plates=[dict(name=n) for n,_ in plates]),open('/tmp/w/layout.json','w'))
for n,pl in plates: print(f"{n}: {len(pl)} pcs, {sum(p['g'] for p,*_ in pl):.0f} g")
print(sum(p['q'] for p in srcparts),'pieces',len(parts),'objects',os.path.getsize(OUT)/1e6,'MB cols',cols)
