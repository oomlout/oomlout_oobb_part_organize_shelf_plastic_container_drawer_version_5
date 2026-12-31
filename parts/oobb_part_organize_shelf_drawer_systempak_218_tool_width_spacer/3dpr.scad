$fn = 96;

difference() {
	union() {
		translate(v = [4, 0, 0]) {
			cube(size = [120.75, 32, 8]);
		}
		translate(v = [0, 4, 0]) {
			cube(size = [128.75, 24, 8]);
		}
		translate(v = [4, 4, 0.0]) {
			cylinder(h = 8, r = 4);
		}
		translate(v = [4, 28, 0.0]) {
			cylinder(h = 8, r = 4);
		}
		translate(v = [124.75, 4, 0.0]) {
			cylinder(h = 8, r = 4);
		}
		translate(v = [124.75, 28, 0.0]) {
			cylinder(h = 8, r = 4);
		}
	}
	union() {
		translate(v = [12, 6, -1]) {
			cube(size = [104.75, 20, 10]);
		}
		translate(v = [6, 12, -1]) {
			cube(size = [116.75, 8, 10]);
		}
		translate(v = [12, 12, -1.0]) {
			cylinder(h = 10, r = 6);
		}
		translate(v = [12, 20, -1.0]) {
			cylinder(h = 10, r = 6);
		}
		translate(v = [116.75, 12, -1.0]) {
			cylinder(h = 10, r = 6);
		}
		translate(v = [116.75, 20, -1.0]) {
			cylinder(h = 10, r = 6);
		}
	}
}
