// Micro-Sat v2. Millimetres. Flat faces on print bed.
part="frame";
$fn=64;
module plate(w,h,d,r=1.5){
 linear_extrude(d) hull()
 for(x=[-1,1],y=[-1,1]) translate([x*(w/2-r),y*(h/2-r)])circle(r);
}
if(part=="frame") difference(){
 plate(66,31,3);
 for(x=[-15,15]) translate([x,0,-1]) plate(12,21,5);
}
if(part=="wing") difference(){
 // Inner 12 mm lands on the frame. Panel starts 22 mm from inner end.
 plate(126,18,4);
 for(x=[-25,10,45])translate([x,0,-1])plate(18,9,6);
}
if(part=="spacer")plate(5,25,13,1);
if(part=="socket")difference(){
 plate(14,14,24,3);
 translate([0,0,2])cylinder(d=8.4,h=23);
}
if(part=="foot")difference(){
 union(){
 cylinder(d=58,h=3);
 cylinder(d=14,h=17);
 }
 translate([0,0,3])cylinder(d=8.4,h=16);
}
if(part=="stick")cylinder(d=8,h=240);
if(part=="light")plate(22,54,2);
