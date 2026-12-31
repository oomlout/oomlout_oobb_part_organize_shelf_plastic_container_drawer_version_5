// Dimensions in mm. Preview with F5. Set travel for the open position.
travel = 0; // [0:0.5:195]
explode = 0; // [0:0.1:1]
show_stock = true;
if(show_stock) color("#c79b70") translate(travel*[0, 0, 0]+explode*[0, 0, 0]) multmatrix([[1.0, 0.0, 0.0, -9.0], [0.0, 1.0, 0.0, 97.5], [0.0, 0.0, 1.0, 98.73333333333333], [0.0, 0.0, 0.0, 1.0]]) cube([18, 195, 197.46666666666667],center=true);
color("#292d33") translate(travel*[0, 0, 0]+explode*[0, 0, 0]) multmatrix([[0.0, 0.0, 1.0, 0.0], [1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 138.1], [0.0, 0.0, 0.0, 1.0]]) import("3dpr.stl",convexity=24);
color("#a2adb5") translate(travel*[0, 0, 0]+explode*[30, 0, 0]) multmatrix([[0.0, 0.0, 1.0, -13.625], [1.0, 0.0, 0.0, 17.0], [0.0, 1.0, 0.0, 143.1], [0.0, 0.0, 0.0, 1.0]]) import("../../source_file/hardware/hardware_screw_wood_pozidriv_net_coat_yellow_plated_m3_5_diameter_20_mm_length_screwtite_710fy.stl",convexity=24);
if(show_stock) color("#c79b70") translate(travel*[0, 0, 0]+explode*[0, 0, 0]) multmatrix([[1.0, 0.0, 0.0, 137.75], [0.0, 1.0, 0.0, 97.5], [0.0, 0.0, 1.0, 98.73333333333333], [0.0, 0.0, 0.0, 1.0]]) cube([18, 195, 197.46666666666667],center=true);
color("#292d33") translate(travel*[0, 0, 0]+explode*[0, 0, 0]) multmatrix([[0.0, 0.0, -1.0, 128.75], [1.0, 0.0, 0.0, 0.0], [0.0, -1.0, 0.0, 148.1], [0.0, 0.0, 0.0, 1.0]]) import("3dpr.stl",convexity=24);
color("#a2adb5") translate(travel*[0, 0, 0]+explode*[-30, 0, 0]) multmatrix([[0.0, 0.0, -1.0, 142.375], [1.0, 0.0, 0.0, 17.0], [0.0, -1.0, 0.0, 143.1], [0.0, 0.0, 0.0, 1.0]]) import("../../source_file/hardware/hardware_screw_wood_pozidriv_net_coat_yellow_plated_m3_5_diameter_20_mm_length_screwtite_710fy.stl",convexity=24);
color("#bdd8df") translate(travel*[0, -1, 0]+explode*[0, 0, 0]) multmatrix([[1.0, 0.0, 0.0, 64.375], [0.0, 1.0, 0.0, 97.5], [0.0, 0.0, 1.0, 24.799999999999997], [0.0, 0.0, 0.0, 1.0]]) import("../oobb_part_organize_shelf_drawer_systempak_218_half_sheet/body.stl",convexity=24);
color("#bdd8df") translate(travel*[0, -1, 0]+explode*[0, 0, 0]) multmatrix([[1.0, 0.0, 0.0, 64.375], [0.0, 1.0, 0.0, 97.5], [0.0, 0.0, 1.0, 24.799999999999997], [0.0, 0.0, 0.0, 1.0]]) import("../oobb_part_organize_shelf_drawer_systempak_218_half_sheet/lid.stl",convexity=24);
