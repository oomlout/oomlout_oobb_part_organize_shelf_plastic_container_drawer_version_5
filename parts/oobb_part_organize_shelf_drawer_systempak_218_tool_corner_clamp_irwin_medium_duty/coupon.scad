$fn = 64;

difference() {
	union() {
		translate(v = [-19.0, -4, 0]) {
			cube(size = [38.0, 4, 8]);
		}
		translate(v = [-19.0, -4, 0]) {
			cube(size = [4, 19.5, 8]);
		}
		translate(v = [-19.0, 11.5, 0]) {
			cube(size = [6.5, 4, 8]);
		}
		translate(v = [15.0, -4, 0]) {
			cube(size = [4, 19.5, 8]);
		}
		translate(v = [12.5, 11.5, 0]) {
			cube(size = [6.5, 4, 8]);
		}
	}
	union();
}
