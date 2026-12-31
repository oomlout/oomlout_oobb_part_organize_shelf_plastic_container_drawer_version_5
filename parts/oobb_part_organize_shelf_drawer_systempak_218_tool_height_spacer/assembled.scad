// Dimensions in mm. Preview with F5. Set travel for the open position.
travel = 0; // [0:0.5:0]
explode = 0; // [0:0.1:1]
show_stock = true;
if(show_stock) color("#c79b70") translate(travel*[0, 0, 0]+explode*[0, 0, 0]) multmatrix([[1.0, 0.0, 0.0, -9.0], [0.0, 1.0, 0.0, 97.5], [0.0, 0.0, 1.0, 172.78333333333333], [0.0, 0.0, 0.0, 1.0]]) cube([18, 195, 345.56666666666666],center=true);
color("#292d33") translate(travel*[0, 0, 0]+explode*[0, 0, 0]) multmatrix([[0.0, 0.0, 1.0, 0.0], [1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 138.1], [0.0, 0.0, 0.0, 1.0]]) import("../oobb_part_organize_shelf_drawer_systempak_218_runner_left/3dpr.stl",convexity=24);
color("#a2adb5") translate(travel*[0, 0, 0]+explode*[30, 0, 0]) multmatrix([[0.0, 0.0, 1.0, -13.625], [1.0, 0.0, 0.0, 30.0], [0.0, 1.0, 0.0, 143.1], [0.0, 0.0, 0.0, 1.0]]) import("../../source_file/hardware/hardware_screw_wood_pozidriv_net_coat_yellow_plated_m3_5_diameter_20_mm_length_screwtite_710fy.stl",convexity=24);
color("#a2adb5") translate(travel*[0, 0, 0]+explode*[30, 0, 0]) multmatrix([[0.0, 0.0, 1.0, -13.625], [1.0, 0.0, 0.0, 150.0], [0.0, 1.0, 0.0, 143.1], [0.0, 0.0, 0.0, 1.0]]) import("../../source_file/hardware/hardware_screw_wood_pozidriv_net_coat_yellow_plated_m3_5_diameter_20_mm_length_screwtite_710fy.stl",convexity=24);
color("#292d33") translate(travel*[0, 0, 0]+explode*[0, 0, 0]) multmatrix([[0.0, 0.0, 1.0, 0.0], [1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 286.2], [0.0, 0.0, 0.0, 1.0]]) import("../oobb_part_organize_shelf_drawer_systempak_218_runner_left/3dpr.stl",convexity=24);
color("#a2adb5") translate(travel*[0, 0, 0]+explode*[30, 0, 0]) multmatrix([[0.0, 0.0, 1.0, -13.625], [1.0, 0.0, 0.0, 30.0], [0.0, 1.0, 0.0, 291.2], [0.0, 0.0, 0.0, 1.0]]) import("../../source_file/hardware/hardware_screw_wood_pozidriv_net_coat_yellow_plated_m3_5_diameter_20_mm_length_screwtite_710fy.stl",convexity=24);
color("#a2adb5") translate(travel*[0, 0, 0]+explode*[30, 0, 0]) multmatrix([[0.0, 0.0, 1.0, -13.625], [1.0, 0.0, 0.0, 150.0], [0.0, 1.0, 0.0, 291.2], [0.0, 0.0, 0.0, 1.0]]) import("../../source_file/hardware/hardware_screw_wood_pozidriv_net_coat_yellow_plated_m3_5_diameter_20_mm_length_screwtite_710fy.stl",convexity=24);
color("#00b1b7") translate(travel*[0, 0, 0]+explode*[45, 0, 0]) multmatrix([[0.0, 0.0, -1.0, 6.0], [1.0, 0.0, 0.0, -5.0], [0.0, 1.0, 0.0, 148.1], [0.0, 0.0, 0.0, 1.0]]) import("3dpr.stl",convexity=24);
