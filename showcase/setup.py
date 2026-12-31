"""Project scene for the shared OOBB workshop studio, in millimetres."""
import json
from mathutils import Matrix


def prints(**kwargs):
    selected = kwargs.get('filter','')
    for folder in sorted((ROOT/"parts").glob("*")):
        if selected not in folder.name or not (folder/"3dpr.stl").is_file() or not (folder/"checks.json").is_file():
            continue
        if folder.name.endswith(("dm183_carrier","dm183_tub")):
            continue
        drill = "drill_guide" in folder.name
        shade = "yellow" if folder.name.endswith("spacer") or drill else "teal"
        obj = mesh(folder/"3dpr.stl",shade=shade,seat=True)
        size = max(obj.dimensions)
        centre = (0,0,obj.dimensions.z*.43)
        eye = (.48,-1.35,1.2)
        if drill:
            eye = (1.45,-.8,1.4)
        if folder.name.endswith("height_spacer"):
            eye = (.8,-1.45,1.02)
        span = 1.65 if drill else 1.32
        if folder.name.endswith("clamp_m6"):
            eye = (-1,-1,1.95)
            span = 1.63
        camera(size*span,centre,eye)
        box("Backdrop","paper",(0,0,-size*.05),(size*10,size*10,size*.1))
        scene.render.resolution_x,scene.render.resolution_y = 920,680
        if folder.name.endswith("height_spacer"):
            scene.render.resolution_y = 940
            scene.camera.data.ortho_scale = size*1.45
        scene.render.filepath = str(folder/"working.jpg")
        bpy.ops.render.render(write_still=True)
        for item in list(scene.objects):
            bpy.data.objects.remove(item,do_unlink=True)


def drawer_controls(**kwargs):
    group = kwargs["group"]
    pots = kwargs["pots"]
    shut = kwargs["shut"]
    # Put each label, ring, lid and tub under one handle. Zero Y is the closed position.
    for (bay,row),pieces in pots.items():
        tag = f"{group.name}  {chr(64+bay)} / {row:02}"
        control = bpy.data.objects.new(tag,None)
        group.objects.link(control)
        control.empty_display_size = 12
        control.lock_location = (True,False,True)
        control.lock_rotation = control.lock_scale = (True,True,True)
        travel = pieces[0].location.y-shut
        control.location = (pieces[0].location.x,travel,pieces[0].location.z)
        for obj in pieces:
            obj.location -= control.location
            obj.parent = control


def arrange(**kwargs):
    scene.cycles.samples = kwargs.get("samples",16)
    scene.cycles.max_bounces = 14
    scene.cycles.transmission_bounces = 12
    scene.cycles.transparent_max_bounces = 24
    scene.render.resolution_percentage = 100
    scene.render.resolution_x,scene.render.resolution_y = 1020,1280
    for key,colour_hex in (("board","BB9164"),("body","B0CFD5"),("lid","E2EDE9"),("wall","D4DCD9"),("blue","18578C")):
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
    selected = kwargs.get("filter","")
    companion = None
    if (ROOT/"build/drawer/fiesta.json").exists() and (not selected or selected in ("fiesta","fiesta_tub")):
        import runpy
        companion = runpy.run_path(str(DEST/"fiesta.py"),init_globals=dict(globals()))["fiesta"](tub_only=selected=="fiesta_tub")
    prints(filter=selected)
    tool_views(filter=selected)
    if selected:
        return
    sources = {}
    partly_open = []
    empty = []
    paths = sorted(ROOT/"build/drawer"/(f.parent.name+".json") for f in (ROOT/"config/part_details").glob("*systempak_218*_sheet/working.yaml"))
    assemblies = []
    x = 0
    for path in paths:
        plan = json.loads((ROOT/"parts"/path.stem/"checks.json").read_text())["layout"]
        group = bpy.data.collections.new("SystemPAK 218")
        drawers = {}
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
                    drawers.setdefault((c,r),[]).append(obj)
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
    drawer_controls(group=group,pots=drawers,shut=drawers[(1,1)][0].location.y)
    if companion:
        other,pots,shut,layout = companion
        scene.collection.children.link(other)
        offset = end+98
        for obj in other.objects:
            obj.location.x += offset
        drawer_controls(group=other,pots=pots,shut=shut)
        end = offset+layout["width_mm"]
    # Both frames share the same floor, orthographic camera and scale.
    for obj in list(scene.objects):
        if obj.type in ("LIGHT","CAMERA"):
            bpy.data.objects.remove(obj,do_unlink=True)
    scene.render.resolution_x,scene.render.resolution_y = 1728,1560
    scene.cycles.samples = max(24,samples)
    camera(max(high*1.27,end*1.2),(end/2,80,high*.485),(.62,-3.2,.78))
    scene.camera.name = "Two shelf sizes"
    bpy.ops.object.select_all(action="DESELECT")
    scene.render.filepath = "//in-use.jpg"


def tool_views(**kwargs):
    selected = kwargs.get("filter","")
    flip = Matrix.Diagonal(Vector((1,-1,-1,1)))
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    samples = scene.cycles.samples
    for job in json.loads((ROOT/"build/drawer/tool_scenes.json").read_text()):
        if selected not in job["part"]:
            continue
        folder = ROOT/"parts"/job["part"]
        output = folder/"assembly/cards"
        output.mkdir(parents=True,exist_ok=True)
        actors = []
        for row in job["rows"]:
            role = row["role"]
            if "file" in row:
                obj = mesh(row["file"],shade=row["shade"],name=role)
            else:
                obj = box(role,row["shade"],(0,0,0),row["size"],.65)
            mat = flip @ Matrix(row["matrix"])
            obj.matrix_world = mat
            actors.append((obj,mat,row))
        focus = flip.to_3x3() @ Vector(job["focus"])
        camera(job["span"],focus,flip.to_3x3() @ Vector(job["eye"]))
        for step in (1,2,3,4,5,6):
            added = job["steps"][step-1] if step<=4 else []
            visible = sum(job["steps"][:step],[])
            for obj,mat,row in actors:
                role = row["role"]
                obj.hide_render = (role not in visible and role not in ("head","bar","jaw","pad") and step<5)
                if role in ("cap board","upright","rear brace","front L","tee"):
                    obj.hide_render = step==6 or (step<4 and job["kind"] in ("screw","quick"))
                if role=="pilot":
                    obj.hide_render = step<4 or step==6
                obj.matrix_world = mat.copy()
                if step==6 or (role in added and step<4):
                    obj.location += (flip.to_3x3() @ Vector(row["explode"]))*(.72 if step==6 else .35)
                if step<4 and job["kind"]=="quick":
                    obj.location += (flip.to_3x3() @ Vector(row["move"]))*job["limit"]
            scene.camera.data.ortho_scale = job["span"]*(1.3 if step==6 else 1)
            scene.cycles.samples = 10 if step>=5 else 4
            scene.render.resolution_x,scene.render.resolution_y = (1140,940) if step>=5 else (650,500)
            target = folder/"installed.png" if step==5 else folder/"exploded.png" if step==6 else output/f"step_{step:02}.png"
            scene.render.filepath = str(target)
            bpy.ops.render.render(write_still=True)
        for obj in list(scene.objects):
            bpy.data.objects.remove(obj,do_unlink=True)
    scene.cycles.samples = samples
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.color_mode = "RGB"
