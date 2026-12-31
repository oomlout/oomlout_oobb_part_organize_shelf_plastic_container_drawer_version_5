# SystemPAK 218 drawer shelf

<!-- workshop:start -->
## Recreate the featured design

[Design](parts/oobb_part_organize_shelf_drawer_systempak_218_half_sheet/README.md) · [Part notes](parts/oobb_part_organize_shelf_drawer_systempak_218_half_sheet/README_AI.md) · [Edit inputs](config/part_details/oobb_part_organize_shelf_drawer_systempak_218_half_sheet/working.yaml) · [Resolved record](parts/oobb_part_organize_shelf_drawer_systempak_218_half_sheet/working.yaml) · [Populated record](parts_source/oobb_part_organize_shelf_drawer_systempak_218_half_sheet/working.yaml)

Full ID `oobb_part_organize_shelf_drawer_systempak_218_half_sheet`

Input | Value
---|---
`runner_source` | `oobb_part_organize_shelf_drawer_systempak_218_runner_left`
`right_source` | `oobb_part_organize_shelf_drawer_systempak_218_runner_right`
`short_left_source` | `oobb_part_organize_shelf_drawer_systempak_218_runner_left_short`
`short_right_source` | `oobb_part_organize_shelf_drawer_systempak_218_runner_right_short`
`gauge_source` | `oobb_part_organize_shelf_drawer_systempak_218_width_spacer`
`jig_source` | `oobb_part_organize_shelf_drawer_systempak_218_height_spacer`
`sheet_fraction` | `1`
`stock.material` | `MDF`
`stock.sheet_mm` | `[1220, 2440]`
`stock.kerf_mm` | `3`
`stock.min_panel_mm` | `[500, 230]`
`stock.max_panel_mm` | `[3300, 2160, 80]`
`stock.approved_strip_mm` | `195`
`stock.source` | `https://www.diy.com/services/timber-cutting`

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

**Check the result** — Compare the selected design against its reference dimensions. Record outstanding fit checks in the source definition. The saw order covers two sets. Use four finished ends for two tops and two bottoms. Divide the wide K01 offcut into four equal pieces. Keep K02 as a spare. Check the intact tab, neck, lip and loaded slide. Verify actual MDF, edge fastenings, bracing and wall restraint. No load rating or tested print profile.

[Mesh and fit checks](parts/oobb_part_organize_shelf_drawer_systempak_218_half_sheet/checks.json) · [Assembly](parts/oobb_part_organize_shelf_drawer_systempak_218_half_sheet/assembly.scad)

## Rebuild the documentation

Edit the matching full-ID record under `config/part_details/`. Keep evidence, units and assumptions with the source values.

Edit [working_ai.yaml](working_ai.yaml) for descriptions, links and individual design notes. The [templates](showcase/templates/) control the layout. Install the documentation dependencies with `python -m pip install -r showcase/requirements.txt`.

Each design has its own `parts/<full-id>/README_AI.md`. Run `python working_showcase.py` to refresh the workshop sections and `python working_showcase.py --check` to detect drift. Run `python working_showcase.py --render` to rebuild the [Blender scene](showcase/workshop.blend).
<!-- workshop:end -->

## Build environment

Use Python 3.12 with the project_base OOMP modules (`oomp`, `oomp_helper`, `oomp_populate_helper`, `oomlout_roboclick`), the [OOBB base](https://github.com/oomlout/oomlout_oobb_version_5) and its dependencies on PYTHONPATH. Install `python -m pip install -r requirements.txt`. Put Blender and OpenSCAD on PATH. Run all commands from the repository root.

```shell
python action_make_all.py
python working_showcase.py --check
python -m unittest discover -s tests -p test_drawer.py
```

The source records reference other full IDs. The left runner defines the common rail section and each hand defines its own centres, the width gauge owns the bay span, the height gauge owns the pitch and the cabinet owns the saw, stock, hardware and tub data. Change the source records together when adjusting a fit. The cabinet checks the cap width against the sum of bays and uprights. Nominal submillimetre printed dimensions are independent of integer saw dimensions.

Population resolves the references, then OOMP materialises the records. The SCAD stage calls [working_drawer.py](working_drawer.py) and [working_cabinet.py](working_cabinet.py). The action stage runs [working_guide.py](working_guide.py) and [working_3mf.py](working_3mf.py). The sheet schedule covers both sets. The assembly and print kit cover one shelf. The shared panel saw scheduler and guide artwork come from the OOBB base presentation installer. Blender uses [the shared studio](https://github.com/oomlout/oomlout_oobb_version_5/tree/3d004f44e38ff9458034e9af7df8edd946a036cf/presentation/workshop) and the installed transforms under `build/drawer`. Run make-all before a standalone rerender on a fresh checkout. Use `python action_generate_readmes.py` to refresh prose and links only.

The cabinet record links the exact shelf, cosmetic adapter and packaging sources. Local copies in [hardware](source_file/hardware/) and [SystemPAK](source_file/systempak/) keep builds offline. All meshes are millimetres. The assembly uses X right, Y back and Z up. Open `assembly.scad` with F5 in the checkout. Set `draw_mm` to move the first tub.

The packaging profile is an estimate. The supplier sheet conflicts with the listing on capacity. Confirm SKU, rim, tab, closed lid, real kerf, stock and print shrinkage. Test a loaded pair over time. The digital checks do not establish retention, anchor suitability, MDF screw strength or allowable load.
