<!-- oomp:readme:start -->
# SystemPAK 218 tall half-sheet shelf

<!-- workshop:start -->
The two caps enclose five identical uprights. Install the rails on loose boards and then use the two width gauges to place each divider.

[Cut sheet (PDF)](cutting.pdf) · [Cut list (CSV)](cut_list.csv) · [Full assembly guide (PDF)](assembly_instructions.pdf) · [Print project (3MF)](working.3mf) · [Print plates](plates.yaml) · [Panel labels](labels.pdf) · [Offline assembly guide (HTML)](assembly_instructions.html) · [Saw order](saw.csv) · [Bill of materials](bom.csv) · [Runner holes](holes.csv) · [Rear brace view](assembly/rear.png) · [Bracket centres](brackets.csv) · [Installed assembly](assembly.scad)

**Before you print** — Use the full factory width for all uprights. Check the actual sheet width and kerf before cutting both 605 mm plates from one strip. Only 4 mm of waste remains after both cuts.

[Recreate this exact design](README_AI.md) · [Project overview](../../README.md)
<!-- workshop:end -->

AI-generated reference, made primarily for reuse with AI tools. Check the details against the physical part.

[AI notes](README_AI.md) · [Project overview](../../README.md)

**32 containers · 4 bays × 8 rows**

605 × 1256 × 195 mm MDF frame before brackets. Cut two 605 mm caps and 5 identical 1220 mm uprights. All seven panels are 195 mm deep and 18 mm thick.

**One full sheet makes two matching cabinets.** Set the saw to 195 mm. Cut 12 strips across the 1220 mm sheet width, allowing 3 mm kerf each time. The first 10 are uprights. With the local strip agreement, request 11 cuts at [B&Q](https://www.diy.com/services/timber-cutting) and keep the 262 mm remainder. Finish the last strip in the workshop. Set the saw to 605 mm for two plates from each of the last two strips. Allow for a 64 mm side offcut and two 4 mm end trims. [Saw order](saw.csv) | [Panel labels](labels.pdf) | [Runner holes](holes.csv)

For one cabinet, use 31 full rails per hand and one short rail per hand. Use 128 runner screws.

**Print one shelf** with [working.3mf](working.3mf) and the [plate list](plates.yaml). Reuse the gauges from plate 1 on the second cabinet. Repeat plates 2 to 9 without the two fit samples. Use the supplied flat orientation and check the gauge after cooling.

[Plate 1](print_plate_01.png) · [Plate 2](print_plate_02.png) · [Plate 3](print_plate_03.png) · [Plate 4](print_plate_04.png) · [Plate 5](print_plate_05.png) · [Plate 6](print_plate_06.png) · [Plate 7](print_plate_07.png) · [Plate 8](print_plate_08.png) · [Plate 9](print_plate_09.png)

Plate 1 includes the [corner guide](../oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_edge_m14_5_mm/README.md) and [two-sided guide](../oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_face_m14_5_mm/README.md) with built-in fences. Print both cylinders M14 opening down. Fit a [steel bush](https://www.aliexpress.com/item/1005013362189122.html) with a 5 mm bore and M14 × 1.5 thread. Use the short tip on front L and T tabs and the long tip on their arms. Exclude the triangular rear braces. Clamp the work and guide before drilling.

The 195 mm pot sits flush with both MDF edges. The stops catch the body 0.75 mm below the lip. The left holes are at [30, 150] mm and the right holes at [45, 165] mm from the front.

The 128.75 mm bays leave 3.85 mm of estimated lip support and 0.85 mm neck clearance on each side. The 148.1 mm pitch leaves 14.1 mm between tubs. The first pot sits 24.8 mm above the bottom with 24.5 mm above the top pot. Check a real loaded pair before printing the batch. Support the tub during withdrawal.

**Top row only** — Use the two 179 mm runners from plate 5 on U01 (left) and U05 (right). Keep the front edges flush. The full runner opposite each short one stops the pot. Check for skew and centre the lid as it passes the corner grips.

Plate 6 holds the deep M7 Confirmat front corners and slotted tees. Plate 7 holds the unmodified flat rear braces. Plate 8 holds the rear slotted tees. Turn all edge tabs onto the top and bottom panels. Centre the front corner screws 30 mm from the front edge. Leave the crossing 30 mm upright hole empty. Use both horizontal holes on each tee. Fit one flat adapter and cap from plate 9 per fixing. Test the 7 × 50 mm screws and pilots on scrap MDF.

### Assembly for one shelf

1. Check the lip on two test pieces. Clamp the width gauge to the bottom of a loose upright as a ledge.
2. Hook the gauge over the front. Fit the left runner flush at the front of U01, stop at the rear. Seat both screws in their countersinks.
3. Remove the ledge. Index from the last rail for eight rows at 148.1 mm pitch. Fit short rails only at the top of U01 and U05. Keep a full runner opposite each one.
4. Enclose U01 and U05 between C01 and C02. Square the frame. Fit deep front corners and flat rear braces. Drive each front tab screw through the top or bottom, 30 mm from the front edge. Leave the crossing upright hole open.
5. Slide U02 in from the front. Space it from U01 with both gauges. Remove them and fit four slotted tees. Use both horizontal holes and the edge tab on each.
6. Slide U03 in from the front. Space it from U02 with both gauges. Remove them and fit four slotted tees. Use both horizontal holes and the edge tab on each.
7. Slide U04 in from the front. Space it from U03 with both gauges. Remove them and fit four slotted tees. Use both horizontal holes and the edge tab on each.
8. Brace the frame and secure against tipping before loading. Check one tub with the tab forward, then fill the bays. Support each tub during withdrawal.

Per shelf | Individual file or item | Use
---:|---|---
31 | [Left rail](../oobb_part_organize_shelf_drawer_systempak_218_runner_left/3dpr.stl) | —
2 | [Width gauge](../oobb_part_organize_shelf_drawer_systempak_218_tool_width_spacer/3dpr.stl) | —
1 | [Height gauge](../oobb_part_organize_shelf_drawer_systempak_218_tool_height_spacer/3dpr.stl) | —
2 | [Lip test sample](../oobb_part_organize_shelf_drawer_systempak_218_tool_lip_test/3dpr.stl) | Trial only
2 | [M7 Confirmat front deep L](../../source_file/hardware/oobb_part_organize_shelf_bracket_corner_l_deep_18_mm_stock_confirmat_m7_long_30_mm_offset_44_mm_depth.stl) | —
12 | [M7 Confirmat long slotted T](../../source_file/hardware/oobb_part_organize_shelf_bracket_tee_t_18_mm_stock_confirmat_m7_long_30_mm_offset_19_mm_depth.stl) | —
2 | [M7 Confirmat front deep mirror](../../source_file/hardware/oobb_part_organize_shelf_bracket_corner_l_deep_mirror_18_mm_stock_confirmat_m7_long_30_mm_offset_44_mm_depth.stl) | —
60 | [M7 Confirmat adapter](../../source_file/hardware/oobb_part_cosmetic_adapter_m7_confirmat_12_mm_diameter_2_6_mm_depth_to_flat.stl) | —
60 | [M7 Confirmat cap](../../source_file/hardware/oobb_part_cosmetic_cap_m7_confirmat_14_mm_diameter_3_6_mm_depth_to_flat.stl) | —
128 | 3.5 x 20 mm countersunk wood screw | Runner
60 | 7 x 50 mm Confirmat screw | Bracket fixing, 4 mm hex key. Trial length
32 | SystemPAK 218 | Clear, with lid
31 | [Right rail](../oobb_part_organize_shelf_drawer_systempak_218_runner_right/3dpr.stl) | —
2 | [M7 Confirmat rear flat L](../../source_file/hardware/oobb_part_organize_shelf_bracket_rear_brace_l_flat_18_mm_stock_confirmat_m7_double_long_60_mm_offset_44_mm_depth.stl) | —
2 | [M7 Confirmat rear flat mirror](../../source_file/hardware/oobb_part_organize_shelf_bracket_rear_brace_l_flat_mirror_18_mm_stock_confirmat_m7_double_long_60_mm_offset_44_mm_depth.stl) | —
1 | [Short left rail](../oobb_part_organize_shelf_drawer_systempak_218_runner_left_short/3dpr.stl) | Top outer upright only
1 | [Short right rail](../oobb_part_organize_shelf_drawer_systempak_218_runner_right_short/3dpr.stl) | Top outer upright only
1 | [Corner guide](../oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_edge_m14_5_mm/3dpr.stl) | Short tip for front L and T tabs.
1 | [MDF edge guide](../oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_face_m14_5_mm/3dpr.stl) | Long tip for L and T arms
1 | M14 x 1.5 / 5 mm bush | Steel drill bushing. https://www.aliexpress.com/item/1005013362189122.html

| cutting | working |
| :---: | :---: |
| <a href="cutting.png"><img src="cutting.png" width="245" alt="cutting"></a> | <a href="working.jpg"><img src="working.jpg" width="245" alt="working"></a> |
<!-- oomp:readme:end -->
