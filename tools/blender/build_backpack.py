"""Campfire · expedition pack with a stitched badge, rolled blanket, flask and map.
Run blender -b -P tools/blender/build_backpack.py -- --preview
"""
import os
import sys
import math
from math import sin, cos, tau, pi
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cf_common as C
import bpy
from mathutils import Vector, Matrix

OUT_GLB = os.path.join(C.REPO, 'assets', 'models', 'backpack.glb')
SRC = os.path.join(C.REPO, 'assets', 'source', 'backpack')
TEX = os.path.join(SRC,'textures')
C.reset()
root=C.empty('BackpackRoot',size=.16)
hinge=C.empty('LidPivot',(0,.121,.649),root,size=.046)
CANVAS, LID, POCKET = '#42665c','#587d6d','#537665'
EDGE, GUSSET, WOOL = '#284238','#35564d','#a15139'
HIDE, TAN, SEAM, GOLD = '#8e4829','#b16a3b','#f5ce87','#eaba68'
families=defaultdict(list)
fabrics=defaultdict(list)
front=Vector((0,-1,0))


def cloth(ob,colour,moving=False):
    fabrics[(colour,moving)].append(ob)
    return ob


def trim(ob,colour,family='Trim'):
    # Attribute colours let the entire embroidery, thread and seams share one draw call.
    layer=ob.data.color_attributes.new(name='Color',type='BYTE_COLOR',domain='POINT')
    col=(*C.srgb(colour),1)
    for vert in layer.data:
        vert.color=col
    families[family].append(ob)
    return ob


def wire(points,width,col,family='Trim',sides=4):
    return trim(C.curve_tube('Welt',points,width,sides=sides),col,family)


def strap(pts,width=.032,thick=.005,color=TAN,norm=None,taper=None):
    normals = norm or [front]*len(pts)
    return trim(C.strip('Hide',pts,normals,width,thick,taper=taper),color,'SaddleLeather')


def stud(x,y,z,r=.008):
    shape = [(x,y+.004,z),(x,y-.002,z),(x,y-.005,z)]
    trim(C.sweep('Snap',shape,[r,r,.58*r],sides=8,cap_start=False,cap_end=True),GOLD,'Hardware')


def buckle(x,y,z,w=.043,h=.040):
    a,b=w/2,h/2
    ring=[(x+u,y,z+v) for u,v in [(-a,-b+.005),(-a+.005,-b),(a-.005,-b),(a,-b+.005),
        (a,b-.005),(a-.005,b),(-a+.005,b),(-a,b-.005),(-a,-b+.005)]]
    wire(ring,.0033,GOLD,'Hardware',6)
    wire([(x-a,y,z),(x+a,y,z)],.0026,'#be8743','Hardware')
    wire([(x,y,z),(x,y-.003,z-b-.002)],.0024,GOLD,'Hardware')


def stitch(x,y,z,count,step=.013):
    verts,faces=[],[]
    for i in range(count):
        k=z+i*step
        f=len(verts)
        verts.extend([(x+dx,y,k+dz) for dx,dz in [(-.00083,0),(.00083,0),(.00083,.0065),(-.00083,.0065)]])
        faces.append((f,f+1,f+2,f+3))
    trim(C.mesh_object('Saddle stitch',verts,faces,smooth=False),SEAM)


def fold(v):
    x,y,z=v
    w=(z-.39)/.39
    d=.005*sin(47*z+8*x+3*y)+.004*sin(27*z-11*x)+.0025*cos(72*z+17*x)
    return Vector((x*(1+.065*w+d*2),y*(1+.12*w)+d,z+.003*sin(26*x+11*y)))


cloth(C.superellipsoid('Canvas',(.19,.149,.386),p=3.35,res=10,center=(0,0,.401),deform=fold),CANVAS)
cloth(C.superellipsoid('Heel',(.18,.142,.084),p=4,res=5,center=(0,0,.092)),EDGE)
cloth(C.superellipsoid('Back',(.16,.038,.30),p=4,res=5,center=(0,.137,.404)),GUSSET)

# Rolled lip on the cover and both bellows pockets. Broad top surface curves into
# the vertical face with the hem following the turned corners.
def flap(cx, path, half, color, moving=False):
    run=C.catmull([(cx,y,z) for y,z in path],2)
    normals=[]
    for j,p in enumerate(run):
        t=Vector(run[min(len(run)-1,j+1)])-Vector(run[max(0,j-1)])
        normals.append(Vector((0,t.z,-t.y)).normalized())
    def taper(t):
        return 1-.093*max(0,(t-.84)/.16)**2-.095*max(0,1-t/.2)
    thickness=.018 if moving else .012
    sheet=C.strip('Cover',run,normals,half*2,thickness,taper=taper)
    for v in sheet.data.vertices:
        v.co.z -= .0035*abs((v.co.x-cx)/half)**2
    cloth(sheet,color,moving)
    left=[Vector(p)+n*(thickness*.32)+Vector((-half*taper(i/(len(run)-1)),0,-.003))
          for i,(p,n) in enumerate(zip(run,normals))]
    right=[Vector((2*cx-v.x,v.y,v.z)) for v in left]
    welt=left+list(reversed(right))
    cloth(C.curve_tube('Hem',welt,.0042 if moving else .003,sides=6),EDGE,moving)
    return run,normals


cover,normals=flap(0,[(.121,.649),(.155,.735),(.113,.79),(.006,.814),(-.105,.8),
                     (-.171,.755),(-.177,.686),(-.175,.619),(-.171,.593)],.209,LID,True)

for s in (-1,1):
    x=.092*s
    cloth(C.superellipsoid('Bellows',(.0865,.056,.122),p=4.2,res=6,center=(x,-.181,.321)),POCKET)
    flap(x,[(-.145,.40),(-.17,.446),(-.216,.446),(-.24,.42),(-.241,.382)],.086,LID)
    rim=[(x+u,-.223,z) for u,z in [(-.075,.414),(-.075,.244),(-.07,.23),(-.054,.22),(.05,.22),(.069,.228),(.075,.247),(.075,.414)]]
    wire(rim,.0031,EDGE)
    strap([(x,-.241,.417),(x,-.249,.389),(x,-.242,.36),(x,-.242,.324),(x,-.242,.314)],
          width=.036,thick=.006,color=HIDE,taper=lambda t:1-.76*max(0,4*t-3))
    for k in (-1,1):
        stitch(x+.013*k,-.2458,.327,3)
    stud(x,-.246,.347,.010)
    # Long load straps, punched tongues, keepers and tensioning buckles.
    x=.108*s
    path=[Vector(p)+n*.014+Vector((x,0,0)) for p,n in zip(cover,normals)]
    path += [Vector((x,-.182,z)) for z in (.57,.533,.496,.476,.463)]
    strap(path,norm=normals+[front]*5,taper=lambda t:1-.82*max(0,(t-.95)/.05))
    strap([(x,-.149,.576),(x,-.175,.539),(x,-.164,.478),(x,-.152,.448)],.042,color=HIDE)
    for k in (-1,1):
        stitch(x+.012*k,-.1856,.481,7)
    for z in (.489,.506,.523,.54):
        trim(C.sweep('Punch',[(x,-.184,z),(x,-.1858,z)],[.0026,.0026],7,cap_start=False,cap_end=True),'#381d13')
    buckle(x,-.19,.556)
    strap([(x-.021,-.181,.58),(x-.018,-.192,.58),(x+.018,-.192,.58),(x+.021,-.181,.58)],
          .012,.004,HIDE)
    # Collared map and bottle sleeves.
    x=.211*s
    cloth(C.superellipsoid('Gusset',(.065,.081,.128),p=3.7,res=5,center=(x,.002,.257)),GUSSET)
    for z,r,h,color in [(.354,.065,.031,HIDE),(.368,.0655,.005,TAN),(.235,.064,.010,EDGE)]:
        loop=[(x+r*cos(tau*j/16),.081*sin(tau*j/16),z) for j in range(17)]
        strap(loop,h,.004,color,[(cos(tau*j/16),sin(tau*j/16),0) for j in range(17)])
    stud(x,-.084,.352)
    # Shoulder pads and hip belt.
    pad=C.catmull([(.07*s,.143,.694),(.106*s,.206,.663),(.117*s,.237,.577),(.114*s,.219,.426),
                   (.11*s,.208,.331),(.134*s,.17,.235)],3)
    cloth(C.strip('Harness',pad,[(0,1,.25)]*len(pad),.069,.028,taper=lambda t:1-.48*t),GUSSET)
    strap([(q[0],q[1]+.018,q[2]) for q in pad],.025,.004,HIDE,[(0,1,.25)]*len(pad))
    buckle(.11*s,.235,.363,.038,.033)
    cloth(C.superellipsoid('Waist',(.102,.038,.063),p=3.3,res=4,center=(.124*s,.146,.192)),EDGE)
    for z in (.53,.568):
        strap([(.16*s,-.101,z),(.197*s,-.064,z),(.207*s,.003,z),(.194*s,.09,z),(.153*s,.124,z)],
              .024,.005,HIDE,[(s,0,0)]*5)
    C.empty('HandleSocketR' if s>0 else 'HandleSocketL',(.065*s,.097,.804),root,size=.016)

handle=C.catmull([(-.068,.094,.782),(-.063,.094,.827),(-.039,.094,.859),
                  (.037,.094,.859),(.063,.094,.827),(.068,.094,.782)],3)
strap(handle,.021,.01,HIDE)
for s in (-1,1):
    stud(.067*s,.085,.809,.007)

# Enamel canteen in the right-hand pocket and a loosely rolled map opposite it.
def flask(label,profile,col,family='Hardware'):
    trim(C.lathe(label,profile,18,loc=(.223,0,0)),col,family)


flask('Canteen',[(.046,.331),(.052,.398),(.052,.471),(.047,.496),(.038,.511),(.025,.516),(.024,.532)],'#b5c2bd')
flask('Enamel',[(.0525,.383),(.053,.471)],'#257477','Trim')
for z in (.393,.461,.48,.522):
    r=.054 if z<.48 else .053 if z==.48 else .029
    flask('Bead',[(.95*r,z-.005),(r,z-.002),(r,z+.003),(.95*r,z+.005)],'#e9d6ae')
flask('Cap',[(.025,.526),(.03,.529),(.03,.549),(.026,.553),(0,.553)],'#94683b')
wire([(.223+.019*cos(tau*i/16),0,.559+.023*sin(tau*i/16)) for i in range(17)],.0033,GOLD,'Hardware',6)
loc=Matrix.Translation((-.214,.005,.35)) @ Matrix.Rotation(-.161,4,'Y')
roll=C.lathe('Map',[(.045,-.013),(.045,.221),(.043,.223),(.041,.221),(.041,.190),(.033,.19),
                     (.033,.235),(.029,.235),(.029,.19),(.022,.19),(.022,.232),(.018,.232),(.018,.154)],18)
roll.data.transform(loc)
trim(roll,'#ddba79')
for z,w,c in [(.134,.021,HIDE),(.195,.004,'#a47543')]:
    band=C.lathe('Tie',[(.046,z-w/2),(.047,z+w/2)],18)
    band.data.transform(loc)
    trim(band,c,'SaddleLeather')
# Striped wool blanket slung under the front pockets. Tightly coiled ends are
# modelled in relief and remain visible at grazing angles.
def blanket_section(profile,c):
    ob=C.lathe('Wool',profile,24)
    ob.data.transform(Matrix.Translation((0,-.19,.09445)) @ Matrix.Rotation(pi/2,4,'Y'))
    cloth(ob,c)


blanket_section([(0,-.27),(.075,-.27),(.087,-.273),(.093,-.264),(.094,-.18),(.092,-.138),
                 (.094,-.085),(.094,.085),(.092,.138),(.094,.18),(.093,.264),(.087,.273),(.075,.27),(0,.27)],WOOL)
for s in (-1,1):
    for xx,w,c in [(.187,.003,'#e7c596'),(.201,.010,'#f2ce99'),(.216,.004,'#efd599'),(.25,.006,'#713323')]:
        x=s*xx
        blanket_section([(.0948,x-w/2),(.0948,x+w/2)],c)
    spiral=[(.272*s,-.19+(.003+.078*i/72)*cos(4.25*tau*i/72),.09445+(.003+.078*i/72)*sin(4.25*tau*i/72)) for i in range(73)]
    wire(spiral,.0038,'#743125')
    wire([(x+s*.002,y,z+.002) for x,y,z in spiral],.0012,'#d68857')
    a=[j*tau/24 for j in range(25)]
    strap([(.141*s,-.19-.095*cos(t),.09445+.095*sin(t)) for t in a],
          .031,.005,HIDE,[(0,-cos(t),sin(t)) for t in a])
    buckle(.141*s,-.289,.109,.041,.033)
    strap([(.141*s,-.13,.218),(.141*s,-.182,.184),(.141*s,-.201,.19)],.031,.005,HIDE)
    stud(.141*s,-.288,.069,.005)

# The layered alpine patch uses thin coloured faces instead of a floating decal.
def motif(points,depth,col):
    verts=[(x*.001,-.188-depth*.00055,.682+z*.001) for x,z in points]
    trim(C.mesh_object('Badge',verts,[tuple(range(len(verts)))],smooth=False),col)


border=[(-52,35),(-52,-10),(-36,-32),(0,-51),(36,-32),(52,-10),(52,35),(0,52)]
motif(border,1,'#14352f')
outline=[(.001*x,-.1895,.682+.001*z) for x,z in border+[border[0]]]
wire(outline,.0035,'#d8a962','Trim',6)
motif([(16+13*cos(tau*i/16),15+13*sin(tau*i/16)) for i in range(16)],4,'#f89a46')
motif([(-42,-14),(-11,24),(20,-14)],5,'#d0c595')
motif([(-24,8),(-11,24),(3,7),(-5,11),(-10,6),(-17,12)],6,'#fff0cc')
motif([(-6,-15),(21,11),(42,-15)],7,'#76a593')
motif([(9,-1),(21,11),(32,-2),(21,2),(18,-2)],8,'#fff0d4')
motif([(-27,-21),(24,-21),(0,-34)],7,'#d7964c')

C.merge_flat_panels(4)
soft=[]
for (color,moving),items in fabrics.items():
    ob=C.join(items,items[0].name)
    ob['cf_color']=C.srgb(color)
    ob['cf_rough']=.895
    ob['moving']=moving
    soft.append(ob)
C.unwrap_uv1(soft,uv0_tile=.074,margin=.0038)
base,orm=C.bake_weathering(soft,'pack_fabric',TEX,size=1024,dirt_height=.119,fade=.2,
    edge_wear=.39,ao_distance=.04,stains=.22,seed=47)
weave=C.weave_normal('pack_weave_normal',TEX,period=6,strength=1.45)
fabric=C.baked_material('PackFabric',base,orm,weave,.64)
bpy.context.view_layer.update()
panels={which:[o for o in soft if bool(o.get("moving"))==which] for which in (True,False)}
for moving,name,parent in [(False,'PackBody',root),(True,'Lid',hinge)]:
    things=panels[moving]
    for item in things:
        C.set_material(item,fabric)
    ob=C.join(things,name)
    ob.parent=parent
    ob.matrix_parent_inverse=parent.matrix_world.inverted()
for name,rough,metal in [('SaddleLeather',.69,0),('Hardware',.38,.58),('Trim',.86,0)]:
    material=C.pbr(name,(1,1,1),rough,metal,cull=False)
    tree=material.node_tree
    vc=tree.nodes.new('ShaderNodeVertexColor')
    vc.layer_name='Color'
    tree.links.new(vc.outputs['Color'],tree.nodes['Principled BSDF'].inputs['Base Color'])
    ob=C.join(families[name],name)
    C.set_material(ob,material)
    ob.parent=root
    if name=='Trim':
        ob['noCastShadow']=True
print(f'[backpack] triangles: {C.triangle_count()}')
print(f'[backpack] exported {OUT_GLB} ({C.export_glb(OUT_GLB,tangents=True) / 1024:.0f} KB)')
print(f'[backpack] saved .blend ({C.save_blend(os.path.join(SRC,"backpack.blend")) / 1024:.0f} KB)')
if '--preview' in sys.argv:
    C.preview(os.path.join(SRC,'preview.png'),(.72,-1.72,.91),(0,-.04,.42),key_loc=(-.4,-1.3,1.75),size=(750,900),samples=30)
