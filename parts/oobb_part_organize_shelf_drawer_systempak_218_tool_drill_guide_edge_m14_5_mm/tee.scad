// Dimensions in mm. Preview with F5. Set travel for the open position.
travel = 0; // [0:0.5:34]
explode = 0; // [0:0.1:1]
show_stock = true;
if(show_stock) color("#c79b70") translate(travel*[0, 0, 0]+explode*[0, 0, 0]) multmatrix([[1.0, 0.0, 0.0, 449.25], [0.0, 1.0, 0.0, 9.0], [0.0, 0.0, 1.0, 97.5], [0.0, 0.0, 0.0, 1.0]]) cube([144, 18, 195],center=true);
if(show_stock) color("#c79b70") translate(travel*[0, 0, 0]+explode*[0, 0, 0]) multmatrix([[1.0, 0.0, 0.0, 449.25], [0.0, 1.0, 0.0, 54.0], [0.0, 0.0, 1.0, 97.5], [0.0, 0.0, 0.0, 1.0]]) cube([18, 72, 195],center=true);
if(show_stock) color("#00b1b7") translate(travel*[0, 0, 0]+explode*[0, 0, 0]) multmatrix([[1.0, 0.0, 0.0, 449.25], [0.0, 1.0, 0.0, 9.0], [0.0, 0.0, 1.0, -4.0], [0.0, 0.0, 0.0, 1.0]]) import("../../source_file/hardware/oobb_part_organize_shelf_bracket_tee_t_18_mm_stock_confirmat_m7_long_30_mm_offset_19_mm_depth.stl",convexity=24);
color("#fec601") translate(travel*[0, 0, 0]+explode*[-0.0, -25.0, -0.0]) multmatrix([[0.7071067811865476, -0.7071067811865476, 0.0, 449.25], [0.0, 0.0, 1.0, -28.6], [-0.7071067811865476, -0.7071067811865476, 0.0, 7.5], [0.0, 0.0, 0.0, 1.0]]) import("3dpr.stl",convexity=24);
color("#a2adb5") translate(travel*[0, 0, 0]+explode*[-0.0, -52.0, -0.0]) multmatrix([[0.7071067811865476, -0.7071067811865476, 0.0, 449.25], [0.0, 0.0, 1.0, -28.6], [-0.7071067811865476, -0.7071067811865476, 0.0, 7.5], [0.0, 0.0, 0.0, 1.0]]) import("bushing.stl",convexity=24);
color("#292d33") translate(travel*[0.0, 1.0, 0.0]+explode*[-0.0, -68.0, -0.0]) multmatrix([[0.7071067811865476, -0.7071067811865476, 0.0, 449.25], [0.0, 0.0, 1.0, -28.6], [-0.7071067811865476, -0.7071067811865476, 0.0, 7.5], [0.0, 0.0, 0.0, 1.0]]) import("pilot.stl",convexity=24);
