$fn = 96;

difference() {
	union() {
		translate(v = [2, 0, 0]) {
			cube(size = [149.9, 9, 6]);
		}
		translate(v = [0, 2, 0]) {
			cube(size = [153.9, 5, 6]);
		}
		translate(v = [2, 2, 0.0]) {
			cylinder(h = 6, r = 2);
		}
		translate(v = [2, 7, 0.0]) {
			cylinder(h = 6, r = 2);
		}
		translate(v = [151.9, 2, 0.0]) {
			cylinder(h = 6, r = 2);
		}
		translate(v = [151.9, 7, 0.0]) {
			cylinder(h = 6, r = 2);
		}
		translate(v = [151.9, 0, 0]) {
			cube(size = [3.5, 9, 6]);
		}
		translate(v = [153.9, 0.75, 0]) {
			cube(size = [2.5, 8.25, 25]);
		}
		translate(v = [155.4, 0.75, 0]) {
			cube(size = [2.0, 8.25, 25]);
		}
		translate(v = [153.9, 2.25, 0]) {
			cube(size = [5, 5.25, 25]);
		}
		translate(v = [155.4, 2.25, 0.0]) {
			cylinder(h = 25, r = 1.5);
		}
		translate(v = [155.4, 7.5, 0.0]) {
			cylinder(h = 25, r = 1.5);
		}
		translate(v = [157.4, 2.25, 0.0]) {
			cylinder(h = 25, r = 1.5);
		}
		translate(v = [157.4, 7.5, 0.0]) {
			cylinder(h = 25, r = 1.5);
		}
	}
	union() {
		translate(v = [44, 4.5, -1.0]) {
			cylinder(h = 8, r = 1.75);
		}
		translate(v = [44, 4.5, 3.8499999999999996]) {
			cylinder(h = 3.1500000000000004, r1 = 1.75, r2 = 4.8999999999999995);
		}
		translate(v = [119, 4.5, -1.0]) {
			cylinder(h = 8, r = 1.75);
		}
		translate(v = [119, 4.5, 3.8499999999999996]) {
			cylinder(h = 3.1500000000000004, r1 = 1.75, r2 = 4.8999999999999995);
		}
	}
}
