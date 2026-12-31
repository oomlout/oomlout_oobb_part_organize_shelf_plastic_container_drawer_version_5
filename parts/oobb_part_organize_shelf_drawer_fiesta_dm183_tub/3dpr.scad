// DM183 open bin, base on the bed. Remove support from under the rim.
$fn=96;
difference(){ union(){ hull(){
translate([0,0,0.000000]) linear_extrude(.01) offset(r=12.500000) square([62.000000,117.000000],center=true);
translate([0,0,0.022788]) linear_extrude(.01) offset(r=12.760472) square([62.000000,117.000000],center=true);
translate([0,0,0.090461]) linear_extrude(.01) offset(r=13.013030) square([62.000000,117.000000],center=true);
translate([0,0,0.200962]) linear_extrude(.01) offset(r=13.250000) square([62.000000,117.000000],center=true);
translate([0,0,0.350933]) linear_extrude(.01) offset(r=13.464181) square([62.000000,117.000000],center=true);
translate([0,0,0.535819]) linear_extrude(.01) offset(r=13.649067) square([62.000000,117.000000],center=true);
translate([0,0,0.750000]) linear_extrude(.01) offset(r=13.799038) square([62.000000,117.000000],center=true);
translate([0,0,0.986970]) linear_extrude(.01) offset(r=13.909539) square([62.000000,117.000000],center=true);
translate([0,0,1.239528]) linear_extrude(.01) offset(r=13.977212) square([62.000000,117.000000],center=true);
translate([0,0,1.500000]) linear_extrude(.01) offset(r=14.000000) square([62.000000,117.000000],center=true);
$fn = 96;

difference() {
	union() {
		translate(v = [-39.0, -82.5, 72.5]) {
			cube(size = [78, 165, 0.01]);
		}
		translate(v = [-55.0, -66.5, 72.5]) {
			cube(size = [110, 133, 0.01]);
		}
		translate(v = [-39.0, -66.5, 72.5]) {
			cylinder(h = 0.01, r = 16);
		}
		translate(v = [-39.0, 66.5, 72.5]) {
			cylinder(h = 0.01, r = 16);
		}
		translate(v = [39.0, -66.5, 72.5]) {
			cylinder(h = 0.01, r = 16);
		}
		translate(v = [39.0, 66.5, 72.5]) {
			cylinder(h = 0.01, r = 16);
		}
	}
	union();
}

} hull(){
translate([0,0,76.490000]) linear_extrude(.01) offset(r=18.500000) square([80.000000,135.000000],center=true);
translate([0,0,76.467212]) linear_extrude(.01) offset(r=18.760472) square([80.000000,135.000000],center=true);
translate([0,0,76.399539]) linear_extrude(.01) offset(r=19.013030) square([80.000000,135.000000],center=true);
translate([0,0,76.289038]) linear_extrude(.01) offset(r=19.250000) square([80.000000,135.000000],center=true);
translate([0,0,76.139067]) linear_extrude(.01) offset(r=19.464181) square([80.000000,135.000000],center=true);
translate([0,0,75.954181]) linear_extrude(.01) offset(r=19.649067) square([80.000000,135.000000],center=true);
translate([0,0,75.740000]) linear_extrude(.01) offset(r=19.799038) square([80.000000,135.000000],center=true);
translate([0,0,75.503030]) linear_extrude(.01) offset(r=19.909539) square([80.000000,135.000000],center=true);
translate([0,0,75.250472]) linear_extrude(.01) offset(r=19.977212) square([80.000000,135.000000],center=true);
translate([0,0,74.990000]) linear_extrude(.01) offset(r=20.000000) square([80.000000,135.000000],center=true);
$fn = 96;

difference() {
	union() {
		translate(v = [-40.0, -87.5, 72.5]) {
			cube(size = [80, 175, 0.01]);
		}
		translate(v = [-60.0, -67.5, 72.5]) {
			cube(size = [120, 135, 0.01]);
		}
		translate(v = [-40.0, -67.5, 72.5]) {
			cylinder(h = 0.01, r = 20);
		}
		translate(v = [-40.0, 67.5, 72.5]) {
			cylinder(h = 0.01, r = 20);
		}
		translate(v = [40.0, -67.5, 72.5]) {
			cylinder(h = 0.01, r = 20);
		}
		translate(v = [40.0, 67.5, 72.5]) {
			cylinder(h = 0.01, r = 20);
		}
	}
	union();
}

}} hull(){
$fn = 96;

difference() {
	union() {
		translate(v = [-31.0, -70.9, 2]) {
			cube(size = [62.0, 141.8, 0.01]);
		}
		translate(v = [-43.4, -58.50000000000001, 2]) {
			cube(size = [86.8, 117.00000000000001, 0.01]);
		}
		translate(v = [-31.0, -58.50000000000001, 2.0]) {
			cylinder(h = 0.01, r = 12.4);
		}
		translate(v = [-31.0, 58.50000000000001, 2.0]) {
			cylinder(h = 0.01, r = 12.4);
		}
		translate(v = [31.0, -58.50000000000001, 2.0]) {
			cylinder(h = 0.01, r = 12.4);
		}
		translate(v = [31.0, 58.50000000000001, 2.0]) {
			cylinder(h = 0.01, r = 12.4);
		}
	}
	union();
}

$fn = 96;

difference() {
	union() {
		translate(v = [-39.0, -80.9, 72.49]) {
			cube(size = [78.0, 161.8, 0.01]);
		}
		translate(v = [-53.4, -66.5, 72.49]) {
			cube(size = [106.8, 133.0, 0.01]);
		}
		translate(v = [-39.0, -66.5, 72.49]) {
			cylinder(h = 0.01, r = 14.4);
		}
		translate(v = [-39.0, 66.5, 72.49]) {
			cylinder(h = 0.01, r = 14.4);
		}
		translate(v = [39.0, -66.5, 72.49]) {
			cylinder(h = 0.01, r = 14.4);
		}
		translate(v = [39.0, 66.5, 72.49]) {
			cylinder(h = 0.01, r = 14.4);
		}
	}
	union();
}

$fn = 96;

difference() {
	union() {
		translate(v = [-39.0, -80.9, 77.5]) {
			cube(size = [78.0, 161.8, 0.01]);
		}
		translate(v = [-53.4, -66.5, 77.5]) {
			cube(size = [106.8, 133.0, 0.01]);
		}
		translate(v = [-39.0, -66.5, 77.5]) {
			cylinder(h = 0.01, r = 14.4);
		}
		translate(v = [-39.0, 66.5, 77.5]) {
			cylinder(h = 0.01, r = 14.4);
		}
		translate(v = [39.0, -66.5, 77.5]) {
			cylinder(h = 0.01, r = 14.4);
		}
		translate(v = [39.0, 66.5, 77.5]) {
			cylinder(h = 0.01, r = 14.4);
		}
	}
	union();
}

}}
