"""Builds the full VNTC I STEP assembly for Fusion from the 3D Builds export plus the exact head and tool CAD."""
import re,sys,math,collections
from OCP.STEPCAFControl import STEPCAFControl_Reader,STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_AsIs
from OCP.Interface import Interface_Static
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString as X
from OCP.XCAFDoc import *
from OCP.TDF import TDF_LabelSequence, TDF_Label
from OCP.Quantity import Quantity_Color,Quantity_ColorRGBA,Quantity_TOC_sRGB
from OCP.TDataStd import TDataStd_Name
from OCP.TopLoc import TopLoc_Location
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import *
from OCP.TopoDS import TopoDS_Compound
from OCP.gp import gp_Trsf,gp_Pnt,gp_Ax2,gp_Dir
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox,BRepPrimAPI_MakeCylinder,BRepPrimAPI_MakeCone
from OCP.BRep import BRep_Builder
import cadquery as cq
SRC,PROJ,PF,OUT=sys.argv[1:5]
d=TDocStd_Document(X('x')); r=STEPCAFControl_Reader(); r.SetColorMode(True); r.SetNameMode(True)
r.ReadFile(SRC); r.Transfer(d)
S=XCAFDoc_DocumentTool.ShapeTool_s(d.Main()); C=XCAFDoc_DocumentTool.ColorTool_s(d.Main())
fr=TDF_LabelSequence(); S.GetFreeShapes(fr); cs=TDF_LabelSequence(); S.GetComponents_s(fr.Value(1),cs)
uses=[]
for m in re.finditer(r'^ *use (\w+) = part\("(\w+)\.part"(.*?)\)\s*$',open(PROJ+'/main.asm.txt').read(),re.M):
    c=re.search(r'copies: (\d+)',m[3]); uses+=[(m[1],i,m[2],m[3]) for i in range(int(c[1]) if c else 1)]
assert len(uses)==cs.Length()
import json,numpy as np
BOX={q['name']:[q['xMm'][0],q['yMm'][0],q['zMm'][0],q['xMm'][1],q['yMm'][1],q['zMm'][1]] for q in json.load(open(sys.argv[5]))}
G=collections.OrderedDict((k,k) for k in['01 Frame and base','02 Gantry and bed','03 Toolhead','04 Tool docks','05 Tools T0-T4','06 Tool T5 (TPU 2.85 mm)','07 Doors and windows','08 Heated chamber','09 Purge station and bin','10 Nozzle height switch','11 Riser','12 Camera and light','13 USB ports (optional add-on)','14 Touchscreen','15 Filament rack','16 Filament dryer','17 Lid and hood','18 Cable box and clips','19 Panel screws'])
g=list(G)
def grp(u,f):
    if u in('uprights','voron_beams','base_rails','feet','voron_base'): return g[0]
    if u in('voron_bed','voron_gantry'): return g[1]
    if u=='yudx_head': return g[2]
    if u in('dock_rail','docks','dock_blocks','dock_knobs'): return g[3]
    if u in('tools','tube_holders'): return g[4]
    if u in('tpu_front','tpu_back','tpu_sink','tpu_block','tpu_nozzle','tpu_heater','tpu_mount','tpu_extruder'): return g[5]
    if u in('right_door','left_door','right_window','left_window'): return g[6]
    if u in('right_pad','left_pad','chamber_back','back_insulation','heater_duct','heater_jacket','psu_box','shelves','chamber_heaters','chamber_fan'): return g[7]
    if u in('chute','purge_base','purge_flap','flap_clamp','chute_hood','waste_bin','bin_rail','wiper'): return g[8]
    if u.startswith('touch_'): return g[9]
    if 'screw' in u and f=='m3_screw' and u!='box_screws': return g[18]
    if u.startswith('riser_'): return g[10]
    if u.startswith('camera') or u=='light_strips': return g[11]
    if u.startswith('usb_'): return g[12]
    if u.startswith('screen_') and u not in('screen_clips','screen_pads') or u in('touchscreen','tilt_bolt'): return g[13]
    if u.startswith('cable_') or 'clips' in u or 'pad' in u or u=='box_screws': return g[17]
    if u.startswith('dryer') or u in('tpu_passage','thermostats','vent_body','shutter','vent_cap','vent_servo','heater_wall') or u.startswith('tpu_') or u in('yellow_spools','blue_spools'): return g[15]
    if u.startswith(('lid','visor','hood','hinge')): return g[16]
    return g[14]
SCREWS='screw bolt nut pin axle'.split()
SIMPLE={'camera','psu_box','ptc','touch_spring','tpu_extruder','tpu_gear','tpu_heater','tpu_nozzle','usb_socket','vent_servo','voron_base','voron_bed','voron_gantry','wiper','yudx_head','yudx_tool',
 'spool_blue','spool_green','spool_orange','spool_white','spool_yellow','fan','touchscreen','thermostat','light_strip','touch_switch','voron_door','voron_window','voron_bar','rack_bar','m3_screw','hex_bolt','camera_bolt','usb_screw','screen_screw','touch_screw','tpu_nut','tpu_bearing','foot'}
def title(f): return re.search(r'part "([^"]+)"',open(f'{PROJ}/{f}.part.txt').read())[1].replace('×','x')
def nm(l):
    n=TDataStd_Name(); return n.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(),n) else ''
D=TDocStd_Document(X('XmlOcaf')); T=XCAFDoc_DocumentTool.ShapeTool_s(D.Main()); K=XCAFDoc_DocumentTool.ColorTool_s(D.Main())
def name(l,s): TDataStd_Name.Set_s(l,X(s))
root=T.NewShape(); name(root,'VNTC I')
groups={}
for k in g: groups[k]=T.NewShape(); name(groups[k],k)
def color(shape):
    q=Quantity_ColorRGBA()
    for k in(XCAFDoc_ColorSurf,XCAFDoc_ColorGen):
        if C.GetColor(shape,k,q): return q
def hexcol(h):
    return Quantity_ColorRGBA(Quantity_Color(*(int(h[i:i+2],16)/255 for i in(1,3,5)),Quantity_TOC_sRGB))
def solids(s,t=TopAbs_SOLID):
    e=TopExp_Explorer(s,t); o=[]
    while e.More(): o.append(e.Current()); e.Next()
    return o
defs={}; names=collections.Counter(); placed=[]
def define(key,shape,label,base,facecolors=()):
    if key in defs: return defs[key]
    names[label]+=1
    if names[label]>1: label+=f' {names[label]}'
    l=T.AddShape(shape,False); name(l,label); K.SetColor(l,base,XCAFDoc_ColorSurf)
    for f,c in facecolors:
        s=T.AddSubShape(l,f)
        if not s.IsNull(): K.SetColor(s,c,XCAFDoc_ColorSurf)
    defs[key]=l; return l
def put(gr,l,loc,label=None):
    c=T.AddComponent(groups[gr],l,loc)
    name(c,label or nm(l))
    placed.append((gr,nm(l)))
def length(f,extra):
    m=re.search(r'length: ([\d.]+) mm',extra); return f' {float(m[1]):g} mm' if m else ''
# the STEP's components are matched to the design's names by title and place
def bb(l):
    ref=TDF_Label(); S.GetReferredShape_s(l,ref); b=cq.Shape.cast(S.GetShape_s(ref)).moved(cq.Location(S.GetLocation_s(l))).BoundingBox()
    return re.sub(r'\.\d+$','',nm(ref)),np.array([b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax])
comp=[(cs.Value(i+1),*bb(cs.Value(i+1))) for i in range(cs.Length())]; free=set(range(len(comp))); worst=0
RAW=lambda f:{'dock_mount':'tool_head_seat','tpu_front':'Tool_head_front_part','tpu_back':'Tool_head_back_part'}.get(f)
for i,(u,k,f,extra) in enumerate(uses):
    want=np.array(BOX.get(f'{u}[{k}]') or BOX[u])
    e,j=min((float(np.abs(comp[j][2]-want).max())+(0 if comp[j][1].replace('×','x') in(title(f),RAW(f)) else 1000),j) for j in free)
    assert e<2,(u,k,e,comp[j][1]); free.discard(j); worst=max(worst,e); uses[i]=(u,k,f,extra,j)
print('all',len(uses),'parts matched, worst box difference',round(worst,3),'mm')
for i,(u,k,f,extra,j) in enumerate(uses):
    if u in('yudx_head','voron_gantry','tools'): continue
    l=comp[j][0]; ref=TDF_Label(); S.GetReferredShape_s(l,ref); sh=S.GetShape_s(ref)
    fcs=[]
    m=re.search(r'^ *color "(#\w+)"',open(f'{PROJ}/{f}.part.txt').read(),re.M); base=hexcol(m[1] if m else "#aab0b6")
    for so in solids(sh):
        sc=color(so)
        for fa in solids(so,TopAbs_FACE):
            c=color(fa) or sc
            if c is not None and c.GetRGB().Distance(base.GetRGB())>0.02: fcs.append((fa,c))
    t=title(f)+length(f,extra)
    if f=='fan': t=re.sub(r'size: (\d+).*',r'\1',extra.strip(', ')).join(['Axial fan ',' mm'])
    if f=='ptc' and 'watts' in extra: t='24 V 100 W PTC heater'
    if f in SIMPLE: t+=' (simplified)'
    lab=None
    if u in('docks','dock_blocks','dock_knobs','tube_holders'): lab=f'{t} T{k}'
    put(g[5] if (u,k)==('tube_holders',5) else grp(u,f),define(nm(ref)+str(ref.Tag()),sh,t,base,fcs),S.GetLocation_s(l),lab)
# exact toolhead covers and tools
def step(p): return cq.importers.importStep(p).val().wrapped
def trsf(rows):
    t=gp_Trsf(); t.SetValues(*[float(v) for r in rows for v in r]); return TopLoc_Location(t)
H=trsf([[-1,0,0,0],[0,-1,0,22],[0,0,1,284]])
for n,t,c in(('carriage_mount','YUDX 401 carriage mount, slim','#3c4248'),('front_cover','YUDX 402 front cover, slim','#30353a'),('back_cover','YUDX 403 back cover, slim','#30353a'),('part_fan_mount','YUDX 404 part fan mount, slim','#3c4248')):
    put(g[2],define(n,step(f'{PF}/hardware/slim-head/source-step/{n}.step'),t,hexcol(c)),H)
import shutil,tempfile
tmp=tempfile.mkdtemp()
def tool(n): shutil.copy(f'{PROJ}/{n}.step.txt',f'{tmp}/{n}.step'); return step(f'{tmp}/{n}.step')
front,back=tool('yudx_tool_front'),tool('yudx_tool_back')
def mk(*boxes):
    b=BRep_Builder(); c=TopoDS_Compound(); b.MakeCompound(c)
    for s in boxes: b.Add(c,s)
    return c
def box(x0,x1,y0,y1,z0,z1): return BRepPrimAPI_MakeBox(gp_Pnt(x0,y0,z0),gp_Pnt(x1,y1,z1)).Solid()
def ax(x,y,z): return gp_Ax2(gp_Pnt(x,y,z),gp_Dir(0,0,1))
nozzle=mk(BRepPrimAPI_MakeCylinder(ax(0,0,2),7,19).Solid(),BRepPrimAPI_MakeCone(ax(0,0,-8),1,5,8).Solid(),BRepPrimAPI_MakeCylinder(ax(0,0,0),5,2).Solid())
F=define('tf',front,'YUDX 410 tool front',hexcol('#5d636b')); Bk=define('tb',back,'YUDX 411 tool back',hexcol('#5d636b'))
Z=define('nz',nozzle,'Hotend X1C type (simplified)',hexcol('#b9bdc2'))
for t,x in enumerate((-110,-66,-22,22,66)):
    y,z=-138,210
    put(g[4],F,trsf([[1,0,0,x],[0,0,-1,y-13.29],[0,1,0,z+71]]),f'YUDX 410 tool front T{t}')
    put(g[4],Bk,trsf([[1,0,0,x],[0,-1,0,y-15.3],[0,0,-1,z+91.5]]),f'YUDX 411 tool back T{t}')
    put(g[4],Z,trsf([[1,0,0,x],[0,1,0,y],[0,0,1,z]]),f'Hotend X1C type (simplified) T{t}')
# gantry stand-in, laid out as in the machine simulation so that the exact head fits it
AL,DK,MO=hexcol('#8b9199'),hexcol('#30353a'),hexcol('#3a444c'); I=TopLoc_Location()
for n,t,c,b in(('gsl','Gantry side beam, left (simplified)',AL,[(-180,-160,-150,203,243,263)]),('gsr','Gantry side beam, right (simplified)',AL,[(160,180,-150,203,243,263)]),
 ('gal','Dock rail arm, left (simplified, real mount not known)',DK,[(-180,-160,-156.8,-150,243,288)]),('gar','Dock rail arm, right (simplified, real mount not known)',DK,[(160,180,-156.8,-150,243,288)]),
 ('gml','XY motor, left (simplified)',MO,[(-184,-142,160,202,263,303)]),('gmr','XY motor, right (simplified)',MO,[(142,184,160,202,263,303)]),
 ('grb','Gantry rear beam (simplified)',AL,[(-158,158,190,205,243,263)]),('gxb','X beam (simplified)',AL,[(-158,158,56,76,243.5,263.5)]),('gxr','X linear rail (simplified)',DK,[(-158,158,52.3,56,249,258)])):
    put(g[1],define(n,box(*b[0]),t,c),I)
for k in g: name(T.AddComponent(root,groups[k],I),k)
T.UpdateAssemblies()
Interface_Static.SetCVal_s('write.step.schema','AP214IS'); Interface_Static.SetCVal_s('write.step.unit','MM'); Interface_Static.SetIVal_s('write.surfacecurve.mode',0)
w=STEPCAFControl_Writer(); w.SetColorMode(True); w.SetNameMode(True)
# only the root: write it alone
assert w.Transfer(root,STEPControl_AsIs)
print(w.Write(OUT)); print(len(placed),'placed',len(defs),'definitions')
for k in g: print(k,collections.Counter(n for q,n in placed if q==k))
