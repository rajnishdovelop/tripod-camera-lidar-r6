"""P3 shared CAD utilities. CadQuery 2.8, numpy, trimesh. Units mm."""
from pathlib import Path
import json, math, csv, base64, os, sys
import numpy as np
import cadquery as cq
import trimesh
ROOT=Path(__file__).resolve().parent
P=json.loads((ROOT/'parameters.json').read_text())
for d in ('stl','step','data','templates','preview'):(ROOT/d).mkdir(exist_ok=True)
def box(x0,x1,y0,y1,z0,z1):
    return cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0).translate(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)).val()
def rounded(x0,x1,y0,y1,z0,z1,r):
    return cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0).edges('|Z').fillet(r).translate(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)).val()
def cyl(x,y,z,r,h):return cq.Solid.makeCylinder(r,h,cq.Vector(x,y,z))
def xcyl(x,y,z,r,h):return cq.Solid.makeCylinder(r,h,cq.Vector(x,y,z),cq.Vector(1,0,0))
def fuse(*shapes):
    a=shapes[0]
    for b in shapes[1:]:a=a.fuse(b)
    return a.clean()
def bore(s,points,diam,z0,z1):
    for x,y in points:s=s.cut(cyl(x,y,z0,diam/2,z1-z0))
    return s.clean()
def slot(s,x,y,length,diam,z0,z1):
    c=cq.Workplane('XY').center(x,y).slot2D(length,diam,90).extrude(z1-z0).translate((0,0,z0)).val()
    return s.cut(c).clean()
def metal_nut_x(x0,x1,y,z,af):
    n=cq.Workplane('YZ').polygon(6,af/math.cos(math.pi/6)).extrude(x1-x0).val()
    n=n.rotate((0,0,0),(1,0,0),30).translate((x0,y,z))
    return n.cut(xcyl(x0-1,y,z,2.5,x1-x0+2))
parts=[];checks=[];scene=[];scene_shapes={}
def payload(s):
    v,f=s.tessellate(.25,.16)
    a=np.array([[q.x,q.y,q.z] for q in v],np.float32);b=np.array(f,np.uint32)
    return dict(v=base64.b64encode(a.tobytes()).decode(),f=base64.b64encode(b.tobytes()).decode())
def add(name,s,color,group,explode=(0,0,0),note=''):
    item=dict(name=name,color=color,group=group,explode=explode,note=note,**payload(s))
    scene.append(item);scene_shapes[id(item)]=s
def printable(name,s,note,group='Integrated base',angle=0,installed=True):
    s=s.clean();assert s.isValid() and len(s.Solids())==1,name
    placed=s.rotate((0,0,0),(1,0,0),angle) if angle else s
    b=placed.BoundingBox();placed=placed.translate((-b.xmin,-b.ymin,-b.zmin))
    cq.exporters.export(placed,str(ROOT/'stl'/(name+'.stl')),tolerance=.07,angularTolerance=.12)
    cq.exporters.export(s,str(ROOT/'step'/(name+'.step')))
    m=trimesh.load_mesh(ROOT/'stl'/(name+'.stl'),process=True)
    c=dict(part=name,watertight=bool(m.is_watertight),consistent_winding=bool(m.is_winding_consistent),connected_components=len(m.split(only_watertight=False)),positive_volume=bool(m.volume>0),size_mm=np.round(m.extents,3).tolist(),triangles=len(m.faces),solid_volume_cm3=round(s.Volume()/1000,2))
    assert c['watertight'] and c['consistent_winding'] and c['connected_components']==1 and c['positive_volume'],c
    checks.append(c);parts.append(dict(id=name,qty=1,installed=installed,stl='stl/'+name+'.stl',step='step/'+name+'.step',note=note,size_mm=c['size_mm'],solid_volume_cm3=c['solid_volume_cm3']))
    if installed:add(name.replace('_',' '),s,'#e6ece4' if group!='Hood' else '#f6f4eb',group,(0,0,135) if group=='Hood' else (0,0,0),note)
    print(name,c['size_mm'],flush=True)
    return s

