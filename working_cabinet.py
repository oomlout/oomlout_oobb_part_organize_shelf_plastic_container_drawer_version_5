"""Assemble the actual print meshes, check fit and export shop coordinates."""
from hashlib import sha256
import csv
import json
import math
import os
from pathlib import Path
import shutil

import numpy as np
import trimesh
from working_drawer import export_stl

ROOT = Path(__file__).resolve().parent
BUILD = ROOT/"build"/"drawer"
HARDWARE = ROOT/"source_file"/"hardware"


def write_csv(path, rows):
    with path.open("w",newline="",encoding="utf-8") as stream:
        writer = csv.DictWriter(stream,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def container_mesh(**kwargs):
    tub = kwargs.get("container", {})
    source = ROOT/"source_file"/"systempak"
    if tub["tab_removed"]:
        raise ValueError("Use the intact short-end tab reference")
    shutil.copyfile(source/"systempak_rectangle.scad",BUILD/"systempak_rectangle.scad")
    model = (source/"systempak_model.scad").read_text()
    # Only extend the straight part of the tub. Keep the radius and wall thickness.
    import re
    delta = tub["deep_mm"]-tub["reference_depth_mm"]
    def adjust(match):
        fields = match[1].split(",")
        if float(fields[5])!=tub["reference_depth_mm"]:
            raise ValueError("Recheck the SystemPAK reference depth")
        for index in (2,5):
            fields[index] = str(float(fields[index])+delta)
        return "systempak("+",".join(fields)+")"
    model = re.sub(r"systempak\(([^)]+)\)",adjust,model)
    meshes = []
    for name in ("body","lid"):
        (BUILD/(name+".scad")).write_text(model.replace('component="assembled"',f'component="{name}"'))
        mesh = export_stl(BUILD,name)
        if not mesh.is_volume:
            raise ValueError(f"Inspect {name} reference mesh")
        meshes.append(mesh)
    box = trimesh.util.concatenate(meshes)
    if not np.allclose(box.extents,[tub["across_mm"],tub["deep_mm"],tub["high_mm"]],atol=.02):
        raise ValueError("Check the container against the OOMP reference")
    return meshes


def cut_list(**kwargs):
    layout = kwargs.get("layout", {})
    stock = kwargs.get("stock", {})
    runner = kwargs.get("runner", {})
    roles = kwargs.get("saw_guide",{}).get("panel_roles",{})
    ddict_cuts = []
    from presentation.scripts.lib.panel_saw import outputs
    origins = {layout["saw"][0]["sheet"]:(0,0)}
    for row in layout["saw"]:
        x,y = origins[row["source"]]
        for key,w,h,nxt in outputs(row):
            origins[key] = x,y
            if not nxt and not key.startswith("K"):
                unit,panel = key.split("-")
                a,b = layout["finish_mm"].get(key,(w,h))
                ddict_cuts.append(dict(piece=key,unit=unit,panel=panel,role=roles.get(panel,"Upright"),material=stock["material"],quantity=1,
                     length_mm=a,depth_mm=b,thickness_mm=runner["stock_mm"],x_mm=x,y_mm=y,
                     blank_length_mm=w,blank_depth_mm=h))
            if row["datum"]=="left":
                x += w+row["kerf_mm"]
            else:
                y += h+row["kerf_mm"]
    for row in layout["offcut"]:
        x,y = origins[row["source"]]
        unit,panel = row["first"].split("-")
        ddict_cuts.append(dict(piece=row["first"],unit=unit,panel=panel,role=row["operation"],
            material=stock["material"],quantity=1,length_mm=row["setting_mm"],depth_mm=row["span_mm"],
            thickness_mm=runner["stock_mm"],x_mm=x,y_mm=y,blank_length_mm=row["setting_mm"],
            blank_depth_mm=row["span_mm"]))
        origins[row["second"]] = x+row["setting_mm"]+row["kerf_mm"],y
    return ddict_cuts


def pose(x,y,z,axes=None):
    mat = np.eye(4)
    if axes is not None:
        mat[:3,:3] = axes
    mat[:3,3] = (x,y,z)
    return mat


def head_recess(hw):
    angle = math.radians(hw["countersink_deg"]/2)
    return (hw["seat_mouth_depth_mm"]-hw["screw_rim_mm"]+
            (hw["seat_mouth_mm"]-hw["screw_head_mm"])/(2*math.tan(angle)))


def install(**kwargs):
    folder = kwargs.get("folder", ROOT)
    data = kwargs.get("data", {})
    plan, rail, tub = data["layout"],data["runner"],data["container"]
    hw, gauge = data["hardware"],data["gauge"]
    w,h,d = plan["width_mm"],plan["height_mm"],plan["depth_mm"]
    t,p = rail["stock_mm"],rail["projection_mm"]
    ddict_items = []
    ddict_holes = []
    ddict_joints = []
    def add(role, mat, file=None, size=None, name=None):
        ddict_items.append(dict(role=role, matrix=mat.tolist(),
                                mesh=file.relative_to(ROOT).as_posix() if file else None,
                                size=size, name=name or role))
    for i,z in enumerate((0,h-t)):
        add("board",pose(0,0,z),size=[w,d,t],name=f"C{i+1:02}")
    for i,x in enumerate(plan["centres_mm"]):
        add("board",pose(x-t/2,0,t),size=[t,d,h-2*t],name=f"U{i+1:02}")
        corner = i in (0,plan["bays"])
        for top in (False,True):
            up = -1 if top else 1
            z = h-t/2 if top else t/2
            for rear in (False,True):
                back = -1 if rear else 1
                y = d+hw["plate_mm"] if rear else -hw["plate_mm"]
                across = -1 if i==plan["bays"] else 1
                axes = [[across,0,0],[0,0,back],[0,up,0]]
                transform = pose(x,y,z,axes)
                # Work in local coordinates along the cap, up the upright and into the MDF.
                # Swap arms for mirrored parts so every edge fixing starts on a cap.
                off = hw["offset_mm"]
                kind = "tee"
                oriented = transform.copy()
                if corner:
                    kind = "brace" if rear else "corner"
                    if across*up*back>0:
                        kind += "_mirror"
                        oriented[:3,[0,1]] = transform[:3,[1,0]]
                elif np.linalg.det(oriented[:3,:3])<0:
                    oriented[:3,0] *= -1
                add("bracket",oriented,HARDWARE/(hw[kind]+".stl"),name=kind)
                holes = [(off,0)]
                if not corner:
                    holes.append((-off,0))
                elif rear:
                    outer = hw["brace_offset_mm"]
                    holes.extend(((outer,0),(0,outer)))
                mounts = [("plate",pose(a,b,0)) for a,b in holes]
                # The tab screw crosses the 30 mm upright bore on both L and T brackets.
                setback = hw["tee_edge_setback_mm"]
                if corner:
                    setback = hw["rear_edge_setback_mm" if rear else "front_edge_setback_mm"]
                surface = -hw["channel_mm"]/2-hw["wall_mm"]
                mounts.append(("edge",pose(0,surface,hw["plate_mm"]+setback,
                                           [[1,0,0],[0,0,1],[0,-1,0]])))
                for entry,mount in mounts:
                    base = transform @ mount
                    centre = base[:3,3]
                    ddict_joints.append(dict(upright=i+1,level="top" if top else "bottom",
                                             face="rear" if rear else "front",bracket=kind,entry=entry,
                                             fastener=hw["fastener"],length_mm=hw["screw_length_mm"],
                                             x_from_left_mm=centre[0],z_from_floor_mm=round(centre[2],3),
                                             y_from_front_mm=round(centre[1],3)))
                    outward = np.diag([1,-1,-1])
                    tip = hw["screw_length_mm"]-hw["seat_height_mm"]+head_recess(hw)
                    add("seat",base @ pose(0,0,0,outward),HARDWARE/(hw["seat"]+".stl"))
                    add("screw",base @ pose(0,0,tip,outward),HARDWARE/(hw["screw"]+".stl"))
                    add("cap",base @ pose(0,0,-hw["cap_height_mm"]),HARDWARE/(hw["cap"]+".stl"))
    for bay,x in enumerate(plan["centres_mm"][:-1]):
        left = x+t/2
        for row,bearing in enumerate(plan["bearing_mm"]):
            z = t+bearing-rail["height_mm"]
            for sign,side in ((1,"left"),(-1,"right")):
                edge = left if sign==1 else left+gauge["span_mm"]
                origin = z if sign==1 else t+bearing
                axes = [[0,0,sign],[1,0,0],[0,sign,0]]
                placement = pose(edge,rail["front_mm"],origin,axes)
                source = data["runner_source" if side=="left" else "right_source"]
                if row==plan["rows"]-1 and ((bay==0 and side=="left") or (bay==plan["bays"]-1 and side=="right")):
                    source = data["short_"+side+"_source"]
                add("rail",placement,ROOT/"parts"/source/"3dpr.stl",name=side)
                for hole_number,hole in enumerate(data[side+"_holes_mm"],1):
                    point = placement @ [hole-rail["front_mm"],rail["hole_axis_mm"],0,1]
                    ddict_holes.append(dict(upright=bay+(1 if sign==1 else 2),
                        upright_face="right" if sign==1 else "left",bay=bay+1,row=row+1,
                        runner=side,runner_id=source,hole_number=hole_number,from_front_mm=point[1],above_upright_bottom_mm=round(point[2]-t,5)))
            # Short end and intact pull tab face the front.
            matrix = pose(left+gauge["span_mm"]/2,d-tub["deep_mm"]/2,
                          t+bearing-tub["lip_height_mm"])
            for role in ("body","lid"):
                add(role,matrix,BUILD/(role+".stl"),name=f"Bay {bay+1} row {row+1}")
    write_csv(folder/"holes.csv",ddict_holes)
    write_csv(folder/"brackets.csv",ddict_joints)
    (BUILD/(folder.name+".json")).write_text(json.dumps(ddict_items))
    lines = ["// mm, X right, Y rear, Z up. Preview with F5. Individual prints are separate.",
             "show_tubs = true;", "draw_mm = 0; // Pull bay 1, row 1 towards the front"]
    colours = dict(board="#C79B70",rail="#191C20",bracket="#00B1B7",seat="#FEC601",
                   cap="#FEC601",screw="#B4BDC3",body="#BCD9DD",lid="#E0F0EB")
    for part in ddict_items:
        role = part["role"]
        code = ""
        if role in ("body","lid"):
            code += "if(show_tubs) "
            if part["name"]=="Bay 1 row 1":
                code += "translate([0,-draw_mm,0]) "
        code += f'color("{colours[role]}") multmatrix({part["matrix"]}) '
        if part["mesh"]:
            path = ROOT/part["mesh"]
            if role in ("body","lid"):
                path = folder/(role+".stl")
                if not path.exists() or path.read_bytes() != (BUILD/path.name).read_bytes():
                    shutil.copyfile(BUILD/path.name,path)
            code += 'import("'+Path(os.path.relpath(path,folder)).as_posix()+'");'
        else:
            code += f'cube({part["size"]});'
        lines.append(code)
    (folder/"assembly.scad").write_text("\n".join(lines)+"\n")
    return ddict_items


def verify(**kwargs):
    data = kwargs.get("data", {})
    items = kwargs.get("items", [])
    meshes = kwargs.get("meshes", [])
    plan, r, tub = data["layout"], data["runner"],data["container"]
    hw, jig, g = data["hardware"],data["jig"],data["gauge"]
    span = g["span_mm"]
    throat = span-2*r["projection_mm"]
    t = r["stock_mm"]
    reach = hw["channel_mm"]/2+hw["wall_mm"]-t/2
    bite = (tub["lip_bearing_width_mm"]-throat)/2
    float_mm = (throat-tub["neck_width_mm"])/2
    left,right = data["left_holes_mm"],data["right_holes_mm"]
    if len(left)!=2 or len(right)!=2:
        raise ValueError("Each runner needs two holes")
    stagger = min(abs(a-b) for a in left for b in right)
    embed = r["screw_length_mm"]-r["projection_mm"]
    for key,digest in hw["source_sha256"].items():
        if sha256((HARDWARE/(hw[key]+".stl")).read_bytes()).hexdigest()!=digest:
            raise ValueError("Check hardware ID and pinned mesh for "+key)
    for role,diameter,height in (("seat","seat_diameter_mm","seat_height_mm"),
                                 ("cap","cap_diameter_mm","cap_height_mm"),
                                 ("screw","screw_head_mm","screw_length_mm")):
        mesh = trimesh.load_mesh(HARDWARE/(hw[role]+".stl"))
        if not np.allclose(mesh.extents,[hw[diameter],hw[diameter],hw[height]],atol=.01):
            raise ValueError("Check hardware size for "+role)
    if not math.isclose(hw["cap_height_mm"]-hw["cap_roof_mm"],hw["seat_height_mm"]):
        raise ValueError("Adapter and cap depths differ")
    penetration = hw["screw_length_mm"]-hw["plate_mm"]-hw["seat_height_mm"]+head_recess(hw)
    margins = dict(confirmat_head_to_cap=head_recess(hw),confirmat_embed=penetration,
                   confirmat_opposing_tips=plan["depth_mm"]-2*penetration,
                   confirmat_to_mdf_side=(t-hw["screw_diameter_mm"])/2,
                   confirmat_bore_radial=(hw["bore_mm"]-hw["screw_diameter_mm"])/2,
                   adapter_bore_radial=(hw["seat_bore_mm"]-hw["screw_diameter_mm"])/2,
                   neck_per_side=float_mm, lip_per_side=bite, lip_at_lateral_limit=bite-float_mm,
                   lid_per_side=(span-tub["across_mm"])/2,
                   under_base=plan["bearing_mm"][0]-tub["lip_height_mm"],
                   above_lid=plan["upright_mm"]-plan["bearing_mm"][-1]-tub["high_mm"]+tub["lip_height_mm"],
                   between_tubs=jig["pitch_mm"]-tub["high_mm"],
                   top_bracket=plan["upright_mm"]-plan["bearing_mm"][-1]-
                                (tub["high_mm"]-tub["lip_height_mm"])-reach,
                   bottom_bracket=plan["bearing_mm"][0]-tub["lip_height_mm"]-reach,
                   grip=hw["channel_mm"]-t, screw_embed=embed,
                   screw_tip_to_far_face=t-embed, opposing_screw_stagger=stagger,
                   screw_edge_gap=stagger-r["screw_mm"],
                   cap_spacing=min(hw["brace_offset_mm"]-hw["offset_mm"],hw["offset_mm"])-hw["cap_diameter_mm"],
                   lid_to_grip_centred=(span-tub["across_mm"])/2-reach,
                   top_edge_tip_to_runner_screw=plan["upright_mm"]+t+reach-
                       (hw["screw_length_mm"]-hw["seat_height_mm"]+head_recess(hw))-
                       (plan["bearing_mm"][-1]-min(r["hole_axis_mm"],r["height_mm"]-r["hole_axis_mm"]))-
                       r["screw_mm"]/2,
                   upper_rail_to_front_corner=plan["upright_mm"]-plan["bearing_mm"][-1]-hw["offset_mm"]-reach,
                   upper_rail_to_rear_grip=plan["depth_mm"]-hw["grip_mm"]-max(
                       trimesh.load_mesh(ROOT/"parts"/data["short_"+side+"_source"]/"3dpr.stl").bounds[1,0]
                       for side in ("left","right")),
                   gauge_to_stop=r["stop_face_mm"]-jig["reach_mm"],

                   rear_clearance=plan["depth_mm"]-r["stop_face_mm"]-r["stop_thickness_mm"])
    if min(margins.values()) <= 0 or r["front_mm"] != 0 or jig["web_mm"]>r["projection_mm"]:
        raise ValueError(f"Check fit {margins}")
    # Verify both hands, including the unused plate bores opposite the edge screws.
    for key in hw["bracket_names"]:
        ref = trimesh.load_mesh(HARDWARE/(hw[key]+".stl"))
        radius = hw["channel_mm"]/2+hw["wall_mm"]
        off = hw["offset_mm"]
        arm = hw["brace_offset_mm"] if "brace" in key else off
        depth = hw["plate_mm"]+hw["grip_mm"]
        if "brace" in key:
            depth = hw["brace_depth_mm"]
        elif "corner" in key:
            depth = hw["front_corner_depth_mm"]
        wide = arm*(2 if key=="tee" else 1)+2*radius
        if not ref.is_volume or not np.allclose(ref.extents,[wide,arm+2*radius,depth]):
            raise ValueError(f"Check bracket reference {key}")
        # Confirm the through bore at the inside face of the tab on both hands.
        axis = 0 if key.endswith("_mirror") else 1
        side = ref.vertices[np.isclose(ref.vertices[:,axis],-hw["channel_mm"]/2)][:,[1-axis,2]]
        edge_key = "tee" if key=="tee" else ("rear" if "brace" in key else "front")
        edge = (0,hw["plate_mm"]+hw[edge_key+"_edge_setback_mm"])
        if not len(side) or abs(2*np.linalg.norm(side-edge,axis=1).min()-hw["bore_mm"])>.01:
            raise ValueError(f"Check edge screw setback for {key}")
        centres = [(off,0),(0,off)]
        if key=="tee":
            centres.append((-off,0))
        if "brace" in key:
            centres.extend(((arm,0),(0,arm)))
        plane = ref.vertices[np.isclose(ref.vertices[:,2],hw["plate_mm"]),:2]
        for centre in centres:
            bore = 2*np.linalg.norm(plane-centre,axis=1).min()
            if abs(bore-hw["bore_mm"])>.01:
                raise ValueError(f"Unexpected {key} through bore at {centre}")
    boards = []
    for item in items:
        if item["role"]=="board":
            centre = np.asarray(item["matrix"])[:3,3]+np.array(item["size"])/2
            boards.append(trimesh.creation.box(item["size"]).apply_translation(centre))
    # Test all installed short and full runners against the actual unmodified grip meshes.
    runners = [trimesh.load_mesh(ROOT/i["mesh"]).apply_transform(i["matrix"])
               for i in items if i["role"]=="rail"]
    for item in items:
        if item["role"]!="bracket":
            continue
        bracket = trimesh.load_mesh(ROOT/item["mesh"]).apply_transform(item["matrix"])
        if not np.isclose(np.linalg.det(np.array(item["matrix"])[:3,:3]),1):
            raise ValueError("Bracket handedness must match the print file")
        for rail in runners:
            if np.all(bracket.bounds[0]<rail.bounds[1]) and np.all(bracket.bounds[1]>rail.bounds[0]):
                common = trimesh.boolean.intersection([rail,bracket],engine="manifold")
                if not common.is_empty and abs(common.volume)>.01:
                    raise ValueError("Bracket grip intersects runner")
        for board in boards:
            if np.all(bracket.bounds[0]<board.bounds[1]) and np.all(bracket.bounds[1]>board.bounds[0]):
                common = trimesh.boolean.intersection([board,bracket],engine="manifold")
                if not common.is_empty and abs(np.einsum("ij,ij->",common.triangles[:,0],common.triangles_cross)/6)>.01:
                    raise ValueError("Bracket grip intersects MDF")
    # Test a full pair, then check the two upper outer bays for a single retained stop.
    rails = runners[:2]
    for bay in range(plan["bays"]):
        end = 2*plan["rows"]*(bay+1)
        for side,m in enumerate(runners[end-2:end]):
            short = (bay==0 and side==0) or (bay==plan["bays"]-1 and side==1)
            expected = (plan["depth_mm"]-hw["grip_mm"]-hw["runner_end_gap_mm"] if short
                        else r["stop_face_mm"]+r["stop_thickness_mm"])
            if not np.isclose(m.bounds[1,1],expected):
                raise ValueError("Check the top outside runner pair")
    first = next(i for i in items if i["role"]=="body")
    box = trimesh.util.concatenate(meshes).apply_transform(first["matrix"])
    # Constant-section rails run along Y. Check XZ at every vertex below the lip
    # and the rear plane. This covers continuous forward translation to removal.
    z = t+plan["bearing_mm"][0]
    below = box.vertices[box.vertices[:,2]<z-0.001]
    if below[:,0].min()<t+r["projection_mm"] or below[:,0].max()>t+span-r["projection_mm"]:
        raise ValueError("Container catches a rail below the lip")
    if abs(box.bounds[1,1]-plan["depth_mm"])>.001:
        raise ValueError("Lid must finish flush at rear")
    # Recessed stops contact the body just below the bearing, leaving the lip above.
    for side in (1,-1):
        edge = t if side==1 else t+span
        distance = (box.vertices[:,0]-edge)*side
        rear = box.vertices[(distance<=r["stop_projection_mm"]) &
                            (box.vertices[:,2]<=z-r["stop_drop_mm"]+.001),1]
        if abs(max(rear)-r["stop_face_mm"])>.001:
            raise ValueError("Rear body must meet the stop under the lip")
    for rail in rails:
        for travel in (0,tub["deep_mm"]/2,plan["depth_mm"]+1):
            for shape in meshes:
                moved = shape.copy().apply_transform(first["matrix"]).apply_translation([0,-travel,0])
                overlap = trimesh.boolean.intersection([rail,moved],engine="manifold")
                if not overlap.is_empty and abs(np.einsum("ij,ij->",overlap.triangles[:,0],overlap.triangles_cross)/6)>.01:
                    raise ValueError(f"Runner interference at {travel} mm")
    return dict(clearance_mm={k:round(v,4) for k,v in margins.items()},
                checked_confirmat_screws=sum(i["role"]=="screw" for i in items),
                checked_brackets=sum(i["role"]=="bracket" for i in items),
                travel_checked_mm=[0,tub["deep_mm"]/2,plan["depth_mm"]+1],
                container_depth_mm=tub["deep_mm"],reference_depth_mm=tub["reference_depth_mm"],
                front_projection_mm=tub["deep_mm"]-plan["depth_mm"],
                scope="OOMP estimated shell adjusted for reported depth with intact front tab. Nominal dimensions, no physical load test.",
                layout=plan)


def build(**kwargs):
    items = kwargs.get("items", [])
    BUILD.mkdir(parents=True,exist_ok=True)
    for folder,data in items:
        if data["oobb_type"] != "drawer_cabinet":
            continue
        meshes = container_mesh(**data)
        pieces = install(folder=folder,data=data)
        result = verify(data=data,items=pieces,meshes=meshes)
        (folder/"checks.json").write_text(json.dumps(result,indent=2))
        cuts = cut_list(**data)
        write_csv(folder/"cut_list.csv",cuts)
        write_csv(folder/"saw.csv",data["layout"]["saw"]+data["layout"]["offcut"])
        print(folder.name, data["layout"]["capacity"],"positions")

