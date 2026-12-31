<!-- oomp:readme:start -->
# Two-sided 18 mm MDF edge guide for the bracket face · AI notes

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_face_m14_5_mm/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_face_m14_5_mm/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_face_m14_5_mm`

Input | Value
---|---
`bracket_source` | `oobb_part_organize_shelf_drawer_systempak_218_half_sheet`
`drill_source` | `oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_edge_m14_5_mm`
`face.mode` | `face`
`face.nub_length_mm` | `3`
`face.boss_mm` | `70`
`face.knurl_count` | `48`
`face.fence_depth_mm` | `5`
`face.end_stop_mm` | `3.5`
`face.stock_clearance_mm` | `0.25`
`face.alignment` | `Use the 3 mm tip on the 4 mm plate. Align the long cheeks with the horizontal arm before pressing down.`

Run this geometry check at the repository root with OpenSCAD on PATH.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_face_m14_5_mm"
output = Path("build") / "recreate" / part.name
output.mkdir(parents=True, exist_ok=True)
cad = shutil.which("openscad")
if not cad:
    raise FileNotFoundError("OpenSCAD")
files = ['3dpr.scad']
for name in files:
    dst = output / Path(name).with_suffix(".stl")
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([cad, "-o", str(dst), str(part / name)], check=True)
    assert dst.stat().st_size > 84, dst
```

Run `python working_oomp_populate.py` to resolve shared dimensions into `parts_source/oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_face_m14_5_mm/working.yaml`. Check the `oobb_details` mapping, then run `python working_oomp.py` and `python action_make_all.py`. The project uses OOBB and OpenSCAD. Print the individual STLs in the exported orientations. Regenerate and validate the P1S plates in Bambu Studio with `python working_3mf.py --slice`. Check the file digest and slice results in `plates.yaml`. Physical print tests remain open.

**Check the result** — Compare the selected design against its reference dimensions. Record outstanding fit checks in the source definition. Use this longer nub on the 4 mm bracket face only. Secure the work and guide before drilling. Confirm fit on scrap. Print M14 opening down and locating tip up. Use the steel bush and clamp securely before drilling. Physical fit remains untested.

[Mesh and fit checks](checks.json) · [SCAD](3dpr.scad) · [Assembly](assembly.scad)
<!-- workshop:end -->

Part ID `oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_face_m14_5_mm`

[Part overview](README.md) · [Project workflow](../../README_AI.md)

Edit the [source definition](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_face_m14_5_mm/working.yaml). Preserve taxonomy, evidence and unrelated fields.

[Populated record](../../parts_source/oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_face_m14_5_mm/working.yaml) · [Generated record](working.yaml)

[bracket_source](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_half_sheet/working.yaml)

[drill_source](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_edge_m14_5_mm/working.yaml)

Preview assembled.scad with F5 from the project tree. Keep sibling parts and source_file in place. Run python action_make_all.py to rebuild the scenes.

[Product archive](https://ro.pricearchive.org/aliexpress.com/item/1005013362189122) · [Drill safety](https://www.ccohs.ca/oshanswers/safety_haz/power_tools/drills.html)

AliExpress required browser verification. The archive for item 1005013362189122 identifies an M14 x 1.5 knurled steel guide. The requested M5 denotes a 5 mm bit bore. The shaft length and head dimensions are unverified. Measure the threaded length below the shoulder before use. Allow up to 16 mm. The runout and conical transition follow that depth. Single-start right-hand metric thread with a trial radial print allowance on both major and minor radii.

Use the 3 mm tip on the 4 mm plate. Align the long cheeks with the horizontal arm before pressing down.

The catalogue bracket throat is 7.6 mm. The revised tip leaves 0.20 mm radial clearance and a 0.80 mm wall around the 5.6 mm bit passage. Verify free seating in printed bores without forcing. The full flat cylinder carries the pressing load.

The front L and the T have matching 21.2 mm wide arms. The 21.7 mm channel clears each side by 0.25 mm. Fill both cheeks back to the transverse arm, 30 mm minus half the arm width and clearance. Beyond the end step down to 18.5 mm for the board. The stop is 3.5 mm high on the 4 mm plate. Exclude both triangular rear corner braces.

Print M14 opening down with a clear bore. Allow 0.4 mm radial and axial relief at the first layers. A conical lead starts the internal thread above the bed. At the blind end a 52 degree roof measured from horizontal closes down to the bit clearance without a flat bridge. Do not add support in the threads.

Print M14 opening down and locating tip up. Use the steel bush and clamp securely before drilling. Physical fit remains untested.

Check dimensions, units and CAD options in the definition. Record measured values and assumptions separately.
<!-- oomp:readme:end -->
