"""One shelf per project. The optional DM183 carrier has its own print file."""
from collections import Counter
from pathlib import Path
import csv
import numpy as np
import trimesh
import yaml
from working_3mf import ROOT, SummaryPlate, tool_summary


def plates(**kwargs):
    folder,data = kwargs["folder"],kwargs["data"]
    pr = data["printing"]
    rows = csv.DictReader((folder/"bom.csv").read_text().splitlines())
    sources = {r["item"]:(int(r["quantity"]),(folder/r["file"]).resolve()) for r in rows if r["file"]}
    loaded = {k:trimesh.load_mesh(path) for k,(_,path) in sources.items()}
    expected = Counter({k:n for k,(n,path) in sources.items()})
    used = Counter()
    result,items,files = [],[],set()
    def add(k,x,y,turn=False):
        mesh = loaded[k].copy()
        if turn:
            mesh.apply_transform([[0,-1,0,0],[1,0,0,0],[0,0,1,0],[0,0,0,1]])
        mesh.apply_translation([x,y,0]-mesh.bounds[0])
        used[k]+=1
        items.append((f"{k} {used[k]:02}",mesh))
        files.add(sources[k][1].relative_to(ROOT).as_posix())
    def finish(name,section,note,center=True):
        result.append(SummaryPlate(part_id=folder.name,name=name,pieces=items.copy(),source_stls=sorted(files),
                     notes=note,filaments=[pr["slots"][section]]*len(items),keep_layout=True,center_layout=center))
        items.clear()
        files.clear()

    add("Height gauge",0,0)
    for i in range(2):
        add("Width gauge",0,94+36*i)
        add("Lip test sample",40*i,168)
    add("Corner guide",130,94)
    add("MDF edge guide",167,0)
    finish("Gauges and test pieces","gauges","Check the lip with two samples before the long runs. The guides fit L and T brackets.")
    total = data["layout"]["capacity"]
    row,cols,pitch = pr["rail_rows"],pr["rail_columns"],pr["rail_pitch_mm"]
    x,y = pr["origin_mm"]
    length = loaded["Left rail"].extents[0]
    if total != 2*(row+cols):
        raise ValueError("The four rail plates must each hold half of one hand")
    for first in range(0,2*total,row+cols):
        end = min(first+row+cols,2*total)
        for i in range(first,end):
            j = i-first
            k = "Left rail" if i<total else "Right rail"
            if j<row:
                add(k,x,y+j*pitch)
            else:
                add(k,x+length+pr["gap_mm"]+(j-row)*pitch,y,True)
        finish(f"{k}s {first%total+1} to {(end-1)%total+1}","rails","Fit the stopped end at the back. Use the staggered screw pattern.",False)
    hw = data["hardware"]
    def key(role):
        return hw["fastener"]+" "+hw["bracket_names"].get(role,role)
    for side in ("Front","Rear"):
        for i in range(expected[key("tee")]//2):
            if i<8:
                add(key("tee"),84*(i%2),54*(i//2))
            else:
                add(key("tee"),168,84*(i-8),True)
        finish(side+" slotted T brackets","brackets","Use both horizontal holes and the tab.")
    for i in range(4):
        hand = "_mirror" if i%2 else ""
        add(key("brace"+hand),84*(i%2),84*(i//2))
        add(key("corner"+hand),54*i,168)
    finish("Deep front corners and flat rear braces","brackets","Match the two hands at opposite corners.")
    for i in range(expected[key("cap")]):
        for j,role in enumerate(("cap","adapter")):
            add(key(role),16*(i%14),16*(i//14+6*j))
    finish("M7 adapters and caps","cosmetics","One adapter and one cap per Confirmat.")
    if expected!=used or len(result)>9:
        raise ValueError(f"Check Fiesta print counts {expected-used} / {used-expected}")
    return result


def publish(**kwargs):
    parts = kwargs["parts"]
    selected = kwargs.get("filter","")
    indexes = []
    for folder,d in parts:
        if selected not in folder.name:
            continue
        if d["oobb_type"]=="drawer_fiesta_tub":
            from working_fiesta_tub import template
            stl = folder/"3dpr.stl"
            jobs = [SummaryPlate(part_id=folder.name,name="Open bin",pieces=[("Printed DM183 tub",trimesh.load_mesh(stl))],
                source_stls=[stl.relative_to(ROOT).as_posix()],notes=d["build_note"],filaments=[d["tub"]["colour_slot"]])]
            profile = template(data=d)
            tool_summary(folder=folder,template=profile,plates=jobs,title=d["title"])
            indexes.append(folder/"plates.yaml")
            ring = ROOT/"parts"/d["carrier_source"]/"3dpr.stl"
            jobs.append(SummaryPlate(part_id=d["carrier_source"],name="Matching carrier",
                pieces=[("DM183 collar and pull",trimesh.load_mesh(ring))],source_stls=[ring.relative_to(ROOT).as_posix()],
                notes="Print rim down. Drop the printed tub in from above.",filaments=[d["carrier"]["colour_slot"]]))
            combo = ROOT/"output/fiesta_dm183_drawer"
            combo.mkdir(exist_ok=True,parents=True)
            tool_summary(folder=combo,template=profile,plates=jobs,title="Fiesta fully printed drawer")
            indexes.append(combo/"plates.yaml")
            continue
        if d["oobb_type"]=="drawer_fiesta_cabinet":
            jobs = plates(folder=folder,data=d)
        elif d["oobb_type"]=="drawer_fiesta_carrier":
            stl = folder/"3dpr.stl"
            jobs = [SummaryPlate(part_id=folder.name,name="Optional carrier",pieces=[("DM183 collar and pull",trimesh.load_mesh(stl))],
                    source_stls=[stl.relative_to(ROOT).as_posix()],notes=d["build_note"],filaments=[d["carrier"]["colour_slot"]])]
        else:
            continue
        tool_summary(folder=folder,template=ROOT/d["printing"]["template"],plates=jobs,title=d["title"])
        indexes.append(folder/"plates.yaml")
    return indexes
