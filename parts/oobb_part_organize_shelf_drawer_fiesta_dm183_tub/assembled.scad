// Dimensions in mm. Preview with F5. Set travel for the open position.
travel = 0; // [0:0.5:0]
explode = 0; // [0:0.1:1]
show_stock = true;
color("#292d33") translate(travel*[0, -1, 0]+explode*[0, 0, 95]) multmatrix([[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]]) import("3dpr.stl",convexity=24);
color("#00b1b7") translate(travel*[0, -1, 0]+explode*[0, 0, 0]) multmatrix([[1.0, 0.0, 0.0, 0.0], [0.0, -1.0, 0.0, 0.0], [0.0, 0.0, -1.0, 72.5], [0.0, 0.0, 0.0, 1.0]]) import("../oobb_part_organize_shelf_drawer_fiesta_dm183_carrier/3dpr.stl",convexity=24);
