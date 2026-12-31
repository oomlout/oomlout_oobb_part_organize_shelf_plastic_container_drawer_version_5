// Dimensions in mm. Preview with F5. Set travel for the open position.
travel = 0; // [0:0.5:0]
explode = 0; // [0:0.1:1]
show_stock = true;
if(show_stock) color("#c79b70") translate(travel*[0, 0, 0]+explode*[0, 0, 0]) multmatrix([[1.0, 0.0, 0.0, -9.0], [0.0, 1.0, 0.0, 97.5], [0.0, 0.0, 1.0, 100.21666666666667], [0.0, 0.0, 0.0, 1.0]]) cube([18, 195, 200.43333333333334],center=true);
color("#292d33") translate(travel*[0, 0, 0]+explode*[0, 0, 0]) multmatrix([[0.0, 0.0, 1.0, 0.0], [1.0, 0.0, 0.0, 16.0], [0.0, 1.0, 0.0, 76.9], [0.0, 0.0, 0.0, 1.0]]) import("../oobb_part_organize_shelf_drawer_fiesta_dm183_runner_left/3dpr.stl",convexity=24);
color("#a2adb5") translate(travel*[0, 0, 0]+explode*[30, 0, 0]) multmatrix([[0.0, 0.0, 1.0, -14.0], [1.0, 0.0, 0.0, 45.0], [0.0, 1.0, 0.0, 81.4], [0.0, 0.0, 0.0, 1.0]]) import("../../source_file/hardware/hardware_screw_wood_pozidriv_net_coat_yellow_plated_m3_5_diameter_20_mm_length_screwtite_710fy.stl",convexity=24);
color("#a2adb5") translate(travel*[0, 0, 0]+explode*[30, 0, 0]) multmatrix([[0.0, 0.0, 1.0, -14.0], [1.0, 0.0, 0.0, 120.0], [0.0, 1.0, 0.0, 81.4], [0.0, 0.0, 0.0, 1.0]]) import("../../source_file/hardware/hardware_screw_wood_pozidriv_net_coat_yellow_plated_m3_5_diameter_20_mm_length_screwtite_710fy.stl",convexity=24);
color("#292d33") translate(travel*[0, 0, 0]+explode*[0, 0, 0]) multmatrix([[0.0, 0.0, 1.0, 0.0], [1.0, 0.0, 0.0, 16.0], [0.0, 1.0, 0.0, 162.8], [0.0, 0.0, 0.0, 1.0]]) import("../oobb_part_organize_shelf_drawer_fiesta_dm183_runner_left/3dpr.stl",convexity=24);
color("#a2adb5") translate(travel*[0, 0, 0]+explode*[30, 0, 0]) multmatrix([[0.0, 0.0, 1.0, -14.0], [1.0, 0.0, 0.0, 45.0], [0.0, 1.0, 0.0, 167.3], [0.0, 0.0, 0.0, 1.0]]) import("../../source_file/hardware/hardware_screw_wood_pozidriv_net_coat_yellow_plated_m3_5_diameter_20_mm_length_screwtite_710fy.stl",convexity=24);
color("#a2adb5") translate(travel*[0, 0, 0]+explode*[30, 0, 0]) multmatrix([[0.0, 0.0, 1.0, -14.0], [1.0, 0.0, 0.0, 120.0], [0.0, 1.0, 0.0, 167.3], [0.0, 0.0, 0.0, 1.0]]) import("../../source_file/hardware/hardware_screw_wood_pozidriv_net_coat_yellow_plated_m3_5_diameter_20_mm_length_screwtite_710fy.stl",convexity=24);
color("#00b1b7") translate(travel*[0, 0, 0]+explode*[45, 0, 0]) multmatrix([[0.0, 0.0, -1.0, 5.0], [1.0, 0.0, 0.0, -5.0], [0.0, 1.0, 0.0, 85.9], [0.0, 0.0, 0.0, 1.0]]) import("3dpr.stl",convexity=24);
