"""Workshop assemblies in a common corner frame. Z points into the panel ends."""
from pathlib import Path
import os
import math
import json
import shutil
import numpy as np
import trimesh
from working_cabinet import ROOT,BUILD,HARDWARE,pose
from working_corner_tools import SOURCE

COLOUR = dict(teal="#00b1b7",black="#292d33",yellow="#fec601",board="#c79b70",
              steel="#a2adb5",blue="#18578c",body="#bdd8df")
Z = np.array([0,0,1])


def transform(**kwargs):
    pos = kwargs.get("pos",(0,0,0))
    z = np.array(kwargs.get("z",Z),float)
    x = np.array(kwargs.get("x",[1,0,0]),float)
    return pose(*pos,np.column_stack((x,np.cross(z,x),z)))


def item(role, file, mat, shade="teal", move=None, explode=None):
    return dict(role=role,file=Path(file).relative_to(ROOT).as_posix(),matrix=mat.tolist(),shade=shade,
                move=np.array(move).tolist() if move is not None else [0,0,0],explode=np.array(explode).tolist() if explode is not None else [0,0,0])


def cube(role,size,centre,shade="board",**kwargs):
    return dict(role=role,size=size,matrix=pose(*centre).tolist(),shade=shade,
                move=[0,0,0],explode=[0,0,0],**kwargs)


def solid(row, travel=0):
    m = trimesh.load_mesh(ROOT/row["file"]) if "file" in row else trimesh.creation.box(row["size"])
    m.apply_transform(row["matrix"])
    if "pivot" in row:
        travel += row["take_up"] if travel>0 else 0
        m.apply_transform(trimesh.transformations.rotation_matrix(
            2*math.pi*travel/row["pitch"],row["move"],row["pivot"]))
    return m.apply_translation(np.array(row["move"])*travel)


def overlap(a,b):
    if np.any(np.minimum(a.bounds[1],b.bounds[1])-np.maximum(a.bounds[0],b.bounds[0])<.002):
        return 0
    c = trimesh.boolean.intersection([a,b],engine="manifold")
    if c.is_empty:
        return 0
    return abs(np.einsum("ij,ij->",c.triangles[:,0],c.triangles_cross)/6)


def bench(**kwargs):
    data = kwargs["data"]
    t = data["stock_mm"]
    hw = data["hardware"]
    length = kwargs.get("length",160)
    depth = kwargs.get("depth",105)
    rows = []
    rows.append(cube("cap board",[length,t,depth],[length/2,t/2,depth/2]))
    rows.append(cube("upright",[t,length-t,depth],[t/2,(length+t)/2,depth/2]))
    front = kwargs.get("front",False)
    key = "corner" if front else "brace"
    rows.append(item("front L" if front else "rear brace",HARDWARE/(hw[key]+".stl"),pose(t/2,t/2,-hw["plate_mm"])))
    return rows


def drives(**kwargs):
    folder = kwargs["folder"]
    d = kwargs["data"]["tool"]
    a,h = d["axis_mm"],d["jaw_axis_mm"]
    offset = d["web_mm"]+d["bridge_gap_mm"]
    rows = []
    rows.append(item("frame",folder/"3dpr.stl",pose(0,0,-offset)))
    pocket = 2*d["nut_thickness_mm"]+d["jam_clearance_mm"]
    seat = d["shoe_mm"]-pocket
    tip = seat-d["tip_overrun_mm"]
    head = tip+d["drive_length_mm"]
    wheel = head+d["wheel_head_mm"]
    for side in (0,1):
        out = np.array([0,-1,0]) if not side else np.array([-1,0,0])
        tangent = np.cross(Z,out)
        origin = -tangent*a if side else tangent*a
        origin[2] = h-offset
        def add(key,role,z,x=0,reverse=False,nut=False,shift=0):
            path = SOURCE/(d[key]+".stl") if key in ("drive","long","short","m6","m3") else folder/(key+".stl")
            mat = transform(pos=origin+out*z+tangent*x,z=-out if reverse else out,x=Z if nut else tangent)
            colour = "steel" if path.parent==SOURCE else ("black" if key=="keeper" else "yellow")
            rows.append(item(role,path,mat,colour,move=out if role!="tower" else None,explode=out*shift))
            if role in ("drive","wheel","cap","jam","short","wheel_nut"):
                rows[-1].update(pivot=origin.tolist(),pitch=d["drive_pitch_mm"],take_up=d["jam_clearance_mm"])
        add("m6","tower",d["back_mm"]-d["jaw_width_mm"]/2-d["nut_thickness_mm"]/2,nut=True)
        add("drive","drive",tip)
        add("wheel","wheel",wheel,reverse=True,shift=10)
        add("cap","cap",wheel,shift=22)
        for i in (0,1):
            add("m6","jam",seat+i*d["nut_thickness_mm"],shift=-6-i*2)
        add("shoe","shoe",0,shift=-40)
        add("keeper","keeper",d["shoe_mm"],shift=-4)
        for sign in (-1,1):
            x = sign*d["wheel_fixing_mm"]
            add("m3","wheel_nut",wheel-d["wheel_nut_floor_mm"],x,True,True,6)
            add("short","short",wheel+d["wheel_cap_mm"]-d["wheel_screw_mm"],x,shift=35)
            x = sign*d["keeper_offset_mm"]
            add("m3","keeper_nut",d["shoe_mm"]+d["keeper_mm"]-d["keeper_seat_mm"],x,nut=True)
            add("long","long",d["keeper_screw_mm"]+d["recess_mm"],x,reverse=True,shift=-55)
    return rows


def quick_grip(**kwargs):
    folder = kwargs["folder"]
    data = kwargs["data"]
    d = data["tool"]
    t = data["stock_mm"]
    diagonal = np.array([1.,1.,0])/math.sqrt(2)
    cross = np.array([1.,-1.,0])/math.sqrt(2)
    end = d["jaw_end_mm"]
    stop = end-d["stop_mm"]
    length = d["test_length_mm"]
    pad = d["test_thickness_mm"]
    back = stop-d["throat_mm"]
    rows = []
    for inside in (False,True):
        key = "inside" if inside else "outside"
        sign = 1 if inside else -1
        x = -cross*sign
        outward = sign*diagonal
        dist = math.sqrt(2)*t+d["inside_back_mm"] if inside else -d["outside_back_mm"]
        base = diagonal*dist
        file = folder/("inside.stl" if inside else "3dpr.stl")
        rows.append(item(key,file,transform(pos=base+Z*end,z=-Z,x=x),"teal",move=outward/2,explode=Z*36))
        # Fit envelopes only. No claim of a measured moulding or handle.
        for part,size,y,z,shade in (
                ("pad",[d["test_width_mm"],pad,length],pad/2,stop-length/2,"yellow"),
                ("jaw",[d["neck_opening_mm"]-2,18,stop-back],pad+9,(stop+back)/2,"blue"),
                ("head",[23,34,36],pad+14,back-10,"blue")):
            row = cube(part,size,[0,0,0],shade)
            row["matrix"] = transform(pos=base+outward*y+Z*z,z=-Z,x=x).tolist()
            row["move"] = list(outward/2)
            rows.append(row)
    bar = cube("bar",[d["bar_length_mm"],d["bar_width_mm"],d["bar_depth_mm"]],[0,0,0],"black")
    bar["matrix"] = transform(pos=diagonal*(d["bar_length_mm"]/2-d["outside_back_mm"]-55)+Z*(back-d["bar_depth_mm"]/2),x=diagonal).tolist()
    rows.append(bar)
    return rows


def guide_setup(**kwargs):
    sample = kwargs["sample"]
    folder = ROOT/"parts"/sample["part"]
    data = kwargs["data"]
    d = data["drill"]
    to_local = pose(data["layout"]["width_mm"],0,0,[[-1,0,0],[0,0,1],[0,1,0]])
    mat = to_local@sample["pose"]
    rows = []
    rows.append(item("body",folder/"3dpr.stl",mat,"yellow",explode=-mat[:3,2]*25))
    rows.append(item("bush",folder/"bushing.stl",mat,"steel",explode=-mat[:3,2]*52))
    bit = folder/"pilot.stl"
    trimesh.creation.cylinder(radius=d["bit_mm"]/2,height=86,sections=d["segments"]).apply_translation([0,0,-50]).export(bit)
    rows.append(item("pilot",bit,mat,"black",move=mat[:3,2],explode=-mat[:3,2]*68))
    return rows


def write_scene(**kwargs):
    folder = kwargs["folder"]
    rows = kwargs["rows"]
    name = kwargs.get("name","assembled")
    limit = kwargs.get("limit",0)
    focus = kwargs.get("focus",[30,30,0])
    eye = kwargs.get("eye",[-.65,-1.5,-2.5])
    span = kwargs.get("span",300)
    lines = ["// Dimensions in mm. Preview with F5. Set travel for the open position.",
             f"travel = 0; // [0:0.5:{limit}]","explode = 0; // [0:0.1:1]","show_stock = true;"]
    for row in rows:
        if "file" in row:
            rel = os.path.relpath(ROOT/row["file"],folder).replace(chr(92),"/")
            shape = f'import("{rel}",convexity=24);'
        else:
            shape = f'cube({row["size"]},center=true);'
        prefix = "if(show_stock) " if row["role"] in ("cap board","upright","rear brace","front L","tee") else ""
        motion = ""
        displacement = "travel"
        if "pivot" in row:
            displacement = f'(travel>0 ? travel+{row["take_up"]} : 0)'
            motion = (f'translate({row["pivot"]}) rotate(a=360*{displacement}/{row["pitch"]},v={row["move"]}) '
                      f'translate(-{row["pivot"]}) ')
        lines.append(prefix+f'color("{COLOUR[row["shade"]]}") translate({displacement}*{json.dumps(row["move"])}+explode*{json.dumps(row["explode"])}) {motion}multmatrix({json.dumps(row["matrix"])}) {shape}')
    (folder/(name+".scad")).write_text("\n".join(lines)+"\n")
    if name=="assembled":
        (folder/"assembly.scad").write_text("include <assembled.scad>\n")
        (folder/"exploded.scad").write_text("include <assembled.scad>\nexplode=1;\nshow_stock=false;\n")
    return dict(part=folder.name,rows=rows,name=name,focus=focus,eye=eye,span=span,limit=limit)


def verify(**kwargs):
    rows,stock = kwargs["rows"],kwargs["stock"]
    travel = kwargs.get("travel",0)
    solids = [solid(row,travel) for row in rows]
    errors = []
    for i,(piece,a) in enumerate(zip(rows,solids)):
        for component,b in [(r,solid(r)) for r in stock]+list(zip(rows[:i],solids[:i])):
            pair = {piece["role"],component["role"]}
            if pair<=set(("head","jaw","bar","pad")) or pair in ({"jam","drive"},{"drive","tower"},{"keeper_nut","long"},{"short","wheel_nut"}):
                continue
            volume = overlap(a,b)
            if volume>.012:
                errors.append((piece["role"],component["role"],round(float(volume),3)))
    return errors


def locator_section(**kwargs):
    """Axial sections of the actual prints on the front bracket, in guide coordinates."""
    import fitz
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.colors import HexColor
    scenes = kwargs["scenes"]
    parts = kwargs["parts"]
    dest = ROOT/"showcase/guide-section.png"
    pdf = BUILD/"guide-section.pdf"
    c = Canvas(str(pdf),pagesize=(820,440),invariant=1)
    c.setFillColor(HexColor("#202c31"))
    c.setFont("Helvetica-Bold",21)
    c.drawString(27,403,"Straight locators in the front L bracket")
    c.setFont("Helvetica",11)
    c.drawRightString(792,404,"Section through tip and stop   /   mm")
    for i,kind in enumerate(("edge","face")):
        scene = next(s for s in scenes if s["kind"]==kind)
        d = next(d["drill"] for f,d in parts if f.name==scene["part"])
        rows = scene["rows"]
        disc = next(r for r in rows if r["role"]=="body")
        centre = np.linalg.inv(disc["matrix"])
        cx,cy,scale = 210+i*400,205,10
        c.setFillColor(HexColor("#202c31"))
        c.setFont("Helvetica-Bold",14)
        c.drawCentredString(cx,364,("Corner guide" if kind=="edge" else "18 mm edge guide")+f'    /    {d["nub_length_mm"]} mm tip')
        c.saveState()
        window = c.beginPath()
        window.rect(cx-182,70,364,275)
        c.clipPath(window,stroke=0)
        c.setFillColor(HexColor("#f2f5f6"))
        c.rect(cx-182,70,364,275,stroke=0,fill=1)
        if kind=="edge":
            cx -= 30
        for row in rows:
            if row["role"] in ("pilot","bush"):
                continue
            m = solid(row).apply_transform(centre)
            # Offset the section through the working corner flat beyond the tip.
            split = d["bearing_mm"]/2
            if kind=="edge":
                cuts = [(.0001,-30,split),(2*split,split,30)]
            else:
                m.apply_transform(trimesh.transformations.rotation_matrix(-math.pi/2,Z))
                cuts = [(split,-30,-split),(.0001,-split,split),(split,split,30)]
            for offset,left,right in cuts:
                c.saveState()
                zone = c.beginPath()
                zone.rect(cx+scale*left,70,(right-left)*scale,275)
                c.clipPath(zone,stroke=0)
                section = m.section(plane_normal=[1,0,0],plane_origin=[offset,0,0])
                if section is None:
                    c.restoreState()
                    continue
                path = c.beginPath()
                for loop in section.discrete:
                    for index,(_,y,z) in enumerate(loop):
                        plot = path.lineTo if index else path.moveTo
                        plot(cx+scale*y,cy-scale*(z-d["shoulder_height_mm"]))
                    path.close()
                colour = "#3e636e" if row["role"]=="front L" else COLOUR[row["shade"]]
                c.setFillColor(HexColor(colour))
                c.setLineWidth(.4)
                c.setStrokeColor(HexColor("#374248"))
                c.drawPath(path,stroke=1,fill=1,fillMode=0)
                c.restoreState()
        c.restoreState()
        c.setFillColor(HexColor("#202c31"))
        c.setStrokeColor(HexColor("#202c31"))
        c.setLineWidth(.8)
        half = scale*d["nub_mm"]/2
        c.setFont("Helvetica-Bold",11)
        c.line(cx-half,179,cx+half,179)
        for x in (cx-half,cx+half):
            c.line(x,174,x,184)
        c.setFont("Helvetica-Bold",11)
        c.drawCentredString(cx,140,f'Ø{d["nub_mm"]} mm')
        c.setFont("Helvetica",10)
        c.drawCentredString(cx,cy+10,f'Ø{d["bit_clearance_mm"]}')
        if kind=="edge":
            x = cx+scale*15
            base = cy-scale*d["fence_depth_mm"]
            c.line(x,cy,x,base)
            for y in (cy,base):
                c.line(x-5,y,x+5,y)
            c.setFillColor(HexColor("#202c31"))
            c.drawCentredString(x,base-16,f'{d["fence_depth_mm"]} mm stop')
    for x,shade,name in ((29,"yellow","One-piece guide and integral stop"),
                         (462,None,"Bracket"),(646,"board","18 mm MDF")):
        c.setFillColor(HexColor(COLOUR[shade] if shade else "#3e636e"))
        c.rect(x,29,13,13,stroke=0,fill=1)
        c.setFillColor(HexColor("#202c31"))
        c.setFont("Helvetica",11)
        c.drawString(x+21,31,name)
    c.save()
    guide_contact_views(scenes=scenes,parts=parts)
    with fitz.open(pdf) as doc:
        doc[0].get_pixmap(dpi=120).save(dest)


def guide_contact_views(**kwargs):
    """Plan sections of assembled meshes. Cut across the lips looking down the drill axis."""
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.colors import HexColor
    import fitz
    scenes = kwargs["scenes"]
    parts = kwargs["parts"]
    pdf = BUILD/"guide-fit.pdf"
    c = Canvas(str(pdf),pagesize=(840,506),invariant=1)
    ink = "#18323a"
    for i,kind in enumerate(("edge","face")):
        scene = next(s for s in scenes if s["kind"]==kind)
        d = next(d["drill"] for f,d in parts if f.name==scene["part"])
        disc = next(r for r in scene["rows"] if r["role"]=="body")
        mat = np.linalg.inv(disc["matrix"])
        cx,cy = 215+410*i,255
        scale = 360/d["boss_mm"]
        c.setFillColor(HexColor(ink))
        c.setFont("Helvetica-Bold",16)
        c.drawCentredString(cx,477,("Broad face   /   full corner" if i==0 else "18 mm edge   /   both sides"))
        c.setFont("Helvetica",11)
        c.drawCentredString(cx,456,f'{d["boss_mm"]} mm disc   /   {d["nub_length_mm"]} mm locating tip')
        c.saveState()
        win = c.beginPath()
        win.rect(cx-191,cy-191,382,382)
        c.clipPath(win,stroke=0)
        c.setFillColor(HexColor("#f1f3f3"))
        c.rect(cx-191,cy-191,382,382,fill=1,stroke=0)
        c.setFillColor(HexColor("#fff1bc"))
        c.setStrokeColor(HexColor("#b48512"))
        c.circle(cx,cy,d["boss_mm"]*scale/2,fill=1,stroke=1)
        def draw(mesh,z,colour):
            cut = mesh.section(plane_origin=[0,0,d["shoulder_height_mm"]+z],plane_normal=[0,0,1])
            if cut is None:
                return
            path = c.beginPath()
            for loop in cut.discrete:
                for j,(x,y,_) in enumerate(loop):
                    (path.lineTo if j else path.moveTo)(cx+scale*x,cy+scale*y)
                path.close()
            c.setFillColor(HexColor(colour))
            c.setStrokeColor(HexColor(ink))
            c.setLineWidth(.65)
            c.drawPath(path,fill=1,stroke=1,fillMode=0)
        for row in scene["rows"]:
            if row["role"] in ("pilot","bush"):
                continue
            mesh = solid(row).apply_transform(mat)
            if row["role"] in ("cap board","upright"):
                draw(mesh,d["fence_depth_mm"]-.1,COLOUR["board"])
            elif row["role"]=="front L":
                draw(mesh,d["nub_length_mm"]-.1,COLOUR["teal"])
            elif row["role"]=="body":
                draw(mesh,d["nub_length_mm"]-.1,"#ffe382")
                draw(mesh,d["fence_depth_mm"]-.1,COLOUR["yellow"])
        c.restoreState()
    for x,colour,name in ((30,COLOUR["yellow"],"5 mm stop"),(206,"#ffe382","Tip and lower step"),
                         (439,COLOUR["teal"],"Bracket"),(647,COLOUR["board"],"MDF")):
        c.setFillColor(HexColor(colour))
        c.rect(x,26,12,12,stroke=0,fill=1)
        c.setFillColor(HexColor(ink))
        c.setFont("Helvetica",11)
        c.drawString(x+20,27,name)
    c.save()
    with fitz.open(pdf) as doc:
        doc[0].get_pixmap(dpi=120).save(ROOT/"showcase/guide-fit.png")


def spacer_scene(**kwargs):
    folder = kwargs["folder"]
    cabinet = kwargs["cabinet"]
    data = kwargs["data"]
    mode = kwargs["mode"]
    r,g,j = data["runner"],data["gauge"],data["jig"]
    t,span,depth = r["stock_mm"],g["span_mm"],data["layout"]["depth_mm"]
    sample = mode=="drawer_test"
    height = mode=="drawer_height"
    bearings = data["layout"]["bearing_mm"][:1 if sample else 2]
    rows = []
    screw = HARDWARE/(r["wood_screw"]+".stl")
    from hashlib import sha256
    if sha256(screw.read_bytes()).hexdigest()!=r["screw_sha256"]:
        raise ValueError(screw)
    for sign,side in ((1,"left"),(-1,"right")):
        if height and sign<0:
            continue
        x = 0 if sign==1 else span
        z = bearings[-1]+j["pitch_mm"]/3
        rows.append(cube("upright",[t,depth,z],[x-sign*t/2,depth/2,z/2]))
        runner = ROOT/"parts"/data["runner_source" if sign==1 else "right_source"]
        for b in bearings:
            bottom = b-r["height_mm"] if sign==1 else b
            mat = transform(pos=[x,r["front_mm"],bottom],x=[0,1,0],z=[sign,0,0])
            rows.append(item("rail",(folder if sample else runner)/"3dpr.stl",mat,"black"))
            holes = [r["sample_length_mm"]/2] if sample else [val-r["front_mm"] for val in data[side+"_holes_mm"]]
            for y in holes:
                screw_pos = mat@pose(y,r["hole_axis_mm"],r["projection_mm"]-r["screw_length_mm"])
                rows.append(item("wood screw",screw,screw_pos,"steel",explode=[sign*30,0,0]))
    if sample:
        mat = pose(span/2,kwargs.get("tub_centre",depth/2),bearings[0]-data["container"]["lip_height_mm"])
        for role in ("body","lid"):
            rows.append(item(role,cabinet/(role+".stl"),mat,"body",move=[0,-1,0]))
    elif height:
        mat = pose(j["web_mm"],-j["fence_mm"],bearings[0],[[0,0,-1],[1,0,0],[0,1,0]])
        rows.append(item("height spacer",folder/"3dpr.stl",mat,explode=[45,0,0]))
    else:
        for b in bearings:
            rows.append(item("width spacer",folder/"3dpr.stl",pose(0,t,b),explode=[0,-depth/2,0]))
    write_scene(folder=folder,rows=rows,limit=depth if sample else 0)


def main(**kwargs):
    from working_drawer import records
    parts = kwargs.get("items") or list(records())
    cabinet,cab = next((f,d) for f,d in parts if d["oobb_type"]=="drawer_cabinet")
    samples = json.loads((BUILD/"drill_setups.json").read_bytes())
    corners = [s for s in samples if s["kind"]=="corner" and s["joint"][2]<cab["layout"]["height_mm"]/2]
    ddict_scenes = []
    for f,d in parts:
        if d["oobb_type"]=="drawer_drill_guide":
            shutil.copyfile(BUILD/"bushing.stl",f/"bushing.stl")
    for folder,data in parts:
        if data["oobb_type"] in ("drawer_width","drawer_height","drawer_test"):
            spacer_scene(folder=folder,cabinet=cabinet,data=cab,mode=data["oobb_type"])
        if data["oobb_type"] not in ("drawer_corner_tool","drawer_drill_guide"):
            continue
        stock = bench(data=data)
        checks = json.loads((folder/"checks.json").read_bytes())
        if data["oobb_type"]=="drawer_corner_tool":
            d = data["tool"]
            screw = d["kind"]=="screw"
            rows = (drives if screw else quick_grip)(folder=folder,data=data)
            distance = d["release_mm"] if screw else 12
            scene = write_scene(folder=folder,rows=stock+rows,limit=distance,span=320 if screw else 285)
            for travel in ([0,d["drive_pitch_mm"]/8,distance/2,distance] if screw else [0,distance/2,distance]):
                errors = verify(rows=rows,stock=stock,travel=travel)
                if errors:
                    raise ValueError((folder.name,travel,errors))
            checks["travel_mm"]=[0,distance/2,distance]
            if screw:
                checks["jam_seat_clearance_mm"]=d["jam_clearance_mm"]
                checks["tip_gap_mm"]=d["tip_well_mm"]-d["tip_overrun_mm"]
                checks["release_gap_mm"]=d["back_mm"]-d["jaw_width_mm"]-d["shoe_mm"]-d["keeper_mm"]-distance
                if abs(checks["release_gap_mm"])>.001:
                    raise ValueError("The keeper must touch the tower at full release")
                checks["maximum_opening_mm"]=data["stock_mm"]+distance
                checks["screw_withdrawal_mm"]=distance+d["jam_clearance_mm"]
                front_stock = bench(data=data,front=True)
                for sample in corners:
                    drilling = guide_setup(sample=sample,data=cab)
                    errors = verify(rows=drilling,stock=front_stock+rows)
                    if errors:
                        raise ValueError(("Drilling",sample["centre"],errors))
                write_scene(folder=folder,rows=front_stock+rows+guide_setup(sample=corners[0],data=cab),name="with_guide")
            else:
                checks["pad_width_clearance_mm"]=d["slot_width_mm"]-d["test_width_mm"]
                checks["bar_to_brace_mm"]=d["throat_mm"]-d["jaw_end_mm"]+d["stop_mm"]-data["hardware"]["plate_mm"]
        else:
            d = data["drill"]
            face = d["mode"]=="face"
            stock = bench(data=data,front=True)
            sample = next(s for s in corners if s["fence"]==("face" if face else "corner"))
            rows = guide_setup(sample=sample,data=cab)
            tee = next(s for s in samples if s["kind"]=="tee" and s["part"]==folder.name and s["joint"][1]<0 and s["joint"][2]<cab["layout"]["height_mm"]/2)
            x,front,y = tee["joint"]
            x = cab["layout"]["width_mm"]-x
            t,depth = data["stock_mm"],cab["stock"]["depth_mm"]
            boards = []
            boards.append(cube("cap board",[8*t,t,depth],[x,y,depth/2]))
            boards.append(cube("upright",[t,4*t,depth],[x,3*t,depth/2]))
            boards.append(item("tee",HARDWARE/(data["hardware"]["tee"]+".stl"),
                               pose(x,y,front)))
            fitted = guide_setup(sample=tee,data=cab)
            errors = verify(rows=fitted,stock=boards)
            if errors:
                raise ValueError(("T bracket",errors))
            write_scene(folder=folder,rows=boards+fitted,name="tee",limit=34)
            (folder/"inner_brace.scad").unlink(missing_ok=True)
            centre = np.array(rows[0]["matrix"])
            point = (centre[:3,3]+centre[:3,2]*(d["shoulder_height_mm"]-d["fence_depth_mm"])).tolist()
            scene = write_scene(folder=folder,rows=stock+rows,limit=34,focus=point,span=161 if face else 177,
                eye=[-.55,-1,-2.1] if face else [-.75,-2.2,-1.2])
            errors = verify(rows=rows,stock=stock)
            if errors:
                raise ValueError((folder.name,errors))
        scene["steps"] = d["steps"]
        scene["kind"] = d.get("kind",d.get("mode"))
        if scene["kind"]=="screw":
            scene["span"]=355
            scene["focus"]=[39,39,18]
            centre = d["axis_mm"]
            (folder/"section.scad").write_text(f'intersection() {{ union() {{ include <assembled.scad> }} translate([{centre-25},-105,-60]) cube([25,125,155]); }}\n')
        elif scene["kind"]=="quick":
            scene["eye"]=[1.9,-2.4,-1.6]
            scene["focus"]=[26,26,24]
            scene["span"]=260
        else:
            (folder/"section.scad").write_text('intersection() { union() { include <assembled.scad> } translate([-150,-150,-160]) cube([%g,330,320]); }\n'%(150+point[0]))
        ddict_scenes.append(scene)
        (folder/"checks.json").write_text(json.dumps(checks,indent=2))
    (BUILD/"tool_scenes.json").write_text(json.dumps(ddict_scenes))
    locator_section(scenes=ddict_scenes,parts=parts)
    import working_guide_alignments
    working_guide_alignments.main(parts=parts,samples=samples)
    return ddict_scenes


if __name__=="__main__":
    main()
