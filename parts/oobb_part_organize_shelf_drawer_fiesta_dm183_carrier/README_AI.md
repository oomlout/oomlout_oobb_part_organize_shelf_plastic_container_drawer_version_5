<!-- oomp:readme:start -->
# Fiesta DM183 optional label carrier and pull · AI notes

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_organize_shelf_drawer_fiesta_dm183_carrier/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_organize_shelf_drawer_fiesta_dm183_carrier/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_organize_shelf_drawer_fiesta_dm183_carrier`

Input | Value
---|---
`container_source` | `oobb_part_organize_shelf_drawer_fiesta_dm183_half_sheet`
`carrier.material` | `Teal PLA prototype`
`carrier.outer_mm` | `[120, 175]`
`carrier.outer_radius_mm` | `20`
`carrier.opening_mm` | `[111.2, 166.2]`
`carrier.opening_radius_mm` | `16.6`
`carrier.band_mm` | `3.6`
`carrier.face_width_mm` | `120`
`carrier.face_height_mm` | `71`
`carrier.face_thickness_mm` | `4`
`carrier.face_bottom_mm` | `10`
`carrier.label_mm` | `[76.2, 50.8]`
`carrier.label_recess_mm` | `[77.4, 52, 0.6]`
`carrier.label_start_mm` | `16.5`

Run this geometry check at the repository root with OpenSCAD on PATH.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_organize_shelf_drawer_fiesta_dm183_carrier"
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

Run `python working_oomp_populate.py` to resolve shared dimensions into `parts_source/oobb_part_organize_shelf_drawer_fiesta_dm183_carrier/working.yaml`. Check the `oobb_details` mapping, then run `python working_oomp.py` and `python action_make_all.py`. The project uses OOBB and OpenSCAD. Print the individual STLs in the exported orientations. Regenerate and validate the P1S plates in Bambu Studio with `python working_3mf.py --slice`. Check the file digest and slice results in `plates.yaml`. Physical print tests remain open.

**Check the result** — Compare the selected design against its reference dimensions. Record outstanding fit checks in the source definition. Try a real lidded pot. Centre the lid and check it clears the grip. Support the base when removing the drawer. Optional single print, sliced separately from the shelf kit. Seat the container from above. Check the collar with the lid on and off and try the handle on a supported tub before use. Not load tested.

[Mesh and fit checks](checks.json) · [SCAD](3dpr.scad) · [Assembly](assembly.scad)
<!-- workshop:end -->

Part ID `oobb_part_organize_shelf_drawer_fiesta_dm183_carrier`

[Part overview](README.md) · [Project workflow](../../README_AI.md)

Edit the [source definition](../../config/part_details/oobb_part_organize_shelf_drawer_fiesta_dm183_carrier/working.yaml). Preserve taxonomy, evidence and unrelated fields.

[Populated record](../../parts_source/oobb_part_organize_shelf_drawer_fiesta_dm183_carrier/working.yaml) · [Generated record](working.yaml)

[container_source](../../config/part_details/oobb_part_organize_shelf_drawer_fiesta_dm183_half_sheet/working.yaml)

One piece with a continuous bearing ring. Opening clears the estimated 110 x 165 mm shoulder by 0.6 mm per straight side. Rounded aperture follows the 16 mm tub corners. The 3 x 2 inch adhesive label fits landscape on a recessed flat. Allow 0.6 mm per edge. Print upside down with the top of the rim and finger pull on the bed. The handle pulls the drawer horizontally. Support the tub from below on removal.

R1.5 mm tangent rounds on the exposed fascia, pull, and finger opening. Larger plan corners run smoothly into the tapered pull. Keep the pot opening, rim seating plane, underside running surfaces and adhesive label datum square. Dimensions refer to the finished solid. The 20 mm deep finger recess opens from below. Check the first layer and rim registration on one physical print.

Grip flares from a nominal 94 mm at the top to 112 mm at finger level, before R1.5 rounds. The outer wall thickens from 5 to 9 mm over 14 mm. The finger pocket stays 20 mm deep and 92 mm across. Print with the narrow side on the bed.

Check dimensions, units and CAD options in the definition. Record measured values and assumptions separately.
<!-- oomp:readme:end -->
