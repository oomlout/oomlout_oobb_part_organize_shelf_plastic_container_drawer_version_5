"""Regression checks on the published cabinet, runners and setting tools."""
import csv
import json
from pathlib import Path
import re
import unittest
from collections import Counter
from xml.etree import ElementTree
from zipfile import ZipFile

import fitz
import numpy as np
import trimesh
import yaml
from working_layout import check_panel, layout

ROOT = Path(__file__).resolve().parents[1]


class DrawerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder, = (ROOT/"parts").glob("*_systempak_218_half_sheet")
        cls.data = yaml.safe_load((cls.folder/"working.yaml").read_bytes())["oobb_details"]
        cls.plan = cls.data["layout"]

    def rows(self, filename):
        with (self.folder/filename).open(encoding="utf-8") as stream:
            return list(csv.DictReader(stream))

    def test_build_and_cut_dimensions(self):
        p = self.plan
        self.assertEqual(layout(**self.data),p)
        self.assertEqual((p["bays"],p["rows"],p["capacity"]),(4,8,32))
        self.assertEqual((p["width_mm"],p["height_mm"],p["depth_mm"]),(605,1256,195))
        cuts = self.rows("cut_list.csv")
        self.assertEqual(len(cuts),14)
        self.assertEqual([r["role"] for r in cuts if r["panel"].startswith("C")],["Bottom","Top"]*2)
        self.assertEqual([int(r["x_mm"]) for r in cuts[:10]],[198*i for i in range(10)])
        self.assertEqual(set(int(r["y_mm"]) for r in cuts[10:]),{0,608})
        self.assertEqual((p["strip_waste_mm"],p["plate_waste_mm"]),(64,4))
        self.assertEqual(p["bearing_mm"],[148.1,296.2,444.3,592.4,740.5,888.6,1036.7,1184.8])
        self.assertEqual([r["span_mm"] for r in p["saw"]],[1220]*12+[195]*4)
        for unit in ("A","B"):
            subset = [r for r in cuts if r["unit"]==unit]
            self.assertEqual(sorted(float(r["length_mm"]) for r in subset),[605]*2+[1220]*5)
            self.assertTrue(all(int(r["depth_mm"])==195 for r in subset))
        for row in cuts:
            self.assertEqual(row["piece"],row["unit"]+"-"+row["panel"])
            for dimension in ("length_mm","depth_mm"):
                self.assertEqual(float(row[dimension])%5,0)
                self.assertEqual(float(row["blank_"+dimension]),float(row[dimension]))
        rows = self.rows("saw.csv")
        self.assertEqual([int(r["step"]) for r in rows],list(range(1,17)))
        self.assertEqual([float(r["setting_mm"]) for r in rows],[195]*12+[605]*4)
        self.assertEqual([r["station"] for r in rows],["B&Q"]*11+["Workshop"]*5)
        for row in rows:
            before,take,after,other = (float(row[k+"_mm"]) for k in ("divide","first","remainder","other"))
            self.assertEqual(take+after+3,before)
            self.assertEqual(take%5,0)
            if row["station"]=="Workshop":
                continue
            for piece in (take,after):
                check_panel(dict(self.data["stock"],min_panel_mm=[500,195]),piece,other,18)
        with self.assertRaises(ValueError):
            check_panel(self.data["stock"],499,230,18)
        with fitz.open(self.folder/"cutting.pdf") as guide:
            self.assertEqual(len(guide),8)
            content = guide[0].get_text()
            for n in (1256,605,195,64,1220,2440):
                self.assertIn(str(n),content)
            self.assertEqual(content.count("Set saw to 605 mm"),1)
            self.assertEqual(guide[5].get_text().count("Set saw to 605 mm"),4)
            for key in ("A-C01","A-C02","B-C01","B-C02","K01","K02","K03"):
                self.assertIn(key,guide[1].get_text())
        with fitz.open(self.folder/"labels.pdf") as labels:
            self.assertEqual(len(labels),32)
            self.assertIn("A-C02",labels[-2].get_text())
        with fitz.open(self.folder/"assembly_instructions.pdf") as book:
            self.assertEqual(len(book),16)
            self.assertIn("Parts for one shelf",book[2].get_text())
        self.assertEqual((self.folder/"assembly_instructions.html").read_text(encoding="utf8").count("data:image/png;base64"),16)

    def test_print_kit(self):
        from hashlib import sha256
        index = yaml.safe_load((self.folder/"plates.yaml").read_bytes())
        file, = index["files"]
        self.assertEqual(sha256((self.folder/file["file"]).read_bytes()).hexdigest(),file["sha256"])
        self.assertEqual([p["printed_pieces"] for p in file["plates"]],[5,18,16,16,16,10,4,6,120])
        ddict_counts = []
        ddict_counts.append({"front deep L":2,"front deep mirror":2,"long slotted T":6})
        ddict_counts.append({"rear flat L":2,"rear flat mirror":2})
        ddict_counts.append({"long slotted T":6})
        ddict_counts.append({"adapter":60,"cap":60})
        hw = self.data["hardware"]
        self.assertIn("bracket_tee_t_18_mm_stock_confirmat_m7_long_",hw["tee"])
        tee = "source_file/hardware/"+hw["tee"]+".stl"
        for i in (5,7):
            self.assertIn(tee,file["plates"][i]["source_stls"])
        self.assertEqual(sha256((ROOT/tee).read_bytes()).hexdigest(),hw["source_sha256"]["tee"])
        for key in ("corner","corner_mirror"):
            self.assertIn("bracket_corner_l_deep",hw[key])
            source = "source_file/hardware/"+hw[key]+".stl"
            self.assertIn(source,file["plates"][5]["source_stls"])
            self.assertAlmostEqual(trimesh.load_mesh(ROOT/source).extents[2],44)
            self.assertEqual(sha256((ROOT/source).read_bytes()).hexdigest(),hw["source_sha256"][key])
        for key in ("brace","brace_mirror"):
            source = "source_file/hardware/"+hw[key]+".stl"
            self.assertIn(source,file["plates"][6]["source_stls"])
            self.assertEqual(sha256((ROOT/source).read_bytes()).hexdigest(),hw["source_sha256"][key])
        for plate,counts in zip(file["plates"][-4:],ddict_counts,strict=True):
            for kind,n in counts.items():
                self.assertEqual(sum(obj["name"].startswith("M7 Confirmat "+kind+" ") for obj in plate["objects"]),n)
            self.assertTrue(all("confirmat" in path for path in plate["source_stls"]))
        self.assertEqual(sum(int(r["quantity"]) for r in self.rows("bom.csv") if r["file"]),211)
        for plate in file["plates"]:
            for path,digest in zip(plate["source_stls"],plate["source_sha256"],strict=True):
                self.assertEqual(sha256((ROOT/path).read_bytes()).hexdigest(),digest)
        for check in index.get("slice_validation",[]):
            self.assertEqual(check["sha256"],file["sha256"])
            self.assertFalse(any(p["warnings"] for p in check["plates"]))

    def test_both_shelf_files_match_installed_parts(self):
        for folder in (ROOT/"parts").glob("*_half_sheet"):
            with self.subTest(shelf=folder.name):
                details = yaml.safe_load((folder/"working.yaml").read_bytes())["oobb_details"]
                plan = details["layout"]
                bill = list(csv.DictReader((folder/"bom.csv").read_text().splitlines()))
                expected = Counter({r["item"]:int(r["quantity"]) for r in bill if r["file"]})
                with ZipFile(folder/"working.3mf") as kit:
                    config = ElementTree.fromstring(kit.read("Metadata/model_settings.config"))
                    names = {obj.get("id"):obj.find("metadata[@key='name']").get("value").rsplit(" ",1)[0]
                             for obj in config.findall("object")}
                    plates = config.findall("plate")
                    self.assertEqual(len(plates),9)
                    printed = Counter(names[node.get("value")] for plate in plates for node in
                                      plate.findall("model_instance/metadata[@key='object_id']"))
                self.assertEqual(printed,expected)
                holes = list(csv.DictReader((folder/"holes.csv").read_text().splitlines()))
                self.assertEqual(len(holes),4*plan["capacity"])
                for hand in ("left","right"):
                    short = sum(row["runner"]==hand and row["runner_id"].endswith("_short") for row in holes)//2
                    self.assertEqual(printed["Short "+hand+" rail"],short)
                    self.assertEqual(printed[hand.title()+" rail"]+short,plan["capacity"])
                self.assertEqual(len(list(csv.DictReader((folder/"brackets.csv").read_text().splitlines()))),60)
                self.assertEqual((printed["M7 Confirmat cap"],printed["M7 Confirmat adapter"]),(60,60))
                for stage in ("parts_source","parts"):
                    spec = yaml.safe_load((ROOT/stage/folder.name/"working.yaml").read_bytes())["oobb_details"]
                    self.assertEqual(spec["layout"],layout(**spec))

    def test_hardware_and_rail_coordinates(self):
        self.assertEqual(len(self.rows("brackets.csv")),60)
        front = [r for r in self.rows("brackets.csv") if r["bracket"].startswith("corner")]
        self.assertEqual(len(front),8)
        tabs = [(r["upright"],r["level"],float(r["y_from_front_mm"])) for r in front if r["entry"]=="edge"]
        self.assertCountEqual(tabs,[(post,level,30) for post in ("1","5") for level in ("top","bottom")])
        tees = [r for r in self.rows("brackets.csv") if r["bracket"]=="tee"]
        for post in ("2","3","4"):
            for level in ("top","bottom"):
                for face,y in (("front",7.5),("rear",187.5)):
                    joint = [r for r in tees if (r["upright"],r["level"],r["face"])==(post,level,face)]
                    self.assertCountEqual([r["entry"] for r in joint],["plate","plate","edge"])
                    self.assertEqual([float(r["y_from_front_mm"]) for r in joint if r["entry"]=="edge"],[y])
        screws = self.rows("holes.csv")
        self.assertEqual(len(screws),128)
        for hand,holes in (("left",{30,150}),("right",{45,165})):
            self.assertEqual({float(r["from_front_mm"]) for r in screws if r["runner"]==hand},holes)
        short = [r for r in screws if r["runner_id"].endswith("_short")]
        self.assertEqual(len(short),4)
        for hand,post in (("left","1"),("right","5")):
            part = self.data["short_"+hand+"_source"]
            pair = [r for r in short if r["runner_id"]==part]
            self.assertEqual([(r["upright"],r["row"],r["runner"]) for r in pair],[(post,"8",hand)]*2)
            rail = trimesh.load_mesh(ROOT/"parts"/part/"3dpr.stl")
            self.assertEqual(rail.euler_number,-2)
            np.testing.assert_allclose(rail.extents,[179,10,6.375])
        for index in range(1,6):
            holes = set()
            for row in screws:
                if int(row["upright"])==index:
                    pos = (row["above_upright_bottom_mm"],row["from_front_mm"])
                    self.assertNotIn(pos,holes)
                    holes.add(pos)
        for row in self.rows("bom.csv"):
            if row["file"]:
                path = self.folder/row["file"]
                self.assertTrue(trimesh.load_mesh(path).is_volume,path)

    def test_geometry(self):
        r = self.data["runner"]
        for key in ("runner_source","right_source","gauge_source","jig_source"):
            folder = ROOT/"parts"/self.data[key]
            m = trimesh.load_mesh(folder/"3dpr.stl")
            self.assertTrue(m.is_volume and m.body_count==1)
            self.assertAlmostEqual(m.bounds[0,2],0)
            if key=="gauge_source":
                self.assertEqual(m.extents[0],self.data["gauge"]["span_mm"])
            elif key=="jig_source":
                prongs = m.vertices[m.vertices[:,0]>self.data["jig"]["fence_mm"]+.001]
                self.assertAlmostEqual(np.ptp(prongs[:,1])+r["height_mm"],self.data["jig"]["pitch_mm"],places=4)
            else:
                self.assertEqual(m.euler_number,-2)
                self.assertAlmostEqual(m.extents[0],r["stop_face_mm"]+r["stop_thickness_mm"],places=4)
        check = json.loads((self.folder/"checks.json").read_bytes())
        self.assertEqual(check["checked_confirmat_screws"],60)
        self.assertAlmostEqual(check["clearance_mm"]["confirmat_head_to_cap"],.3155,places=4)
        self.assertEqual(check["clearance_mm"]["upper_rail_to_rear_grip"],1)
        self.assertEqual(check["front_projection_mm"],0)
        self.assertEqual(check["container_depth_mm"],195)
        self.assertGreater(min(check["clearance_mm"].values()),0)
        self.assertEqual(check["clearance_mm"]["between_tubs"],14.1)
        self.assertEqual(check["clearance_mm"]["under_base"],24.8)
        self.assertEqual(check["clearance_mm"]["above_lid"],24.5)
        self.assertEqual(sorted({float(r["above_upright_bottom_mm"]) for r in self.rows("holes.csv")}),
                         [143.1,291.2,439.3,587.4,735.5,883.6,1031.7,1179.8])

    def test_guide_contact_sheet(self):
        rows = self.rows("brackets.csv")
        with fitz.open(ROOT/"showcase/guide-alignments.pdf") as sheets:
            self.assertEqual(len(sheets),5)
            overview = sheets[0].get_text()
            counts = re.findall(r"^(\d+) holes$",overview,re.M)
            self.assertEqual(len(counts),6)
            self.assertEqual(sum(map(int,counts)),44)
            for page,(side,level) in enumerate((("front","top"),("front","bottom"),
                                                ("rear","top"),("rear","bottom")),1):
                detail = sheets[page].get_text()
                cases = re.findall(r"^(\d+) +([A-Za-z ]+)\n(\d+) mm disc$",detail,re.M)
                expected = [i for i,r in enumerate(rows,1) if r["face"]==side and r["level"]==level and not r["bracket"].startswith("brace")]
                self.assertEqual(sorted(int(n) for n,_,_ in cases),expected)
                for number,label,diameter in cases:
                    short = rows[int(number)-1]["entry"]=="edge"
                    self.assertEqual(int(diameter),92 if short else 70)
        self.assertTrue((ROOT/"showcase/guide-alignments.png").is_file())

    def test_two_guide_plate(self):
        from hashlib import sha256
        folder = ROOT/"output/drill_guides"
        project, = yaml.safe_load((folder/"plates.yaml").read_bytes())["files"]
        self.assertEqual(project["sha256"],sha256((folder/"working.3mf").read_bytes()).hexdigest())
        plate, = project["plates"]
        self.assertEqual(plate["printed_pieces"],2)
        self.assertCountEqual(plate["source_stls"],["parts/"+self.data[k]+"/3dpr.stl" for k in ("face_source","drill_source")])
        for p,digest in zip(plate["source_stls"],plate["source_sha256"],strict=True):
            self.assertEqual(sha256((ROOT/p).read_bytes()).hexdigest(),digest)

    def test_tools(self):
        from hashlib import sha256
        checks = json.loads((self.folder/"checks.json").read_bytes())
        self.assertEqual(checks["drill_guide_positions"],44)
        tools = sorted((ROOT/"parts").glob("*_systempak_218_tool_*"))
        self.assertEqual(len(tools),7)
        for folder in tools:
            with self.subTest(tool=folder.name):
                record = yaml.safe_load((folder/"working.yaml").read_bytes())["oobb_details"]
                scene = (folder/"assembled.scad").read_text()
                for path in re.findall(r'import\("([^"]+)"',scene):
                    self.assertTrue((folder/path).is_file(),path)
                if record["oobb_type"] not in ("drawer_drill_guide","drawer_corner_tool"):
                    self.assertIn(record.get("runner",self.data["runner"])["wood_screw"],scene)
                    continue
                checks = json.loads((folder/"checks.json").read_bytes())
                if "drill" in record:
                    d = record["drill"]
                    lengths = dict(face=3,edge=1.25)
                    count = [1]
                    self.assertEqual(d["nub_length_mm"],lengths[d["mode"]])
                    self.assertEqual(checks["right_hand_pitch_mm"],1.5)
                    self.assertGreater(min(checks["clearance_mm"].values()),0)
                    mesh = trimesh.load_mesh(folder/"3dpr.stl")
                    diameter = 70 if d["mode"]=="face" else 92
                    np.testing.assert_allclose(mesh.extents,[diameter,diameter,32])
                    self.assertEqual(checks["clearance_mm"]["nub_wall"],.8)
                    self.assertEqual(checks["clearance_mm"]["nub_radial"],.2)
                    contacts = checks["bearing_contact"].values()
                    self.assertEqual(sum(v["positions"] for v in contacts),28 if d["mode"]=="face" else 16)
                    self.assertGreater(min(v["min_mm2"] for v in contacts),d["minimum_contact_mm2"])
                    shoulder = d["shoulder_height_mm"]
                    self.assertFalse(list(folder.glob("saddle_*.stl")))
                    if d["mode"]=="edge":
                        from working_drill_guide import edge_lands
                        pad = edge_lands(**record)
                        mask = np.isclose(mesh.triangles[:,:,2],shoulder+d["fence_depth_mm"]).all(axis=1)
                        pad_area = mesh.area_faces[mask & (np.linalg.norm(mesh.triangles_center[:,:2],axis=1)>10)].sum()
                        self.assertAlmostEqual(pad_area,pad.area,delta=.05)
                        self.assertGreater(pad_area,260)
                        self.assertAlmostEqual(mesh.bounds[1,2],32)
                        self.assertEqual(d["fence_depth_mm"],5)
                        self.assertEqual(d["nub_length_mm"],1.25)
                        near_top = mesh.section(plane_normal=[0,0,1],plane_origin=[0,0,31.98])
                        self.assertEqual(len(near_top.discrete),1)
                        self.assertGreater(near_top.vertices[:,1].max(),40)
                        self.assertGreater(near_top.vertices[:,0].max(),40)
                        self.assertEqual(set(checks["bearing_contact"]),{"corner","tee"})
                        self.assertEqual(checks["bearing_contact"]["tee"]["positions"],12)
                        self.assertGreater(min(checks["tee_end_wall_mm"]),2)
                        self.assertFalse((folder/"inner_brace.scad").exists())
                        tee = trimesh.load_mesh(ROOT/"source_file/hardware"/(record["hardware"]["tee"]+".stl"))
                        self.assertAlmostEqual(tee.extents[0],d["tee_span_mm"],places=3)
                    else:
                        for y,gap in ((-18,21.7),(8,21.7),(16,18.5)):
                            # Both cheeks continue below the end stop and straddle the stock.
                            cut = mesh.section(plane_normal=[0,1,0],plane_origin=[0,y,0])
                            ends = cut.vertices[cut.vertices[:,2]>31.99,0]
                            self.assertAlmostEqual(ends[ends>0].min(),gap/2,delta=.04)
                            self.assertAlmostEqual(ends[ends<0].max(),-gap/2,delta=.04)
                    for level in (shoulder+.02,shoulder+d["nub_length_mm"]-.02):
                        cut = mesh.section(plane_normal=[0,0,1],plane_origin=[0,0,level])
                        radii = np.linalg.norm(cut.vertices[:,:2],axis=1)
                        inner = radii[radii<10]
                        np.testing.assert_allclose([min(inner),max(inner)],[2.8,3.6],atol=.005)
                        self.assertGreater(max(radii),13)
                    for z in (.01,.2,.39):
                        mouth = mesh.section(plane_normal=[0,0,1],plane_origin=[0,0,z])
                        inner = np.linalg.norm(mouth.vertices[:,:2],axis=1).min()
                        self.assertAlmostEqual(inner,7.62,delta=.01)
                    plate = mesh.section(plane_normal=[0,0,1],plane_origin=[0,0,shoulder-.02])
                    self.assertEqual(len(plate.discrete),2)
                    self.assertGreater(max(np.linalg.norm(plate.vertices[:,:2],axis=1)),23.4)
                    grip = np.linalg.norm(mesh.vertices[:,:2],axis=1)
                    self.assertGreater(np.sum(np.isclose(grip,diameter/2-d["knurl_depth_mm"])),100)
                elif record["tool"]["kind"]=="screw":
                    count = [9]
                    self.assertEqual(checks["travel_mm"],[0,1.5,3])
                    self.assertEqual(checks["maximum_opening_mm"],21)
                    self.assertEqual(checks["screw_withdrawal_mm"],4.2)
                    self.assertEqual(checks["release_gap_mm"],0)
                    self.assertEqual(checks["hole_count"],{"m6":26,"m3":37})
                    self.assertEqual(scene.count("hardware_set_screw_m6_60_mm_length.stl"),2)
                    for i,a in enumerate(checks["grid"]):
                        for b in checks["grid"][:i]:
                            self.assertGreaterEqual(np.linalg.norm(np.subtract(a["centre_mm"],b["centre_mm"])),7.499)
                    self.assertGreater(min(checks[k] for k in ("jam_seat_clearance_mm","tip_gap_mm")),0)
                    self.assertEqual(scene.count(record["tool"]["m6"]+".stl"),6)
                else:
                    count = [1,2]
                    self.assertGreater(checks["pad_width_clearance_mm"],0)
                    self.assertGreater(checks["bar_to_brace_mm"],0)
                index = yaml.safe_load((folder/"plates.yaml").read_bytes())
                file, = index["files"]
                self.assertEqual([p["printed_pieces"] for p in file["plates"]],count)
                self.assertEqual(file["sha256"],sha256((folder/"working.3mf").read_bytes()).hexdigest())
                with fitz.open(folder/"assembly_instructions.pdf") as doc:
                    self.assertEqual(len(doc),8)
                for plate in file["plates"]:
                    for path,digest in zip(plate["source_stls"],plate["source_sha256"],strict=True):
                        self.assertEqual(sha256((ROOT/path).read_bytes()).hexdigest(),digest)

    def test_all_examples(self):
        for guide in sorted((ROOT/"parts").glob("*/README_AI.md")):
            code, = re.findall(r"```python\n(.*?)\n```",guide.read_text(encoding="utf-8"),re.S)
            self.assertIn(guide.parent.name,code)
            exec(compile(code,str(guide),"exec"),{})

