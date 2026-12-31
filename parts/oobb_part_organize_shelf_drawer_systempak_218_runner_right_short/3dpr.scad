$fn = 96;

difference() {
	union() {
		translate(v = [2, 0, 0]) {
			cube(size = [175, 10, 6.375]);
		}
		translate(v = [0, 2, 0]) {
			cube(size = [179, 6, 6.375]);
		}
		translate(v = [2, 2, 0.0]) {
			cylinder(h = 6.375, r = 2);
		}
		translate(v = [2, 8, 0.0]) {
			cylinder(h = 6.375, r = 2);
		}
		translate(v = [177, 2, 0.0]) {
			cylinder(h = 6.375, r = 2);
		}
		translate(v = [177, 8, 0.0]) {
			cylinder(h = 6.375, r = 2);
		}
	}
	union() {
		translate(v = [45, 5, -1.0]) {
			cylinder(h = 8.375, r = 1.75);
		}
		translate(v = [45, 5, 4.225]) {
			cylinder(h = 3.1500000000000004, r1 = 1.75, r2 = 4.8999999999999995);
		}
		translate(v = [165, 5, -1.0]) {
			cylinder(h = 8.375, r = 1.75);
		}
		translate(v = [165, 5, 4.225]) {
			cylinder(h = 3.1500000000000004, r1 = 1.75, r2 = 4.8999999999999995);
		}
	}
}
