"""Tangent rolling-ball fillets for the DM183 fascia and recessed pull."""
import numpy as np
from OCP.Bnd import Bnd_Box
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
from OCP.gp import gp_Pnt
from OCP.StlAPI import StlAPI_Writer
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS


def edges(solid):
    it = TopExp_Explorer(solid,TopAbs_EDGE)
    seen = []
    while it.More():
        edge = TopoDS.Edge_s(it.Current())
        it.Next()
        if any(e.IsSame(edge) for e in seen):
            continue
        seen.append(edge)
        box = Bnd_Box()
        BRepBndLib.AddOptimal_s(edge,box,False,False)
        yield edge,np.array(box.Get()).round(4).reshape((2,3))


def fillet(solid,radius,select):
    job = BRepFilletAPI_MakeFillet(solid)
    for edge,(lo,hi) in edges(solid):
        if select(*lo,*hi) and not job.Contour(edge):
            job.Add(radius,edge)
    if not job.NbContours():
        raise ValueError("No edges at this datum")
    job.Build()
    if not job.IsDone() or not BRepCheck_Analyzer(job.Shape()).IsValid():
        raise ValueError(f"Invalid fillet R{radius}")
    return job.Shape()


def make(**kwargs):
    c = kwargs["carrier"]
    width,height = c["face_width_mm"],c["face_height_mm"]
    shoulder = c["outer_mm"][1]/2
    back = shoulder-c["face_rear_inset_mm"]
    face = shoulder+c["face_thickness_mm"]
    tip = shoulder+c["handle_depth_mm"]
    bottom = c["handle_drop_mm"]
    roof = c["handle_thickness_mm"]
    slot = tip-c["handle_wall_mm"]-c["hand_depth_mm"]
    radius = c["edge_radius_mm"]
    def slab(w,y,z,l,h):
        return BRepPrimAPI_MakeBox(gp_Pnt(-w/2,y,z),w,l,h).Shape()
    apron = slab(width,back,0,face-back,height)
    apron = fillet(apron,c["face_bottom_mm"],lambda x,y,z,X,Y,Z: z==Z==height and x==X)
    # The narrow top prints first. Both ends and the front flare out towards the fingertips.
    loft = BRepOffsetAPI_ThruSections(True,True)
    for z,w,end in ((0,c["handle_top_width_mm"],tip),(bottom,c["handle_land_width_mm"],tip+c["handle_flare_mm"])):
        wire = BRepBuilderAPI_MakePolygon()
        for x,y in ((-w/2,back),(w/2,back),(w/2,end),(-w/2,end)):
            wire.Add(gp_Pnt(x,y,z))
        wire.Close()
        loft.AddWire(wire.Wire())
    loft.Build()
    hood = fillet(loft.Shape(),c["handle_radius_mm"],lambda x,y,z,X,Y,Z: y>=tip and z<Z)
    unite = BRepAlgoAPI_Fuse(hood,apron)
    unite.SimplifyResult()
    pocket = slab(c["hand_width_mm"],slot,roof,c["hand_depth_mm"],bottom)
    pocket = fillet(pocket,c["hand_radius_mm"],lambda x,y,z,X,Y,Z: z<Z)
    body = BRepAlgoAPI_Cut(unite.Shape(),pocket).Shape()
    body = fillet(body,c["hand_roof_radius_mm"],lambda x,y,z,X,Y,Z: z==Z==roof)
    body = fillet(body,radius,lambda x,y,z,X,Y,Z:
        z==Z==0 or z==Z==bottom or (x==X and y==Y==back) or y==Y==face or z==Z==height)
    a,b,inset = c["label_recess_mm"]
    cutter = slab(a,face-inset,c["label_start_mm"],inset+1,b)
    body = BRepAlgoAPI_Cut(body,cutter).Shape()
    if not BRepCheck_Analyzer(body).IsValid():
        raise ValueError("Check label pocket")
    return body


def mesh(**kwargs):
    from pathlib import Path
    import tempfile
    import trimesh
    front = make(**kwargs)
    BRepMesh_IncrementalMesh(front,.028,False,.17,True).Perform()
    with tempfile.TemporaryDirectory() as tmp:
        file = Path(tmp)/"front.stl"
        writer = StlAPI_Writer()
        writer.ASCIIMode = False
        writer.Write(front,str(file))
        model = trimesh.load_mesh(file)
    # OCC triangulates each analytic face separately. Weld seam vertices at sub-micron precision.
    model.merge_vertices(digits_vertex=6)
    model.update_faces(model.nondegenerate_faces())
    model.update_faces(model.unique_faces())
    model.remove_unreferenced_vertices()
    if not model.is_volume or model.body_count!=1:
        raise ValueError("Non-solid front")
    return model
