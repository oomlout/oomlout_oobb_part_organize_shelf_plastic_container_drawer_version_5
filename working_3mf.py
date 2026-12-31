"""Publish the complete shelf kit, with individually selectable P1S objects."""
import argparse
from collections import Counter
import csv
from pathlib import Path
import sys
from zipfile import ZipFile
import trimesh
import yaml

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/"components/print_profiles"))
from print_projects import publish_print_projects, slice_print_projects
from project_summary import SummaryPlate, PLATES_PER_FILE


def project(**kwargs):
    folder = kwargs.get("folder", ROOT)
    data = kwargs.get("data", {})
    config = data["printing"]
    width, height = config["usable_mm"]
    gap = config["gap_mm"]
    with (folder/"bom.csv").open(encoding="utf8") as stream:
        rows = {row["item"]:row for row in csv.DictReader(stream)
                if row["file"] and int(row["quantity"]) and
                (row["note"]!="Trial only" or config["include_fit_samples"])}
    expected = Counter({key:int(row["quantity"]) for key,row in rows.items()})
    counts = Counter()
    plates = []

    def plate(name, group, jobs, note):
        rail = group=="rails"
        area = config["rail_zone_mm"] if rail else (width,height)
        x = y = high = sample_x = 0
        pieces, files = [], set()
        for role, quantity in jobs:
            path = (folder/rows[role]["file"]).resolve()
            files.add(path.relative_to(ROOT).as_posix())
            mesh = trimesh.load_mesh(path)
            if not mesh.is_volume or mesh.body_count != 1:
                raise ValueError(f"Invalid physical component {role}")
            w,h,_ = mesh.extents
            for _ in range(quantity):
                if rail:
                    # Keep left and right rows in distinct banks.
                    copy = mesh.copy()
                    if role.endswith("rail"):
                        y = len(pieces)*(h+gap)
                        sample_x = max(sample_x,w+gap)
                    else:
                        copy.apply_transform([[0,-1,0,0],[1,0,0,0],[0,0,1,0],[0,0,0,1]])
                        y = counts[role]*(w+gap)
                    x = 0 if role.endswith("rail") else sample_x
                    if x+copy.extents[0]>area[0] or y+copy.extents[1]>area[1]:
                        raise ValueError("Rail tray exceeds assigned region")
                    counts[role]+=1
                    copy.apply_translation([x,y,0]-copy.bounds[0])
                    pieces.append((f"{role} {counts[role]:02}",copy))
                    continue
                if x+w>width:
                    x,y,high = 0,y+high+gap,0
                if w>width or y+h>height:
                    raise ValueError(f"Check packing on {name} at {role} ({y+h:g} mm)")
                counts[role] += 1
                copy = mesh.copy().apply_translation([x,y,0]-mesh.bounds[0])
                pieces.append((f"{role} {counts[role]:02}",copy))
                x += w+gap
                high = max(high,h)
        plates.append(SummaryPlate(part_id=folder.name,name=name,pieces=pieces,
                      source_stls=sorted(files),notes=note,keep_layout=True,
                      filaments=[config["slots"][group]]*len(pieces)))

    plate("Setting gauges","gauges",[(key,expected[key]) for key in ("Height gauge","Width gauge")],
          "Print flat with the front fence up. Check straightness and both cooled widths.")
    pairs = config["pairs_per_plate"]
    total = expected["Left rail"]+expected["Short left rail"]
    for start in range(0,total,pairs):
        n = min(pairs,total-start)
        last = start+n==total
        jobs = [("Left rail",n-int(last)),("Right rail",n-int(last))]
        if last:
            jobs.extend((("Short left rail",1),("Short right rail",1)))
        if start==0 and config["include_fit_samples"]:
            jobs.append(("Lip test sample",expected["Lip test sample"]))
        note = "One short runner on each top outside wall. Keep a stopped rail opposite." if last else "Fit the closer front hole on the left of each bay."
        plate(f"Rail pairs {start+1:02}-{start+n:02}","rails",jobs,
              "Test the two short samples first." if start==0 and len(jobs)>1 else note)
    hw = data["hardware"]
    family = hw["fastener"]
    def key(role):
        return family+" "+hw["bracket_names"].get(role,role)
    per_face = expected[key("tee")]//2
    jobs = [(key("corner"),2),(key("corner_mirror"),2),(key("tee"),per_face)]
    plate(family+" deep front corners and tees","brackets",jobs,"Deep corners and slotted divider tees for the front.")
    plate(family+" flat rear braces","brackets",[(key("brace"),2),(key("brace_mirror"),2)],
          "Unmodified flat triangular braces. Two of each hand.")
    plate(family+" rear slotted tees","brackets",[(key("tee"),per_face)],"Rear divider joints.")
    plate(family+" adapters and caps","cosmetics",[(key(role),expected[key(role)]) for role in ("cap","adapter")],
          f"One flat {family} adapter and matching cap per fixing.")
    if counts != expected or len(plates)>PLATES_PER_FILE:
        raise ValueError("The complete printed BOM must fit one editable file")
    return plates


def main(**kwargs):
    selected = kwargs.get("filter","")
    slice_profiles = kwargs.get("slice_profiles",False)
    from working_drawer import records
    plates = []
    for folder, data in records():
        if data["oobb_type"]=="drawer_cabinet" and selected in folder.name:
            template = ROOT/data["printing"]["template"]
            plates.extend(project(folder=folder,data=data))
    if not plates:
        raise ValueError("Select a shelf ID")
    indexes = publish_print_projects(plates=plates,repo_root=ROOT,template=template,
                  title="SystemPAK 218 drawer shelf",full_catalogue=not selected)
    for index in indexes:
        if index.parent.parent.name!="parts":
            continue
        volume, = yaml.safe_load(index.read_bytes())["files"]
        with ZipFile(index.parent/volume["file"]) as archive:
            for item in volume["plates"]:
                n = item["plate"]
                (index.parent/f"print_plate_{n:02}.png").write_bytes(archive.read(f"Metadata/plate_{n}.png"))
        print(index.parent.name,len(volume["plates"]),"plates",sum(p["printed_pieces"] for p in volume["plates"]),"objects")
    if slice_profiles:
        slice_print_projects(indexes)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--slice",dest="slice_profiles",action="store_true")
    parser.add_argument("--filter",default="")
    main(**vars(parser.parse_args()))

