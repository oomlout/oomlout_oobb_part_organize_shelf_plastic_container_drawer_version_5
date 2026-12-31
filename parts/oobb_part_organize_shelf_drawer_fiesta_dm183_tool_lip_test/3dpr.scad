$fn = 96;

difference() {
	union() {
		translate(v = [2, 0, 0]) {
			cube(size = [30, 9, 6]);
		}
		translate(v = [0, 2, 0]) {
			cube(size = [34, 5, 6]);
		}
		translate(v = [2, 2, 0.0]) {
			cylinder(h = 6, r = 2);
		}
		translate(v = [2, 7, 0.0]) {
			cylinder(h = 6, r = 2);
		}
		translate(v = [32, 2, 0.0]) {
			cylinder(h = 6, r = 2);
		}
		translate(v = [32, 7, 0.0]) {
			cylinder(h = 6, r = 2);
		}
	}
	union() {
		translate(v = [17.0, 4.5, -1.0]) {
			cylinder(h = 8, r = 1.75);
		}
		translate(v = [17.0, 4.5, 3.8499999999999996]) {
			cylinder(h = 3.1500000000000004, r1 = 1.75, r2 = 4.8999999999999995);
		}
	}
}
