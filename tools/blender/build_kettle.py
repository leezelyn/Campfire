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


# A single spun shell from the foot through the shoulder. Fade the flutes
# with a zero slope at both ends so the specular reflection stays continuous.
pot = turn('Body','Kettle',[(0,.004),(.139,0),(.148,.002),(.151,.013),
    (.166,.021),(.179,.032),(.190,.046),(.198,.063),(.202,.081),(.204,.102),
    (.204,.123),(.201,.144),(.195,.163),(.185,.181),(.172,.196),(.156,.208),
    (.138,.219),(.111,.234),(.108,.245)],IRON,64)
for v in pot.data.vertices:
    x,y,z=v.co
    ridge=.004*max(0,1-((z-.118)/.103)**2)**2*(.5+.5*cos(16*math.atan2(y,x)))
    v.co.x *= 1+ridge/.2
    v.co.y *= 1+ridge/.2
turn('Body','Rolled neck',[(.108,.238),(.113,.24),(.114,.244),(.111,.248)],BRASS,40)
turn('Body','Shoulder bead',[(.156,.207),(.157,.210),(.147,.213)],PATINA,40)
arch = [(.182,.222),(.19,.254),(.191,.30),(.182,.347),(.158,.389),(.119,.423),
        (.074,.44),(.04,.444),(.027,.448),(.013,.460),(0,.464)]
# One continuous bail, including the saddle that rests on the hook.
path = [(-x,0,z) for x,z in arch] + [(x,0,z) for x,z in arch[-2::-1]]
bar('Handle','Bail',C.catmull(path,2),[.0074]*41,STEEL)
for s in (-1,1):
    x=s*.159
    finish('Body',C.rounded_box('Lug',(.035,.038,.06),(x,0,.207),normal=(0,-1,0),tangent=(0,0,1),p=3,res=3),IRON)
    bar('Body','Pivot',[(s*t,0,.226) for t in (.158,.182,.192,.20)],[.011,.012,.012,.008],BRASS,10)
    bar('Handle','Eye',[(s*t,0,.226) for t in (.174,.181,.192)],[.015,.018,.013],PATINA,12)
    bar('Handle','Stop',[(s*t,0,h) for t,h in [(.058,.442),(.051,.443),(.042,.444)]],[.009,.011,.009],BRASS)
turn('Lid','Lid',[(.106,.246),(.116,.250),(.117,.255),(.112,.26),(.094,.267),
                  (.072,.273),(.047,.278),(.018,.281)],IRON,40)
turn('Lid','Lip',[(.115,.250),(.119,.252),(.119,.255),(.115,.257)],STEEL,40)
turn('Lid','Finial',[(.023,.279),(.027,.282),(.024,.286),(.014,.289),(.012,.299),(.019,.302)],BRASS,20)
turn('Lid','Knob',[(.014,.298),(.022,.302),(.029,.306),(.032,.311),(.032,.317),
                   (.029,.323),(.022,.327),(.009,.329)],GRIP,24)
turn('Lid','Rivet',[(.011,.328),(.009,.331),(0,.332)],BRASS,16)


def make_spout():
    # Planar Bezier, in millimetres. Its derivative gives the exact cross-section
    # plane, even at the two turns and where the lip curls back into the bore.
    control = [(167,84),(220,89),(259,90),(282,152),(288,239),(319,251),(353,260)]
    tangent = [(b[0]-a[0],b[1]-a[1]) for a,b in zip(control,control[1:])]

    def bezier(pts,t):
        n = len(pts)-1
        return [sum(math.comb(n,i)*(1-t)**(n-i)*t**i*v for i,v in enumerate(axis))
                for axis in zip(*pts)]

    def radius(t):
        # Keep the throat tangent-continuous as it narrows towards the outlet.
        return 15 + 32*(1-t)**2.4 - 3*max(0,(t-.68)/.32)**2

    def shell(name, profile, material):
        sides = 20
        verts, faces = [], []
        for j,(t,r) in enumerate(profile):
            x,z = bezier(control,t)
            dx,dz = bezier(tangent,t)
            length = math.hypot(dx,dz)
            for i in range(sides):
                a = tau*i/sides
                off = r*cos(a)/length
                verts.append(((x-dz*off)*.001, -r*sin(a)*.001, (z+dx*off)*.001))
                if j:
                    u,v = (j-1)*sides+i, (j-1)*sides+(i+1)%sides
                    faces.append((u,v,v+sides,u+sides))
        finish('Spout',C.mesh_object(name,verts,faces),material)

    # End the iron and start the narrow brass lip on exactly the same ring.
    lip = .974
    path = [.025,.087] + [.12+i*.032 for i in range(26)] + [lip]
    shell('Gooseneck', [(t,radius(t)) for t in path], IRON)
    shell('Ferrule', [(t,radius(t)+d) for t,d in
                     [(.233,-.6),(.241,1.4),(.252,2.0),(.276,2.0),(.287,1.4),(.295,-.6)]],
          ('#a5723e',.39,.62))
    shell('Inturned mouth', [(lip,radius(lip)),(.984,12.28),(.992,12.04),(.998,11.64),
                            (1,11.08),(.999,10.48),(.995,10.02),(.987,9.78)], BRASS)
    shell('Bore', [(.987,9.78),(.93,10.94),(.86,11.95),(.78,12.42),(.68,13.9),
                   (.53,16.8),(.39,21.5)], BLACK)
    x,z = bezier(control,1)
    outlet = C.empty('SteamAnchor',(x*.001,0,z*.001),root,size=.015)
    # Local +X is the direction of both the escaping steam and the first drop.
    dx,dz = tangent[-1]
    outlet.rotation_euler.y = -math.atan2(dz,dx)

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
# Preserve the regular cross-sections of the spout rather than dissolving
# shallow longitudinal edges into irregular triangles along the silhouette.
C.merge_flat_panels(2.5)
make_spout()
for key,parts in mesh.items():
    parent = stand if key=='Stand' else pivot if key=='ChainAndHook' else root
    for ob in parts:
        ob.parent=parent
bpy.context.view_layer.update()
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
