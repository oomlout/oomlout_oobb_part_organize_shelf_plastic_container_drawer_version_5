// Dimensions in mm. Preview with F5. Set travel for the open position.
travel = 0; // [0:0.5:175]
explode = 0; // [0:0.1:1]
show_stock = true;
color("#292d33") translate(travel*[0, -1, 0]+explode*[0, 0, 95]) multmatrix([[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]]) import("3dpr.stl",convexity=24);
color("#00b1b7") translate(travel*[0, -1, 0]+explode*[0, 0, 0]) multmatrix([[1.0, 0.0, 0.0, 0.0], [0.0, -1.0, 0.0, 0.0], [0.0, 0.0, -1.0, 72.5], [0.0, 0.0, 0.0, 1.0]]) import("../oobb_part_organize_shelf_drawer_fiesta_dm183_carrier/3dpr.stl",convexity=24);
color("#292d33") translate(travel*[0, 0, 0]+explode*[0, 0, 0]) multmatrix([[0.0, 0.0, 1.0, -62.0], [1.0, 0.0, 0.0, -72.01182772014367], [0.0, 1.0, 0.0, 59.900000000000006], [0.0, 0.0, 0.0, 1.0]]) import("../oobb_part_organize_shelf_drawer_fiesta_dm183_runner_left/3dpr.stl",convexity=24);
color("#292d33") translate(travel*[0, 0, 0]+explode*[0, 0, 0]) multmatrix([[0.0, 0.0, -1.0, 62.0], [1.0, 0.0, 0.0, -72.01182772014367], [0.0, -1.0, 0.0, 68.9], [0.0, 0.0, 0.0, 1.0]]) import("../oobb_part_organize_shelf_drawer_fiesta_dm183_runner_right/3dpr.stl",convexity=24);
