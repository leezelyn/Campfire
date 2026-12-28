"""Campfire · fluted field kettle, chain, forged hook and folding tripod.
Run blender -b -P tools/blender/build_kettle.py -- --preview
"""
import math
import os
import sys
from math import cos, sin, tau, pi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cf_common as C
import bpy
from mathutils import Vector

SRC = os.path.join(C.REPO, 'assets', 'source', 'kettle')
OUT_GLB = os.path.join(C.REPO, 'assets', 'models', 'kettle.glb')
TEX = os.path.join(SRC, 'textures')
IRON = ('#454344', .52, .47)
PATINA = ('#625750', .54, .40)
STEEL = ('#817968', .40, .57)
BRASS = ('#d0944b', .38, .60)
GRIP = ('#743e20', .68, .04)
BLACK = ('#232226', .65, .34)
PIVOT = 1.776
BAIL = .464
HOOK = 1.300
C.reset()
root = C.empty('KettleRoot', size=.1)
stand = C.empty('KettleStandRoot', size=.16)
pivot = C.empty('Suspension', (0,0,PIVOT), stand, size=.04)
C.empty('BailAnchor',(0,0,BAIL),root,size=.019)
C.empty('HookAnchor',(0,0,HOOK-PIVOT),pivot,size=.019)
C.empty('SteamAnchor',(.316,0,.262),root,size=.021)
mesh = {k: [] for k in ('Body','Handle','Lid','Spout','Stand','ChainAndHook')}


def finish(name, obj, material=IRON):
    color,rough,metal=material
    obj['cf_color'],obj['cf_metal'],obj['cf_rough']=C.srgb(color),metal,rough
    mesh[name].append(obj)
    return obj


def turn(group, name, profile, material=IRON, sides=32):
    return finish(group,C.lathe(name,profile,sides),material)


def bar(group,name,pts,radii,material=IRON,sides=8):
    return finish(group,C.sweep(name,pts,radii,sides=sides,cap_end=True),material)


pot = turn('Body','Kettle',[(0,.005),(.125,.004),(.137,0),(.147,.002),(.15,.011),
    (.17,.021),(.19,.045),(.2,.079),(.204,.109),(.202,.144),(.19,.176),(.169,.201),
    (.141,.221),(.111,.233),(.107,.242),(.112,.251),(.104,.254),(.098,.241)],IRON,64)
# Shallow vertical fluting. Stop before the rolled neck and heel.
for v in pot.data.vertices:
    x,y,z=v.co
    ridge=.0047*max(0,1-((z-.118)/.103)**2)*(.5+.5*cos(16*math.atan2(y,x)))
    v.co.x *= 1+ridge/.2
    v.co.y *= 1+ridge/.2
turn('Body','Heel',[(.133,.004),(.146,.003),(.151,.008),(.15,.015),(.149,.017)],BLACK)
turn('Body','Rolled neck',[(.104,.238),(.114,.24),(.116,.246),(.113,.253),(.106,.253)],BRASS,40)
turn('Body','Shoulder bead',[(.155,.207),(.16,.211),(.153,.215),(.147,.216)],PATINA,40)
for s in (-1,1):
    x=s*.159
    finish('Body',C.rounded_box('Lug',(.035,.038,.06),(x,0,.207),normal=(0,-1,0),tangent=(0,0,1),p=3,res=3),IRON)
    bar('Body','Pivot',[(s*t,0,.226) for t in (.158,.182,.192,.20)],[.011,.012,.012,.008],BRASS,10)
    bar('Handle','Eye',[(s*t,0,.226) for t in (.174,.181,.192)],[.015,.018,.013],PATINA,12)
    arch = [(s*r,0,z) for r,z in [(.182,.222),(.19,.254),(.191,.30),(.182,.347),(.158,.389),(.119,.423),
                                  (.074,.44),(.04,.444),(.027,.448),(.013,.460),(0,.464)]]
    bar('Handle','Bail',C.catmull(arch,2),[.0074]*21,STEEL)
    bar('Handle','Stop',[(s*t,0,h) for t,h in [(.058,.442),(.051,.443),(.042,.444)]],[.009,.011,.009],BRASS)
turn('Lid','Lid',[(.098,.244),(.111,.251),(.117,.255),(.114,.261),(.086,.271),(.052,.278),(.021,.28),(0,.281)],IRON,40)
turn('Lid','Lip',[(.111,.252),(.119,.254),(.119,.258),(.115,.26)],STEEL,40)
turn('Lid','Finial',[(.022,.278),(.028,.282),(.026,.288),(.013,.291),(.012,.305),(.019,.31)],BRASS,20)
turn('Lid','Knob',[(.014,.298),(.029,.302),(.033,.311),(.032,.323),(.025,.33),(0,.33)],GRIP,20)
turn('Lid','Rivet',[(.009,.328),(.01,.332),(0,.335)],BRASS,12)
# Hollow tapered swan neck, with the joint set well underneath the shoulder.
spine = C.catmull([(.156,0,.079),(.202,0,.090),(.241,0,.112),(.268,0,.148),(.285,0,.205),(.301,0,.237),(.316,0,.255)],3)
radii = [.042,.040,.038,.036,.033,.031,.028,.026,.024,.023,.021,.020,.019,.018,.0175,.017,.017,.0185,.021]
tube = C.sweep('Spout wall',spine,radii,14,cap_start=False)
C.solidify(tube,.003,offset=-1)
C.apply_modifiers(tube)
finish('Spout',tube)
bar('Spout','Socket',[(.185,0,.084),(.202,0,.09),(.211,0,.095)],[.042,.043,.037],PATINA,16)
rim = C.sweep('Rolled mouth',spine[-3:],[.018,.022,.023],16,cap_start=False)
C.solidify(rim,.0035,offset=-1)
C.apply_modifiers(rim)
finish('Spout',rim,BRASS)

# Three long staves with forged shoes, hinge pins and brass compression bands.
for deg in (100,222,342):
    a=-math.radians(deg)
    d=Vector((cos(a),sin(a),0))
    def leg(z):
        return d*(.049+1.47*(1-z/1.85))+Vector((0,0,z))
    bar('Stand','Leg',[leg(t) for t in (.012,.12,1.49,1.80,1.88)],[.013,.017,.018,.021,.021],IRON,10)
    for z,r,mat,h in [(.064,.021,BLACK,.096),(.119,.021,BRASS,.021),(.537,.019,STEEL,.022),
                      (1.68,.022,BRASS,.022),(1.77,.024,PATINA,.12),(1.84,.026,BRASS,.016)]:
        bar('Stand','Collar',[leg(z+h*i) for i in (-.5,-.35,.35,.5)],[.9*r,r,r,.9*r],mat)
    finish('Stand',C.rounded_box('Foot',(.054,.084,.014),leg(.008),normal=(0,0,1),tangent=d,p=4,res=2),BLACK)
    bar('Stand','Cap bolt',[leg(1.84)+d*t for t in (.008,.033,.043)],[.011,.014,.01],BRASS)
turn('Stand','Hinge',[(.006,1.786),(.041,1.8),(.064,1.846),(.072,1.89),(.062,1.907),(.031,1.912)],PATINA,18)
turn('Stand','Crown',[(.059,1.901),(.07,1.909),(.068,1.92),(.04,1.933),(0,1.94)],BRASS,18)
turn('Stand','Swivel',[(.01,1.77),(.019,1.785),(.022,1.81)],STEEL,12)
bar('Stand','Hinge pin',[(0,y,1.776) for y in (-.026,.026)],[.007,.007],BRASS)

# Opposing links. First link hangs from the transverse pin. All geometry below
# the pin is local to the pendulum so the chain and kettle always swing together.
for i in range(5):
    centre = -.044-i*.065
    axis = Vector((1,0,0) if not i%2 else (0,1,0))
    pts=[axis*(.020*cos(j*tau/16))+Vector((0,0,centre+.038*sin(j*tau/16))) for j in range(17)]
    finish('ChainAndHook',C.curve_tube('Link',pts,.0056,sides=6,caps=False),STEEL)
hook = [(0,y,z) for y,z in [(-.026,-.349),(-.028,-.37),(-.009,-.386),(.021,-.375),(.027,-.346),(.009,-.329),
                            (-.013,-.335),(-.019,-.354),(.006,-.403),(.036,-.449),(.03,-.478),
                            (0,-.491),(-.035,-.479),(-.041,-.452),(-.033,-.436)]]
# The upper loop crosses the last link at the inside crown only.
hook = hook[3:]
hook[0]=(0,.024,-.368)
hook[1]=(0,.023,-.345)
hook[2]=(0,0,-.329)
finish('ChainAndHook',C.curve_tube('Hook',C.catmull(hook,3),.0075,sides=8),BRASS)
root.location.z=HOOK-BAIL
for key,parts in mesh.items():
    parent = stand if key=='Stand' else pivot if key=='ChainAndHook' else root
    for ob in parts:
        ob.parent=parent
bpy.context.view_layer.update()
C.merge_flat_panels(2.5)
all_parts=[obj for group in mesh.values() for obj in group]
C.unwrap_uv1(all_parts,uv0_tile=.10,margin=.004)
base,orm=C.bake_weathering(all_parts,'kettle_iron',TEX,size=1024,dirt_height=.016,fade=.12,
    edge_wear=.41,ao_distance=.039,seed=17,metal=True,chips=.22,chip_color='#8e836c',rust=.11,
    soot_bottom=(.004,.08,.83))
iron=C.baked_material('KettleIron',base,orm,None)
frame=C.baked_material('StandIron',base,orm,None)
for key,parts in mesh.items():
    for ob in parts:
        C.set_material(ob, frame if key in ('Stand','ChainAndHook') else iron)
    C.join(parts,key)
print(f'[kettle] triangles: {C.triangle_count()}')
print(f'[kettle] exported {OUT_GLB} ({C.export_glb(OUT_GLB) / 1024:.0f} KB)')
print(f'[kettle] saved .blend ({C.save_blend(os.path.join(SRC, "kettle.blend")) / 1024:.0f} KB)')
if '--preview' in sys.argv:
    C.preview(os.path.join(SRC,'preview.png'),(2.5,-4.6,2.18),(0,0,.88),key_loc=(1,-2.1,2.42),size=(900,820),samples=24)
