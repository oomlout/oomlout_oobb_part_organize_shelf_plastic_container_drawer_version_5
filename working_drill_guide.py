"""Circular bracket drill jig. The bushing shoulder prints against the bed."""
import math
import json
from pathlib import Path

import numpy as np
import oobb
import trimesh


def thread_radii(**kwargs):
    d = kwargs.get("drill", {})
    root = d["thread_major_mm"]/2 + d["thread_radial_allowance_mm"]
    height = d["thread_pitch_mm"]/(2*math.tan(math.radians(d["flank_angle_deg"]/2)))
    return root, root-5*height/8


def edge_lands(**kwargs):
    """Project the portion of each real tab that enters the end of the edge guide."""
    import shapely
    from shapely.geometry import Point, Polygon
    d = kwargs["drill"]
    hw = kwargs["hardware"]
    source = kwargs.get("source",Path(__file__).resolve().parent/"source_file/hardware")
    radius = d["boss_mm"]/2-d["edge_chamfer_mm"]
    rim = Point(0,0).buffer(radius,quad_segs=d["segments"]//2)
    reach = hw["channel_mm"]/2+hw["wall_mm"]
    theta = math.radians(d["tee_rotation_deg"])
    c,s = math.cos(theta),math.sin(theta)
    profiles = []
    for key in d["supported_brackets"]:
        if key=="tee":
            dist = hw["plate_mm"]+hw["tee_edge_setback_mm"]
            axes = [[c,0,-s,dist*s],[-s,0,-c,dist*c],[0,1,0,reach]]
        else:
            dist = hw["plate_mm"]+hw["front_edge_setback_mm"]
            if key.endswith("_mirror"):
                axes = [[0,-1,0,0],[0,0,-1,dist],[1,0,0,reach]]
            else:
                axes = [[0,0,-1,dist],[-1,0,0,0],[0,1,0,reach]]
        bracket = trimesh.load_mesh(source/(hw[key]+".stl")).apply_transform(axes+[[0,0,0,1]])
        band = bracket.slice_plane([0,0,d["fence_depth_mm"]],[0,0,-1])
        # Use the exterior silhouette so a screw bore cannot become an extra pin.
        patches = shapely.polygons(band.triangles[:,:,:2])
        profile = shapely.union_all(patches[shapely.area(patches)>1e-9],grid_size=.0001)
        profiles.extend(Polygon(p.exterior) for p in shapely.get_parts(profile) if p.area>.001)
    # Past the thin tab, reserve the full MDF half-plane as well.
    if d["fence_depth_mm"] > reach-kwargs["stock_mm"]/2:
        side = kwargs["stock_mm"]/2
        setback = hw["front_edge_setback_mm"]
        profiles.append(shapely.box(-2*radius,-2*radius,setback,side))
        profiles.append(shapely.box(-2*radius,-2*radius,side,setback))
        panel = shapely.box(-2*radius,-2*radius,2*radius,hw["tee_edge_setback_mm"])
        from shapely.affinity import rotate
        profiles.append(rotate(panel,-d["tee_rotation_deg"],origin=(0,0)))
    pocket = shapely.union_all(profiles).buffer(d["fence_clearance_mm"])
    free = rim.difference(pocket)
    fillet = d["pad_radius_mm"]
    return free.buffer(-fillet).buffer(fillet).simplify(.005)


def get_drawer_drill_guide(thing, **kwargs):
    d = kwargs.get("drill", {})
    hw = kwargs.get("hardware", {})
    boss = d["boss_mm"]/2
    top, nub = d["shoulder_height_mm"], d["nub_mm"]/2
    major, minor = thread_radii(**kwargs)
    lead, depth = d["lead_mm"], d["thread_depth_mm"]
    throat = d["bit_clearance_mm"]/2
    relief = major + d["thread_radial_allowance_mm"]
    taper = (relief-throat)*math.tan(math.radians(d["roof_angle_deg"]))
    if not (minor>throat and depth+d["relief_mm"]+taper<top and nub>throat):
        raise ValueError("Check guide thread runout, throat and pilot length")

    def cylinder(z0,z1,radius,*,end_radius=None,y=0,cut=False):
        args = dict(radius=radius) if end_radius is None else dict(radius_1=radius,radius_2=end_radius)
        oobb.append_full(thing,shape="oobb_cylinder",type="negative" if cut else "positive",
                         depth=z1-z0,pos=[0,y,(z0+z1)/2],**args)

    # Uninterrupted knurl and flat seating face.
    n = 2*d["knurl_count"]
    rows = 2*d["knurl_rows"]
    bevel = d["edge_chamfer_mm"]
    profile = f"""
      let(n={n}, rows={rows}, h={top}, r={boss}, b={bevel}, cut={d["knurl_depth_mm"]}) {{
        vertices = [for(j=[0:rows+2],i=[0:n-1]) let(
             a=360*i/n,rr=(j==0 || j==rows+2)?r-b:r-((i+j)%2)*cut,
             z=j==0?0:j==rows+2?h:b+(h-2*b)*(j-1)/rows) [rr*cos(a),rr*sin(a),z]];
        faces = concat([[for(i=[0:n-1]) i],[for(i=[n-1:-1:0]) ix(i,rows+2,n)]],
           [for(j=[0:rows+1],i=[0:n-1]) let(a=ix(i,j,n),b0=ix(i,j+1,n),c=ix(i+1,j+1,n),e=ix(i+1,j,n))
                each ((i+j)%2==0 ? [[a,b0,c],[a,c,e]] : [[a,b0,e],[b0,c,e]])]);
        polyhedron(vertices,faces,convexity=10);
      }}
    """
    thing["grip"] = profile
    cylinder(top-.5,top+d["nub_length_mm"],nub)
    import shapely
    if d["mode"]=="face":
        # The T and both front L arms share the same straight channel.
        from working_drawer import rounded
        reach = hw["channel_mm"]/2+hw["wall_mm"]
        a = reach+d["fence_clearance_mm"]
        source = Path(__file__).resolve().parent/"source_file/hardware"
        tee = trimesh.load_mesh(source/(hw["tee"]+".stl"))
        xy = tee.vertices[:,:2]-[hw["offset_mm"],0]
        faces = shapely.polygons(xy[tee.faces][:,:,::-1])
        hull = shapely.union_all(faces[shapely.area(faces)>1e-8],grid_size=.0001)
        profile = shapely.Polygon(max(shapely.get_parts(hull),key=lambda p:p.area).exterior)
        from shapely.affinity import scale
        pocket = profile.union(scale(profile,xfact=-1,yfact=1,origin=(0,0))).buffer(d["fence_clearance_mm"])
        # Protect the full stock width including wall grips past the free tip.
        panel = kwargs["stock_mm"]/2+d["stock_clearance_mm"]
        clearance = shapely.box(-a,-boss,a,a).union(shapely.box(-panel,-boss,panel,boss))
        rim = shapely.Point(0,0).buffer(boss-bevel,quad_segs=d["segments"]//2)
        fillet = d["pad_radius_mm"]
        land = rim.difference(pocket.union(clearance)).buffer(-fillet).buffer(fillet).simplify(.005)
        rounded(thing,pos=(-a-2,a,top-.5),size=(2*a+4,boss-bevel-a-4,d["end_stop_mm"]+.5),radius=1)
    else:
        land = edge_lands(**kwargs)
    if land.is_empty or not land.is_valid:
        raise ValueError("Check the projected bracket clearances")
    for patch in shapely.get_parts(land):
        if patch.interiors:
            raise ValueError("Unexpected opening in bearing surface")
        points = np.array(patch.exterior.coords[:-1]).round(5).tolist()
        thing["grip"] += (f'translate([0,0,{top-.5}]) linear_extrude(height={d["fence_depth_mm"]+.5}) '
                          f'polygon(points={points});\n')

    # Keep the thread out of the first two layers. The flat bed land supports the bush.
    bed = d["bed_relief_mm"]
    cylinder(-1,bed,major+bed,cut=True)
    cylinder(bed,bed+lead,major+bed,end_radius=minor,cut=True)
    cylinder(depth,depth+d["relief_mm"],relief,cut=True)
    cylinder(depth+d["relief_mm"],depth+d["relief_mm"]+taper,relief,end_radius=throat,cut=True)
    cylinder(depth,top+d["nub_length_mm"]+1,throat,cut=True)


def thread_cut(**kwargs):
    """Close a helical polyhedron with planar end rings beyond the working thread."""
    path = kwargs.get("path", Path("3dpr.scad"))
    d = kwargs.get("drill", {})
    body = path.read_text(encoding="utf8")
    body = body.replace("union() {", "union() {"+kwargs["grip"],1)
    major, minor = thread_radii(**kwargs)
    # Four landmarks per pitch. Join the seam to the next turn, without a radial step.
    # The first and last partial turns terminate away from the active flanks.
    path.write_text(f"""// Right-hand internal metric thread. Dimensions in mm.
function ix(i,j,n) = (i%n)+j*n;
pitch = {d['thread_pitch_mm']};
root = {major};
crest = {minor};
n = {d['segments']};
depth = {d['thread_depth_mm']};
runout = {d['relief_mm']};
module thread_tool() {{
    phase = [1/16, 6/16, 10/16, 15/16];
    radius = [root, crest, crest, root];
    rows = (ceil((depth+runout)/pitch)+4)*4;
    function idx(i,j) = i==n ? (j+4)*n : j*n+i;
    function ring(i,j) = let(a=360*i/n, r=radius[j%4])
        [r*cos(a),r*sin(a),pitch*(floor(j/4)-2+phase[j%4]+i/n)];
    points = [for(j=[0:rows-1],i=[0:n-1]) ring(i,j)];
    // The seam uses four extra steps at each end, so cap along each helical boundary.
    last = (rows-1)*n;
    faces = concat(
        [for(j=[0:rows-2],i=[0:n-1]) if(i<n-1 || j<rows-5)
            each [[idx(i,j),idx(i,j+1),idx(i+1,j+1)],
                  [idx(i,j),idx(i+1,j+1),idx(i+1,j)]]],
        [for(j=[0:3]) each
            [[n-1,(j+1)*n,j*n],[last,last+n-1-(j+1)*n,last+n-1-j*n]]],
        [for(i=[0:n-1]) each
            [[len(points),i,(i+1)%n],
             [len(points)+1,last+(i+1)%n,last+i]]]);
    polyhedron(concat(points,[[0,0,-3*pitch],[0,0,depth+4*pitch]]),faces,convexity=32);
}}
difference() {{
  union() {{
{body}
  }}
  intersection() {{
    thread_tool();
    translate([0,0,-1]) cylinder(r=root+1,h=depth+1+runout/2,$fn=n);
  }}
}}
""",encoding="utf8")


def check_print(**kwargs):
    d = kwargs.get("drill", {})
    hw = kwargs.get("hardware", {})
    mesh = kwargs["mesh"]
    major,minor = thread_radii(**kwargs)
    if mesh.euler_number!=0 or not np.allclose(mesh.extents,
            [d["boss_mm"],d["boss_mm"],d["shoulder_height_mm"]+max(d["nub_length_mm"],d["fence_depth_mm"])],atol=.001):
        raise ValueError("Check the through bore, round grip and jig envelope")
    # Check a complete turn at a fixed angle and the sign of the thread lead.
    v = mesh.vertices
    radial = np.linalg.norm(v[:,:2],axis=1)
    z = v[:,2]
    band = (z>d["lead_mm"]+1)&(z<d["thread_depth_mm"]-1)&(radial<major+.1)
    phase = (z[band]/d["thread_pitch_mm"]-np.arctan2(v[band,1],v[band,0])/(2*math.pi))%1
    target = np.interp(phase,[0,1/16,6/16,10/16,15/16,1],[major,major,minor,minor,major,major])
    tip = radial[np.isclose(z,d["shoulder_height_mm"]+d["nub_length_mm"]) & (radial<d["nub_mm"])]
    if (not np.allclose([tip.min(),tip.max()],[d["bit_clearance_mm"]/2,d["nub_mm"]/2],atol=.001)
        or not band.any() or np.ptp(radial[band])<major-minor-.01
        or not np.allclose(radial[band],target,atol=.002)):
        raise ValueError("Check the locating nub and internal thread profile")
    gaps = dict(nub_radial=(hw["bore_mm"]-d["nub_mm"])/2,
                nub_floor=hw["plate_mm" if d["mode"]=="face" else "wall_mm"]-d["nub_length_mm"],
                bit_radial=(d["bit_clearance_mm"]-d["bit_mm"])/2,
                nub_wall=(d["nub_mm"]-d["bit_clearance_mm"])/2)
    if min(gaps.values())<=0:
        raise ValueError(f"Guide clearance {gaps}")
    opening = radial[np.isclose(z,0)].min()
    if not np.isclose(opening,major+d["bed_relief_mm"],atol=.002):
        raise ValueError("Check the underside of the thread for a first-layer restriction")
    extra = {}
    if d["mode"]=="edge":
        # Section the exported mesh across both end returns in the T tab frame.
        turn = trimesh.transformations.rotation_matrix(math.radians(d["tee_rotation_deg"]),[0,0,1])
        planar = mesh.copy().apply_transform(turn)
        line = planar.section(plane_origin=[0,d["tee_end_check_mm"],0],plane_normal=[0,1,0])
        ends = line.vertices[line.vertices[:,2] > d["shoulder_height_mm"]+d["fence_depth_mm"]-.01,0]
        widths = []
        for sign in (-1,1):
            half = sign*ends[sign*ends>0]
            space = half.min()-d["tee_span_mm"]/2
            if abs(space-d["fence_clearance_mm"])>.02 or np.ptp(half)<d["tee_end_min_wall_mm"]:
                raise ValueError("T tab end is not captured")
            widths.append(round(float(np.ptp(half)),3))
        extra["tee_end_wall_mm"] = widths
    return dict(**extra,clearance_mm={k:round(v,4) for k,v in gaps.items()},
                bed_opening_mm=round(float(2*opening),3),roof_angle_deg=d["roof_angle_deg"],
                thread_diameters_mm=[round(2*minor,4),2*major],right_hand_pitch_mm=d["thread_pitch_mm"],
                physical_fit_verified=False)


def check_installation(**kwargs):
    data = kwargs.get("data", {})
    items = kwargs.get("items", [])
    root = kwargs.get("root", Path.cwd())
    build = kwargs.get("build", root/"build/drawer")
    edge = data["drill"]
    guides = {}
    for key in ("face_source","drill_source"):
        directory = root/"parts"/data[key]
        guides[key] = trimesh.load_mesh(directory/"3dpr.stl")
    width, height = data["layout"]["width_mm"], data["layout"]["height_mm"]
    # Test before any cosmetic hardware is fitted. Align the fences with the arm ends.
    targets = []
    for item in items:
        if item["role"]=="board":
            board = trimesh.creation.box(item["size"])
            targets.append(board.apply_translation(np.array(item["matrix"])[:3,3]+np.array(item["size"])/2))
        elif item["role"] in ("bracket","rail"):
            targets.append(trimesh.load_mesh(root/item["mesh"]).apply_transform(item["matrix"]))
    checked = 0
    seat_number = 0
    contact = {}
    hw = data["hardware"]
    samples = []
    for item in items:
        if item["role"]=="bracket":
            kind = item["name"]
            joint = np.array(item["matrix"])[:3,3]
            bracket = trimesh.load_mesh(root/item["mesh"]).apply_transform(item["matrix"])
        if item["role"]!="seat":
            continue
        seat_number += 1
        if kind not in edge["supported_brackets"]:
            continue
        mount = np.array(item["matrix"])
        p,axis = mount[:3,3],-mount[:3,2]
        is_face = abs(axis[1])>.5
        key = "face_source" if is_face else "drill_source"
        folder = root/"parts"/data[key]
        guide = guides[key]
        forward = np.array([0,1 if p[1]<data["layout"]["depth_mm"]/2 else -1,0])
        if is_face:
            arm = p-joint
            direction = arm/np.linalg.norm(arm)
            placement = "face"
        elif kind=="tee":
            angle = math.radians(edge["tee_rotation_deg"])
            outward = -forward
            direction = math.cos(angle)*outward-math.sin(angle)*np.cross(outward,axis)
            placement = "tee"
        else:
            outside = np.array([-1 if p[0]<width/2 else 1,0,0])
            direction = outside if np.dot(np.cross(outside,axis),-forward)>.5 else -forward
            placement = "corner"
        pose = np.eye(4)
        pose[:3,:3] = np.column_stack((np.cross(direction,axis),direction,axis))
        pose[:3,3] = p-edge["shoulder_height_mm"]*axis
        disc = guide.copy().apply_transform(pose)
        # Central contact on the complete flat disc outside the bracket countersink.
        import shapely
        def seat(mesh,normal):
            points = (mesh.vertices-p)@pose[:3,:3]
            on_face = np.abs(points[:,2])<.001
            mask = on_face[mesh.faces].all(axis=1)&(mesh.face_normals@axis*normal>.999)
            triangles = points[mesh.faces[mask],:2]
            return shapely.union_all(shapely.polygons(triangles))
        disk = shapely.Point(0,0).buffer(edge["bearing_mm"]/2,quad_segs=64)
        area = seat(bracket,-1).intersection(seat(disc,1)).intersection(disk).area
        if area<edge["minimum_contact_mm2"]:
            raise ValueError(f"Insufficient bearing area at {p}: {area} mm2")
        contact.setdefault(placement,[]).append(round(area,2))
        placed = disc
        # Keep every validated position in the same order as the cabinet's brackets.csv.
        samples.append(dict(seat_number=seat_number,part=folder.name,pose=pose.tolist(),fence=placement,kind=kind,centre=p.tolist(),joint=joint.tolist()))
        for part in targets:
            if np.all(np.minimum(placed.bounds[1],part.bounds[1])-np.maximum(placed.bounds[0],part.bounds[0])>.001):
                common = trimesh.boolean.intersection([placed,part],engine="manifold")
                if not common.is_empty and abs(np.einsum("ij,ij->",common.triangles[:,0],common.triangles_cross)/6)>.001:
                    raise ValueError(f"Drill guide fouls assembly at {p}")
        checked += 1
    (build/"drill_setups.json").write_text(json.dumps(samples))
    for key in ("face_source","drill_source"):
        path = root/"parts"/data[key]/"checks.json"
        result = json.loads(path.read_bytes())
        result["bearing_contact"] = {k:dict(positions=len(v),min_mm2=min(v),max_mm2=max(v))
                                     for k,v in contact.items() if (k=="face")==(key=="face_source")}
        path.write_text(json.dumps(result,indent=2))
    d = edge
    # Illustrative steel sleeve only. The shank uses the pitch envelope for display.
    bore, head = d["bit_mm"]/2, d["illustrative_head_mm"]/2
    length, shank = d["illustrative_head_height_mm"], thread_radii(drill=d)[1]-d["thread_radial_allowance_mm"]
    outline = [(bore,-length),(head-.5,-length),(head,-length+.5),(head,-.5),
               (head-.5,0),(shank,0),(shank,d["thread_depth_mm"]),(bore,d["thread_depth_mm"]),(bore,-length)]
    bush = trimesh.creation.revolve(outline,sections=2*d["segments"])
    xy = bush.vertices[:,:2]
    knurl = np.isclose(np.linalg.norm(xy,axis=1),head)
    xy[knurl] *= (1+.015*np.cos(d["segments"]*np.arctan2(xy[knurl,1],xy[knurl,0])))[:,None]
    bush.export(build/"bushing.stl")
    return checked
