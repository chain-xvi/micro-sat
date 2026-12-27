// Micro-Sat v4 • all dimensions in mm. Printable alternatives to scrap.
part="assembly"; // deck, stick, saddle, rail, assembly
rod=3;
height=150;
clearance=0.35;
module rounded(w,d,h,r=1.5){
 linear_extrude(h) hull()
 for(x=[-1,1],y=[-1,1]) translate([x*(w/2-r),y*(d/2-r)])circle(r,$fn=32);
}
module deck(){
 difference(){
  rounded(90,50,7,4);
  translate([0,-13,1]) cylinder(d=rod+clearance,h=7,$fn=36);
 }
}
module saddle(){
 difference(){
  rounded(14,6,10,1);
  translate([0,0,-1])cylinder(d=rod+clearance,h=10,$fn=36);
 }
}
module stick(){cylinder(d=rod,h=height,$fn=36);}
module rail(){rounded(170,8,3,1);}
if(part=="rail")rail();
if(part=="deck")deck();
if(part=="saddle")translate([0,0,10])rotate([180,0,0])saddle();
if(part=="stick")stick();
if(part=="assembly"){
 color("tan")deck();
 translate([0,-7,147])rotate([90,0,0])rail();
 for(side=[-1,1])
  %translate([64*side,-11,147])cube([68,2,37],center=true);
 translate([0,-13,1]){
  color("burlywood")stick();
  translate([0,0,height-9])color("black")saddle();
  // Reference volumes only. No enclosure or battery clamp.
  %translate([0,-5,height-4])rounded(38,3,12);
 }
 %translate([0,13,7])rounded(78,22,21);
 %translate([-25,-12,7])rounded(19,24,7);
 %translate([25,-13,7])rounded(17,29,5);
}
