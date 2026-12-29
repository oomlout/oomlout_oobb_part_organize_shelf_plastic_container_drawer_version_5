$fn = 96;

difference() {
	union() {
		translate(v = [2, 0, 0]) {
			cube(size = [184.8, 10, 6.375]);
		}
		translate(v = [0, 2, 0]) {
			cube(size = [188.8, 6, 6.375]);
		}
		translate(v = [2, 2, 0.0]) {
			cylinder(h = 6.375, r = 2);
		}
		translate(v = [2, 8, 0.0]) {
			cylinder(h = 6.375, r = 2);
		}
		translate(v = [186.8, 2, 0.0]) {
			cylinder(h = 6.375, r = 2);
		}
		translate(v = [186.8, 8, 0.0]) {
			cylinder(h = 6.375, r = 2);
		}
		translate(v = [186.8, 0, 0]) {
			cube(size = [3.5, 10, 6.375]);
		}
		translate(v = [188.8, 0.75, 0]) {
			cube(size = [3.0, 9.25, 22]);
		}
		translate(v = [190.3, 0.75, 0]) {
			cube(size = [3.0, 9.25, 22]);
		}
		translate(v = [188.8, 2.25, 0]) {
			cube(size = [6, 6.25, 22]);
		}
		translate(v = [190.3, 2.25, 0.0]) {
			cylinder(h = 22, r = 1.5);
		}
		translate(v = [190.3, 8.5, 0.0]) {
			cylinder(h = 22, r = 1.5);
		}
		translate(v = [193.3, 2.25, 0.0]) {
			cylinder(h = 22, r = 1.5);
		}
		translate(v = [193.3, 8.5, 0.0]) {
			cylinder(h = 22, r = 1.5);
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
