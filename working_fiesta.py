"""Assembly and fit of a Fiesta DM183 in either a bare bay or an optional printed carrier."""
import json
import math
import shutil
from hashlib import sha256
import numpy as np
import trimesh
from working_cabinet import ROOT, BUILD, pose, cut_list, install, write_csv
from working_drawer import rounded, export_stl


def carrier_body(thing,**kwargs):
    c = kwargs.get("carrier",{})
    w,l = c["outer_mm"]
    a,b = c["opening_mm"]
    h = c["band_mm"]
    # In print coordinates the upper seat is on the bed, the pull points along +Y.
    rounded(thing,pos=(-w/2,-l/2,0),size=(w,l,h),radius=c["outer_radius_mm"])
    rounded(thing,pos=(-a/2,-b/2,-1),size=(a,b,h+2),radius=c["opening_radius_mm"],negative=True)
    # Continue the straight rails into the hood before rounding the exposed front corners.
    front = l/2+c["seat_overlap_mm"]
    corner = c["seat_front_radius_mm"]
    rounded(thing,pos=(-w/2,0,0),size=(w,front,h),radius=corner)



def finish_carrier(**kwargs):
    import working_fiesta_front
    path = kwargs["path"]
    front = working_fiesta_front.mesh(**kwargs)
    points = json.dumps(front.vertices.round(7).tolist(),separators=(",",":"))
    triangles = json.dumps(front.faces[:,::-1].tolist(),separators=(",",":"))
    ring = path.read_text()
    path.write_text(f"""// Rim down. Run working_fiesta_front.py via make-all to rebuild the filleted pull.
union() {{
{ring}
polyhedron(points={points},faces={triangles},convexity=10);
}}
""")


def reference(**kwargs):
    folder = kwargs["folder"]
    t = kwargs["container"]
    src = ROOT/t["cad"]
    if sha256(src.read_bytes()).hexdigest()!=t["sha256"]:
        raise ValueError("Check the pinned DM183 reference")
    shapes = []
    for role in ("body","lid"):
        code = src.read_text().replace('component = "assembled"',f'component = "{role}"')
        (folder/(role+".scad")).write_text(code.replace('if (component=="body"', 'rotate([0,0,90]) if (component=="body"').replace('if (component=="lid"','rotate([0,0,90]) if (component=="lid"'))
        shapes.append(export_stl(folder,role))
    if not all(m.is_volume for m in shapes) or not np.allclose(trimesh.util.concatenate(shapes).extents,
            [t["across_mm"],t["deep_mm"],t["high_mm"]],atol=.01):
        raise ValueError("Fiesta reference scale or orientation")
    return shapes


def seated(**kwargs):
    t,r = kwargs["container"],kwargs["runner"]
    lift = kwargs.get("lift",0)
    mesh = kwargs["body"]
    z = t["lip_height_mm"]-lift-r["stop_drop_mm"]
    cut = mesh.section(plane_normal=[0,0,1],plane_origin=[0,0,z])
    return float(r["stop_face_mm"]-cut.bounds[1,1])


def fit(**kwargs):
    from working_tool_assembly import overlap
    folder,items,data,models,holder = (kwargs[k] for k in ("folder","items","data","models","holder"))
    p,t,r,g,c,hw = (data[k] for k in ("layout","container","runner","gauge","carrier","hardware"))
    stock = r["stock_mm"]
    span = g["span_mm"]
    pitch = data["jig"]["pitch_mm"]
    rise = c["band_mm"]
    throat = span-2*r["projection_mm"]
    reach = hw["channel_mm"]/2+hw["wall_mm"]-stock/2
    top = p["upright_mm"]-p["bearing_mm"][-1]-t["high_mm"]+t["lip_height_mm"]
    widths = c["opening_mm"]
    margins = dict(bare_lip_each_side=(t["lip_bearing_width_mm"]-throat)/2,
        neck_each_side=(throat-t["neck_width_mm"])/2,
        lip_at_side_limit=(t["lip_bearing_width_mm"]+t["neck_width_mm"])/2-throat,
        lid_to_grip_centred=(span-t["across_mm"])/2-reach,top_bare=top,top_carrier=top-rise,
        bottom_bare=p["bearing_mm"][0]-t["lip_height_mm"],between_bare=pitch-t["high_mm"],
        mixed_clearance=pitch-t["high_mm"]-rise,carrier_bearing=(c["outer_mm"][0]-throat)/2,
        aperture_each_side=(widths[0]-t["neck_width_mm"])/2,
        carrier_lip_each_side=(t["lip_bearing_width_mm"]-widths[0])/2,
        label_each_edge=min(a-b for a,b in zip(c["label_recess_mm"],c["label_mm"]))/2,
        pull_depth=c["hand_depth_mm"],
        front_grip=r["front_mm"]-hw["grip_mm"],
        rear_grip=p["depth_mm"]-hw["grip_mm"]-r["stop_face_mm"]-r["stop_thickness_mm"],
        screw_tip=stock-r["screw_length_mm"]+r["projection_mm"],
        opposing_screws=min(abs(a-b) for a in data["left_holes_mm"] for b in data["right_holes_mm"])-r["screw_mm"])
    if min(margins.values())<=0:
        raise ValueError(margins)
    for key,digest in hw["source_sha256"].items():
        if sha256((ROOT/"source_file/hardware"/(hw[key]+".stl")).read_bytes()).hexdigest()!=digest:
            raise ValueError(key)
    rails,brackets,bolts,wood = [],[],[],[]
    for item in items:
        role = item["role"]
        if role not in ("bracket","screw","rail"):
            continue
        mesh = trimesh.load_mesh(ROOT/item["mesh"]).apply_transform(item["matrix"])
        if role=="bracket":
            brackets.append(mesh)
        elif role=="screw":
            bolts.append(mesh)
        else:
            rails.append(mesh)
            for y in data[item["name"]+"_holes_mm"]:
                screw = trimesh.creation.cylinder(radius=r["screw_mm"]/2,height=r["screw_length_mm"])
                screw.apply_transform(np.array(item["matrix"])@pose(y-r["front_mm"],r["hole_axis_mm"],r["projection_mm"]-r["screw_length_mm"]/2))
                wood.append(screw)
    def clear(a,b,where):
        if np.all(np.minimum(a.bounds[1],b.bounds[1])-np.maximum(a.bounds[0],b.bounds[0])>.0001):
            volume = overlap(a,b)
            if volume>.005:
                raise ValueError((where,volume,a.bounds,b.bounds))
    for bracket in brackets:
        for rail in rails:
            clear(bracket,rail,"Bracket and rail")
    for bolt in bolts:
        for screw in wood:
            clear(bolt,screw,"Crossed fasteners")
    # Guide the carrier onto the same pair of rails. The smaller section of the
    # tapered tub meets the unchanged rear stop a little further in.
    body,lid = models
    travel = [0,1,t["deep_mm"]/2,t["deep_mm"]+1]
    positions = {}
    first = np.array(next(it["matrix"] for it in items if it["role"]=="body"))
    for mode,lift in (("bare",0),("carrier",rise)):
        centre = seated(body=body,lift=lift,**data)
        positions[mode] = round(centre,5)
        pieces = [m.copy().apply_translation([0,0,lift]) for m in models]
        if lift:
            placed = holder.copy().apply_transform(pose(0,0,t["lip_height_mm"]+lift,np.diag([1,-1,-1])))
            for piece in pieces:
                clear(placed,piece,"Tub in ring")
            pieces.append(placed)
        for part in pieces:
            part.apply_translation([first[0,3],centre,first[2,3]])
            # Only the cross-section below the seat passes between the rails.
            # The full-width pull stays in front of the rails throughout withdrawal.
            region = part.vertices[(part.vertices[:,2]<stock+p["bearing_mm"][0]-.001) &
                                   (part.vertices[:,1]>=r["front_mm"])]
            if len(region) and np.max(abs(region[:,0]-first[0,3]))>throat/2+.001:
                raise ValueError("Sliding throat")
            for distance in travel:
                moved = part.copy().apply_translation([0,-distance,0])
                for rail in rails[:2]:
                    clear(moved,rail,"Slide "+mode)
                for z in [0,p["bearing_mm"][-1]-p["bearing_mm"][0]]:
                    end = moved.copy().apply_translation([0,0,z])
                    for bracket in brackets:
                        clear(end,bracket,"Outside bracket "+mode)
    return dict(layout=p,clearance_mm={k:round(v,4) for k,v in margins.items()},
                centre_from_front_mm=positions,travel_checked_mm=travel,checked_confirmat_screws=len(bolts),
                checked_brackets=len(brackets),runner_screws=len(wood),rails=len(rails),physical_fit_verified=False)


def build(**kwargs):
    from working_tool_assembly import spacer_scene
    parts = kwargs["items"]
    for folder,data in parts:
        if data["oobb_type"]!="drawer_fiesta_cabinet":
            continue
        p,t,c,r = (data[k] for k in ("layout","container","carrier","runner"))
        opt = ROOT/"parts"/data["carrier_source"]
        models = reference(folder=folder,**data)
        holder = trimesh.load_mesh(opt/"3dpr.stl")
        centre = seated(body=models[0],**data)
        pieces = install(folder=folder,data=data,model_dir=folder,tub_centre=centre)
        checks = fit(folder=folder,items=pieces,data=data,models=models,holder=holder)
        (folder/"checks.json").write_text(json.dumps(checks,indent=2))
        write_csv(folder/"cut_list.csv",cut_list(**data))
        write_csv(folder/"saw.csv",p["saw"])
        for key,kind in (("jig","height"),("gauge","width"),("test","test")):
            spacer_scene(folder=ROOT/"parts"/data[key+"_source"],cabinet=folder,data=data,
                         mode="drawer_"+kind,tub_centre=centre)
        assembly(folder=folder,opt=opt,data=data,checks=checks)
        import working_fiesta_tub
        tub,detail = next((f,d) for f,d in parts if f.name==data["tub_source"])
        working_fiesta_tub.assembly(folder=tub,data=detail,cab=data)


def assembly(**kwargs):
    from working_tool_assembly import item, cube, write_scene, solid, overlap
    folder,opt = kwargs["folder"],kwargs["opt"]
    data,checks = kwargs["data"],kwargs["checks"]
    t,c = data["container"],data["carrier"]
    r,g = data["runner"],data["gauge"]
    rim = t["lip_height_mm"]
    facing = np.diag([1,-1,-1])
    rows = []
    rows.append(item("carrier",opt/"3dpr.stl",pose(0,0,rim,facing)))
    z = rim-c["label_start_mm"]-c["label_recess_mm"][1]/2
    y = -c["outer_mm"][1]/2-c["face_thickness_mm"]+c["label_recess_mm"][2]-c["label_thickness_mm"]/2
    rows.append(cube("adhesive label",[c["label_mm"][0],c["label_thickness_mm"],c["label_mm"][1]],
                     [0,y,z],"body"))
    rows[-1]["explode"] = [0,-24,0]
    rows.append(item("tub",folder/"body.stl",pose(0,0,0),"body",explode=[0,0,85]))
    rows.append(item("lid",folder/"lid.stl",pose(0,0,0),"body",explode=[0,0,113]))
    if overlap(solid(rows[0]),solid(rows[1]))>.001:
        raise ValueError("Label seat")
    write_scene(folder=opt,rows=rows,span=330)
    checks_part = json.loads((opt/"checks.json").read_bytes())
    checks_part.update(clearance_mm=checks["clearance_mm"],physical_fit_verified=False,
                       label_mm=c["label_mm"],slide_checked_mm=checks["travel_checked_mm"])
    (opt/"checks.json").write_text(json.dumps(checks_part,indent=2))
    centre = checks["centre_from_front_mm"]["carrier"]
    for row in rows:
        row["move"] = [0,-1,0]
    for sign,key in ((1,"runner_source"),(-1,"right_source")):
        mat = pose(-sign*g["span_mm"]/2,r["front_mm"]-centre,
                   rim-c["band_mm"]-(r["height_mm"] if sign==1 else 0),
                   [[0,0,sign],[1,0,0],[0,sign,0]])
        rows.append(item("rail",ROOT/"parts"/data[key]/"3dpr.stl",mat,"black"))
    write_scene(folder=opt,rows=rows,name="on_runners",limit=t["deep_mm"])
    # A single fitted carrier in the lower left bay, alongside the bare drawers.
    lines = (folder/"assembly.scad").read_text().splitlines()
    lines = [line for line in lines if not line.startswith("if(show_tubs) translate([0,-draw_mm")]
    x = r["stock_mm"]+g["span_mm"]/2
    z = r["stock_mm"]+data["layout"]["bearing_mm"][0]-rim+c["band_mm"]
    lines.append(f'if(show_tubs) translate([{x},{centre}-draw_mm,{z}]) {{ include <../{opt.name}/assembled.scad> }}')
    (folder/"with_carrier.scad").write_text("\n".join(lines)+"\n")
    (BUILD/"fiesta.json").write_text(json.dumps(dict(shelf=folder.name,carrier=opt.name,tub=data["tub_source"],
         label=rows[1],pull=c,container=t,plan=data["layout"],centre=centre,stock=r["stock_mm"],
         bearing=rim,lift=c["band_mm"],sku=t["sku"])))
