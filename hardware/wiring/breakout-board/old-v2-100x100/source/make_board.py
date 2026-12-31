# VNTC breakout board v2 (nearly all low-voltage wires). KiCad 7: /usr/bin/python3 make_board.py OUT.kicad_pcb OUT_FOLDER
import sys,re,csv,pcbnew
from pcbnew import FromMM as mm, VECTOR2I
F,B,FC,BC=pcbnew.F_SilkS,pcbnew.B_SilkS,pcbnew.F_Cu,pcbnew.B_Cu
S=100; OX,OY=100,50
P=lambda x,y:VECTOR2I(mm(OX+x),mm(OY+y))
b=pcbnew.CreateEmptyBoard(); b.GetDesignSettings().m_CopperEdgeClearance=mm(.5)
b.GetDesignSettings().m_NetSettings.m_DefaultNetClass.SetClearance(mm(.3))
nets={}
def net(n):
    if n not in nets: nets[n]=pcbnew.NETINFO_ITEM(b,n);b.Add(nets[n])
    return nets[n]
def track(pts,w,n,layers):
    for l in layers:
        for a,c in zip(pts,pts[1:]):
            if a==c: continue
            t=pcbnew.PCB_TRACK(b);t.SetStart(P(*a));t.SetEnd(P(*c));t.SetWidth(mm(w));t.SetLayer(l);t.SetNet(net(n));b.Add(t)
def line(par,a,c,w,layer):
    fp=isinstance(par,pcbnew.FOOTPRINT);s=pcbnew.FP_SHAPE(par) if fp else pcbnew.PCB_SHAPE(b)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT);s.SetStart(P(*a));s.SetEnd(P(*c));s.SetWidth(mm(w));s.SetLayer(layer)
    if fp:s.SetLocalCoord()
    par.Add(s)
def text(t,x,y,size=1.2,layer=F,th=None,just=0):
    s=pcbnew.PCB_TEXT(b);s.SetText(t);s.SetPosition(P(x,y));s.SetLayer(layer);s.SetTextSize(VECTOR2I(mm(size),mm(size)))
    s.SetTextThickness(mm(th or max(.153,size*.16)));s.SetHorizJustify([pcbnew.GR_TEXT_H_ALIGN_CENTER,pcbnew.GR_TEXT_H_ALIGN_LEFT][just])
    if layer==B:s.SetMirrored(True)
    b.Add(s)
r=2.5
for a,c in(((r,0),(S-r,0)),((S,r),(S,S-r)),((S-r,S),(r,S)),((0,S-r),(0,r))): line(b,a,c,.1,pcbnew.Edge_Cuts)
for X in(0,S):
    for Y in(0,S):
        sx,sy=(1 if X else -1),(1 if Y else -1);k=r*(1-2**-.5)
        s=pcbnew.PCB_SHAPE(b);s.SetShape(pcbnew.SHAPE_T_ARC);s.SetArcGeometry(P(X-sx*r,Y),P(X-sx*k,Y-sy*k),P(X,Y-sy*r));s.SetWidth(mm(.1));s.SetLayer(pcbnew.Edge_Cuts);b.Add(s)
# type: part, LCSC, pitch, pad(w,h), drill, body left/right of outer pin, body top/bottom of pin row
T={'RA4':('KF2EDGR-3.5-4P','C441173',3.5,(2.2,3),1.4,2.25,(-7.9,1.3)),
   'V2':('KF2EDGV-3.5-2P','C441321',3.5,(2.2,3),1.4,2.25,(-4,3)),
   'X2':('B2B-XH-A','C158012',2.5,(1.7,2),1.0,2.45,(-2.35,3.4)),
   'X3':('B3B-XH-A','C144394',2.5,(1.7,2),1.0,2.45,(-2.35,3.4)),
   'X4':('B4B-XH-A','C144395',2.5,(1.7,2),1.0,2.45,(-2.35,3.4))}
parts=[]
def conn(kind,x,y,ns):   # x = first pin, y = pin row, ns = net per pin (None = not connected)
    part,lcsc,pt,sz,dr,m,(t,bo)=T[kind];ref=f'J{len(parts)+1}'
    f=pcbnew.FOOTPRINT(b);f.SetFPID(pcbnew.LIB_ID('VNTC',part));f.SetReference(ref);f.SetValue(part);f.SetPosition(P(x,y));f.SetAttributes(pcbnew.FP_THROUGH_HOLE);b.Add(f)
    for i,n in enumerate(ns):
        p=pcbnew.PAD(f);p.SetNumber(str(i+1));p.SetAttribute(pcbnew.PAD_ATTRIB_PTH);p.SetShape(pcbnew.PAD_SHAPE_OVAL)
        p.SetSize(VECTOR2I(mm(sz[0]),mm(sz[1])));p.SetDrillSize(VECTOR2I(mm(dr),mm(dr)));p.SetLayerSet(pcbnew.PAD.PTHMask());p.SetPosition(P(x+i*pt,y))
        if n:p.SetNet(net(n))
        p.SetLocalCoord();f.Add(p)
    x0,x1,y0,y1=x-m,x+(len(ns)-1)*pt+m,y+t,y+bo
    e=.3 if kind=='RA4' else 0
    box=((x0,y0+e),(x1,y0+e),(x1,y1),(x0,y1));pad_clash=kind=='RA4'
    for i in range(4):
        if pad_clash and i==2: continue
        line(f,box[i],box[(i+1)%4],.15,F)
    c=.05 if kind!='RA4' else .2
    cy=((x0-c,y0-(0 if kind=='RA4' else c)),(x1+c,y0-(0 if kind=='RA4' else c)),(x1+c,y1+c+(.3 if kind=='RA4' else 0)),(x0-c,y1+c+(.3 if kind=='RA4' else 0)))
    for i in range(4): line(f,cy[i],cy[(i+1)%4],.05,pcbnew.F_CrtYd)
    f.Reference().SetVisible(False);f.Value().SetVisible(False)
    parts.append((ref,kind,x+(len(ns)-1)*pt/2,y,(x0,x1,y0,y1)))
# tools and hotends
for t in range(4):
    c=15+18*t;n=[f'T{t}_{q}' for q in('S1','H1','H2','S2')]
    conn('RA4',c-5.25,7.9,n);conn('V2',c-6.25,20,n[1:3]);conn('X2',c+3.35,20,[n[0],n[3]])
    track([(c-1.75,7.9),(c-1.75,10),(c-6.25,15),(c-6.25,20)],2,n[1],[FC]);track([(c+1.75,7.9),(c+1.75,10),(c-2.75,15),(c-2.75,20)],2,n[2],[FC])
    track([(c-5.25,7.9),(c-5.25,10.6),(c+3.35,16.5),(c+3.35,20)],.6,n[0],[BC]);track([(c+5.25,7.9),(c+5.25,16),(c+5.85,17),(c+5.85,20)],.6,n[3],[FC])
    for i,l in enumerate('SHHS'): text(l,c-5.25+3.5*i,10.75,1.2,th=.2)
    text(f'T{t}',c,12.9,1.7,th=.32);text('HEAT',c-4.5,24.4,1.1,th=.18);text('SENS',c+4.6,24.4,1.1,th=.18)
# straight pairs: upper row = wire from the printer, lower row = lead to the control board
def pair(x,y,up,lo,name,fn,w,dy=9):
    k=int(up[1]);kl=int(lo[1]);ns=[f'{name}_{i+1}' for i in range(k)]
    conn(up,x,y,ns);conn(lo,x-(kl-k)*2.5,y+dy,[None]*(kl-k)+ns)
    for i,n in enumerate(ns): track([(x+2.5*i,y),(x+2.5*i,y+dy)],w,n,[FC,BC])
    mid=x+1.25*(k-1);text(fn,mid,y-3.35,1.0,th=.16);text(name,mid,y+5.05,1.2,th=.2)
pair(84,11.0,'X2','X2','TB','BED SENS',.6)
for i,f in enumerate(('HOTEND','PART','DOCK 0','DOCK 1','DOCK 2','DOCK 3')):
    pair(5.2+9*i,43.5,'X2','X2',f'F{i}',f,.9); text('+',5.2+9*i-1.6,43.5+5.05,1.2,th=.2)
pair(5.2+9*6,43.5,'X2','X2','BED','SSR',.9);text('+',5.2+54-1.9,43.5+5.05,1.2,th=.2)
for i,f in enumerate(('X','Y','SPARE','SPARE','SPARE','NOZZLE','DOOR','SPARE')):
    pair(10.2+11*i,61.3,'X2','X3',f'S{i}',f,.6)
for i,f in enumerate(('B LEFT','A RIGHT','Z F LEFT','Z R LEFT','Z R RIGHT','Z F RIGHT','HEAD')):
    pair(7.45+12.93*i,78.9,'X4','X4',f'M{i}',f,1.0)
for i,(x,y) in enumerate(((4,4),(96,4),(4,96),(96,96))):
    f=pcbnew.FOOTPRINT(b);f.SetFPID(pcbnew.LIB_ID('VNTC','M3'));f.SetReference(f'H{i+1}');f.SetPosition(P(x,y));f.SetAttributes(pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_EXCLUDE_FROM_POS_FILES);b.Add(f)
    p=pcbnew.PAD(f);p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH);p.SetShape(pcbnew.PAD_SHAPE_CIRCLE);p.SetSize(VECTOR2I(mm(3.2),mm(3.2)));p.SetDrillSize(VECTOR2I(mm(3.2),mm(3.2)));p.SetLayerSet(pcbnew.PAD.UnplatedHoleMask());p.SetPosition(P(x,y));p.SetLocalCoord();f.Add(p);f.Reference().SetVisible(False);f.Value().SetVisible(False)
d=re.search(r' d="([^"]+)"',open('/mnt/project-files/logo/vntc-logo-black.svg').read()).group(1);assert not re.search('[a-zA-KN-Y]',d)
rings=[[tuple(map(float,q.split())) for q in s.rstrip('Z').split('L')] for s in d.split('M')[1:]]
xs_=[q[0] for R in rings for q in R];ys_=[q[1] for R in rings for q in R]
LX,LY,LH=(min(xs_)+max(xs_))/2,(min(ys_)+max(ys_))/2,max(ys_)-min(ys_)
def inside(p,R):
    c=False
    for i in range(len(R)):
        (x1,y1),(x2,y2)=R[i],R[i-1]
        if (y1>p[1])!=(y2>p[1]) and p[0]<(x2-x1)*(p[1]-y1)/(y2-y1)+x1:c=not c
    return c
def logo(cx,cy,h,layer):
    k=h/LH;m=-1 if layer==B else 1;dep=lambda R:sum(inside(R[0],Q) for Q in rings if Q is not R);full=pcbnew.SHAPE_POLY_SET()
    for R in sorted(rings,key=dep):
        o=pcbnew.SHAPE_POLY_SET();o.NewOutline()
        for x,y in R:o.Append(P(cx+m*k*(x-LX),cy+k*(y-LY)))
        (full.BooleanSubtract if dep(R)%2 else full.BooleanAdd)(o,pcbnew.SHAPE_POLY_SET.PM_FAST)
    full.Fracture(pcbnew.SHAPE_POLY_SET.PM_FAST)
    for i in range(full.OutlineCount()):
        one=pcbnew.SHAPE_POLY_SET();one.AddOutline(full.Outline(i));s=pcbnew.PCB_SHAPE(b);s.SetShape(pcbnew.SHAPE_T_POLY);s.SetPolyShape(one);s.SetFilled(True);s.SetWidth(0);s.SetLayer(layer);b.Add(s)
logo(22.8,32,11,F)
text('BREAKOUT BOARD v2',61,30.4,1.6,th=.27);text('LOW VOLTAGE ONLY, NO 230 V',61,33.6,1.3,th=.21)
for i,(t,z) in enumerate((('UPPER ROW:',1.3),('FROM THE PRINTER',1.2),('LOWER ROW:',1.3),('TO THE CONTROL BOARD',1.2),('HEATERS: 24 V, MAX 3 A',1.2),('UNPLUG MAINS FIRST',1.2))): text(t,68,[41.5,43.6,47,49.1,52.5,55][i],z,just=1,th=z*.16)
logo(25.5,32.5,12.5,B)
for i,t in enumerate(('AS SECOND BOARD, LATER:','T0 chamber  T1 dryer  T2 = tool T4  T3 = tool T5','F0 chamber  F1 filter  F2 dryer  F3 dock T4','F4 dock T5  F5 light  TB dryer sensor','S0 to S7 filament switches  M5 TPU motor')): text(t,73,27+2.8*i,1.15,B,th=.18)
pcbnew.SaveBoard(sys.argv[1],b)
o=sys.argv[2];g={}
for p in parts:g.setdefault(p[1],[]).append(p[0])
w=csv.writer(open(o+'/2-parts-list-BOM.csv','w',newline=''));w.writerow(['Comment','Designator','Footprint','LCSC Part #'])
for k,v in g.items():w.writerow([T[k][0],','.join(v),T[k][0],T[k][1]])
w=csv.writer(open(o+'/3-positions-CPL.csv','w',newline=''));w.writerow(['Designator','Mid X','Mid Y','Layer','Rotation'])
for ref,k,x,y,_ in parts:w.writerow([ref,f'{OX+x:.2f}mm',f'{-(OY+y):.2f}mm','Top',180 if k=='RA4' else 0])
import json;json.dump(parts,open('parts.json','w'));print({k:len(v) for k,v in g.items()})
