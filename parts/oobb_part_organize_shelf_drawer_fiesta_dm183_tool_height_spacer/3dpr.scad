$fn = 96;

difference() {
	union() {
		translate(v = [4, 0, 0]) {
			cube(size = [155, 76.9, 5]);
		}
		translate(v = [0, 4, 0]) {
			cube(size = [163, 68.9, 5]);
		}
		translate(v = [4, 4, 0.0]) {
			cylinder(h = 5, r = 4);
		}
		translate(v = [4, 72.9, 0.0]) {
			cylinder(h = 5, r = 4);
		}
		translate(v = [159, 4, 0.0]) {
			cylinder(h = 5, r = 4);
		}
		translate(v = [159, 72.9, 0.0]) {
			cylinder(h = 5, r = 4);
		}
		translate(v = [2, -6, 0]) {
			cube(size = [1, 88.9, 12]);
		}
		translate(v = [0, -4, 0]) {
			cube(size = [5, 84.9, 12]);
		}
		translate(v = [2, -4, 0.0]) {
			cylinder(h = 12, r = 2);
		}
		translate(v = [2, 80.9, 0.0]) {
			cylinder(h = 12, r = 2);
		}
		translate(v = [3, -4, 0.0]) {
			cylinder(h = 12, r = 2);
		}
		translate(v = [3, 80.9, 0.0]) {
			cylinder(h = 12, r = 2);
		}
		translate(v = [4.5, -6, 0]) {
			cube(size = [16.5, 6, 5]);
		}
		translate(v = [4.5, 76.9, 0]) {
			cube(size = [16.5, 6, 5]);
		}
	}
	union() {
		translate(v = [22, 10, -1]) {
			cube(size = [124, 23.450000000000003, 7]);
		}
		translate(v = [15, 17, -1]) {
			cube(size = [138, 9.450000000000003, 7]);
		}
		translate(v = [22, 17, -1.0]) {
			cylinder(h = 7, r = 7);
		}
		translate(v = [22, 26.450000000000003, -1.0]) {
			cylinder(h = 7, r = 7);
		}
		translate(v = [146, 17, -1.0]) {
			cylinder(h = 7, r = 7);
		}
		translate(v = [146, 26.450000000000003, -1.0]) {
			cylinder(h = 7, r = 7);
		}
		translate(v = [22, 43.45, -1]) {
			cube(size = [124, 23.450000000000003, 7]);
		}
		translate(v = [15, 50.45, -1]) {
			cube(size = [138, 9.450000000000003, 7]);
		}
		translate(v = [22, 50.45, -1.0]) {
			cylinder(h = 7, r = 7);
		}
		translate(v = [22, 59.900000000000006, -1.0]) {
			cylinder(h = 7, r = 7);
		}
		translate(v = [146, 50.45, -1.0]) {
			cylinder(h = 7, r = 7);
		}
		translate(v = [146, 59.900000000000006, -1.0]) {
			cylinder(h = 7, r = 7);
		}
	}
}
