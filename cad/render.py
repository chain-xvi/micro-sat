# blender -b -t 4 -P cad/render.py
import bpy as b, math, mathutils, os, random
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=36
s.cycles.use_denoising=False
s.render.film_transparent=True
s.render.resolution_x=1920
s.render.resolution_y=1680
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
amber=mat((1,.185,.012),.25);green=mat((.025,.96,.23),.1,.18,1.1)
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
font=b.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf')
def label(t,x,z,size,c=ink,y=-34):
 b.ops.object.text_add(location=(x,y,z),rotation=(math.pi/2,0,0))
 a=b.context.object;a.data.body=t;a.data.font=font;a.data.size=size;a.data.materials.append(c)
def lead(points,c,r=.29):
 data=b.data.curves.new('insulation','CURVE');data.dimensions='3D';data.bevel_depth=r;data.bevel_resolution=3
 spline=data.splines.new('BEZIER');spline.bezier_points.add(len(points)-1)
 for pt,xyz in zip(spline.bezier_points,points):
  pt.co=xyz;pt.handle_left_type='AUTO';pt.handle_right_type='AUTO'
 a=b.data.objects.new('lead',data);s.collection.objects.link(a);data.materials.append(c)
wood=mat((.63,.37,.155),0,.64);edge=mat((.31,.142,.053));gold=mat((.86,.48,.12),.76)
black=mat((.001,.003,.006),.22,.19);blue=mat((.005,.06,.18));wire=mat((.59,.02,.008))
glow=mat((.73,.91,1),0,.34,1.8);mint=mat((.012,.35,.32),.14)
# Reclaimed plywood, skewer and taped-down ribbon
for z,c in [(0,wood),(1.4,edge),(2.8,wood),(4.2,edge),(5.6,wood)]:
 box(0,0,z+.7,90,50,1.4,c,.42)
cyl(0,-13,76,1.5,150,wood)
for i,c in enumerate([ink,ink,wire,ink,ink,ink,ink]):
 x=(i-3)*.39
 lead([(-18+i,-8,10),(-9,-7+i*.4,9), (x,-11.3,15),(x,-11.3,23),(x,-11.3,76),(x,-11.3,97),(x,-11.3,135),(x,-11.3,140),(-16+i,-14,146)],c,.24)
for z in [19,76,136]:cyl(0,-12.68,z,2.1,2.4,ink)
box(0,-13,147,14,6,10,ink,.5)
# Exposed OLED PCB, pads, bezel and white pixels
box(0,-16.7,147,38,1.4,12,blue,.36)
for x in [-17.2,17.2]:
 for z in [142.7,151.3]:
  cyl(x,-17.5,z,.92,.16,gold,True);cyl(x,-17.61,z,.62,.08,ink,True)
box(0,-18,147,29,1.25,10.8,black,.36)
box(0,-18.68,147,23,.12,6.1,ink,.05)
for i in range(4):cyl(-15.47,-17.6,143.4+i*2.4,.56,.52,silver,True)
label('22.6 C    4.07 V',-10.85,148.58,1.86,glow,-18.92)
label('LIT 73%',-10.85,146.58,1.7,glow,-18.92)
label('BAT 68%',-10.85,144.44,1.7,glow,-18.92)
for j in range(2):
 for i in range(50):
  x=-2.6+i*.272
  v=(.48+.23*math.sin(i*.25)+.14*math.cos(i*.72)+.08*math.sin(i*1.9)) if j==0 else .86-.18*i/49
  z=146.1-2.03*j+round(v*8)*.18
  if i:
   a=box(x-.136,-18.95,(z+last)/2,math.hypot(.272,z-last)+.065,.058,.143,glow)
   a.rotation_euler.y=-math.atan2(z-last,.272)
  last=z
# LED, exposed photocell and thermistor
for x in [-.65,.65]:cyl(x,-15,153,.16,4,silver)
cyl(0,-15,155.55,1.85,.75,green);cyl(0,-15,156.9,1.5,2.5,green)
b.ops.mesh.primitive_uv_sphere_add(radius=1.5,location=(0,-15,158));finish(b.context.object,green,0)
for i in [-1,1]:
 lead([(16,-15,147+i),(20,-15,147+i),(22,-15,147+i)],silver,.16)
 lead([(-16,-15,147+i),(-21,-15,147+i),(-23,-15,147+i*.4)],silver,.16)
cyl(22,-16,147,2.5,1.8,edge,True);cyl(22,-17,147,2.32,.2,wood,True)
for i in range(5):box(22,-17.14,146+i*.52,3,.1,.2,edge)
b.ops.mesh.primitive_uv_sphere_add(radius=1.52,location=(-23,-15,147));finish(b.context.object,ink,0)
# 18650 spring holder and two low-level boards, facing forward
box(0,12,8.5,77,21,3,ink,.7)
for x in [-37,37]:box(x,12,16,3,21,18,ink,1)
a=cyl(0,12,18.6,9.1,65,mint);a.rotation_euler.y=math.pi/2
for x in [-33,33]:
 a=cyl(x,12,18.6,5,3,silver);a.rotation_euler.y=math.pi/2
label('18650     +',-15,17,4.2,ink,2.9)
for side in [-1,1]:
 x=side*25
 box(x,-12 if side<0 else -13,8.5,18,23 if side<0 else 29,1.5,blue if side==1 else ink,.48)
 offset=0 if side<0 else 2.5
 box(x,-21.5-offset,10.8,9,7.4,3.4,silver,.64)
 box(x,-25.23-offset,10.8,7.7,.2,2,black,.09)
 box(x,-25.38-offset,10.8,6,.2,.39,steel)
 box(x,-12,10,6,6,1.8,ink,.3)
 for i in range(8):
  for j in [-1,1]:
   cyl(x+7.5*j,-21+i*2.54,9.31,.68,.23,gold)
   cyl(x+7.5*j,-21+i*2.54,9.46,.36,.15,ink)
   box(x+j*4.8,-18+i*1.9,9.56,1.24,.75,.58,silver,.08)
 if side<0:box(x,-3,10,8,2,1.6,wood,.2)
 else:box(x,-5,10,4,4,1.6,ink,.2)
for i,c in enumerate([wire,ink]):
 lead([(32,8+i,11),(41,5+i,9),(38,-3+i,9),(30,-3+i,9.8)],c,.52)
 lead([(19,-7+i,9.8),(10,-6+i,8),(-7,-5+i,8),(-19,-4+i,9.8)],c,.49)
# Slide switch near the front edge
box(0,-21,10,19,7,5,ink,.5)
box(0,-21,12.6,21,7,.6,silver,.2)
box(0,-21,13,11,4,.5,black,.15)
box(-3,-21,14.4,5,3.8,3,ink,.2)
# 170 mm scrap crossbar with two unframed 68 x 37 mm modules
box(0,-8.5,147,170,3,8,wood,.55)
cells=mat((.005,.014,.042),.38,.22)
trace=mat((.33,.39,.45),.64)
for side in [-1,1]:
 x=64*side
 box(x,-11,147,68,2,37,ink,.88)
 box(x,-12.05,147,65,.2,34,cells,.095)
 for k in range(34):
  box(x+(k-16.5)*1.9,-12.18,147,.14,.065,32.8,trace)
 for k in [-1,0,1]:
  box(x+k*16,-12.19,147,.44,.08,33,steel)
 for i,c in enumerate([wire,ink]):
  lead([(x,-9.6,141),(x,-6,139),(side*42,-5.8,142+i),(side*8,-5.8,143+i),
        (side*(1.3+i*.46),-11,132),(side*(1.3+i*.46),-11,70),
        (side*(1.3+i*.46),-11,21),(side*6,-6,11),(13,-5,9)],c,.27)
# Solar disconnect, next to the charger
box(0,-5,10,19,7,5,ink,.5)
box(0,-5,12.6,21,7,.6,silver,.2)
box(0,-5,13,11,4,.5,black,.15)
box(3,-5,14.4,5,3.8,3,amber,.2)
def aim(a):a.rotation_euler=(mathutils.Vector((0,-6,80))-a.location).to_track_quat('-Z','Y').to_euler()
for pos,power,size in [((-180,-220,350),1250000,245),((220,150,270),980000,200),((65,-250,130),310000,175)]:
 b.ops.object.light_add(type='AREA',location=pos);a=b.context.object;a.data.energy=power;a.data.shape='DISK';a.data.size=size;aim(a)
b.ops.object.camera_add(location=(112,-580,205));a=b.context.object;aim(a);a.data.type='ORTHO';a.data.clip_end=3000;a.data.ortho_scale=220;s.camera=a
b.ops.render.render(write_still=True)
