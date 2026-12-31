"""Published DM183 shelf, the optional printed drawer and the flared finger pull."""
import json
from pathlib import Path

import fitz
import numpy as np
import trimesh
import yaml

ROOT = Path(__file__).resolve().parents[1]
FAMILY = "oobb_part_organize_shelf_drawer_fiesta_dm183_"
SHELF = ROOT/"parts"/(FAMILY+"half_sheet")
CARRIER = ROOT/"parts"/(FAMILY+"carrier")
TUB = ROOT/"parts"/(FAMILY+"tub")


def test_stock_and_spacing():
    data = yaml.safe_load((SHELF/"working.yaml").read_bytes())["oobb_details"]
    p = data["layout"]
    assert (p["bays"],p["rows"],p["capacity"]) == (4,14,56)
    assert [step["setting_mm"] for step in p["saw"]] == [195]*12+[586]*4
    for step in p["saw"]:
        assert step["setting_mm"]+3+step["remainder_mm"] == step["divide_mm"]
    assert 12*(p["depth_mm"]+3)+p["strip_waste_mm"] == data["stock"]["sheet_mm"][1]
    assert 2*(p["width_mm"]+3)+p["plate_waste_mm"] == p["upright_mm"] == 1220
    assert (p["width_mm"],p["height_mm"],p["strip_waste_mm"],p["plate_waste_mm"])==(586,1256,64,42)
    assert [step["station"] for step in p["saw"]]==["B&Q"]*11+["Workshop"]*5
    assert np.all(np.diff(p["centres_mm"])-18 == 124)
    assert p["bearing_mm"] == [round(i*85.9,1) for i in range(1,15)]
    checks = json.loads((SHELF/"checks.json").read_bytes())
    assert (checks["rails"],checks["runner_screws"],checks["checked_confirmat_screws"]) == (112,224,60)
    with fitz.open(SHELF/"assembly_instructions.pdf") as doc:
        assert len(doc)==16 and "586" in doc[3].get_text()


def test_pull_widens_from_bed_to_finger_land():
    mesh = trimesh.load_mesh(CARRIER/"3dpr.stl")
    assert mesh.is_volume and mesh.body_count==1
    # In print orientation the top of the rim is on the bed, with the pull at +Y.
    for z in (2,7,12):
        section = trimesh.intersections.mesh_plane(mesh,[0,0,1],[0,0,z]).reshape(-1,3)
        finger = section[section[:,1]>101]
        assert abs(np.ptp(finger[:,0])-(94+18*z/14))<0.2
        assert abs(finger[:,1].max()-(120.5+4*z/14))<0.1
    checks = json.loads((CARRIER/"checks.json").read_bytes())
    assert checks["label_mm"]==[76.2,50.8]
    assert min(checks["clearance_mm"].values())>0
    assert checks["slide_checked_mm"][-1]>=175


def test_printed_tub_and_carrier():
    tub = trimesh.load_mesh(TUB/"3dpr.stl")
    assert tub.is_volume and tub.body_count==1
    np.testing.assert_allclose(tub.extents,[120,175,76.5],atol=0.01)
    checks = json.loads((TUB/"checks.json").read_bytes())
    assert checks["open_capacity_ml"]>=1000
    np.testing.assert_allclose(checks["carrier_clearance_mm"],[0.6,0.6])
    assert set(checks["centre_from_front_mm"])=={"bare","carrier"}


def test_shelf_bill_rebuilds_from_resolved_parts(monkeypatch,tmp_path):
    import working_guide as guide
    sample = SHELF.parent/(FAMILY+"tool_lip_test")
    parts = [(f,yaml.safe_load((f/"working.yaml").read_bytes())["oobb_details"]) for f in (SHELF,sample)]
    save = guide.write_csv
    monkeypatch.setattr(guide,"write_csv",lambda path,rows: save(tmp_path/path.name,rows))
    guide.cabinet_bills(parts=parts)
    assert (tmp_path/"bom.csv").read_text()==(SHELF/"bom.csv").read_text()


def test_extras_stay_separate():
    def plates(folder):
        return yaml.safe_load((folder/"plates.yaml").read_bytes())["files"][0]["plates"]
    shelf = plates(SHELF)
    assert len(shelf)==9 and sum(len(row["objects"]) for row in shelf)==259
    sources = {Path(file).parent.name for row in shelf for file in row["source_stls"]}
    assert sources.isdisjoint({CARRIER.name,TUB.name})
    pair = plates(ROOT/"output"/"fiesta_dm183_drawer")
    assert [row["part_id"] for row in pair]==[TUB.name,CARRIER.name]
    for folder in (CARRIER,TUB):
        assert len(plates(folder))==1
        assert (folder/"assembly_instructions.html").exists()
