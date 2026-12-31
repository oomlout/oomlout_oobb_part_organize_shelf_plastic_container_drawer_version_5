// Dimensions in mm. Preview with F5. Set travel for the open position.
travel = 0; // [0:0.5:175]
explode = 0; // [0:0.1:1]
show_stock = true;
color("#00b1b7") translate(travel*[0, -1, 0]+explode*[0, 0, 0]) multmatrix([[1.0, 0.0, 0.0, 0.0], [0.0, -1.0, 0.0, 0.0], [0.0, 0.0, -1.0, 72.5], [0.0, 0.0, 0.0, 1.0]]) import("3dpr.stl",convexity=24);
color("#bdd8df") translate(travel*[0, -1, 0]+explode*[0, -24, 0]) multmatrix([[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, -90.99000000000001], [0.0, 0.0, 1.0, 30.0], [0.0, 0.0, 0.0, 1.0]]) cube([76.2, 0.18, 50.8],center=true);
color("#bdd8df") translate(travel*[0, -1, 0]+explode*[0, 0, 85]) multmatrix([[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]]) import("../oobb_part_organize_shelf_drawer_fiesta_dm183_half_sheet/body.stl",convexity=24);
color("#bdd8df") translate(travel*[0, -1, 0]+explode*[0, 0, 113]) multmatrix([[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]]) import("../oobb_part_organize_shelf_drawer_fiesta_dm183_half_sheet/lid.stl",convexity=24);
color("#292d33") translate(travel*[0, 0, 0]+explode*[0, 0, 0]) multmatrix([[0.0, 0.0, 1.0, -62.0], [1.0, 0.0, 0.0, -72.1527], [0.0, 1.0, 0.0, 59.900000000000006], [0.0, 0.0, 0.0, 1.0]]) import("../oobb_part_organize_shelf_drawer_fiesta_dm183_runner_left/3dpr.stl",convexity=24);
color("#292d33") translate(travel*[0, 0, 0]+explode*[0, 0, 0]) multmatrix([[0.0, 0.0, -1.0, 62.0], [1.0, 0.0, 0.0, -72.1527], [0.0, -1.0, 0.0, 68.9], [0.0, 0.0, 0.0, 1.0]]) import("../oobb_part_organize_shelf_drawer_fiesta_dm183_runner_right/3dpr.stl",convexity=24);
