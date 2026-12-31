<!-- oomp:readme:start -->
# SystemPAK 218 tall half-sheet shelf · AI notes

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_half_sheet/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_organize_shelf_drawer_systempak_218_half_sheet/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_organize_shelf_drawer_systempak_218_half_sheet`

Input | Value
---|---
`face_source` | `oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_face_m14_5_mm`
`drill_source` | `oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_edge_m14_5_mm`
`runner_source` | `oobb_part_organize_shelf_drawer_systempak_218_runner_left`
`right_source` | `oobb_part_organize_shelf_drawer_systempak_218_runner_right`
`short_left_source` | `oobb_part_organize_shelf_drawer_systempak_218_runner_left_short`
`short_right_source` | `oobb_part_organize_shelf_drawer_systempak_218_runner_right_short`
`gauge_source` | `oobb_part_organize_shelf_drawer_systempak_218_tool_width_spacer`
`jig_source` | `oobb_part_organize_shelf_drawer_systempak_218_tool_height_spacer`
`sheet_fraction` | `1`
`stock.material` | `MDF`
`stock.sheet_mm` | `[1220, 2440]`
`stock.kerf_mm` | `3`
`stock.min_panel_mm` | `[500, 230]`
`stock.max_panel_mm` | `[3300, 2160, 80]`

Inspect the resolved cabinet, its measured clearances and its bill of materials from the repository root.

```python
from pathlib import Path
import subprocess
import shutil
part = Path("parts") / "oobb_part_organize_shelf_drawer_systempak_218_half_sheet"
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

Run `python working_oomp_populate.py` to resolve shared dimensions into `parts_source/oobb_part_organize_shelf_drawer_systempak_218_half_sheet/working.yaml`. Check the `oobb_details` mapping, then run `python working_oomp.py` and `python action_make_all.py`. The project uses OOBB and OpenSCAD. Print the individual STLs in the exported orientations. Regenerate and validate the P1S plates in Bambu Studio with `python working_3mf.py --slice`. Check the file digest and slice results in `plates.yaml`. Physical print tests remain open.

**Check the result** — Compare the selected design against its reference dimensions. Record outstanding fit checks in the source definition. Use the full factory width for all uprights. Check the actual sheet width and kerf before cutting both 605 mm plates from one strip. Only 4 mm of waste remains after both cuts. Check the intact tab, neck, lip and loaded slide. Verify actual MDF, edge fastenings, bracing and wall restraint. No load rating or tested print profile.

[Mesh and fit checks](checks.json) · [Assembly](assembly.scad)
<!-- workshop:end -->

Part ID `oobb_part_organize_shelf_drawer_systempak_218_half_sheet`

[Part overview](README.md) · [Project workflow](../../README_AI.md)

Edit the [source definition](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_half_sheet/working.yaml). Preserve taxonomy, evidence and unrelated fields.

[Populated record](../../parts_source/oobb_part_organize_shelf_drawer_systempak_218_half_sheet/working.yaml) · [Generated record](working.yaml)

[drill_source](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_edge_m14_5_mm/working.yaml)

[face_source](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_face_m14_5_mm/working.yaml)

[gauge_source](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_tool_width_spacer/working.yaml)

[jig_source](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_tool_height_spacer/working.yaml)

[right_source](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_runner_right/working.yaml)

[runner_source](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_runner_left/working.yaml)

[short_left_source](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_runner_left_short/working.yaml)

[short_right_source](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_runner_right_short/working.yaml)

[Container reference](https://github.com/oomlout/oomp_packaging_version_5/tree/4b4921a7bb42cd18f77734df0e49eff0766c1824/parts/packaging_takeaway_container_rectangle_2200_ml_capacity_190_mm_width_125_mm_height_134_mm_depth_tamper_evident_systempak_218) · [Supplier listing](https://systempak.net/product/2200ml-rectangular-tamper-evident-containers-and-lids/) · [Technical sheet](https://systempak.net/wp-content/uploads/2025/02/TDS-218-2200ML.pdf) · [Brackets](https://github.com/oomlout/oomlout_oobb_part_organize_shelf_unit_version_5) · [Adapters and caps](https://github.com/oomlout/oomlout_oobb_part_cosmetic_nut_screw_adapter_version_5/tree/0a796c099cbdbc52c32564ef57ad13948472860a) · [Confirmat screws](https://github.com/oomlout/oomp_hardware_screw_version_5/tree/7df478f50cf92084d5dbda9fcf0860dd3f27233a) · [Restraint guidance](https://professionals.lincolnshire.gov.uk/downloads/file/1071/hsb152-fitted-fixed-and-fastened)

OOMP estimates a 125 mm wide body, 132 mm rim, 8.7 mm collar, 0.65 mm underside inset and 5.35 mm neck inset each side. The 218C PDF confirms the envelope only, calls its photo approximate and lists 1300 ml in conflict with the 2200 ml listing. Measure the actual moulding.

User reports 195 mm. The OOMP lid reference is 190 mm deep. Extend the body and lid by the difference for the fit check, preserving the reference wall, collar and end profiles. Seat the rear body below its rim at the stop. The lid reaches the back and front MDF edges. The corner profile and taper are estimates. Check with one real lidded pot before batch printing.

Check dimensions, units and CAD options in the definition. Record measured values and assumptions separately.
<!-- oomp:readme:end -->
