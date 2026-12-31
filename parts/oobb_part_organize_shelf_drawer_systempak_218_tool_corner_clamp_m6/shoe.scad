$fn = 64;

difference() {
	union() {
		translate(v = [-12.0, -12.5, 0]) {
			cube(size = [24, 25, 17.5]);
		}
		translate(v = [-16.0, -8.5, 0]) {
			cube(size = [32, 17, 17.5]);
		}
		translate(v = [-12.0, -8.5, 0.0]) {
			cylinder(h = 17.5, r = 4);
		}
		translate(v = [-12.0, 8.5, 0.0]) {
			cylinder(h = 17.5, r = 4);
		}
		translate(v = [12.0, -8.5, 0.0]) {
			cylinder(h = 17.5, r = 4);
		}
		translate(v = [12.0, 8.5, 0.0]) {
			cylinder(h = 17.5, r = 4);
		}
	}
	union() {
		translate(v = [-11, 0, -1.0]) {
			cylinder(h = 19.5, r = 1.7);
		}
		translate(v = [-11, 0, -0.61]) {
			cylinder(h = 1.22, r = 3.2);
		}
		translate(v = [-11, 0, 0.6000000000000001]) {
			cylinder(h = 3.2, r1 = 3.2, r2 = 0.01);
		}
		translate(v = [11, 0, -1.0]) {
			cylinder(h = 19.5, r = 1.7);
		}
		translate(v = [11, 0, -0.61]) {
			cylinder(h = 1.22, r = 3.2);
		}
		translate(v = [11, 0, 0.6000000000000001]) {
			cylinder(h = 3.2, r1 = 3.2, r2 = 0.01);
		}
		translate(v = [0, 0, 5.8999999999999995]) {
			cylinder(h = 12.6, r = 6.8);
		}
		translate(v = [0, 0, 3.1499999999999995]) {
			cylinder(h = 15.35, r = 3.4);
		}
	}
}
