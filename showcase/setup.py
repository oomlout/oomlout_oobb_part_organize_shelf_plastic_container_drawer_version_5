"""Project scene for the shared OOBB workshop studio, in millimetres."""
import json
from mathutils import Matrix


def prints():
    for folder in sorted((ROOT/"parts").glob("*")):
        if not (folder/"3dpr.stl").is_file() or not (folder/"checks.json").is_file():
            continue
        shade = "yellow" if folder.name.endswith("spacer") else "teal"
        obj = mesh(folder/"3dpr.stl",shade=shade,seat=True)
        size = max(obj.dimensions)
        centre = (0,0,obj.dimensions.z*.43)
        eye = (.48,-1.35,1.2)
        if folder.name.endswith("height_spacer"):
            eye = (.8,-1.45,1.02)
        camera(size*1.32,centre,eye)
        box("Backdrop","paper",(0,0,-size*.05),(size*10,size*10,size*.1))
        scene.render.resolution_x,scene.render.resolution_y = 920,680
        if folder.name.endswith("height_spacer"):
            scene.render.resolution_y = 940
            scene.camera.data.ortho_scale = size*1.45
        scene.render.filepath = str(folder/"working.jpg")
        bpy.ops.render.render(write_still=True)
        for item in list(scene.objects):
            bpy.data.objects.remove(item,do_unlink=True)


def arrange(**kwargs):
    scene.cycles.samples = kwargs.get("samples",16)
    scene.cycles.max_bounces = 14
    scene.cycles.transmission_bounces = 12
    scene.cycles.transparent_max_bounces = 24
    scene.render.resolution_percentage = 100
    scene.render.resolution_x,scene.render.resolution_y = 1020,1280
    for key,colour_hex in (("board","BB9164"),("body","B0CFD5"),("lid","E2EDE9"),("wall","D4DCD9")):
        mat = materials["paper"].copy()
        mat.name = key
        shader = mat.node_tree.nodes["Principled BSDF"]
        shader.inputs["Base Color"].default_value = colour(colour_hex)
        shader.inputs["Roughness"].default_value = .55 if key=="board" else .30
        if key in ("body","lid"):
            shader.inputs["Base Color"].default_value = colour("F4FDFF")
            shader.inputs["Transmission Weight"].default_value = .95
            shader.inputs["IOR"].default_value = 1.49
            shader.inputs["Roughness"].default_value = .13
            # Preserve the highlights and rim while softening deep nested shadows.
            tree = mat.node_tree
            mix = tree.nodes.new("ShaderNodeMixShader")
            mix.inputs[0].default_value = .68
            see = tree.nodes.new("ShaderNodeBsdfTransparent")
            tree.links.new(shader.outputs[0],mix.inputs[1])
            tree.links.new(see.outputs[0],mix.inputs[2])
            tree.links.new(mix.outputs[0],tree.nodes["Material Output"].inputs[0])
        mat.diffuse_color = colour(colour_hex)
        materials[key] = mat
    prints()
    sources = {}
    partly_open = []
    empty = []
    paths = sorted(ROOT/"build/drawer"/(f.parent.name+".json") for f in (ROOT/"config/part_details").glob("*_sheet/working.yaml"))
    assemblies = []
    x = 0
    for path in paths:
        plan = json.loads((ROOT/"parts"/path.stem/"checks.json").read_text())["layout"]
        group = bpy.data.collections.new(path.stem.split("218_")[-1])
        scene.collection.children.link(group)
        for item in json.loads(path.read_text()):
            role = item["role"]
            mat = Matrix.Translation((x,0,0)) @ Matrix(item["matrix"])
            if role=="board":
                obj = box(item["name"],"board",mat.translation+Vector(item["size"])/2,item["size"],.65)
            else:
                if role in ("body","lid"):
                    _,column,_,row = item["name"].split()
                    c,r = int(column),int(row)
                shade = dict(rail="black",bracket="teal",screw="steel",seat="yellow",cap="yellow").get(role,role)
                key = item["mesh"]
                if key not in sources:
                    obj = mesh(key,shade=shade)
                    sources[key] = obj
                else:
                    obj = sources[key].copy()
                    scene.collection.objects.link(obj)
                obj.matrix_world = mat
                obj.name = item["name"]+" / "+role
                if role in ("body","lid"):
                    if (c+2*r)%7==0 or (c==2 and r==3):
                        empty.append(obj)
                    if (c==3 and r==4) or (c==2 and r==plan["rows"]-1):
                        partly_open.append(obj)
            for parent in list(obj.users_collection):
                parent.objects.unlink(obj)
            group.objects.link(obj)
            i = min(range(len(plan["centres_mm"])),key=lambda j:abs(plan["centres_mm"][j]-mat.translation.x+x))
            obj["stage"] = 8 if role in ("body","lid") else 4 if i in (0,plan["bays"]) else 4+i
        assemblies.append((path,group,x,plan))
        x += plan["width_mm"]+140
    end = x-140
    high = max(entry[3]["height_mm"] for entry in assemblies)
    box("Studio floor","paper",(0,0,-27),(18000,14000,50))
    box("Background","wall",(0,420,3000),(18000,50,9000))
    camera(high*1.17,(end/2,90,high*.48),(.67,-2.7,.7))
    scene.camera.data.ortho_scale = high*1.15
    samples = scene.cycles.samples
    scene.cycles.samples = 5
    scene.render.resolution_x,scene.render.resolution_y = 640,780
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = "RGBA"
    for obj in scene.objects:
        if obj.name in ("Studio floor","Background"):
            obj.hide_render = True
    for path,group,offset,plan in assemblies:
        dest = ROOT/"parts"/path.stem/"assembly"
        dest.mkdir(exist_ok=True)
        for step in range(4,9):
            for obj in group.objects:
                obj.hide_render = obj["stage"]>step
            scene.render.filepath = str(dest/f"step_{step:02}.png")
            bpy.ops.render.render(write_still=True)
    # The rear braces and the two short rails are visible with the pots removed.
    front = scene.camera.matrix_world.copy()
    target = Vector((end/2,95,high*.49))
    scene.camera.location = target+Vector((-.57,2.7,.72))*high
    scene.camera.rotation_euler = (target-scene.camera.location).to_track_quat("-Z","Y").to_euler()
    scene.render.resolution_x,scene.render.resolution_y = 920,1120
    scene.cycles.samples = 12
    for path,group,offset,plan in assemblies:
        for obj in group.objects:
            obj.hide_render = obj["stage"]==8
        scene.render.filepath = str(ROOT/"parts"/path.stem/"assembly/rear.png")
        bpy.ops.render.render(write_still=True)
    scene.camera.matrix_world = front
    for obj in scene.objects:
        obj.hide_render = False
    scene.cycles.samples = samples
    scene.render.film_transparent = False
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.file_format = "JPEG"
    # Portrait framing for the joint view. Keep the independent renders on disk.
    original = scene.camera.location.copy()
    scene.camera.location = (end/2,-high*3,high/2)
    scene.camera.rotation_euler = (1.57079632679,0,0)
    scene.camera.data.ortho_scale = high*1.07
    scene.render.resolution_x,scene.render.resolution_y = 1020,1410
    scene.render.filepath = str(DEST/"spacing.jpg")
    bpy.ops.render.render(write_still=True)
    for obj in empty:
        obj.hide_render = True
        obj.hide_set(True)
    for obj in partly_open:
        obj.location.y -= 70
    for path,group,offset,plan in assemblies:
        for _,other,_,_ in assemblies:
            other.hide_render = other!=group
        target = Vector((offset+plan["width_mm"]/2,95,plan["height_mm"]*.49))
        scene.camera.location = target+Vector((.76,-2.7,.84))*high
        scene.camera.rotation_euler = (target-scene.camera.location).to_track_quat("-Z","Y").to_euler()
        scene.camera.data.ortho_scale = plan["height_mm"]*1.18
        scene.render.resolution_x = 820
        scene.render.resolution_y = 1100
        scene.render.filepath = str(ROOT/"parts"/path.stem/"working.jpg")
        bpy.ops.render.render(write_still=True)
    for _,group,_,_ in assemblies:
        group.hide_render = False
    scene.render.resolution_x,scene.render.resolution_y = 1020,1280
    scene.camera.location = original
    scene.camera.rotation_euler = (-Vector((.67,-2.7,.7))).to_track_quat("-Z","Y").to_euler()
    scene.camera.data.ortho_scale = high*1.15
    scene.render.filepath = "//in-use.jpg"

