<!-- oomp:readme:start -->
# Slide-on corner jaws for IRWIN Quick-Grip 300 mm Medium-Duty · AI notes

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_tool_corner_clamp_irwin_medium_duty/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_organize_shelf_drawer_systempak_218_tool_corner_clamp_irwin_medium_duty/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_organize_shelf_drawer_systempak_218_tool_corner_clamp_irwin_medium_duty`

Input | Value
---|---
`bracket_source` | `oobb_part_organize_shelf_drawer_systempak_218_half_sheet`
`tool.kind` | `quick`
`tool.source` | `https://www.irwin.de/uploads/eu/products/brochure/24_workholding.pdf`
`tool.pad_reference` | `https://cults3d.com/en/3d-model/tool/pad-for-medium-size-clamps-for-irwin-quick-grip-and-for-dewalt`
`tool.model` | `IRWIN Quick-Grip 300 mm / 12 inch Medium-Duty`
`tool.throat_mm` | `81`
`tool.material` | `PLA, six walls. No load rating. Hand snug on scrap only.`
`tool.walls` | `6`
`tool.slot_width_mm` | `30`
`tool.slot_depth_mm` | `11.5`
`tool.neck_opening_mm` | `25`
`tool.cheek_mm` | `4`
`tool.stop_mm` | `3`
`tool.jaw_end_mm` | `69`

Run this geometry check at the repository root with OpenSCAD on PATH.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_organize_shelf_drawer_systempak_218_tool_corner_clamp_irwin_medium_duty"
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

Run `python working_oomp_populate.py` to resolve shared dimensions into `parts_source/oobb_part_organize_shelf_drawer_systempak_218_tool_corner_clamp_irwin_medium_duty/working.yaml`. Check the `oobb_details` mapping, then run `python working_oomp.py` and `python action_make_all.py`. The project uses OOBB and OpenSCAD. Print the individual STLs in the exported orientations. Regenerate and validate the P1S plates in Bambu Studio with `python working_3mf.py --slice`. Check the file digest and slice results in `plates.yaml`. Physical print tests remain open.

**Check the result** — Compare the selected design against its reference dimensions. Record outstanding fit checks in the source definition. Print the plate 1 coupon first. Check retention on both pads and clearance for each jaw neck before printing plate 2. The clamp, jaw neck and stock rubber pads have not been measured. Confirm bar clearance and pad retention before use. Release and reposition if the bar obstructs the drill. Never apply the full rated force of the clamp to these printed jaws.

[Mesh and fit checks](checks.json) · [SCAD](3dpr.scad) · [Assembly](assembly.scad)
<!-- workshop:end -->

Part ID `oobb_part_organize_shelf_drawer_systempak_218_tool_corner_clamp_irwin_medium_duty`

[Part overview](README.md) · [Project workflow](../../README_AI.md)

Edit the [source definition](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_tool_corner_clamp_irwin_medium_duty/working.yaml). Preserve taxonomy, evidence and unrelated fields.

[Populated record](../../parts_source/oobb_part_organize_shelf_drawer_systempak_218_tool_corner_clamp_irwin_medium_duty/working.yaml) · [Generated record](working.yaml)

[bracket_source](../../config/part_details/oobb_part_organize_shelf_drawer_systempak_218_half_sheet/working.yaml)

Preview assembled.scad with F5 from the project tree. Keep sibling parts and source_file in place. Run python action_make_all.py to rebuild the scenes.

IRWIN specifies 81 mm throat. A third-party medium replacement pad lists a 27.46 x 42.486 x 9.801 mm envelope. This does not verify the actual pad, neck or shape. Trial slide dimensions include clearance. Test the small coupon before printing jaws. Keep stock pads installed.

The clamp, jaw neck and stock rubber pads have not been measured. Confirm bar clearance and pad retention before use. Release and reposition if the bar obstructs the drill. Never apply the full rated force of the clamp to these printed jaws.

https://www.irwin.de/uploads/eu/products/brochure/24_workholding.pdf

https://cults3d.com/en/3d-model/tool/pad-for-medium-size-clamps-for-irwin-quick-grip-and-for-dewalt

Check dimensions, units and CAD options in the definition. Record measured values and assumptions separately.
<!-- oomp:readme:end -->
