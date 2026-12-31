"""Publish the complete shelf kit, with individually selectable P1S objects."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import sys
from zipfile import ZipFile
import trimesh
import yaml

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/"components/print_profiles"))
from print_projects import publish_print_projects, slice_print_projects, file_hashes
from project_summary import SummaryPlate, PLATES_PER_FILE, publish_summary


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

    def plate(name, group, jobs, note, *, layout=None, limit=width):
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
            if group=="gauges" and role in ("Height gauge","Width gauge"):
                mesh.apply_transform([[0,-1,0,0],[1,0,0,0],[0,0,1,0],[0,0,0,1]])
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
                if layout:
                    x,y = layout[role][counts[role]]
                elif x+w>limit:
                    x,y,high = 0,y+high+gap,0
                if x+w>limit or y+h>height:
                    raise ValueError(f"Check packing on {name} at {role} ({y+h:g} mm)")
                counts[role] += 1
                copy = mesh.copy().apply_translation([x,y,0]-mesh.bounds[0])
                pieces.append((f"{role} {counts[role]:02}",copy))
                x += w+gap
                high = max(high,h)
        plates.append(SummaryPlate(part_id=folder.name,name=name,pieces=pieces,
                      source_stls=sorted(files),notes=note,keep_layout=True,
                      filaments=[config["slots"][group]]*len(pieces)))

    # Both one-piece guides print on their threaded faces.
    diameter = data["drill"]["boss_mm"]
    gauges = {"Height gauge":[(0,0)],"Width gauge":[(27,28),(90,28)],
              "Corner guide":[(width-diameter,0)],"MDF edge guide":[(153,diameter+gap)]}
    plate("Setting gauges and drill guides","gauges",[(k,expected[k]) for k in gauges],
          "M14 openings down. Locating tips and built-in stops up.",layout=gauges)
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


def tool_project(**kwargs):
    folder,data = kwargs["folder"],kwargs["data"]
    template = ROOT/data["printing"]["template"]
    plates = []
    def add(name,positions,slot):
        pieces,files = [],[]
        for stem,locations in positions.items():
            path = folder/(stem+".stl")
            files.append(path.relative_to(ROOT).as_posix())
            for i,(x,y) in enumerate(locations):
                m = trimesh.load_mesh(path)
                m.apply_translation([x,y,0]-m.bounds[0])
                label = name if stem=="3dpr" else stem.replace("_"," ")
                pieces.append((f"{label} {i+1}",m))
        plates.append(SummaryPlate(part_id=folder.name,name=name,pieces=pieces,source_stls=files,
            notes=data["build_note"],filaments=[slot]*len(pieces),keep_layout=True))
    if data["oobb_type"]=="drawer_drill_guide":
        positions = {"3dpr":[(0,0)]}
        add(guide_label(data=data),positions,data["printing"]["slots"]["gauges"])
    else:
        tool = data["tool"]
        if tool["kind"]=="quick":
            add("Test pad slot",{"coupon":[(0,0)]},2)
            add("Corner jaws",{"3dpr":[(0,0)],"inside":[(55,0)]},2)
        else:
            positions = {"3dpr":[(0,0)]}
            for i,key in enumerate(("wheel","cap","keeper","shoe")):
                positions[key]=[(186,40*i),(26+40*i,186)]
            add("Corner frame",positions,2)
        profile = ROOT/"build/drawer"/(folder.name+".3mf")
        with ZipFile(template) as z, ZipFile(profile,"w") as out:
            key = "Metadata/project_settings.config"
            settings = json.loads(z.read(key))
            settings["wall_loops"] = str(tool["walls"])
            out.writestr(key,json.dumps(settings))
        template = profile
    tool_summary(folder=folder,template=template,plates=plates,title=data["title"])


def guide_label(**kwargs):
    data = kwargs.get("data",{})
    drill = data["drill"]
    # The original IDs describe the plastic bracket surface, not the MDF.
    location = "Corner guide" if drill["mode"]=="edge" else "MDF edge guide"
    return f'{location} {drill["boss_mm"]} mm'


def drill_pair(**kwargs):
    guides = kwargs["guides"]
    folder = kwargs.get("folder",ROOT/"output/drill_guides")
    files,pieces,slots = [],[],[]
    for f,data in guides:
        path = f/"3dpr.stl"
        files.append(path.relative_to(ROOT).as_posix())
        pieces.append((guide_label(data=data),trimesh.load_mesh(path)))
        slots.append(data["printing"]["slots"]["gauges"])
    plate = SummaryPlate(part_id="+".join(f.name for f,d in guides),name="Face and edge drill guides",
                         pieces=pieces,source_stls=files,filaments=slots,
                         notes="Print the two cylinders M14 openings down. Fit a steel bushing after printing.")
    tool_summary(folder=folder,plates=[plate],template=ROOT/guides[0][1]["printing"]["template"],
                 title="SystemPAK 218 drill guides")
    return folder/"plates.yaml"


def tool_summary(**kwargs):
    folder = kwargs["folder"]
    plates = kwargs["plates"]
    template = kwargs["template"]
    title = kwargs["title"]
    index = folder/"plates.yaml"
    previous = yaml.safe_load(index.read_bytes()) if index.exists() else {}
    publish_summary(plates=plates,template=template,folder=folder,repo_root=ROOT,
                    title=title,include_listing=False)
    current = yaml.safe_load(index.read_bytes())
    if previous.get("slice_validation") and file_hashes(previous)==file_hashes(current):
        current["slice_validation"] = previous["slice_validation"]
        index.write_text(yaml.safe_dump(current,sort_keys=False,allow_unicode=True),encoding="utf8")


def main(**kwargs):
    selected = kwargs.get("filter","")
    slice_profiles = kwargs.get("slice_profiles",False)
    from working_drawer import records
    plates = []
    guides = []
    parts = list(records())
    for folder, data in parts:
        if data["oobb_type"] in ("drawer_drill_guide","drawer_corner_tool") and selected in folder.name:
            guides.append((folder,data))
        if data["oobb_type"]=="drawer_cabinet" and selected in folder.name:
            template = ROOT/data["printing"]["template"]
            plates.extend(project(folder=folder,data=data))
    indexes = []
    if plates:
        indexes.extend(publish_print_projects(plates=plates,repo_root=ROOT,template=template,
                      title="SystemPAK 218 drawer shelf",full_catalogue=not selected))
    # Offer a single-tool reprint without duplicating it in the combined shelf project.
    for folder,data in guides:
        tool_project(folder=folder,data=data)
        indexes.append(folder/"plates.yaml")
    pair = [(f,d) for f,d in guides if d["oobb_type"]=="drawer_drill_guide"]
    if len(pair)==2:
        indexes.append(drill_pair(guides=pair))
    import working_fiesta_print
    indexes.extend(working_fiesta_print.publish(parts=parts,filter=selected))
    if not indexes:
        raise ValueError("Select a shelf or drill guide ID")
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

