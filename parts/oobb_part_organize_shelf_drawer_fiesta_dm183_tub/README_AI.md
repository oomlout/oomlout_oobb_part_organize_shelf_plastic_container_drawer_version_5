<!-- oomp:readme:start -->
# Fiesta DM183 printable replacement tub · AI notes

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_organize_shelf_drawer_fiesta_dm183_tub/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_organize_shelf_drawer_fiesta_dm183_tub/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_organize_shelf_drawer_fiesta_dm183_tub`

Input | Value
---|---
`container_source` | `oobb_part_organize_shelf_drawer_fiesta_dm183_half_sheet`
`carrier_source` | `oobb_part_organize_shelf_drawer_fiesta_dm183_carrier`
`runner_source` | `oobb_part_organize_shelf_drawer_fiesta_dm183_runner_left`
`gauge_source` | `oobb_part_organize_shelf_drawer_fiesta_dm183_tool_width_spacer`
`tub.base_mm` | `[90, 145]`
`tub.shoulder_mm` | `[110, 165]`
`tub.rim_mm` | `[120, 175]`
`tub.base_radius_mm` | `14`
`tub.shoulder_radius_mm` | `16`
`tub.rim_radius_mm` | `20`
`tub.wall_mm` | `1.6`
`tub.floor_mm` | `2`
`tub.seat_mm` | `72.5`
`tub.rim_height_mm` | `4`

Run this geometry check at the repository root with OpenSCAD on PATH.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_organize_shelf_drawer_fiesta_dm183_tub"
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

Run `python working_oomp_populate.py` to resolve shared dimensions into `parts_source/oobb_part_organize_shelf_drawer_fiesta_dm183_tub/working.yaml`. Check the `oobb_details` mapping, then run `python working_oomp.py` and `python action_make_all.py`. The project uses OOBB and OpenSCAD. Print the individual STLs in the exported orientations. Regenerate and validate the P1S plates in Bambu Studio with `python working_3mf.py --slice`. Check the file digest and slice results in `plates.yaml`. Physical print tests remain open.

**Check the result** — Compare the selected design against its reference dimensions. Record outstanding fit checks in the source definition. Test the bearing surfaces and try one empty drawer before loading it. No lid fit or liquid seal has been verified. Print the open bin base down. Remove support under the flange and check that the seat is flat. Fit directly to the runners or lower it into the separate printed carrier. Support the base on removal. Intended for dry workshop parts.

[Mesh and fit checks](checks.json) · [SCAD](3dpr.scad) · [Assembly](assembly.scad)
<!-- workshop:end -->

Part ID `oobb_part_organize_shelf_drawer_fiesta_dm183_tub`

[Part overview](README.md) · [Project workflow](../../README_AI.md)

Edit the [source definition](../../config/part_details/oobb_part_organize_shelf_drawer_fiesta_dm183_tub/working.yaml). Preserve taxonomy, evidence and unrelated fields.

[Populated record](../../parts_source/oobb_part_organize_shelf_drawer_fiesta_dm183_tub/working.yaml) · [Generated record](working.yaml)

[carrier_source](../../config/part_details/oobb_part_organize_shelf_drawer_fiesta_dm183_carrier/working.yaml)

[container_source](../../config/part_details/oobb_part_organize_shelf_drawer_fiesta_dm183_half_sheet/working.yaml)

[gauge_source](../../config/part_details/oobb_part_organize_shelf_drawer_fiesta_dm183_tool_width_spacer/working.yaml)

[runner_source](../../config/part_details/oobb_part_organize_shelf_drawer_fiesta_dm183_runner_left/working.yaml)

Original open workshop bin derived from the OOMP DM183 envelope. The thicker printable wall replaces the estimated 0.65 mm polypropylene wall. The nominal shoulder, lip datum and taper clear the carrier. A round exposed rim and a square underside preserve the bearing ledge. Base down with removable support from the bed under the ledge. No snap lid, liquid seal, food or microwave suitability assumed.

Check dimensions, units and CAD options in the definition. Record measured values and assumptions separately.
<!-- oomp:readme:end -->
