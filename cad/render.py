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
mesh('foot',0,ink)
cyl(0,0,123,4,240,steel)
cyl(0,0,18,4.1,2,amber)
box(0,0,233,14,14,24,ink,1)
box(0,-8.5,233,66,3,31,ink,.9)
for sign in [-1,1]:
 box(30*sign,-16.5,233,5,13,25,ink,1)
 box(84*sign,-5,233,126,4,18,steel,.8)
 box(38*sign,-5,233,3,4.5,18.3,amber,.4)
 x=99.5*sign
 box(x,-9,233,113,2.6,66,ink,.9)
 box(x,-10.36,233,111.5,.15,64.5,silver)
 random.seed(322)
 for i in range(6):
  for j in range(2):
   xx=x+(i-2.5)*18.5;zz=233+(j-.5)*32
   box(xx,-10.55,zz,18.1,.4,31.6,random.choice(pv),.19)
   for k in range(14):box(xx,-10.8,zz+(k-6.5)*2.2,18,.05,.115,steel)
   box(xx,-10.85,zz,.42,.1,31.6,silver)
box(65,-2,215,22,2,54,ink,.7)
box(65,-4,194,17,2,11,steel,.7)
box(65,-5.5,194,4,1,3,ink)
box(0,-24,233,65,2,30,steel,.6)
box(0,-26,233,61,2.5,29,ink,.8)
box(0,-27.5,233,50,.6,24,lcd,.2)
for sign in [-1,1]:
 for z in [222,244]:cyl(31.3*sign,-25.15,z,.76,.35,silver,True)
label('22.6°C',-23,239.1,7.8,ink,-28)
label('BAT 78%',5,239.1,5.25,ink,-28)
box(0,-28,238.1,47,.1,.25,ink)
label('684 mW',-23,234.5,4.6,ink,-28)
label('18520 lx',3,234.5,4.6,ink,-28)
last=0
for i in range(60):
 x=-23.6+i*.8
 v=math.exp(-((i-36)/22)**2)*(1-.5*math.exp(-((i-29)/3)**2))
 h=.35+v*random.uniform(3.2,5.4)
 box(x,-28,228+h/2,.58,.1,h,ink)
 z=222+4.4*v+.3*math.sin(i*.68)
 if i:
  a=box(x-.4,-28,(z+last)/2,math.hypot(.8,z-last)+.15,.1,.43,ink)
  a.rotation_euler.y=-math.atan2(z-last,.8)
 last=z
cyl(0,-9,249,3,2,ink);cyl(0,-9,252,2.5,4,red)
b.ops.mesh.primitive_uv_sphere_add(radius=2.5,location=(0,-9,254));finish(b.context.object,red,0)
def aim(a):a.rotation_euler=(mathutils.Vector((0,0,135))-a.location).to_track_quat('-Z','Y').to_euler()
for pos,power,size in [((-320,-370,690),4100000,420),((340,200,500),3500000,300),((140,-450,220),900000,280)]:
 b.ops.object.light_add(type='AREA',location=pos);a=b.context.object;a.data.energy=power;a.data.shape='DISK';a.data.size=size;aim(a)
b.ops.object.camera_add(location=(180,-1100,335));a=b.context.object;aim(a);a.data.type='ORTHO';a.data.clip_end=3000;a.data.ortho_scale=355;s.camera=a
b.ops.render.render(write_still=True)
