<!-- oomp:readme:start -->
# Left lip runner with under-lip stop · AI notes

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_runner_left/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_organize_shelf_drawer_systempak_218_runner_left/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_organize_shelf_drawer_systempak_218_runner_left`

Input | Value
---|---
`hand` | `left`
`hole_centres_from_front_mm` | `[30, 150]`
`runner.front_mm` | `0`
`runner.stop_face_mm` | `188.8`
`runner.stop_thickness_mm` | `6`
`runner.stop_drop_mm` | `0.75`
`runner.projection_mm` | `6.375`
`runner.height_mm` | `10`
`runner.hole_axis_mm` | `5`
`runner.screw_mm` | `3.5`
`runner.screw_length_mm` | `20`
`runner.wood_screw` | `hardware_screw_wood_pozidriv_net_coat_yellow_plated_m3_5_diameter_20_mm_length_screwtite_710fy`
`runner.screw_sha256` | `0d102e51f1582fed42a7c23556ba2b1ec14001f6609b945eaea4e2cc4d24d279`
`runner.screw_evidence` | `OOMP display mesh converted to mm, 20 mm overall with a 6.8 mm head. Illustrative seating. Check the purchased head against the countersink.`

Run this geometry check at the repository root with OpenSCAD on PATH.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_organize_shelf_drawer_systempak_218_runner_left"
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

Run `python working_oomp_populate.py` to resolve shared dimensions into `parts_source/oobb_part_organize_shelf_drawer_systempak_218_runner_left/working.yaml`. Check the `oobb_details` mapping, then run `python working_oomp.py` and `python action_make_all.py`. The project uses OOBB and OpenSCAD. Print the individual STLs in the exported orientations. Regenerate and validate the P1S plates in Bambu Studio with `python working_3mf.py --slice`. Check the file digest and slice results in `plates.yaml`. Physical print tests remain open.

**Check the result** — Compare the selected design against its reference dimensions. Record outstanding fit checks in the source definition. Test both countersinks and the under-lip contact against one real pot before printing the batch. Fit on the left as seen from the front. Check that the rear rim passes above the stop, both screw heads seat flush and the lid finishes at the back of the board.

[Mesh and fit checks](checks.json) · [SCAD](3dpr.scad)
<!-- workshop:end -->

Part ID `oobb_part_organize_shelf_drawer_systempak_218_runner_left`

[Part overview](README.md) · [Project workflow](../../README_AI.md)

Edit the [source definition](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_runner_left/working.yaml). Preserve taxonomy, evidence and unrelated fields.

[Populated record](../../parts_source/oobb_part_organize_shelf_drawer_systempak_218_runner_left/working.yaml) · [Generated record](working.yaml)

Check dimensions, units and CAD options in the definition. Record measured values and assumptions separately.
<!-- oomp:readme:end -->
