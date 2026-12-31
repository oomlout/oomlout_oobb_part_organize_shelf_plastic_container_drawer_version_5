<!-- oomp:readme:start -->
# Short right lip runner for the top outside corner · AI notes

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_runner_right_short/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_organize_shelf_drawer_systempak_218_runner_right_short/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_organize_shelf_drawer_systempak_218_runner_right_short`

Input | Value
---|---
`hand` | `right`
`runner_source` | `oobb_part_organize_shelf_drawer_systempak_218_runner_left`
`pattern_source` | `oobb_part_organize_shelf_drawer_systempak_218_runner_right`
`clearance_source` | `oobb_part_organize_shelf_drawer_systempak_218_half_sheet`
`short` | `True`

Run this geometry check at the repository root with OpenSCAD on PATH.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_organize_shelf_drawer_systempak_218_runner_right_short"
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

Run `python working_oomp_populate.py` to resolve shared dimensions into `parts_source/oobb_part_organize_shelf_drawer_systempak_218_runner_right_short/working.yaml`. Check the `oobb_details` mapping, then run `python working_oomp.py` and `python action_make_all.py`. The project uses OOBB and OpenSCAD. Print the individual STLs in the exported orientations. Regenerate and validate the P1S plates in Bambu Studio with `python working_3mf.py --slice`. Check the file digest and slice results in `plates.yaml`. Physical print tests remain open.

**Check the result** — Compare the selected design against its reference dimensions. Record outstanding fit checks in the source definition. Confirm clearance behind the rail and check for skew against the single stop on the opposite wall. Use only on the right outer upright at the highest row, flush with the front. The length is the board depth less the unmodified rear brace grip and assembly gap. Keep the normal screw centres. The full-length runner on the opposite wall stops the tub. Test for skew with a real container.

[Mesh and fit checks](checks.json) · [SCAD](3dpr.scad)
<!-- workshop:end -->

Part ID `oobb_part_organize_shelf_drawer_systempak_218_runner_right_short`

[Part overview](README.md) · [Project workflow](../../README_AI.md)

Edit the [source definition](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_runner_right_short/working.yaml). Preserve taxonomy, evidence and unrelated fields.

[Populated record](../../parts_source/oobb_part_organize_shelf_drawer_systempak_218_runner_right_short/working.yaml) · [Generated record](working.yaml)

[clearance_source](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_half_sheet/working.yaml)

[pattern_source](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_runner_right/working.yaml)

[runner_source](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_runner_left/working.yaml)

Check dimensions, units and CAD options in the definition. Record measured values and assumptions separately.
<!-- oomp:readme:end -->
