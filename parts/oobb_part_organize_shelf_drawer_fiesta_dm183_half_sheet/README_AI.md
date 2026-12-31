<!-- oomp:readme:start -->
# Fiesta DM183 tall half-sheet shelf · AI notes

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_organize_shelf_drawer_fiesta_dm183_half_sheet/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_organize_shelf_drawer_fiesta_dm183_half_sheet/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_organize_shelf_drawer_fiesta_dm183_half_sheet`

Input | Value
---|---
`sheet_fraction` | `1`
`hardware_source` | `oobb_part_organize_shelf_drawer_systempak_218_half_sheet`
`drill_source` | `oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_edge_m14_5_mm`
`face_source` | `oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_face_m14_5_mm`
`runner_source` | `oobb_part_organize_shelf_drawer_fiesta_dm183_runner_left`
`right_source` | `oobb_part_organize_shelf_drawer_fiesta_dm183_runner_right`
`jig_source` | `oobb_part_organize_shelf_drawer_fiesta_dm183_tool_height_spacer`
`gauge_source` | `oobb_part_organize_shelf_drawer_fiesta_dm183_tool_width_spacer`
`test_source` | `oobb_part_organize_shelf_drawer_fiesta_dm183_tool_lip_test`
`carrier_source` | `oobb_part_organize_shelf_drawer_fiesta_dm183_carrier`
`container.sku` | `DM183`
`container.brand` | `Fiesta`
`container.capacity_ml` | `1000`
`container.across_mm` | `120`

Inspect the resolved cabinet, its measured clearances and its bill of materials from the repository root.

```python
from pathlib import Path
import subprocess
import shutil
part = Path("parts") / "oobb_part_organize_shelf_drawer_fiesta_dm183_half_sheet"
output = Path("build") / "recreate" / part.name
output.mkdir(parents=True, exist_ok=True)
import csv, json, yaml
d = yaml.safe_load((part / "working.yaml").read_bytes())["oobb_details"]
check = json.loads((part / "checks.json").read_bytes())
assert d["layout"] == check["layout"]
assert min(check["clearance_mm"].values()) > 0
for row in csv.DictReader((part / "bom.csv").read_text().splitlines()):
    if row["file"]:
        assert (part / row["file"]).is_file()
print(d["layout"]["capacity"], check["clearance_mm"])
```

Run `python working_oomp_populate.py` to resolve shared dimensions into `parts_source/oobb_part_organize_shelf_drawer_fiesta_dm183_half_sheet/working.yaml`. Check the `oobb_details` mapping, then run `python working_oomp.py` and `python action_make_all.py`. The project uses OOBB and OpenSCAD. Print the individual STLs in the exported orientations. Regenerate and validate the P1S plates in Bambu Studio with `python working_3mf.py --slice`. Check the file digest and slice results in `plates.yaml`. Physical print tests remain open.

**Check the result** — Compare the selected design against its reference dimensions. Record outstanding fit checks in the source definition. Try the lip samples and one complete bay before printing in quantity. The shelf print project excludes the carrier and tub. Use both width gauges on bare MDF. Centre the lid before sliding between the grips. Bench test the rim, stops, screws and board thickness. Brace and secure the shelf against tipping before loading. Load capacity is unverified.

[Mesh and fit checks](checks.json) · [Assembly](assembly.scad)
<!-- workshop:end -->

Part ID `oobb_part_organize_shelf_drawer_fiesta_dm183_half_sheet`

[Part overview](README.md) · [Project workflow](../../README_AI.md)

Edit the [source definition](../../config/part_details/oobb_part_organize_shelf_drawer_fiesta_dm183_half_sheet/working.yaml). Preserve taxonomy, evidence and unrelated fields.

[Populated record](../../parts_source/oobb_part_organize_shelf_drawer_fiesta_dm183_half_sheet/working.yaml) · [Generated record](working.yaml)

[carrier_source](../../config/part_details/oobb_part_organize_shelf_drawer_fiesta_dm183_carrier/working.yaml)

[drill_source](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_edge_m14_5_mm/working.yaml)

[face_source](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_face_m14_5_mm/working.yaml)

[gauge_source](../../config/part_details/oobb_part_organize_shelf_drawer_fiesta_dm183_tool_width_spacer/working.yaml)

[hardware_source](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_half_sheet/working.yaml)

[jig_source](../../config/part_details/oobb_part_organize_shelf_drawer_fiesta_dm183_tool_height_spacer/working.yaml)

[right_source](../../config/part_details/oobb_part_organize_shelf_drawer_fiesta_dm183_runner_right/working.yaml)

[runner_source](../../config/part_details/oobb_part_organize_shelf_drawer_fiesta_dm183_runner_left/working.yaml)

[test_source](../../config/part_details/oobb_part_organize_shelf_drawer_fiesta_dm183_tool_lip_test/working.yaml)

[tub_source](../../config/part_details/oobb_part_organize_shelf_drawer_fiesta_dm183_tub/working.yaml)

[OOMP moulding](https://github.com/oomlout/oomp_packaging_version_5/tree/611dbbe0427bf52afe7eeaad0b146fcedbc8905b/parts/packaging_takeaway_container_rectangle_1000_ml_capacity_175_mm_width_120_mm_height_77_mm_depth_fiesta_dm183) · [Supplier](https://www.nisbets.co.uk/large-plastic-microwave-container/dm183)

OOMP model with the original lid and tub rotated through 90 degrees for short end entry. The listed closed envelope is 175 x 120 x 77 mm. The 5 mm shoulder, 1.25 mm flange inset, taper, 16 mm corner radius and thin wall are catalogue estimates. Verify lid, shoulder, seat and withdrawal with real tubs before batch printing.

Check dimensions, units and CAD options in the definition. Record measured values and assumptions separately.
<!-- oomp:readme:end -->
