"""Bench fixtures, coordinates in mm. Origin at the outside MDF corner."""
from pathlib import Path
import hashlib
import math
import json
import numpy as np
import trimesh
import oobb

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT/"source_file/corner_clamp"


def body():
    return dict(components=[],components_objects=[],components_string=[])


def bore(thing, p, r, length, rot=(0,0,0)):
    oobb.append_full(thing,type="negative",shape="oobb_cylinder",pos=list(p),
                     radius=r,depth=length,rot=list(rot))


def raw(thing, source, cut=False):
    name = "corner_profile_"+hashlib.sha256(source.encode()).hexdigest()[:8]
    oobb.append_full(thing,type="negative" if cut else "positive",shape="raw_scad",module=name,
                     source=f"module {name}() {{ {source} }}")


def grid(**kwargs):
    """Use the 2-wide OOBB plate pattern on each uninterrupted face."""
    d = kwargs["tool"]
    t = kwargs["stock_mm"]
    pitch = d["pitch_mm"]
    half = pitch/2
    axis = d["axis_mm"]
    start = t+d["beam_mm"]/2
    margin = d["end_margin_mm"]
    n = int((t+d["back_mm"]-d["jaw_width_mm"]-2*margin)//pitch)+1
    rows = []
    def patch(name,count,centre,along,across,depth):
        for i in range(1-count,count):
            for j in (-1,0,1):
                size = "m6" if (i+count-1)%2==0 and j else "m3"
                pt = np.array(centre)+half*(i*np.array(along)+j*np.array(across))
                rows.append(dict(region=name,centre_mm=pt.round(5).tolist(),hole=size,depth_mm=depth))
    centre = t-margin-(n-1)*half
    for a,b in (([1,0],[0,1]),([0,1],[1,0])):
        for name,pos,count,depth in (("arm",centre,n,d["web_mm"]),("fixed jaw",start,1,d["wall_depth_mm"])):
            patch(name,count,axis*np.array(a)+pos*np.array(b),b,a,depth)
    mid = (axis+start)/2
    patch("bridge",d["diagonal_columns"],[mid,mid],np.array([1,-1])/math.sqrt(2),
          np.array([1,1])/math.sqrt(2),d["web_mm"])
    return rows


def frame(**kwargs):
    from working_drawer import rounded, block
    d = kwargs["tool"]
    t = kwargs["stock_mm"]
    a,w,h = d["axis_mm"],d["beam_mm"],d["web_mm"]
    b,j,r = d["back_mm"],d["jaw_width_mm"],d["radius_mm"]
    z,l = d["jaw_axis_mm"],d["wall_depth_mm"]
    thing = body()
    for swap in (False,True):
        def xy(x,y):
            return (y,x) if swap else (x,y)
        for start,end,depth in ((-b,t+w,h),(-b,j-b,l),(t,t+w,l)):
            rounded(thing,pos=(*xy(a-w/2,start),0),size=(*xy(w,end-start),depth),radius=r)
        mid = j/2-b
        # The open slot follows the nut flats. The point at its bottom sets bolt height.
        clearance = d["nut_slot_mm"]
        side = d["nut_depth_mm"]
        floor = z-d["nut_flat_mm"]/math.sqrt(3)
        # Let the nut slide down from the open end into a captive OOBB hex seat.
        oobb.append_full(thing,shape="oobb_nut",type="negative",radius_name="m6",
                         depth=side,overhang=True,
                         pos=[*xy(a,mid+(-1 if swap else 1)*side/2),z],
                         rot=[0,90,0] if swap else [90,90,0])
        block(thing,(*xy(a-clearance/2,mid-side/2),floor),(*xy(clearance,side),l-floor+1),True)
        rot = (0,90,0) if swap else (-90,0,0)
        bore(thing,(*xy(a,mid-(j+2)/2),z+(j+2)/2),d["guide_radius_mm"],j+2,rot)
    # A diagonal OOBB tie leaves both bracket arms exposed.
    start = t+w/2
    raw(thing,f"hull() {{ translate([{a},{start},0]) cylinder(r={w/2},h={h}); "
              f"translate([{start},{a},0]) cylinder(r={w/2},h={h}); }}")
    for point in grid(**kwargs):
        oobb.append_full(thing,type="negative",shape="oobb_hole",radius_name=point["hole"],
                         pos=[*point["centre_mm"],-1],depth=point["depth_mm"]+2)
    return thing


def pad(**kwargs):
    from working_drawer import rounded
    role = kwargs.get("role","shoe")
    d = kwargs["tool"]
    w,h = d["pad_width_mm"],d["pad_height_mm"]
    length = d["shoe_mm"] if role=="shoe" else d["keeper_mm"]
    x = d["keeper_offset_mm"]
    thing = body()
    rounded(thing,pos=(-w/2,-h/2,0),size=(w,h,length),radius=d["radius_mm"])
    for u in (-x,x):
        bore(thing,(u,0,length/2),d["keeper_bore_mm"]/2,length+2)
        if role=="keeper":
            oobb.append_full(thing,shape="oobb_nut",type="negative",radius_name="m3",
                depth=d["keeper_seat_mm"]+1,pos=[u,0,length-d["keeper_seat_mm"]],
                rot=[0,0,90],overhang=True)
        else:
            head,clear = d["countersink_mm"]/2,d["recess_mm"]
            bore(thing,(u,0,0),head,2*clear+.02)
            oobb.append_full(thing,type="negative",shape="oobb_cylinder",radius_1=head,
                radius_2=0.01,depth=head,pos=[u,0,clear+head/2])
    if role=="shoe":
        jam = 2*d["nut_thickness_mm"]+d["jam_clearance_mm"]
        bore(thing,(0,0,length-jam/2+0.5),d["jam_radius_mm"],jam+1)
        well = jam+d["tip_well_mm"]
        bore(thing,(0,0,length-well/2+.5),d["guide_radius_mm"],well+1)
    else:
        bore(thing,(0,0,length/2),d["guide_radius_mm"],length+2)
    return thing


def quick(**kwargs):
    from working_drawer import block
    role = kwargs["role"]
    d,hw = kwargs["tool"],kwargs["hardware"]
    w,r = d["slot_width_mm"]/2,d["neck_opening_mm"]/2
    wall,depth = d["cheek_mm"],d["slot_depth_mm"]
    reach = hw["brace_depth_mm"]-hw["plate_mm"]+d["grip_gap_mm"]
    stop = d["stop_mm"]
    length = d["jaw_end_mm"]-reach
    support = w+wall
    thing = body()
    # Print on the closed end so both retaining hooks grow vertically.
    if role=="coupon":
        length = d["coupon_mm"]
        stop = 0
        block(thing,(-support,-wall,0),(2*support,wall,length))
    else:
        outer = role=="outside"
        a,b = (d["outside_half_mm"],d["outside_back_mm"]) if outer else (d["inside_half_mm"],d["inside_back_mm"])
        tip = -b
        flank = tip-a if outer else tip+a
        points = [[-a,0],[a,0],[a,flank],[0,tip],[-a,flank]]
        raw(thing,f"linear_extrude(height={length}) polygon({points});")
        block(thing,(-support,-wall,0),(2*support,wall+depth+wall,stop))
        bore(thing,(0,-b/2,length/2),d["guide_hole_mm"]/2,length+2)
    for sign in (-1,1):
        block(thing,(-support if sign<0 else w,-wall,0),(wall,depth+2*wall,length))
        block(thing,(-support if sign<0 else r,depth,0),(support-r,wall,length))
    return thing


def make(**kwargs):
    from working_drawer import export_stl
    folder,data = kwargs["folder"],kwargs["data"]
    d = data["tool"]
    checks = {}
    for role,count in d["pieces"].items():
        stem = "3dpr" if role in ("outside","frame") else role
        file = folder/(stem+".scad")
        if role in ("wheel","cap"):
            src = SOURCE/(role+".scad")
            if hashlib.sha256(src.read_bytes()).hexdigest()!=d[role+"_sha256"]:
                raise ValueError("Clamp wheel reference changed")
            file.write_bytes(src.read_bytes())
        else:
            recipe = frame if role=="frame" else pad if role in ("keeper","shoe") else quick
            thing = recipe(role=role,**data)
            oobb.opsc_make_object(str(file),thing["components"],mode="3dpr",resolution=64)
            source = file.read_text(encoding="utf8")
            for line in source.splitlines():
                if line.startswith("use <../scad_reference/corner_profile_"):
                    source = source.replace(line,(folder/line.split("<")[1].split(">")[0]).read_text())
            file.write_text(source,encoding="utf8")
        mesh = export_stl(folder,stem)
        if not mesh.is_volume or mesh.body_count!=1 or abs(mesh.bounds[0,2])>.001:
            raise ValueError(f"Check {role} print orientation or mesh {mesh.bounds}")
        checks[role]=dict(file=stem+".stl",quantity=count,dimensions_mm=mesh.extents.round(3).tolist())
    result = dict(pieces=checks)
    if d["kind"]=="screw":
        holes = grid(**data)
        mesh = trimesh.load_mesh(folder/"3dpr.stl")
        for point in holes:
            radius = d["grid_radius_mm" if point["hole"]=="m6" else "small_grid_radius_mm"]
            x,y = point["centre_mm"]
            ring = np.isclose(np.linalg.norm(mesh.vertices[:,:2]-[x,y],axis=1),radius,atol=.001)
            for level in (0,point["depth_mm"]):
                if np.count_nonzero(ring & np.isclose(mesh.vertices[:,2],level))<32:
                    raise ValueError(f"Incomplete OOBB hole at {point}")
        result.update(grid=holes,hole_count={k:sum(p["hole"]==k for p in holes) for k in ("m6","m3")})
    (folder/"checks.json").write_text(json.dumps(result,indent=2))
