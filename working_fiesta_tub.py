"""A reusable tapered storage bin with a flat shoulder for the existing shelf and collar."""
from pathlib import Path
import math
import json
from zipfile import ZipFile
import numpy as np
import trimesh
from working_cabinet import ROOT, BUILD, pose
from working_drawer import rounded,export_stl
from working_tool_assembly import item,write_scene,solid,overlap
import oobb


def print_bin(**kwargs):
    folder = kwargs["folder"]
    data = kwargs["data"]
    d = data["tub"]
    r,h = d["edge_radius_mm"],d["seat_mm"]
    w,f = d["wall_mm"],d["floor_mm"]
    top = h+d["rim_height_mm"]
    steps = d["arc_steps"]
    # Stock OOBB rounded profiles for the sloping body and the open cavity.
    def profile(key,level,inset=0):
        size = d[key+"_mm"]
        a,b = (value-2*inset for value in size)
        radius = d[key+"_radius_mm"]-inset
        thing = dict(components=[],components_objects=[],components_string=[])
        rounded(thing,pos=(-a/2,-b/2,level),size=(a,b,.01),radius=radius)
        file = BUILD/"fiesta_profile.scad"
        oobb.opsc_make_object(str(file),thing["components"],mode="3dpr",resolution=96)
        return file.read_text()
    def contour(key,z,inset):
        a,b = (v-2*inset for v in d[key+"_mm"])
        radius = d[key+"_radius_mm"]-inset
        return (f"translate([0,0,{z:.6f}]) linear_extrude(.01) offset(r={radius:.6f}) "
                f"square([{a-2*radius:.6f},{b-2*radius:.6f}],center=true);")
    foot,rim = [],[]
    for i in range(steps+1):
        theta = math.pi*i/(2*steps)
        offset = r*(1-math.sin(theta))
        foot.append(contour("base",r*(1-math.cos(theta)),offset))
        rim.append(contour("rim",top-.01-r*(1-math.cos(theta)),offset))
    rim.append(profile("rim",h))
    foot.append(profile("shoulder",h))
    cavity = [profile("base",f,w),profile("shoulder",h-.01,w),profile("shoulder",top+1,w)]
    # Join the body to the lower rim, keeping the bearing face square.
    code = ["// DM183 open bin, base on the bed. Remove support from under the rim.","$fn=96;",
            "difference(){ union(){ hull(){",*foot,"} hull(){",*rim,"}} hull(){",*cavity,"}}"]
    (folder/"3dpr.scad").write_text("\n".join(code)+"\n")
    model = export_stl(folder,"3dpr")
    if not model.is_volume or model.body_count!=1 or not np.allclose(model.extents,[*d["rim_mm"],top],atol=.01):
        raise ValueError("Check storage tub shell")
    # Integrate the open cavity from inside sections, stopping at the mouth.
    volume = 0
    for z in np.linspace(f,top,101,endpoint=False)+(top-f)/202:
        section = model.section(plane_normal=[0,0,1],plane_origin=[0,0,z])
        from shapely import Polygon
        areas = sorted(Polygon(loop[:,:2]).area for loop in section.discrete)
        if len(areas)!=2:
            raise ValueError("Check inner and outer tub contours")
        volume += areas[0]*(top-f)/101
    result = dict(watertight=True,solids=1,dimensions_mm=model.extents.round(4).tolist(),
        volume_mm3=round(model.volume,2),open_capacity_ml=round(volume/1000,1),physical_fit_verified=False)
    (folder/"checks.json").write_text(json.dumps(result,indent=2))


def template(**kwargs):
    data = kwargs["data"]
    t = data["tub"]
    path = BUILD/"fiesta_tub_profile.3mf"
    with ZipFile(ROOT/data["printing"]["template"]) as source, ZipFile(path,"w") as out:
        key = "Metadata/project_settings.config"
        settings = json.loads(source.read(key))
        settings.update(enable_support="1",support_type="normal(auto)",support_critical_regions_only="0",
            support_on_build_plate_only="1",support_threshold_angle=str(t["support_angle_deg"]),
            support_top_z_distance=str(t["support_gap_mm"]),wall_loops=str(t["wall_loops"]))
        out.writestr(key,json.dumps(settings))
    return path


def assembly(**kwargs):
    data = kwargs["data"]
    folder = kwargs["folder"]
    cab = kwargs["cab"]
    t,r,c,g = (data[k] for k in ("tub","runner","carrier","gauge"))
    from working_fiesta import seated
    rim = t["seat_mm"]
    body = trimesh.load_mesh(folder/"3dpr.stl")
    path = folder/"checks.json"
    result = json.loads(path.read_bytes())
    positions = {}
    for mode,lift in (("bare",0),("carrier",c["band_mm"])):
        centre = seated(body=body,lift=lift,**data)
        rows = []
        rows.append(item("printed tub",folder/"3dpr.stl",pose(0,0,0),"black",move=[0,-1,0],explode=[0,0,95]))
        if lift:
            opt = ROOT/"parts"/data["carrier_source"]
            rows.append(item("carrier",opt/"3dpr.stl",pose(0,0,rim,np.diag([1,-1,-1])),"teal",move=[0,-1,0]))
            if overlap(body,solid(rows[1]))>.001:
                raise ValueError("Printed shoulder catches carrier")
            write_scene(folder=folder,rows=rows)
        for sign,key in ((1,"runner_source"),(-1,"right_source")):
            mat = pose(-sign*g["span_mm"]/2,r["front_mm"]-centre,rim-lift-(r["height_mm"] if sign==1 else 0),
                       [[0,0,sign],[1,0,0],[0,sign,0]])
            rail = item("rail",ROOT/"parts"/cab[key]/"3dpr.stl",mat,"black")
            for part in rows[:1+int(bool(lift))]:
                for travel in (0,1,t["rim_mm"][1]/2,t["rim_mm"][1]+1):
                    if overlap(solid(rail),solid(part,travel))>.005:
                        raise ValueError(("Tub travel",mode,travel))
            rows.append(rail)
        write_scene(folder=folder,rows=rows,name=mode+"_on_runners",limit=t["rim_mm"][1])
        positions[mode] = round(centre,5)
    result["centre_from_front_mm"] = positions
    result["carrier_clearance_mm"] = [(a-b)/2 for a,b in zip(c["opening_mm"],t["shoulder_mm"])]
    result["lip_support_mm"] = (t["rim_mm"][0]-g["span_mm"])/2+r["projection_mm"]
    path.write_text(json.dumps(result,indent=2))
