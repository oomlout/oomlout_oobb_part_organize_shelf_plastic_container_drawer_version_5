"""OOBB print-bed recipes. Dimensions come from the materialised records."""
from pathlib import Path
import json
import math
import shutil
import subprocess

import oobb
import trimesh
import yaml
import working_drill_guide
from part_details import definition_id, load_definitions


def block(thing, pos, size, negative=False):
    oobb.append_full(thing, shape="cube", type="negative" if negative else "positive",
                     pos=list(pos), size=list(size))


def rounded(thing, **kwargs):
    """Tangent OOBB cylinders leave the middle of each datum straight."""
    x,y,z = kwargs.get("pos",(0,0,0))
    w,h,d = kwargs["size"]
    radius = kwargs.get("radius",0)
    negative = kwargs.get("negative",False)
    if not 0 < 2*radius < min(w,h):
        raise ValueError("Check corner radius against the available flats")
    block(thing,(x+radius,y,z),(w-2*radius,h,d),negative)
    block(thing,(x,y+radius,z),(w,h-2*radius,d),negative)
    for u in (x+radius,x+w-radius):
        for v in (y+radius,y+h-radius):
            oobb.append_full(thing,shape="oobb_cylinder",type="negative" if negative else "positive",
                             radius=radius,depth=d,pos=[u,v,z+d/2])


def get_drawer_runner(thing, **kwargs):
    rail = kwargs.get("runner", {})
    hand = kwargs.get("hand","left")
    axis = rail["hole_axis_mm"]
    holes = kwargs.get("hole_centres_from_front_mm", [])
    short = kwargs.get("short",False)
    sample = kwargs.get("oobb_type") in ("drawer_test","drawer_fiesta_test")
    h, p = rail["height_mm"], rail["projection_mm"]
    length = rail["stop_face_mm"] - rail["front_mm"]
    stop = rail["stop_thickness_mm"]
    if short:
        length = kwargs["short_length_mm"]
    if sample:
        length = rail["sample_length_mm"]
        holes = [rail["front_mm"]+length/2]
    # Print on the board face, with the countersinks opening upwards.
    rounded(thing,size=(length,h,p),radius=rail["corner_radius_mm"])
    if not sample and not short:
        # Preserve the square leading contact under the rim. Round only the free rear corners.
        radius = rail["stop_radius_mm"]
        drop = rail["stop_drop_mm"]
        projection = rail["stop_projection_mm"]
        y = 0 if hand=="left" else drop
        block(thing,(length-rail["corner_radius_mm"],0,0),(rail["corner_radius_mm"]+radius,h,p))
        block(thing,(length,y,0),(stop/2,h-drop,projection))
        rounded(thing,pos=(length,y,0),size=(stop,h-drop,projection),radius=radius)
    a, b = rail["bore_mm"]/2, rail["sink_mm"]/2
    slope = math.tan(math.radians(rail["included_angle_deg"]/2))
    cone = (b-a)/slope
    if not 0 < cone < p or b >= min(axis,h-axis) or rail["head_max_mm"] > b*2:
        raise ValueError("Countersink exceeds runner or head allowance")
    for centre in holes:
        x = centre-rail["front_mm"]
        if not b < x < length-b:
            raise ValueError("Hole breaks out of the rail")
        oobb.append_full(thing, type="negative", shape="oobb_cylinder", radius=a,
                         depth=p+2, pos=[x,axis,p/2])
        oobb.append_full(thing, type="negative", shape="oobb_cylinder",
                         radius_1=a, radius_2=b+slope, depth=cone+1,
                         pos=[x,axis,p+(1-cone)/2])


def get_drawer_width(thing, **kwargs):
    gauge = kwargs.get("gauge", {})
    w, h, t = gauge["span_mm"], gauge["width_mm"], gauge["thickness_mm"]
    rim = gauge["rim_mm"]
    rounded(thing,size=(w,h,t),radius=gauge["corner_radius_mm"])
    rounded(thing,pos=(rim,rim,-1),size=(w-2*rim,h-2*rim,t+2),
            radius=gauge["window_radius_mm"],negative=True)


def get_drawer_height(thing, **kwargs):
    jig = kwargs.get("jig", {})
    runner = kwargs.get("runner", {})
    span = jig["pitch_mm"] - runner["height_mm"]
    rim, lip, nose = jig["rim_mm"], jig["front_lip_mm"], jig["nose_mm"]
    web, fence = jig["web_mm"], jig["fence_mm"]
    reach = jig["reach_mm"]
    # The frame sits on the bed. Only the front fence rises above the web.
    rounded(thing,size=(reach+fence,span,web),radius=jig["corner_radius_mm"])
    rounded(thing,pos=(0,-nose,0),size=(fence,span+2*nose,web+lip),
            radius=jig["fence_radius_mm"])
    if jig.get("setback_mm"):
        # Both end tabs register the front of a recessed rail when the gauge is flipped.
        for y in (-nose,span):
            block(thing,(fence-.5,y,0),(jig["setback_mm"]+.5,nose,web))
    window = (span-3*rim)/2
    for y in (rim,2*rim+window):
        rounded(thing,pos=(fence+rim,y,-1),size=(reach-2*rim,window,web+2),
                radius=jig["window_radius_mm"],negative=True)


def export_stl(folder, stem):
    cad = shutil.which("openscad")
    if not cad:
        raise FileNotFoundError("Add the OpenSCAD command line application to PATH")
    subprocess.run([cad,"--export-format","binstl","-o",str(folder/(stem+".stl")),
                    str(folder/(stem+".scad"))],check=True,capture_output=True)
    return trimesh.load_mesh(folder/(stem+".stl"))


def print_part(**kwargs):
    data = kwargs.get("data", {})
    folder = kwargs.get("folder", Path.cwd())
    resolution = kwargs.get("resolution", 96)
    from working_fiesta import carrier_body
    builders = dict(drawer_fiesta_carrier=carrier_body,drawer_fiesta_test=get_drawer_runner,
                    drawer_fiesta_width=get_drawer_width,drawer_fiesta_height=get_drawer_height,drawer_runner=get_drawer_runner, drawer_test=get_drawer_runner,
                    drawer_drill_guide=working_drill_guide.get_drawer_drill_guide,
                    drawer_width=get_drawer_width, drawer_height=get_drawer_height)
    thing = dict(components=[], components_objects=[], components_string=[])
    builders[data["oobb_type"]](thing, **data)
    oobb.opsc_make_object(str(folder/"3dpr.scad"),thing["components"],
                          mode="3dpr",resolution=resolution)
    if data["oobb_type"]=="drawer_drill_guide":
        working_drill_guide.thread_cut(path=folder/"3dpr.scad",grip=thing["grip"],**data)
    if data["oobb_type"]=="drawer_fiesta_carrier":
        from working_fiesta import finish_carrier
        finish_carrier(path=folder/"3dpr.scad",**data)
    mesh = export_stl(folder,"3dpr")
    if not mesh.is_volume or mesh.body_count != 1 or abs(mesh.bounds[0,2]) > 0.001:
        raise ValueError(f"Check print mesh {folder}")
    result = dict(watertight=mesh.is_watertight, solids=mesh.body_count,
                  dimensions_mm=mesh.extents.round(4).tolist(), volume_mm3=round(mesh.volume,2))
    if data["oobb_type"]=="drawer_drill_guide":
        result.update(working_drill_guide.check_print(mesh=mesh,**data))
    if data["oobb_type"] in ("drawer_runner","drawer_test","drawer_fiesta_test"):
        rail = data["runner"]
        holes = [x-rail["front_mm"] for x in data.get("hole_centres_from_front_mm",[])] or [rail["sample_length_mm"]/2]
        for x in holes:
            for z, dia in ((0,rail["bore_mm"]), (rail["projection_mm"],rail["sink_mm"])):
                ring = [math.hypot(a-x,b-rail["hole_axis_mm"]) for a,b,c in mesh.vertices
                        if abs(c-z)<0.001 and abs(a-x)<dia]
                if not ring or abs(min(ring)-dia/2)>0.01:
                    raise ValueError(f"Bad bore or countersink at {x}, {z}")
        result["hole_count"] = len(holes)
    (folder/"checks.json").write_text(json.dumps(result,indent=2))


def records(**kwargs):
    root = kwargs.get("root", Path.cwd())
    for part in load_definitions(root):
        if not part.get("oobb_type","").startswith("drawer_"):
            continue
        ident = definition_id(part)
        folder = root/"parts"/ident
        source = yaml.safe_load((root/"parts_source"/ident/"working.yaml").read_bytes())
        data = yaml.safe_load((folder/"working.yaml").read_bytes())["oobb_details"]
        for field, value in source["oobb_details"].items():
            if data[field] != value:
                raise ValueError(f"Stale OOMP record for {ident} / {field}")
        yield folder, data


def main(**kwargs):
    items = list(records(**kwargs))
    for folder,data in items:
        if data["oobb_type"] == "drawer_fiesta_tub":
            from working_fiesta_tub import print_bin
            print_bin(folder=folder,data=data)
        elif data["oobb_type"] == "drawer_corner_tool":
            import working_corner_tools
            working_corner_tools.make(folder=folder,data=data)
        elif data["oobb_type"] not in ("drawer_cabinet","drawer_fiesta_cabinet"):
            print_part(folder=folder,data=data)
    from working_cabinet import build
    build(items=items)
    import working_tool_assembly
    working_tool_assembly.main(items=items)
    import working_fiesta
    working_fiesta.build(items=items)


if __name__ == "__main__":
    main()

