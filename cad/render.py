# blender -b -t 4 -P cad/render.py
import bpy as b, math, mathutils, os, random
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=24
s.cycles.use_denoising=False
s.render.film_transparent=True
s.render.resolution_x=1500
s.render.resolution_y=1560
s.render.filepath=os.path.abspath('site/satellite.png')
s.world=b.data.worlds.new("Studio")
s.world.color=(.52,.57,.67)
def mat(c,m=0,r=.38,e=0):
 a=b.data.materials.new(str(c));a.use_nodes=True
 p=a.node_tree.nodes.get('Principled BSDF').inputs
 p['Base Color'].default_value=(*c,1);p['Metallic'].default_value=m;p['Roughness'].default_value=r
 p['Emission Color'].default_value=(*c,1);p['Emission Strength'].default_value=e
 return a
white=mat((.82,.83,.8),.22);ink=mat((.011,.016,.025),.28)
steel=mat((.23,.27,.31),.85);silver=mat((.65,.69,.74),.8)
amber=mat((1,.185,.012),.25);red=mat((1,.025,.002),.1,.18,2)
lcd=mat((.72,.76,.69));pv=[mat((.012+i*.004,.033+i*.008,.098+i*.021),.53,.24) for i in range(4)]
def finish(a,c,r):
 a.data.materials.append(c)
 if r:
  f=a.modifiers.new('edge','BEVEL');f.width=r;f.segments=5;f.harden_normals=True
  a.modifiers.new('normal','WEIGHTED_NORMAL')
 return a
def box(x,y,z,w,d,h,c,r=0):
 b.ops.mesh.primitive_cube_add(size=1,location=(x,y,z))
 a=b.context.object;a.dimensions=(w,d,h);b.ops.object.transform_apply(location=False,rotation=False,scale=True)
 return finish(a,c,r)
def cyl(x,y,z,r,h,c,front=False):
 b.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=h,location=(x,y,z),rotation=(1.571 if front else 0,0,0))
 return finish(b.context.object,c,.25)
font=b.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
def label(t,x,z,size,c=ink,y=-34):
 b.ops.object.text_add(location=(x,y,z),rotation=(math.pi/2,0,0))
 a=b.context.object;a.data.body=t;a.data.font=font;a.data.size=size;a.data.materials.append(c)
def mesh(name,z,c):
 b.ops.wm.stl_import(filepath=os.path.abspath('cad/'+name+'.stl'))
 a=b.context.object;a.location.z=z;finish(a,c,.55)
mesh('foot',0,white)
box(0,0,2,166,141,5,ink,2)
box(0,0,133,20,20,242,steel,1.6)
mesh('join',111,ink)
for z in [36,115,148,229]:box(0,0,z,23,23,4,amber,1)
box(0,0,243,29,29,23,ink,3)
box(0,0,254,45,42,4,white,1)
box(0,0,301,96,56,90,white,5)
box(0,27,301,95,5,88,steel,2)
box(0,-29,304,68,6,36,ink,2)
box(0,-32,304,51,.7,25,lcd,.32)
label('22.6°C',-23,306,10)
label('48% RH',5,306,5)
label('BAT 3.92V    PV 5.84V',-23,293,3.8)
random.seed(41)
for i in range(46):
 h=random.uniform(.7,3)+4*math.sin(i*.22)**8
 box(-22+i,-33,297+h/2,.72,.3,h,ink)
label('M I C R O   /   S A T',-30,330,6,ink,-28.3)
box(24,-28.3,332,13,.8,4,amber,.3)
label('MS–01',-11,271,5,steel,-28.3)
for sign in [-1,1]:
 for z in [264,338]:
  cyl(sign*40,-28,z,1.8,1,silver,True)
  box(sign*40,-28.6,z,2,.4,.45,ink)
 for i in range(5):box(sign*(20+4*i),-28,274,2,1,10,ink,.45)
 box(sign*58,0,301,21,10,29,steel,1)
 box(sign*59,0,301,6,11,30,amber,1)
 x=sign*125
 box(x,0,301,118,5,72,ink,1.6)
 box(x,-2.5,301,115,1,68,silver,.4)
 for i in range(6):
  for j in range(2):
   xx=x+(i-2.5)*18.8;zz=301+(j-.5)*33
   box(xx,-3.3,zz,18.3,.8,32.4,random.choice(pv),.39)
   for k in range(13):box(xx,-3.75,zz+(k-6)*2.35,18,.05,.12,steel)
   box(xx,-3.8,zz,.42,.1,32,silver)
cyl(0,0,347,5,3,steel);cyl(0,0,351,3,6,red)
b.ops.mesh.primitive_uv_sphere_add(radius=3,location=(0,0,354));finish(b.context.object,red,0)
def aim(a):a.rotation_euler=(mathutils.Vector((0,0,186))-a.location).to_track_quat('-Z','Y').to_euler()
for pos,power,size in [((-320,-370,690),4100000,420),((340,200,500),3500000,300),((140,-450,220),900000,280)]:
 b.ops.object.light_add(type='AREA',location=pos);a=b.context.object;a.data.energy=power;a.data.shape='DISK';a.data.size=size;aim(a)
b.ops.object.camera_add(location=(310,-1100,490));a=b.context.object;aim(a);a.data.type='ORTHO';a.data.clip_end=3000;a.data.ortho_scale=422;s.camera=a
b.ops.render.render(write_still=True)
