<!-- oomp:readme:start -->
# Bay width spacer · AI notes

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_tool_width_spacer/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_organize_shelf_drawer_systempak_218_tool_width_spacer/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_organize_shelf_drawer_systempak_218_tool_width_spacer`

Input | Value
---|---
`gauge.span_mm` | `128.75`
`gauge.width_mm` | `32`
`gauge.thickness_mm` | `8`
`gauge.rim_mm` | `6`
`gauge.material` | `PLA or PETG`
`gauge.corner_radius_mm` | `4`
`gauge.window_radius_mm` | `6`

Run this geometry check at the repository root with OpenSCAD on PATH.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_organize_shelf_drawer_systempak_218_tool_width_spacer"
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

Run `python working_oomp_populate.py` to resolve shared dimensions into `parts_source/oobb_part_organize_shelf_drawer_systempak_218_tool_width_spacer/working.yaml`. Check the `oobb_details` mapping, then run `python working_oomp.py` and `python action_make_all.py`. The project uses OOBB and OpenSCAD. Print the individual STLs in the exported orientations. Regenerate and validate the P1S plates in Bambu Studio with `python working_3mf.py --slice`. Check the file digest and slice results in `plates.yaml`. Physical print tests remain open.

**Check the result** — Compare the selected design against its reference dimensions. Record outstanding fit checks in the source definition. Measure the finished spans after cooling. Check both cooled lengths. Place one low and one high between bare faces, on the runners above the bottom joint and below the top joint.

[Mesh and fit checks](checks.json) · [SCAD](3dpr.scad) · [Assembly](assembly.scad)
<!-- workshop:end -->

Part ID `oobb_part_organize_shelf_drawer_systempak_218_tool_width_spacer`

[Part overview](README.md) · [Project workflow](../../README_AI.md)

Edit the [source definition](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_tool_width_spacer/working.yaml). Preserve taxonomy, evidence and unrelated fields.

[Populated record](../../parts_source/oobb_part_organize_shelf_drawer_systempak_218_tool_width_spacer/working.yaml) · [Generated record](working.yaml)

Preview assembled.scad with F5 from the project tree. Keep sibling parts and source_file in place. Run python action_make_all.py to rebuild the scenes.

Check dimensions, units and CAD options in the definition. Record measured values and assumptions separately.
<!-- oomp:readme:end -->
