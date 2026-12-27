// Millimetres. Body prints face down, +Z toward rear, +Y toward beacon.
part="body";
$fn=64;
module block(x,y,z,w,h,d,r=1){
 translate([x,y,z]) linear_extrude(d) hull()
 for(i=[-1,1],j=[-1,1]) translate([i*(w/2-r),j*(h/2-r)])circle(r);
}
module socket(h=22){
 difference(){
 block(0,0,0,29,29,h,4);
 block(0,0,-1,20.6,20.6,h+2,1.3);
 }}
if(part=="body")difference(){
 block(0,0,0,96,90,56,6);
 block(0,0,3,90,84,55,3);
 // HAT fits externally. Pass header and wiring through.
 block(0,3,-1,62,29,6);
 for(i=[-1,1]){
 translate([i*42,0,27])rotate([0,90,0])cylinder(h=20,r=3,center=true);
 for(k=[0:4])block(i*(20+4*k),-27,-1,2,10,6,.9);
 }
 translate([0,45,28])rotate([90,0,0])cylinder(h=12,r=2.7,center=true);
}
if(part=="back")difference(){
 block(0,0,0,96,90,3,6);
 block(0,-29,-1,40,18,6,3);
 for(i=[-3:3])block(9*i,29,-1,4,19,6);
}
// Wing is flat on bed. Inner edge against hull, glue separate angle below.
if(part=="wing")difference(){
 block(0,0,0,136,72,4,2);
 block(9,0,2,115,68,4,1);
 block(9,0,-1,97,51,6,3);
 block(-58,0,-1,9,24,6,2);
}
if(part=="angle")difference(){
 block(0,0,0,18,18,26);
 translate([-5,-5,-1])cube([16,16,28]);
}
if(part=="mast")block(0,0,0,20,20,120,1.6);
if(part=="join")socket(42);
if(part=="foot")union(){
 block(0,0,0,170,145,12,16);
 translate([0,0,11])socket(24);
}
if(part=="cap")union(){
 block(0,0,0,45,42,4,4);
 translate([0,0,3])socket();
}
