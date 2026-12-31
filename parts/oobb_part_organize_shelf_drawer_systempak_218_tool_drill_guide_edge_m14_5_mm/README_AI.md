<!-- oomp:readme:start -->
# Broad-face corner guide for the bracket edge tabs · AI notes

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_edge_m14_5_mm/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_edge_m14_5_mm/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_edge_m14_5_mm`

Input | Value
---|---
`bracket_source` | `oobb_part_organize_shelf_drawer_systempak_218_half_sheet`
`drill.material` | `PLA, 0.4 mm nozzle, print with thread opening down and nub up`
`drill.boss_mm` | `92`
`drill.edge_chamfer_mm` | `1.5`
`drill.bearing_mm` | `16`
`drill.minimum_contact_mm2` | `95`
`drill.pad_radius_mm` | `0.6`
`drill.shoulder_height_mm` | `27`
`drill.knurl_count` | `64`
`drill.knurl_rows` | `5`
`drill.knurl_depth_mm` | `0.85`
`drill.nub_mm` | `7.2`
`drill.nub_length_mm` | `1.25`
`drill.bit_clearance_mm` | `5.6`

Run this geometry check at the repository root with OpenSCAD on PATH.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_edge_m14_5_mm"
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

Run `python working_oomp_populate.py` to resolve shared dimensions into `parts_source/oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_edge_m14_5_mm/working.yaml`. Check the `oobb_details` mapping, then run `python working_oomp.py` and `python action_make_all.py`. The project uses OOBB and OpenSCAD. Print the individual STLs in the exported orientations. Regenerate and validate the P1S plates in Bambu Studio with `python working_3mf.py --slice`. Check the file digest and slice results in `plates.yaml`. Physical print tests remain open.

**Check the result** — Compare the selected design against its reference dimensions. Record outstanding fit checks in the source definition. Press down on the round body to seat the guide. Clamp the work and guide securely. Test fit, pilot depth and bit clearance on scrap first. Keep hands away from the rotating bit. Turn over after printing. Press the disc flat, then clamp the guide and work securely before drilling. Keep hands clear of the bit. Use the metal bushing every time. Remove the guide before installing the screws. No physical fit test yet.

[Mesh and fit checks](checks.json) · [SCAD](3dpr.scad) · [Assembly](assembly.scad)
<!-- workshop:end -->

Part ID `oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_edge_m14_5_mm`

[Part overview](README.md) · [Project workflow](../../README_AI.md)

Edit the [source definition](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_edge_m14_5_mm/working.yaml). Preserve taxonomy, evidence and unrelated fields.

[Populated record](../../parts_source/oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_edge_m14_5_mm/working.yaml) · [Generated record](working.yaml)

[bracket_source](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_half_sheet/working.yaml)

Preview assembled.scad with F5 from the project tree. Keep sibling parts and source_file in place. Run python action_make_all.py to rebuild the scenes.

[Product archive](https://ro.pricearchive.org/aliexpress.com/item/1005013362189122) · [Drill safety](https://www.ccohs.ca/oshanswers/safety_haz/power_tools/drills.html)

AliExpress required browser verification. The archive for item 1005013362189122 identifies an M14 x 1.5 knurled steel guide. The requested M5 denotes a 5 mm bit bore. The shaft length and head dimensions are unverified. Measure the threaded length below the shoulder before use. Allow up to 16 mm. The runout and conical transition follow that depth. Single-start right-hand metric thread with a trial radial print allowance on both major and minor radii.

The straight tip projects 1.25 mm. Seat the disc flat over a front L or T tab. Check that both stops register without rocking.

The catalogue bracket throat is 7.6 mm. The revised tip leaves 0.20 mm radial clearance and a 0.80 mm wall around the 5.6 mm bit passage. Verify free seating in printed bores without forcing. The full flat cylinder carries the pressing load.

The bracket mouth measures 10 mm. Check the central 16 mm diameter of the continuous flat disc for contact outside the countersink. No separate printed insert.

Print M14 opening down with a clear bore. Allow 0.4 mm radial and axial relief at the first layers. A conical lead starts the internal thread above the bed. At the blind end a 52 degree roof measured from horizontal closes down to the bit clearance without a flat bridge. Do not add support in the threads.

Turn over after printing. Press the disc flat, then clamp the guide and work securely before drilling. Keep hands clear of the bit. Use the metal bushing every time. Remove the guide before installing the screws. No physical fit test yet.

The front L bore is 30 mm from the end plus 4 mm of plate. Both T tabs measure 81.2 mm across in the catalogue mesh. A 92 mm grip leaves a 44.5 mm flat radius after the bevel. At 45 degrees the pad returns around both exposed ends while clearing both front L hands and MDF. Allow 0.25 mm per side and verify on printed parts.

Check dimensions, units and CAD options in the definition. Record measured values and assumptions separately.
<!-- oomp:readme:end -->
