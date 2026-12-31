"""Check the saved workshop using blender -b showcase/workshop.blend --python-exit-code 1 -P showcase/check_scene.py."""
from pathlib import Path
import json

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]


def check_cabinet(**kwargs):
    family = kwargs["family"]
    group = bpy.data.collections[kwargs["collection"]]
    folder = ROOT/"parts"/("oobb_part_organize_shelf_drawer_"+family+"_half_sheet")
    plan = json.loads((folder/"checks.json").read_bytes())["layout"]
    scene = bpy.context.scene
    controls = [obj for obj in group.objects if obj.type=="EMPTY"]
    assert len(controls)==plan["capacity"], (group.name,len(controls))
    visible = [obj for obj in group.objects if obj.type in ("MESH","FONT") and not obj.hide_render]
    bounds = [obj.matrix_world @ Vector(corner) for obj in visible for corner in obj.bound_box]
    for point in bounds:
        x,y,z = world_to_camera_view(scene,scene.camera,point)
        assert .01<x<.99 and .01<y<.99 and z>0, (group.name,x,y,z)
    assert abs(max(p.z for p in bounds)-min(p.z for p in bounds)-plan["height_mm"])<25
    for obj in controls:
        assert len(obj.children)==kwargs["components"],obj.name
        assert tuple(obj.lock_location)==(True,False,True)
    moving = next(obj for obj in controls if obj.location.y < -1)
    before = {o:o.matrix_world.translation.copy() for o in moving.children}
    y = moving.location.y
    moving.location.y = 0
    bpy.context.view_layer.update()
    for obj,initial in before.items():
        assert (obj.matrix_world.translation-initial-Vector((0,-y,0))).length<.001
    moving.location.y = y
    bpy.context.view_layer.update()
    print(group.name,len(controls),"drawers, closed and open positions checked")
    return min(p.x for p in bounds),max(p.x for p in bounds)


if __name__=="__main__":
    bpy.context.view_layer.update()
    left = check_cabinet(family="systempak_218",collection="SystemPAK 218",components=2)
    right = check_cabinet(family="fiesta_dm183",collection="Fiesta DM183",components=8)
    assert left[1]<right[0]
    print("Both assemblies fit the workshop view.")
