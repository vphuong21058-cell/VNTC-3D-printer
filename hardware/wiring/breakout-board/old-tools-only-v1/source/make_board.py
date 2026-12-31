# Builds the VNTC breakout board with KiCad 7's Python (/usr/bin/python3). Usage: make_board.py OUT.kicad_pcb
import sys,re,pcbnew
from pcbnew import FromMM as mm, VECTOR2I
W,H,PITCH=100,38,15.6
PIN_Y=H/2-7.9            # header front face flush with the board edge (KF2EDGR datasheet: 9.2 deep, pin 1.3 from back)
OX,OY=150,100
P=lambda x,y:VECTOR2I(mm(OX+x),mm(OY+y))
b=pcbnew.CreateEmptyBoard()
ds=b.GetDesignSettings(); ds.m_CopperEdgeClearance=mm(0.5)
nc=ds.m_NetSettings.m_DefaultNetClass; nc.SetClearance(mm(0.3)); nc.SetTrackWidth(mm(0.6))
def track(a,c,w,net,layers):
    for l in layers:
        t=pcbnew.PCB_TRACK(b);t.SetStart(P(*a));t.SetEnd(P(*c));t.SetWidth(mm(w));t.SetLayer(l);t.SetNet(net);b.Add(t)
def line(par,a,c,w,layer):
    s=pcbnew.FP_SHAPE(par) if isinstance(par,pcbnew.FOOTPRINT) else pcbnew.PCB_SHAPE(b)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT);s.SetStart(P(*a));s.SetEnd(P(*c));s.SetWidth(mm(w));s.SetLayer(layer)
    if isinstance(par,pcbnew.FOOTPRINT): s.SetLocalCoord()
    par.Add(s)
def text(t,x,y,size,layer=pcbnew.F_SilkS,th=None,just=0,bold=False):
    s=pcbnew.PCB_TEXT(b);s.SetText(t);s.SetPosition(P(x,y));s.SetLayer(layer)
    s.SetTextSize(VECTOR2I(mm(size),mm(size)));s.SetTextThickness(mm(th or max(.16,size*.16)))
    s.SetHorizJustify([pcbnew.GR_TEXT_H_ALIGN_CENTER,pcbnew.GR_TEXT_H_ALIGN_LEFT,pcbnew.GR_TEXT_H_ALIGN_RIGHT][just])
    if layer==pcbnew.B_SilkS:s.SetMirrored(True)
    b.Add(s)
# outline, rounded corners
r=2.5
for a,c in(((-W/2+r,-H/2),(W/2-r,-H/2)),((W/2,-H/2+r),(W/2,H/2-r)),((W/2-r,H/2),(-W/2+r,H/2)),((-W/2,H/2-r),(-W/2,-H/2+r))): line(b,a,c,.1,pcbnew.Edge_Cuts)
for sx in(-1,1):
    for sy in(-1,1):
        k=r*(1-2**-.5);X,Y=sx*W/2,sy*H/2
        s=pcbnew.PCB_SHAPE(b);s.SetShape(pcbnew.SHAPE_T_ARC)
        s.SetArcGeometry(P(X-sx*r,Y),P(X-sx*k,Y-sy*k),P(X,Y-sy*r));s.SetWidth(mm(.1));s.SetLayer(pcbnew.Edge_Cuts);b.Add(s)
nets={}
for t in range(6):
    for n in('S1','H1','H2','S2'):
        ni=pcbnew.NETINFO_ITEM(b,f'T{t}_{n}');b.Add(ni);nets[t,n]=ni
def header(ref,cx,top,t):
    f=pcbnew.FOOTPRINT(b);f.SetFPID(pcbnew.LIB_ID('VNTC','KF2EDGR-3.5-4P'));f.SetReference(ref);f.SetValue('KF2EDGR-3.5-4P')
    f.SetPosition(P(cx,0));f.SetAttributes(pcbnew.FP_THROUGH_HOLE);b.Add(f)
    d=-1 if top else 1
    for i,n in enumerate(('S1','H1','H2','S2')):
        p=pcbnew.PAD(f);p.SetNumber(str(i+1 if top else 4-i));p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
        p.SetShape(pcbnew.PAD_SHAPE_OVAL);p.SetSize(VECTOR2I(mm(2.2),mm(3.0)));p.SetDrillSize(VECTOR2I(mm(1.4),mm(1.4)))
        p.SetLayerSet(pcbnew.PAD.PTHMask());p.SetPosition(P(cx-5.25+3.5*i,d*PIN_Y));p.SetNet(nets[t,n]);p.SetLocalCoord();f.Add(p)
    x0,x1,y0,y1=cx-7.5,cx+7.5,d*(PIN_Y-1.3),d*H/2
    for a,c in(((x0,y0),(x0,y1-d*.3)),((x1,y0),(x1,y1-d*.3)),((x0,y1-d*.3),(x1,y1-d*.3)),((x0,y0),(x0+.9,y0)),((x1,y0),(x1-.9,y0))): line(f,a,c,.15,pcbnew.F_SilkS)
    x0-=.25;x1+=.25;y0-=d*.35;y1+=d*.25     # courtyard
    for a,c in(((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))): line(f,a,c,.05,pcbnew.F_CrtYd)
    f.Reference().SetVisible(False);f.Value().SetVisible(False);return f
xs=[(i-2.5)*PITCH for i in range(6)]
for t,cx in enumerate(xs):
    header(f'J{t+1}',cx,True,t);header(f'J{t+7}',cx,False,t)
    for i,n in enumerate(('S1','H1','H2','S2')):
        x=cx-5.25+3.5*i;net=nets[t,n]
        if n[0]=='H': track((x,-PIN_Y),(x,PIN_Y),2.5,net,(pcbnew.F_Cu,pcbnew.B_Cu))
        elif (t,n) in((0,'S1'),(5,'S2')):   # step aside for the mounting screws
            j=x+(1.05 if t==0 else -1.05)
            for a,c in(((x,-PIN_Y),(x,-9.6)),((x,-9.6),(j,-8.55)),((j,-8.55),(j,8.55)),((j,8.55),(x,9.6)),((x,9.6),(x,PIN_Y))): track(a,c,.6,net,(pcbnew.F_Cu,))
        else: track((x,-PIN_Y),(x,PIN_Y),.6,net,(pcbnew.F_Cu,))
        for s in(-1,1): text(n[0],x,s*8.45,1.3,th=.22)
    for s in(-1,1): text(f'T{t}',cx,s*6.4,1.8,th=.32)
for i,(sx,sy) in enumerate(((-1,-1),(1,-1),(-1,1),(1,1))):
    f=pcbnew.FOOTPRINT(b);f.SetFPID(pcbnew.LIB_ID('VNTC','M3'));f.SetReference(f'H{i+1}');f.SetPosition(P(sx*47,sy*5.5));f.SetAttributes(pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_EXCLUDE_FROM_POS_FILES);b.Add(f)
    p=pcbnew.PAD(f);p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH);p.SetShape(pcbnew.PAD_SHAPE_CIRCLE);p.SetSize(VECTOR2I(mm(3.2),mm(3.2)));p.SetDrillSize(VECTOR2I(mm(3.2),mm(3.2)))
    p.SetLayerSet(pcbnew.PAD.UnplatedHoleMask());p.SetPosition(P(sx*47,sy*5.5));p.SetLocalCoord();f.Add(p);f.Reference().SetVisible(False);f.Value().SetVisible(False)
# logo from the final SVG (even-odd fill)
d=re.search(r' d="([^"]+)"',open('/mnt/project-files/logo/vntc-logo-black.svg').read()).group(1)
assert not re.search('[a-zA-KN-Y]',d),'path has curves'
rings=[[tuple(map(float,q.split())) for q in s.rstrip('Z').split('L')] for s in d.split('M')[1:]]
def inside(p,ring):
    c=False;n=len(ring)
    for i in range(n):
        (x1,y1),(x2,y2)=ring[i],ring[i-1]
        if (y1>p[1])!=(y2>p[1]) and p[0]<(x2-x1)*(p[1]-y1)/(y2-y1)+x1:c=not c
    return c
def logo(cx,cy,h,layer):
    k=h/346.56;m=-1 if layer==pcbnew.B_SilkS else 1
    chain=lambda R:[P(cx+m*k*(x-562.18),cy+k*(y-213.28)) for x,y in R]
    full=pcbnew.SHAPE_POLY_SET()
    for R in sorted(rings,key=lambda R:sum(inside(R[0],Q) for Q in rings if Q is not R)):
        depth=sum(inside(R[0],Q) for Q in rings if Q is not R)
        o=pcbnew.SHAPE_POLY_SET();o.NewOutline()
        for v in chain(R):o.Append(v)
        (full.BooleanSubtract if depth%2 else full.BooleanAdd)(o,pcbnew.SHAPE_POLY_SET.PM_FAST)
    full.Fracture(pcbnew.SHAPE_POLY_SET.PM_FAST)
    for i in range(full.OutlineCount()):
        one=pcbnew.SHAPE_POLY_SET();one.AddOutline(full.Outline(i))
        s=pcbnew.PCB_SHAPE(b);s.SetShape(pcbnew.SHAPE_T_POLY);s.SetPolyShape(one);s.SetFilled(True);s.SetWidth(0);s.SetLayer(layer);b.Add(s)
F,B=pcbnew.F_SilkS,pcbnew.B_SilkS
logo(0,0,9,F)
text('TOP: TOOLS',-32,-1.6,1.5,th=.25);text('BOTTOM: PRINTER BOARD',-32,1.6,1.2,th=.19)
text('24 V DC, 4 A PER TOOL',32,-1.6,1.2,th=.19);text('NO MAINS / 230 V',32,1.6,1.5,th=.25)
logo(-24,0,13,B)
for i,l in enumerate(('H H = heater wires, either way round','S S = sensor wires, either way round','Same order on both plugs: S H H S','Unplug the printer before you touch this','VNTC breakout board v1')): text(l,24,-5.6+2.8*i,1.3,B,th=.2)
pcbnew.SaveBoard(sys.argv[1],b)
