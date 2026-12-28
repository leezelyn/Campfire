"""Campfire · split oak torch with a riveted brazier and pitch-soaked linen.
Run blender -b -P tools/blender/build_torch.py -- --preview
"""
import math
import os
import sys
from collections import defaultdict
from math import cos, sin, tau

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cf_common as C
from mathutils import Vector

OUT_GLB = os.path.join(C.REPO, 'assets', 'models', 'torch.glb')
SRC = os.path.join(C.REPO, 'assets', 'source', 'torch')
TEX = os.path.join(SRC, 'textures')
C.reset()
root = C.empty('TorchRoot', size=.10)
C.empty('FlameAnchor', (0, 0, 1.292), root, size=.04)
C.empty('GripAnchor', (0, 0, .58), root, size=.04)
bins = defaultdict(list)
OAK = ('#845634', .70, 0, 3)
IRON = ('#4d4c4a', .51, .66, 0)
DARK = ('#2c2a28', .57, .50, 0)
BRASS = ('#d4a25c', .4, .60, 0)
HIDE = ('#75391f', .78, 0, 0)
EDGE = ('#ae6434', .71, 0, 0)
LACE = ('#e1af6e', .87, 0, 0)
PITCH = ('#764526', .97, 0, 5)
CHAR = ('#372118', .91, 0, 4)


def add(ob, mat):
    bins[mat].append(ob)
    return ob


def radial(a, r=1., z=0.):
    return Vector((r*cos(a), r*sin(a), z))


def ring(name, z, r, h, mat, sides=18):
    shape = [(.84, -.50), (.955, -.50), (1, -.33), (1, .33), (.955, .5), (.84, .5)]
    add(C.lathe(name, [(s*r, z+t*h) for s,t in shape], sides), mat)


def stud(name, a, r, z, size):
    add(C.sweep(name, [radial(a, r+d*size, z) for d in (-.38, .14, .46)],
                [size, size, .63*size], sides=6, cap_start=False, cap_end=True), BRASS)


# Each socket overlaps the stave, including the long split seam under the laces.
add(C.lathe('Oak', [(0,.046),(.021,.046),(.025,.105),(.026,.196),(.024,.303),
                    (.027,.428),(.028,.578),(.028,.691),(.032,.776),(.033,.892),(0,.892)], 16), OAK)
for a, r, z in [(-.94,.025,.212),(-2.38,.025,.363),(.75,.030,.747)]:
    add(C.rounded_box('Knot', (.013,.025,.006), radial(a,r,z), normal=radial(a),
                      tangent=(0,0,1), res=2, p=2.4), ('#4d2b18',.83,0,3))
add(C.lathe('Ferrule', [(0,0),(.012,0),(.026,.041),(.028,.081),(.024,.092)], 16), DARK)
ring('Foot band',.084,.029,.011,BRASS,16)
seam = -1.78
grip_path = [seam+.26+(tau-.52)*i/18 for i in range(19)]
add(C.strip('Hide', [radial(a,.032,.5715) for a in grip_path], [radial(a) for a in grip_path],
            .239, .008), HIDE)
for s in (-1,1):
    a = seam+.264*s
    add(C.curve_tube('Bound edge', [radial(a,.035,z) for z in (.452,.691)],.0022,sides=6), EDGE)
    for j in range(9):
        z = .461+.0275*j
        stud('Eyelet',seam+.384*s,.036,z,.0041)
        if j < 8:
            cord = [radial(seam+s*u,r,z+v) for u,r,v in [(.38,.037,0),(0,.038+.00155*s,.01375),(-.38,.037,.0275)]]
            add(C.curve_tube('Waxed lace',cord,.00165,sides=4), LACE)
for z in (.445,.699):
    ring('Grip collar',z,.0385,.022,IRON)
    ring('Beading',z,.0392,.010,BRASS)
eye = -2.96
loop = [radial(eye,.047+.012*cos(tau*i/14),.693+.016*sin(tau*i/14)) for i in range(15)]
add(C.curve_tube('Ring',loop,.0032,sides=6),BRASS)
wrist = C.catmull([radial(eye,r,z) for r,z in [(.048,.69),(.065,.655),(.094,.541),(.091,.443),
                                               (.077,.422),(.059,.444),(.05,.532),(.053,.678),(.061,.66)]],3)
add(C.strip('Wrist sling',wrist,[radial(eye+math.pi/2) for _ in wrist],.016,.004),HIDE)

# Forged socket and open basket. The tines and hoops stay dark while the fuel glows.
add(C.lathe('Socket',[(.03,.818),(.037,.828),(.036,.895),(.039,.915),(.053,.93),(.069,.958),(.077,.995),(.069,.991)],20),IRON)
for z,r,h,mat in [(.829,.039,.014,BRASS),(.887,.038,.01,DARK),(.904,.041,.013,BRASS),
                  (.945,.066,.012,DARK),(.983,.079,.026,IRON),(.979,.08,.007,BRASS),
                  (1.169,.099,.033,IRON),(1.181,.100,.009,BRASS)]:
    ring('Braze',z,r,h,mat,20)
for j in range(8):
    a = -math.pi*.5+tau*j/8
    pts = [radial(a,r,z) for r,z in [(.054,.935),(.075,.979),(.093,1.104),(.096,1.174),(.096,1.197),(.094,1.222)]]
    add(C.strip('Spear',pts,[radial(a)]*len(pts),.023,.008,taper=lambda t: 1 if t<.99 else .065),DARK)
    stud('Rivet',a,.079,.99,.0058)
    stud('Rivet',a,.1,1.165,.0066)
add(C.lathe('Wick',[(0,.954),(.054,.951),(.069,.984),(.076,1.074),(.083,1.178),
                    (.078,1.215),(.064,1.253),(.036,1.266),(0,1.269)],18),PITCH)
helix, normals, hem = [], [], []
for i in range(91):
    t=i/90
    a=tau*5*t
    z=.98+.231*t
    r=.071+.012*min(1., t*1.32)-.004*max(0,(t-.88)/.12)
    helix.append(radial(a,r,z))
    normals.append(radial(a))
    hem.append(radial(a,r+.0018,z-.019))
add(C.strip('Pitch linen',helix,normals,.042,.0038),('#8e5a35',.95,0,5))
add(C.curve_tube('Scorched hem',hem,.0014,sides=4),('#482d1d',.97,0,5))
for i in range(12):
    a = tau*i/12
    z = 1.259+.025*(.5+.5*sin(i*1.716))
    points=[radial(a,.061,1.18),radial(a+.03,.068,1.23),radial(a+.12,.063+.012*sin(i*2),z)]
    add(C.sweep('Splint',points,[.012,.014,.009],5,cap_end=True,smooth=False),CHAR)
add(C.lathe('Char crown',[(.065,1.23),(.051,1.269),(.031,1.284),(0,1.292)],14,smooth=False),CHAR)
C.merge_flat_panels(2.5)
parts, head, shaft = [], [], []
for (color,rough,metal,pattern),items in bins.items():
    ob=C.join(items,items[0].name)
    ob['cf_color'],ob['cf_rough'],ob['cf_metal'],ob['cf_pattern']=C.srgb(color),rough,float(metal),float(pattern)
    parts.append(ob)
    (head if pattern in (4,5) else shaft).append(ob)
C.unwrap_uv1(parts, uv0_tile=.074,margin=.004)
base,orm,relief,glow=C.bake_weathering(parts,'torch',TEX,size=1024,dirt_height=.054,fade=.15,
    edge_wear=.51,ao_distance=.04,patterns=True,metal=True,seed=29,glow_z=(1.148,1.266),
    glow_colors=('#901604','#ff8129'),grain_contrast=1.,normal_depth=.0024,soot_top=(1.143,1.29,.67))
wood=C.baked_material('TorchWood',base,orm,relief,.85,normal_uv='UV1')
weave=C.weave_normal('torch_weave_normal',TEX,size=256,period=6,strength=1.9)
ember=C.baked_material('TorchEmber',base,orm,weave,.92,emissive_path=glow,emissive_strength=1)
for things,material,name in [(shaft,wood,'Handle'),(head,ember,'Wrap')]:
    for ob in things:
        C.set_material(ob,material)
    C.join(things,name).parent=root
print(f'[torch] triangles: {C.triangle_count()}')
print(f'[torch] exported {OUT_GLB} ({C.export_glb(OUT_GLB,tangents=True) / 1024:.0f} KB)')
print(f'[torch] saved .blend ({C.save_blend(os.path.join(SRC, "torch.blend")) / 1024:.0f} KB)')
if '--preview' in sys.argv:
    C.preview(os.path.join(SRC,'preview.png'),(-.80,-1.97,1.14),(0,0,.652),key_loc=(.4,-1,1.7),size=(700,960),samples=22)
