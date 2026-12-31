$fn = 96;

difference() {
	union() {
		translate(v = [4, 0, 0]) {
			cube(size = [172, 138.1, 6]);
		}
		translate(v = [0, 4, 0]) {
			cube(size = [180, 130.1, 6]);
		}
		translate(v = [4, 4, 0.0]) {
			cylinder(h = 6, r = 4);
		}
		translate(v = [4, 134.1, 0.0]) {
			cylinder(h = 6, r = 4);
		}
		translate(v = [176, 4, 0.0]) {
			cylinder(h = 6, r = 4);
		}
		translate(v = [176, 134.1, 0.0]) {
			cylinder(h = 6, r = 4);
		}
		translate(v = [2, -6, 0]) {
			cube(size = [1, 150.1, 13]);
		}
		translate(v = [0, -4, 0]) {
			cube(size = [5, 146.1, 13]);
		}
		translate(v = [2, -4, 0.0]) {
			cylinder(h = 13, r = 2);
		}
		translate(v = [2, 142.1, 0.0]) {
			cylinder(h = 13, r = 2);
		}
		translate(v = [3, -4, 0.0]) {
			cylinder(h = 13, r = 2);
		}
		translate(v = [3, 142.1, 0.0]) {
			cylinder(h = 13, r = 2);
		}
	}
	union() {
		translate(v = [24, 10, -1]) {
			cube(size = [137, 54.05, 8]);
		}
		translate(v = [15, 19, -1]) {
			cube(size = [155, 36.05, 8]);
		}
		translate(v = [24, 19, -1.0]) {
			cylinder(h = 8, r = 9);
		}
		translate(v = [24, 55.05, -1.0]) {
			cylinder(h = 8, r = 9);
		}
		translate(v = [161, 19, -1.0]) {
			cylinder(h = 8, r = 9);
		}
		translate(v = [161, 55.05, -1.0]) {
			cylinder(h = 8, r = 9);
		}
		translate(v = [24, 74.05, -1]) {
			cube(size = [137, 54.05, 8]);
		}
		translate(v = [15, 83.05, -1]) {
			cube(size = [155, 36.05, 8]);
		}
		translate(v = [24, 83.05, -1.0]) {
			cylinder(h = 8, r = 9);
		}
		translate(v = [24, 119.1, -1.0]) {
			cylinder(h = 8, r = 9);
		}
		translate(v = [161, 83.05, -1.0]) {
			cylinder(h = 8, r = 9);
		}
		translate(v = [161, 119.1, -1.0]) {
			cylinder(h = 8, r = 9);
		}
	}
}
