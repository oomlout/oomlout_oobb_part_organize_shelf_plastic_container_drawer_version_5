$fn = 64;

module corner_profile_f728f20a() { linear_extrude(height=25) polygon([[-17.5, 0], [17.5, 0], [17.5, -17.5], [0, -35], [-17.5, -17.5]]); }

difference() {
	union() {
		corner_profile_f728f20a();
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
		translate(v = [0, -17.5, -1.0]) {
			cylinder(h = 27, r = 3.3);
		}
	}
}
