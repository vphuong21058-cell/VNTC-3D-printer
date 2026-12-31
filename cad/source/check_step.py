import sys,cadquery as cq
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString as X
from OCP.XCAFDoc import *
from OCP.XCAFPrs import XCAFPrs_DocumentExplorer
from OCP.TDF import TDF_LabelSequence,TDF_Label
from OCP.TDataStd import TDataStd_Name
from OCP.TopLoc import TopLoc_Location
d=TDocStd_Document(X('x')); r=STEPCAFControl_Reader(); r.SetColorMode(True); r.SetNameMode(True); r.ReadFile(sys.argv[1]); r.Transfer(d)
S=XCAFDoc_DocumentTool.ShapeTool_s(d.Main()); C=XCAFDoc_DocumentTool.ColorTool_s(d.Main())
nm=lambda l:(lambda n:n.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(),n) else '')(TDataStd_Name())
fr=TDF_LabelSequence(); S.GetFreeShapes(fr); print('roots',[nm(fr.Value(i+1)) for i in range(fr.Length())])
leaf=[]
def walk(l,loc,path):
    ref=TDF_Label(); q=l
    if S.GetReferredShape_s(l,ref): loc=loc*S.GetLocation_s(l); q=ref
    if S.IsAssembly_s(q):
        cs=TDF_LabelSequence(); S.GetComponents_s(q,cs)
        for i in range(cs.Length()): walk(cs.Value(i+1),loc,path+[nm(q)])
    else: leaf.append((path[-1],nm(q),nm(l),cq.Shape.cast(S.GetShape_s(q)).moved(cq.Location(loc))))
walk(fr.Value(1),TopLoc_Location(),[])
print('leaves',len(leaf))
import collections
box=collections.OrderedDict()
inv=0;ns=0
for g,n,c,s in leaf:
    b=s.BoundingBox(); v=[b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax]
    o=box.setdefault(g,v[:]); 
    for i in range(3): o[i]=min(o[i],v[i]); o[i+3]=max(o[i+3],v[i+3])
    if not s.isValid(): inv+=1; print('invalid',g,n)
    if not s.Solids(): ns+=1; print('no solid',n)
for g,b in box.items(): print(g,[round(x) for x in b])
print('invalid',inv,'nosolid',ns)
import pickle
# picture
import vtk
from vtkmodules.util.numpy_support import numpy_to_vtk
ren=vtk.vtkRenderer(); ren.SetBackground(1,1,1)
import re
from OCP.Quantity import Quantity_ColorRGBA
def addall():
    from OCP.TopExp import TopExp_Explorer
    for g,n,c,s in leaf:
        q=Quantity_ColorRGBA(); col=(.6,.6,.6); al=1
        import OCP
        for sh in [s.wrapped.Located(TopLoc_Location())]+[x.wrapped for x in s.Solids()[:1]]:
            for k in(XCAFDoc_ColorSurf,XCAFDoc_ColorGen):
                if C.GetColor(sh,k,q): rgb=q.GetRGB(); col=tuple(v**(1/2.2) for v in(rgb.Red(),rgb.Green(),rgb.Blue())); break
        V,T=s.tessellate(0.4,0.4)
        pts=vtk.vtkPoints(); [pts.InsertNextPoint(v.x,v.y,v.z) for v in V]
        ca=vtk.vtkCellArray()
        for t in T: ca.InsertNextCell(3); [ca.InsertCellPoint(i) for i in t]
        pd=vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(ca)
        nf=vtk.vtkPolyDataNormals(); nf.SetInputData(pd); nf.SplittingOn(); nf.SetFeatureAngle(30)
        m=vtk.vtkPolyDataMapper(); m.SetInputConnection(nf.GetOutputPort()); m.ScalarVisibilityOff()
        a=vtk.vtkActor(); a.SetMapper(m); a.GetProperty().SetColor(*col); a.GetProperty().SetAmbient(.25); a.GetProperty().SetDiffuse(.75)
        clear='door' in n or 'Rack lid' in n or 'side panel' in n or 'ront riser' in n or 'Hood' in n and 'angle' not in n or 'wall' in n and g[:2]=='15'
        if clear: a.GetProperty().SetOpacity(.25)
        ren.AddActor(a); act.append((g,n,a))
act=[]; addall()
w=vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetSize(1100,1300); w.AddRenderer(ren); w.SetMultiSamples(4)
def shot(f,pos,foc,hide=lambda g,n:False,par=None):
    for g,n,a in act: a.SetVisibility(not hide(g,n))
    c=ren.GetActiveCamera(); c.SetPosition(*pos); c.SetFocalPoint(*foc); c.SetViewUp(0,0,1); ren.ResetCamera()
    if par: c.Zoom(par)
    ren.ResetCameraClippingRange(); w.Render(); i=vtk.vtkWindowToImageFilter(); i.SetInput(w); i.ReadFrontBufferOff(); i.Update()
    p=vtk.vtkPNGWriter(); p.SetFileName(f); p.SetInputConnection(i.GetOutputPort()); p.Write()
shot(sys.argv[2]+'/full.png',(-900,-1500,900),(0,0,350),par=1.3)
shot(sys.argv[2]+'/head.png',(-300,-600,450),(0,0,250),hide=lambda g,n:g[:2] not in('02','03','04','05','06') or 'heated bed' in n,par=1.4)
shot(sys.argv[2]+'/headback.png',(300,600,350),(0,0,250),hide=lambda g,n:g[:2] not in('02','03','04','05','06') or 'heated bed' in n,par=1.4)
# overlaps of the new exact parts against the rest
new=[l for l in leaf if l[0][:2] in('02','03','05') and 'bed' not in l[1]]; seen=set()
for a in new:
    A=a[3].BoundingBox()
    for b in leaf:
        if a is b or (id(b),id(a)) in seen: continue
        seen.add((id(a),id(b))); B=b[3].BoundingBox()
        if A.xmin<B.xmax and B.xmin<A.xmax and A.ymin<B.ymax and B.ymin<A.ymax and A.zmin<B.zmax and B.zmin<A.zmax:
            try: v=a[3].intersect(b[3]).Volume()
            except Exception as e: print('ERR',a[2],b[2],e); continue
            if v>5: print('overlap',a[2],'|',b[2],round(v))
