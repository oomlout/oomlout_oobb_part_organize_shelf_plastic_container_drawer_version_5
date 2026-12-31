$fn = 96;

difference() {
	union() {
		translate(v = [4, 0, 0]) {
			cube(size = [116, 32, 8]);
		}
		translate(v = [0, 4, 0]) {
			cube(size = [124, 24, 8]);
		}
		translate(v = [4, 4, 0.0]) {
			cylinder(h = 8, r = 4);
		}
		translate(v = [4, 28, 0.0]) {
			cylinder(h = 8, r = 4);
		}
		translate(v = [120, 4, 0.0]) {
			cylinder(h = 8, r = 4);
		}
		translate(v = [120, 28, 0.0]) {
			cylinder(h = 8, r = 4);
		}
	}
	union() {
		translate(v = [12, 6, -1]) {
			cube(size = [100, 20, 10]);
		}
		translate(v = [6, 12, -1]) {
			cube(size = [112, 8, 10]);
		}
		translate(v = [12, 12, -1.0]) {
			cylinder(h = 10, r = 6);
		}
		translate(v = [12, 20, -1.0]) {
			cylinder(h = 10, r = 6);
		}
		translate(v = [112, 12, -1.0]) {
			cylinder(h = 10, r = 6);
		}
		translate(v = [112, 20, -1.0]) {
			cylinder(h = 10, r = 6);
		}
	}
}
