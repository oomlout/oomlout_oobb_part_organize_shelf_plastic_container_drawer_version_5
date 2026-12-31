<!-- oomp:readme:start -->
# Open corner clamp with two captive M6 drives · AI notes

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_tool_corner_clamp_m6/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_organize_shelf_drawer_systempak_218_tool_corner_clamp_m6/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_organize_shelf_drawer_systempak_218_tool_corner_clamp_m6`

Input | Value
---|---
`bracket_source` | `oobb_part_organize_shelf_drawer_systempak_218_half_sheet`
`tool.kind` | `screw`
`tool.source` | `https://github.com/oomlout/oomlout_oobb_holder_clamp_version_5/tree/main/parts/oobb_part_clamp_fancy_version_1`
`tool.wheel_sha256` | `9177abcc9d75765e793af099fd5ffa72d87f34d50e80ada8c7701ab1619a748a`
`tool.cap_sha256` | `1eb0573da6b76f84063509190068db4dd8e1eff401120d7732623d89993a779e`
`tool.material` | `PLA, six walls. Bench prototype only. Check creep and layer adhesion before use.`
`tool.walls` | `6`
`tool.pitch_mm` | `15`
`tool.axis_mm` | `120`
`tool.beam_mm` | `29`
`tool.web_mm` | `16`
`tool.wall_depth_mm` | `52`
`tool.jaw_axis_mm` | `38`
`tool.bridge_gap_mm` | `6`

Run this geometry check at the repository root with OpenSCAD on PATH.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_organize_shelf_drawer_systempak_218_tool_corner_clamp_m6"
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

Run `python working_oomp_populate.py` to resolve shared dimensions into `parts_source/oobb_part_organize_shelf_drawer_systempak_218_tool_corner_clamp_m6/working.yaml`. Check the `oobb_details` mapping, then run `python working_oomp.py` and `python action_make_all.py`. The project uses OOBB and OpenSCAD. Print the individual STLs in the exported orientations. Regenerate and validate the P1S plates in Bambu Studio with `python working_3mf.py --slice`. Check the file digest and slice results in `plates.yaml`. Physical print tests remain open.

**Check the result** — Compare the selected design against its reference dimensions. Record outstanding fit checks in the source definition. Test the captive nuts and free rotation of both shoes. Use light hand pressure only. Load capacity is unverified. Use for temporary positioning on 18 mm stock only. Check both screw tips clear the shoe floors and test the locked nuts and keeper travel on scrap. No load rating. Do not rely on printed clamps to support the cabinet.

[Mesh and fit checks](checks.json) · [SCAD](3dpr.scad) · [Assembly](assembly.scad)
<!-- workshop:end -->

Part ID `oobb_part_organize_shelf_drawer_systempak_218_tool_corner_clamp_m6`

[Part overview](README.md) · [Project workflow](../../README_AI.md)

Edit the [source definition](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_tool_corner_clamp_m6/working.yaml). Preserve taxonomy, evidence and unrelated fields.

[Populated record](../../parts_source/oobb_part_organize_shelf_drawer_systempak_218_tool_corner_clamp_m6/working.yaml) · [Generated record](working.yaml)

[bracket_source](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_half_sheet/working.yaml)

Preview assembled.scad with F5 from the project tree. Keep sibling parts and source_file in place. Run python action_make_all.py to rebuild the scenes.

Use the original knurled wheel and cap from part_4 and part_5. The two locked 5.2 mm nuts rotate in a captive round chamber as in that clamp. Here the chamber travels with a flat shoe. A separate fixed nut in each tower feeds the bolt. Use a fully threaded hex bolt.

Use for temporary positioning on 18 mm stock only. Check both screw tips clear the shoe floors and test the locked nuts and keeper travel on scrap. No load rating. Do not rely on printed clamps to support the cabinet.

OOBB basic 2 by 3 plate 3dpr.scad. Two M6 rows at 15 mm pitch with M3 midway on the 7.5 mm grid. Continue on the fixed jaws and rotate with the bridge. Leave the sliding nut towers solid around the M6 screw and slot.

46 mm outside reach less 21 mm tower, 17.5 mm shoe and 4.5 mm keeper gives 3 mm opening per jaw beyond the 18 mm board. The keeper meets the tower at full opening. Allow up to 1.2 mm screw take-up as the captive nuts transfer from the shoe to the keeper.

https://github.com/oomlout/oomlout_oobb_holder_clamp_version_5/tree/main/parts/oobb_part_clamp_fancy_version_1

https://github.com/oomlout/oomp_hardware_bolt_version_5

https://github.com/oomlout/oomp_hardware_screw_version_5

Local OOMP hardware bolt and screw version 5 model_display.glb files converted from metres Y-up to mm Z-up. OOMP nut meshes measure 5.2 and 2.4 mm thick. Check the actual jam pair.

Move both drives from 111 to 120 mm to clear the 35 mm radius two-sided guide at the outer rear screw on each arm. The larger corner guide also clears the inner screw. Use before fitting dividers.

Check dimensions, units and CAD options in the definition. Record measured values and assumptions separately.
<!-- oomp:readme:end -->
