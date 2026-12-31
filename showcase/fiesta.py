"""Render the same DM183 meshes and matrices as the printed shelf."""
import json
from mathutils import Matrix


def fiesta(**kwargs):
    base = ROOT/"build/drawer"
    spec = json.loads((base/"fiesta.json").read_bytes())
    folder = ROOT/"parts"/spec["shelf"]
    opt = ROOT/"parts"/spec["carrier"]
    dest = folder/"assembly"
    dest.mkdir(exist_ok=True)
    c,p = spec["pull"],spec["plan"]
    old = scene.cycles.samples
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.film_transparent = False
    def reset():
        for item in list(scene.objects):
            bpy.data.objects.remove(item,do_unlink=True)
    def render(path,w,h,n):
        scene.cycles.samples = n
        scene.render.resolution_x,scene.render.resolution_y = w,h
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
    def carrier(pos,title,ident):
        x,y,z = pos
        part = mesh(opt/"3dpr.stl","teal",pos=(x,y,z+spec["bearing"]),rot=(180,0,0))
        part.name = "DM183 optional carrier"
        info = spec["label"]
        a,b,h = info["size"]
        py = y+info["matrix"][1][-1]
        pz = z+info["matrix"][2][-1]
        pieces = [part,box("Example 3 x 2 label","white",(x,py,pz),(a,b,h),.06)]
        for n,(line,size,offset) in enumerate(((ident,9,13),(title,9,-2),("PARTS     /     DM183",4,-15))):
            bpy.ops.object.text_add(location=(x,py-b/2-.04,pz+offset),rotation=(math.pi/2,0,0))
            txt = bpy.context.object
            txt.data.body = line
            txt.data.align_x = "CENTER"
            txt.data.align_y = "CENTER"
            txt.data.size = size
            txt.data.materials.append(materials["ink"])
            pieces.append(txt)
        pieces.append(box("Label rule","teal",(x,py-b/2-.03,pz+6),(a-12,.03,1.1)))
        return pieces
    def surround(size):
        box("Surface","paper",(0,0,-5),(size*20,size*20,10))
        box("Wall","wall",(0,size*.55,size*2),(size*20,10,size*5))
    tub_folder = ROOT/"parts"/spec["tub"]
    surround(400)
    camera(310,(0,-10,36),(.85,-1.35,1.14))
    mesh(tub_folder/"3dpr.stl","black")
    render(tub_folder/"working.jpg",1150,950,14)
    carrier((0,0,0),c["example_label"],"A / 06")
    render(tub_folder/"installed.jpg",1240,1040,15)
    reset()
    if kwargs.get("tub_only",False):
        return
    surround(400)
    carrier((0,0,0),c["example_label"],"A / 06")
    camera(310,(0,-12,37),(.92,-1.65,.61))
    render(opt/"empty.jpg",1240,980,10)
    tub = mesh(folder/"body.stl","body")
    lid = mesh(folder/"lid.stl","lid")
    render(opt/"working.jpg",1240,980,16)
    tub.location.z += 91
    lid.location.z += 125
    for obj in list(scene.objects):
        if obj.type in ("LIGHT","CAMERA"): bpy.data.objects.remove(obj,do_unlink=True)
    camera(340,(0,-9,99),(.86,-1.95,.75))
    render(opt/"exploded.jpg",1060,1140,10)
    reset()
    loaded,parts,pots = {},[],{}
    for item in json.loads((base/(folder.name+".json")).read_bytes()):
        role = item["role"]
        mat = Matrix(item["matrix"])
        if role=="board":
            obj = box(item["name"],"board",mat.translation+Vector(item["size"])/2,item["size"],.6)
        else:
            key = item["mesh"]
            if key in loaded:
                obj = loaded[key].copy()
                scene.collection.objects.link(obj)
            else:
                obj = mesh(key,dict(rail="black",bracket="teal",seat="yellow",screw="steel",cap="yellow").get(role,role))
                loaded[key]=obj
            obj.matrix_world = mat
            if role in ("body","lid"):
                _,bay,_,row = item["name"].split()
                pots.setdefault((int(bay),int(row)),[]).append(obj)
        idx = min(range(len(p["centres_mm"])),key=lambda j:abs(p["centres_mm"][j]-mat.translation.x))
        parts.append((obj,4+p["bays"] if role in ("body","lid") else 4 if idx in (0,p["bays"]) else 4+idx))
    centre = (p["width_mm"]/2,p["depth_mm"]/2,p["height_mm"]*.49)
    camera(p["height_mm"]*1.15,centre,(.7,-2.9,.8))
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    for step in range(4,5+p["bays"]):
        for obj,stage in parts:
            obj.hide_render = stage>step
        render(dest/f"step_{step:02}.png",630,630,4)
    camera(p["height_mm"]*1.15,centre,(-.7,2.9,.8))
    render(dest/"rear.png",680,680,4)
    for obj,_ in parts:
        obj.hide_render = False
    for o in list(scene.objects):
        if o.type in ("LIGHT","CAMERA"):
            bpy.data.objects.remove(o,do_unlink=True)
    surround(p["height_mm"])
    camera(p["height_mm"]*1.15,centre,(.8,-3,.84))
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.color_mode = "RGB"
    render(folder/"working.jpg",920,1280,10)
    for coord,title,code,travel in (((2,6),"M3 NUTS","B / 06",0),((3,6),c["example_label"],"C / 06",79),((4,6),"M5 BOLTS","D / 06",0)):
        for obj in pots[coord]:
            obj.location.y = spec["centre"]-travel
            obj.location.z += spec["lift"]
        pots[coord].extend(carrier(pots[coord][0].location,title,code))
    for obj in pots[(1,4)]:
        obj.location.y -= 60
    render(folder/"with_carriers.jpg",940,1300,10)
    for coord,objects in pots.items():
        if coord in ((2,6),(3,6),(4,6)):
            continue
        bay,row = coord
        for obj in objects:
            obj.location.y = spec["centre"]
            obj.location.z += spec["lift"]
        objects.extend(carrier(objects[0].location,("M3","M4","M5","M6","M8","M10")[bay-1]+" "+
                ("NUTS","WASHERS","SPACERS","INSERTS","KNOBS","BOLTS","CAPS","SCREWS","STUDS","CLIPS","PINS","RINGS","SHIMS","SPRINGS")[row-1],
                f"{chr(64+bay)} / {row:02}"))
    render(folder/"full_unit.jpg",1100,1560,14)
    for obj in list(scene.objects):
        if obj.type in ("LIGHT","CAMERA"):
            bpy.data.objects.remove(obj,do_unlink=True)
    camera(538,(p["centres_mm"][2]+71,5,spec["stock"]+p["bearing_mm"][5]-29),(.6,-2.65,.54))
    render(opt/"installed.jpg",1320,810,10)
    # Keep the complete assembly out of the individual part renders until the joint view.
    group = bpy.data.collections.new("Fiesta DM183")
    for obj in list(scene.objects):
        if obj.type in ("LIGHT","CAMERA") or obj.name in ("Surface","Wall"):
            continue
        group.objects.link(obj)
        for parent in list(obj.users_collection):
            if parent!=group:
                parent.objects.unlink(obj)
    reset()
    scene.cycles.samples = old
    return group,pots,spec["centre"],p
