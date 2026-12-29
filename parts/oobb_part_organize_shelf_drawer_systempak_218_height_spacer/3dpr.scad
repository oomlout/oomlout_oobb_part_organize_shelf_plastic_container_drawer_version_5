$fn = 96;

difference() {
	union() {
		translate(v = [4, 0, 0]) {
			cube(size = [172, 136.7, 6]);
		}
		translate(v = [0, 4, 0]) {
			cube(size = [180, 128.7, 6]);
		}
		translate(v = [4, 4, 0.0]) {
			cylinder(h = 6, r = 4);
		}
		translate(v = [4, 132.7, 0.0]) {
			cylinder(h = 6, r = 4);
		}
		translate(v = [176, 4, 0.0]) {
			cylinder(h = 6, r = 4);
		}
		translate(v = [176, 132.7, 0.0]) {
			cylinder(h = 6, r = 4);
		}
		translate(v = [2, -6, 0]) {
			cube(size = [1, 148.7, 13]);
		}
		translate(v = [0, -4, 0]) {
			cube(size = [5, 144.7, 13]);
		}
		translate(v = [2, -4, 0.0]) {
			cylinder(h = 13, r = 2);
		}
		translate(v = [2, 140.7, 0.0]) {
			cylinder(h = 13, r = 2);
		}
		translate(v = [3, -4, 0.0]) {
			cylinder(h = 13, r = 2);
		}
		translate(v = [3, 140.7, 0.0]) {
			cylinder(h = 13, r = 2);
		}
	}
	union() {
		translate(v = [24, 10, -1]) {
			cube(size = [137, 53.349999999999994, 8]);
		}
		translate(v = [15, 19, -1]) {
			cube(size = [155, 35.349999999999994, 8]);
		}
		translate(v = [24, 19, -1.0]) {
			cylinder(h = 8, r = 9);
		}
		translate(v = [24, 54.349999999999994, -1.0]) {
			cylinder(h = 8, r = 9);
		}
		translate(v = [161, 19, -1.0]) {
			cylinder(h = 8, r = 9);
		}
		translate(v = [161, 54.349999999999994, -1.0]) {
			cylinder(h = 8, r = 9);
		}
		translate(v = [24, 73.35, -1]) {
			cube(size = [137, 53.349999999999994, 8]);
		}
		translate(v = [15, 82.35, -1]) {
			cube(size = [155, 35.349999999999994, 8]);
		}
		translate(v = [24, 82.35, -1.0]) {
			cylinder(h = 8, r = 9);
		}
		translate(v = [24, 117.69999999999999, -1.0]) {
			cylinder(h = 8, r = 9);
		}
		translate(v = [161, 82.35, -1.0]) {
			cylinder(h = 8, r = 9);
		}
		translate(v = [161, 117.69999999999999, -1.0]) {
			cylinder(h = 8, r = 9);
		}
	}
}
