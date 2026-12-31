$fn = 64;

module corner_profile_96cd9761() { linear_extrude(height=25) polygon([[-24, 0], [24, 0], [24, -46], [0, -22], [-24, -46]]); }

difference() {
	union() {
		corner_profile_96cd9761();
		translate(v = [-19.0, -4, 0]) {
			cube(size = [38.0, 19.5, 3]);
		}
		translate(v = [-19.0, -4, 0]) {
			cube(size = [4, 19.5, 25]);
		}
		translate(v = [-19.0, 11.5, 0]) {
			cube(size = [6.5, 4, 25]);
		}
		translate(v = [15.0, -4, 0]) {
			cube(size = [4, 19.5, 25]);
		}
		translate(v = [12.5, 11.5, 0]) {
			cube(size = [6.5, 4, 25]);
		}
	}
	union() {
		translate(v = [0, -11.0, -1.0]) {
			cylinder(h = 27, r = 3.3);
		}
	}
}
