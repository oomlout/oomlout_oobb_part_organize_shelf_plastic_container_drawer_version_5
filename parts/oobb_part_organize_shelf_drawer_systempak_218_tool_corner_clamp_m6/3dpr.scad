$fn = 64;

module corner_profile_9d3d7ead() { hull() { translate([120,32.5,0]) cylinder(r=14.5,h=16); translate([32.5,120,0]) cylinder(r=14.5,h=16); } }

difference() {
	union() {
		translate(v = [109.5, -46, 0]) {
			cube(size = [21, 93, 16]);
		}
		translate(v = [105.5, -42, 0]) {
			cube(size = [29, 85, 16]);
		}
		translate(v = [109.5, -42, 0.0]) {
			cylinder(h = 16, r = 4);
		}
		translate(v = [109.5, 43, 0.0]) {
			cylinder(h = 16, r = 4);
		}
		translate(v = [130.5, -42, 0.0]) {
			cylinder(h = 16, r = 4);
		}
		translate(v = [130.5, 43, 0.0]) {
			cylinder(h = 16, r = 4);
		}
		translate(v = [109.5, -46, 0]) {
			cube(size = [21, 21, 52]);
		}
		translate(v = [105.5, -42, 0]) {
			cube(size = [29, 13, 52]);
		}
		translate(v = [109.5, -42, 0.0]) {
			cylinder(h = 52, r = 4);
		}
		translate(v = [109.5, -29, 0.0]) {
			cylinder(h = 52, r = 4);
		}
		translate(v = [130.5, -42, 0.0]) {
			cylinder(h = 52, r = 4);
		}
		translate(v = [130.5, -29, 0.0]) {
			cylinder(h = 52, r = 4);
		}
		translate(v = [109.5, 18, 0]) {
			cube(size = [21, 29, 52]);
		}
		translate(v = [105.5, 22, 0]) {
			cube(size = [29, 21, 52]);
		}
		translate(v = [109.5, 22, 0.0]) {
			cylinder(h = 52, r = 4);
		}
		translate(v = [109.5, 43, 0.0]) {
			cylinder(h = 52, r = 4);
		}
		translate(v = [130.5, 22, 0.0]) {
			cylinder(h = 52, r = 4);
		}
		translate(v = [130.5, 43, 0.0]) {
			cylinder(h = 52, r = 4);
		}
		translate(v = [-42, 105.5, 0]) {
			cube(size = [85, 29, 16]);
		}
		translate(v = [-46, 109.5, 0]) {
			cube(size = [93, 21, 16]);
		}
		translate(v = [-42, 109.5, 0.0]) {
			cylinder(h = 16, r = 4);
		}
		translate(v = [-42, 130.5, 0.0]) {
			cylinder(h = 16, r = 4);
		}
		translate(v = [43, 109.5, 0.0]) {
			cylinder(h = 16, r = 4);
		}
		translate(v = [43, 130.5, 0.0]) {
			cylinder(h = 16, r = 4);
		}
		translate(v = [-42, 105.5, 0]) {
			cube(size = [13, 29, 52]);
		}
		translate(v = [-46, 109.5, 0]) {
			cube(size = [21, 21, 52]);
		}
		translate(v = [-42, 109.5, 0.0]) {
			cylinder(h = 52, r = 4);
		}
		translate(v = [-42, 130.5, 0.0]) {
			cylinder(h = 52, r = 4);
		}
		translate(v = [-29, 109.5, 0.0]) {
			cylinder(h = 52, r = 4);
		}
		translate(v = [-29, 130.5, 0.0]) {
			cylinder(h = 52, r = 4);
		}
		translate(v = [22, 105.5, 0]) {
			cube(size = [21, 29, 52]);
		}
		translate(v = [18, 109.5, 0]) {
			cube(size = [29, 21, 52]);
		}
		translate(v = [22, 109.5, 0.0]) {
			cylinder(h = 52, r = 4);
		}
		translate(v = [22, 130.5, 0.0]) {
			cylinder(h = 52, r = 4);
		}
		translate(v = [43, 109.5, 0.0]) {
			cylinder(h = 52, r = 4);
		}
		translate(v = [43, 130.5, 0.0]) {
			cylinder(h = 52, r = 4);
		}
		corner_profile_9d3d7ead();
	}
	union() {
		translate(v = [120, -32.725, 38]) {
			rotate(a = [90, 90, 0]) {
				difference() {
					union() {
						translate(v = [-2.875, -5.0, -0.3]) {
							cube(size = [5.75, 10, 0.3]);
						}
						translate(v = [-2.875, -2.875, -0.6]) {
							cube(size = [5.75, 5.75, 0.3]);
						}
						translate(v = [-2.875, -5.0, 5.55]) {
							cube(size = [5.75, 10, 0.3]);
						}
						translate(v = [-2.875, -2.875, 5.85]) {
							cube(size = [5.75, 5.75, 0.3]);
						}
						linear_extrude(height = 5.55) {
							polygon(points = [[5.914249999999999, 0.0], [2.957125, 5.1218907443321156], [-2.9571249999999982, 5.1218907443321156], [-5.914249999999999, 7.242867331857232e-16], [-2.9571250000000022, -5.121890744332115], [2.9571249999999956, -5.121890744332118]]);
						}
						translate(v = [-2.875, -5.0, -0.3]) {
							cube(size = [5.75, 10, 0.3]);
						}
						translate(v = [-2.875, -2.875, -0.6]) {
							cube(size = [5.75, 5.75, 0.3]);
						}
						translate(v = [-2.875, -5.0, 5.55]) {
							cube(size = [5.75, 10, 0.3]);
						}
						translate(v = [-2.875, -2.875, 5.85]) {
							cube(size = [5.75, 5.75, 0.3]);
						}
						translate(v = [-2.875, -5.0, -0.3]) {
							cube(size = [5.75, 10, 0.3]);
						}
						translate(v = [-2.875, -2.875, -0.6]) {
							cube(size = [5.75, 5.75, 0.3]);
						}
						translate(v = [-2.875, -5.0, 5.55]) {
							cube(size = [5.75, 10, 0.3]);
						}
						translate(v = [-2.875, -2.875, 5.85]) {
							cube(size = [5.75, 5.75, 0.3]);
						}
					}
					union();
				}
			}
		}
		translate(v = [-38.275, 120, 38]) {
			rotate(a = [0, 90, 0]) {
				difference() {
					union() {
						translate(v = [-2.875, -5.0, -0.3]) {
							cube(size = [5.75, 10, 0.3]);
						}
						translate(v = [-2.875, -2.875, -0.6]) {
							cube(size = [5.75, 5.75, 0.3]);
						}
						translate(v = [-2.875, -5.0, 5.55]) {
							cube(size = [5.75, 10, 0.3]);
						}
						translate(v = [-2.875, -2.875, 5.85]) {
							cube(size = [5.75, 5.75, 0.3]);
						}
						linear_extrude(height = 5.55) {
							polygon(points = [[5.914249999999999, 0.0], [2.957125, 5.1218907443321156], [-2.9571249999999982, 5.1218907443321156], [-5.914249999999999, 7.242867331857232e-16], [-2.9571250000000022, -5.121890744332115], [2.9571249999999956, -5.121890744332118]]);
						}
						translate(v = [-2.875, -5.0, -0.3]) {
							cube(size = [5.75, 10, 0.3]);
						}
						translate(v = [-2.875, -2.875, -0.6]) {
							cube(size = [5.75, 5.75, 0.3]);
						}
						translate(v = [-2.875, -5.0, 5.55]) {
							cube(size = [5.75, 10, 0.3]);
						}
						translate(v = [-2.875, -2.875, 5.85]) {
							cube(size = [5.75, 5.75, 0.3]);
						}
						translate(v = [-2.875, -5.0, -0.3]) {
							cube(size = [5.75, 10, 0.3]);
						}
						translate(v = [-2.875, -2.875, -0.6]) {
							cube(size = [5.75, 5.75, 0.3]);
						}
						translate(v = [-2.875, -5.0, 5.55]) {
							cube(size = [5.75, 10, 0.3]);
						}
						translate(v = [-2.875, -2.875, 5.85]) {
							cube(size = [5.75, 5.75, 0.3]);
						}
					}
					union();
				}
			}
		}
		translate(v = [114.75, -38.275, 32.226497308103745]) {
			cube(size = [10.5, 5.55, 20.773502691896255]);
		}
		translate(v = [120, -47.0, 38.0]) {
			rotate(a = [-90, 0, 0]) {
				cylinder(h = 23, r = 3.4);
			}
		}
		translate(v = [-38.275, 114.75, 32.226497308103745]) {
			cube(size = [5.55, 10.5, 20.773502691896255]);
		}
		translate(v = [-47.0, 120, 38.0]) {
			rotate(a = [0, 90, 0]) {
				cylinder(h = 23, r = 3.4);
			}
		}
		translate(v = [112.5, -18.5, -1]) {
			cylinder(h = 18, r = 3.25);
		}
		translate(v = [120.0, -18.5, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [127.5, -18.5, -1]) {
			cylinder(h = 18, r = 3.25);
		}
		translate(v = [112.5, -11.0, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [120.0, -11.0, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [127.5, -11.0, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [112.5, -3.5, -1]) {
			cylinder(h = 18, r = 3.25);
		}
		translate(v = [120.0, -3.5, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [127.5, -3.5, -1]) {
			cylinder(h = 18, r = 3.25);
		}
		translate(v = [112.5, 4.0, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [120.0, 4.0, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [127.5, 4.0, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [112.5, 11.5, -1]) {
			cylinder(h = 18, r = 3.25);
		}
		translate(v = [120.0, 11.5, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [127.5, 11.5, -1]) {
			cylinder(h = 18, r = 3.25);
		}
		translate(v = [112.5, 32.5, -1]) {
			cylinder(h = 54, r = 3.25);
		}
		translate(v = [120.0, 32.5, -1]) {
			cylinder(h = 54, r = 1.8);
		}
		translate(v = [127.5, 32.5, -1]) {
			cylinder(h = 54, r = 3.25);
		}
		translate(v = [-18.5, 112.5, -1]) {
			cylinder(h = 18, r = 3.25);
		}
		translate(v = [-18.5, 120.0, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [-18.5, 127.5, -1]) {
			cylinder(h = 18, r = 3.25);
		}
		translate(v = [-11.0, 112.5, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [-11.0, 120.0, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [-11.0, 127.5, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [-3.5, 112.5, -1]) {
			cylinder(h = 18, r = 3.25);
		}
		translate(v = [-3.5, 120.0, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [-3.5, 127.5, -1]) {
			cylinder(h = 18, r = 3.25);
		}
		translate(v = [4.0, 112.5, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [4.0, 120.0, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [4.0, 127.5, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [11.5, 112.5, -1]) {
			cylinder(h = 18, r = 3.25);
		}
		translate(v = [11.5, 120.0, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [11.5, 127.5, -1]) {
			cylinder(h = 18, r = 3.25);
		}
		translate(v = [32.5, 112.5, -1]) {
			cylinder(h = 54, r = 3.25);
		}
		translate(v = [32.5, 120.0, -1]) {
			cylinder(h = 54, r = 1.8);
		}
		translate(v = [32.5, 127.5, -1]) {
			cylinder(h = 54, r = 3.25);
		}
		translate(v = [49.7335, 92.1599, -1]) {
			cylinder(h = 18, r = 3.25);
		}
		translate(v = [55.0368, 97.4632, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [60.3401, 102.7665, -1]) {
			cylinder(h = 18, r = 3.25);
		}
		translate(v = [55.0368, 86.8566, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [60.3401, 92.1599, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [65.6434, 97.4632, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [60.3401, 81.5533, -1]) {
			cylinder(h = 18, r = 3.25);
		}
		translate(v = [65.6434, 86.8566, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [70.9467, 92.1599, -1]) {
			cylinder(h = 18, r = 3.25);
		}
		translate(v = [65.6434, 76.25, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [70.9467, 81.5533, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [76.25, 86.8566, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [70.9467, 70.9467, -1]) {
			cylinder(h = 18, r = 3.25);
		}
		translate(v = [76.25, 76.25, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [81.5533, 81.5533, -1]) {
			cylinder(h = 18, r = 3.25);
		}
		translate(v = [76.25, 65.6434, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [81.5533, 70.9467, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [86.8566, 76.25, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [81.5533, 60.3401, -1]) {
			cylinder(h = 18, r = 3.25);
		}
		translate(v = [86.8566, 65.6434, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [92.1599, 70.9467, -1]) {
			cylinder(h = 18, r = 3.25);
		}
		translate(v = [86.8566, 55.0368, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [92.1599, 60.3401, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [97.4632, 65.6434, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [92.1599, 49.7335, -1]) {
			cylinder(h = 18, r = 3.25);
		}
		translate(v = [97.4632, 55.0368, -1]) {
			cylinder(h = 18, r = 1.8);
		}
		translate(v = [102.7665, 60.3401, -1]) {
			cylinder(h = 18, r = 3.25);
		}
	}
}
