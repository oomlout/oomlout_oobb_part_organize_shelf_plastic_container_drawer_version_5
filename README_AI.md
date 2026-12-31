# SystemPAK 218 and Fiesta DM183 drawer shelves

<!-- workshop:start -->
## Recreate the featured design

[Design](parts/oobb_part_organize_shelf_drawer_systempak_218_half_sheet/README.md) · [Part notes](parts/oobb_part_organize_shelf_drawer_systempak_218_half_sheet/README_AI.md) · [Edit inputs](config/part_details/oobb_part_organize_shelf_drawer_systempak_218_half_sheet/working.yaml) · [Resolved record](parts/oobb_part_organize_shelf_drawer_systempak_218_half_sheet/working.yaml) · [Populated record](parts_source/oobb_part_organize_shelf_drawer_systempak_218_half_sheet/working.yaml)

Full ID `oobb_part_organize_shelf_drawer_systempak_218_half_sheet`

Input | Value
---|---
`face_source` | `oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_face_m14_5_mm`
`drill_source` | `oobb_part_organize_shelf_drawer_systempak_218_tool_drill_guide_edge_m14_5_mm`
`runner_source` | `oobb_part_organize_shelf_drawer_systempak_218_runner_left`
`right_source` | `oobb_part_organize_shelf_drawer_systempak_218_runner_right`
`short_left_source` | `oobb_part_organize_shelf_drawer_systempak_218_runner_left_short`
`short_right_source` | `oobb_part_organize_shelf_drawer_systempak_218_runner_right_short`
`gauge_source` | `oobb_part_organize_shelf_drawer_systempak_218_tool_width_spacer`
`jig_source` | `oobb_part_organize_shelf_drawer_systempak_218_tool_height_spacer`
`sheet_fraction` | `1`
`stock.material` | `MDF`
`stock.sheet_mm` | `[1220, 2440]`
`stock.kerf_mm` | `3`
`stock.min_panel_mm` | `[500, 230]`
`stock.max_panel_mm` | `[3300, 2160, 80]`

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

**Check the result** — Compare the selected design against its reference dimensions. Record outstanding fit checks in the source definition. Use the full factory width for all uprights. Check the actual sheet width and kerf before cutting both 605 mm plates from one strip. Only 4 mm of waste remains after both cuts. Check the intact tab, neck, lip and loaded slide. Verify actual MDF, edge fastenings, bracing and wall restraint. No load rating or tested print profile.

[Mesh and fit checks](parts/oobb_part_organize_shelf_drawer_systempak_218_half_sheet/checks.json) · [Assembly](parts/oobb_part_organize_shelf_drawer_systempak_218_half_sheet/assembly.scad)

## Rebuild the documentation

Edit the matching full-ID record under `config/part_details/`. Keep evidence, units and assumptions with the source values.

Edit [working_ai.yaml](working_ai.yaml) for descriptions, links and individual design notes. The [templates](showcase/templates/) control the layout. Install the documentation dependencies with `python -m pip install -r showcase/requirements.txt`.

Each design has its own `parts/<full-id>/README_AI.md`. Run `python working_showcase.py` to refresh the workshop sections and `python working_showcase.py --check` to detect drift. Run `python working_showcase.py --render` to rebuild the [Blender scene](showcase/workshop.blend).
<!-- workshop:end -->

## Workshop scene

Open [workshop.blend](showcase/workshop.blend) to compare both cabinets at the same scale. In the Outliner, expand either cabinet collection and select a drawer control such as `Fiesta DM183  C / 06`. Decrease its Y location to pull the drawer forward. Set Y to zero to close it. The tub, lid and any fitted carrier and example label move together. Travel is unconstrained in this illustration.

After a full build, use `python working_showcase.py --render` to rebuild the scene and individual images from the installed parts. Run `python action_make_all.py` when the illustrated assembly guides also need updating.

## Fiesta DM183

Start with the [shelf](parts/oobb_part_organize_shelf_drawer_fiesta_dm183_half_sheet/README_AI.md), [carrier](parts/oobb_part_organize_shelf_drawer_fiesta_dm183_carrier/README_AI.md) and [printable tub](parts/oobb_part_organize_shelf_drawer_fiesta_dm183_tub/README_AI.md) records. Both saw schedules use the full sheet width for the uprights. Each sheet yields two cabinets of one design. Keep the two schedules separate.

The shelf uses the [local DM183 reference](source_file/fiesta_dm183/). The carrier definition controls the flared pull and label recess. The exposed rounds use Open Cascade through [working_fiesta_front.py](working_fiesta_front.py). The printed bin is an open workshop substitute. Confirm the real rim and lid clearance with one printed sample.

Make-all regenerates the shelf kit, each optional print and the [two-plate drawer](output/fiesta_dm183_drawer/working.3mf). Run `python -m pytest tests/test_fiesta.py` to check the saw settings, pull sections, tub volume and plate contents.

## Build environment

Use Python 3.12 with the project_base OOMP modules (`oomp`, `oomp_helper`, `oomp_populate_helper`, `oomlout_roboclick`), the [OOBB base](https://github.com/oomlout/oomlout_oobb_version_5) and its dependencies on PYTHONPATH. Install `python -m pip install -r requirements.txt`. Put Blender and OpenSCAD on PATH. Run all commands from the repository root.

```shell
python action_make_all.py
python working_showcase.py --check
python -m unittest discover -s tests -p test_drawer.py
```

The source records reference other full IDs. The left runner defines the common rail section and each hand defines its own centres, the width gauge owns the bay span, the height gauge owns the pitch and the cabinet owns the saw, stock, hardware and tub data. Change the source records together when adjusting a fit. The cabinet checks the cap width against the sum of bays and uprights. The shared working_layout.py recipe uses the full 1220 mm sheet width for each upright. The two height gauges index eight SystemPAK rows or fourteen Fiesta rows. The printed spacers use fractional millimetres while the saw settings are integers.

Population resolves the references, then OOMP materialises the records. The SCAD stage calls [working_drawer.py](working_drawer.py) and [working_cabinet.py](working_cabinet.py). The action stage runs [working_guide.py](working_guide.py) and [working_3mf.py](working_3mf.py). The sheet schedule covers both sets. The assembly and print kit cover one shelf. The shared panel saw scheduler and guide artwork come from the OOBB base presentation installer. Blender uses [the shared studio](https://github.com/oomlout/oomlout_oobb_version_5/tree/3d004f44e38ff9458034e9af7df8edd946a036cf/presentation/workshop) and the installed transforms under `build/drawer`. Run make-all before a standalone rerender on a fresh checkout. Use `python action_generate_readmes.py` to refresh prose and links only.

The cabinet record links the exact shelf, cosmetic adapter and packaging sources. Local copies in [hardware](source_file/hardware/) and [SystemPAK](source_file/systempak/) keep builds offline. All meshes are millimetres. The assembly uses X right, Y back and Z up. Open `assembly.scad` with F5 in the checkout. Set `draw_mm` to move the first tub.

The packaging profile is an estimate. The supplier sheet conflicts with the listing on capacity. Confirm SKU, rim, tab, closed lid, real kerf, stock and print shrinkage. Test a loaded pair over time. The digital checks do not establish retention, anchor suitability, MDF screw strength or allowable load.
