"""Regression checks on the published cabinet, runners and setting tools."""
import csv
import json
from pathlib import Path
import re
import unittest

import fitz
import numpy as np
import trimesh
import yaml
from working_layout import check_panel, layout

ROOT = Path(__file__).resolve().parents[1]


class DrawerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder, = (ROOT/"parts").glob("*_half_sheet")
        cls.data = yaml.safe_load((cls.folder/"working.yaml").read_bytes())["oobb_details"]
        cls.plan = cls.data["layout"]

    def rows(self, filename):
        with (self.folder/filename).open(encoding="utf-8") as stream:
            return list(csv.DictReader(stream))

    def test_build_and_cut_dimensions(self):
        p = self.plan
        self.assertEqual(layout(**self.data),p)
        self.assertEqual((p["bays"],p["rows"],p["capacity"]),(4,6,24))
        self.assertEqual((p["width_mm"],p["height_mm"],p["depth_mm"]),(605,950.5,195))
        cuts = self.rows("cut_list.csv")
        self.assertEqual(len(cuts),18)
        self.assertEqual([r["role"] for r in cuts if r["panel"].startswith("C")],["Bottom","Top"]*2)
        extra = [r for r in cuts if r["unit"]=="K01"]
        self.assertEqual([(int(r["length_mm"]),int(r["depth_mm"])) for r in extra],[(605,230)]*4)
        self.assertEqual([int(r["x_mm"]) for r in extra],[0,608,1216,1824])
        self.assertEqual([r["setting_mm"] for r in p["offcut"]],[605]*4)
        self.assertEqual([r["remainder_mm"] for r in p["saw"][6::2]],[605]*5)
        self.assertEqual(2*(p["upright_mm"]+self.data["stock"]["kerf_mm"])+p["width_mm"],2440)
        self.assertEqual(p["bearing_mm"],[146.7,293.4,440.1,586.8,733.5,880.2])
        self.assertEqual([r["remainder_mm"] for r in p["offcut"]],[1832,1224,616,8])
        self.assertEqual(sum(r["setting_mm"]+r["kerf_mm"] for r in p["offcut"])+8,2440)
        self.assertEqual(len(p["finish_mm"]),0)
        self.assertEqual([r["setting_mm"] for r in p["saw"]],[195]*5+[914.5]*10)
        self.assertEqual([r["span_mm"] for r in p["saw"]],[2440]*5+[195]*10)
        for unit in ("A","B"):
            subset = [r for r in cuts if r["unit"]==unit]
            self.assertEqual(sorted(float(r["length_mm"]) for r in subset),[605]*2+[914.5]*5)
            self.assertTrue(all(int(r["depth_mm"])==195 for r in subset))
        for row in cuts:
            self.assertEqual(row["piece"],row["unit"]+"-"+row["panel"])
            for dimension in ("length_mm","depth_mm"):
                self.assertEqual(float(row[dimension])%(.5 if row["role"]=="Upright" else 5),0)
                self.assertEqual(float(row["blank_"+dimension]),float(row[dimension]))
        rows = self.rows("saw.csv")
        self.assertEqual([int(r["step"]) for r in rows],list(range(1,20)))
        self.assertEqual([float(r["setting_mm"]) for r in rows],[195]*5+[914.5]*10+[605]*4)
        self.assertEqual([r["station"] for r in rows],["B&Q"]*15+["Workshop"]*4)
        for row in rows:
            before,take,after,other = (float(row[k+"_mm"]) for k in ("divide","first","remainder","other"))
            self.assertEqual(take+after+3,before)
            self.assertEqual(take%(.5 if row["operation"]=="Crosscut" else 5),0)
            if row["station"]=="Workshop":
                continue
            for piece in (take,after):
                check_panel(dict(self.data["stock"],min_panel_mm=[500,195]),piece,other,18)
        with self.assertRaises(ValueError):
            check_panel(self.data["stock"],499,230,18)
        with fitz.open(self.folder/"cutting.pdf") as guide:
            self.assertEqual(len(guide),9)
            content = guide[0].get_text()
            for n in (914.5,605,195,230,1220,2440):
                self.assertIn(str(n),content)
            for index in (0,1,6):
                self.assertEqual(guide[index].get_text().count("Set saw to 605 mm"),1)
            for key in ("A-C01","A-C02","B-C01","B-C02","K01-01","K01-04"):
                self.assertIn(key,guide[1].get_text())
        with fitz.open(self.folder/"labels.pdf") as labels:
            self.assertEqual(len(labels),34)
            self.assertIn("K01-04",labels[-1].get_text())
        with fitz.open(self.folder/"assembly_instructions.pdf") as book:
            self.assertEqual(len(book),16)
            self.assertIn("Parts for one shelf",book[2].get_text())
        self.assertEqual((self.folder/"assembly_instructions.html").read_text(encoding="utf8").count("data:image/png;base64"),16)

    def test_print_kit(self):
        from hashlib import sha256
        index = yaml.safe_load((self.folder/"plates.yaml").read_bytes())
        file, = index["files"]
        self.assertEqual(sha256((self.folder/file["file"]).read_bytes()).hexdigest(),file["sha256"])
        self.assertEqual([p["printed_pieces"] for p in file["plates"]],[3,10,8,8,8,8,8,20,104])
        for plate,counts in zip(file["plates"][-2:],({"corner":8,"tee":12},{"adapter":52,"cap":52})):
            for kind,n in counts.items():
                self.assertEqual(sum(obj["name"].startswith("M7 Confirmat "+kind+" ") for obj in plate["objects"]),n)
            self.assertTrue(all("confirmat" in path for path in plate["source_stls"]))
        self.assertEqual(sum(int(r["quantity"]) for r in self.rows("bom.csv") if r["file"]),177)
        for plate in file["plates"]:
            for path,digest in zip(plate["source_stls"],plate["source_sha256"],strict=True):
                self.assertEqual(sha256((ROOT/path).read_bytes()).hexdigest(),digest)
        for check in index.get("slice_validation",[]):
            self.assertEqual(check["sha256"],file["sha256"])
            self.assertFalse(any(p["warnings"] for p in check["plates"]))

    def test_hardware_and_rail_coordinates(self):
        self.assertEqual(len(self.rows("brackets.csv")),52)
        screws = self.rows("holes.csv")
        self.assertEqual(len(screws),96)
        for hand,holes in (("left",{30,150}),("right",{45,165})):
            self.assertEqual({float(r["from_front_mm"]) for r in screws if r["runner"]==hand},holes)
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
        self.assertEqual(check["checked_confirmat_screws"],52)
        self.assertAlmostEqual(check["clearance_mm"]["confirmat_head_to_cap"],.3155,places=4)
        self.assertEqual(check["front_projection_mm"],0)
        self.assertEqual(check["container_depth_mm"],195)
        self.assertGreater(min(check["clearance_mm"].values()),0)
        self.assertEqual(check["clearance_mm"]["between_tubs"],12.7)
        self.assertEqual(check["clearance_mm"]["under_base"],23.4)
        self.assertEqual(check["clearance_mm"]["above_lid"],23.6)
        self.assertEqual(sorted({float(r["above_upright_bottom_mm"]) for r in self.rows("holes.csv")}),
                         [141.7,288.4,435.1,581.8,728.5,875.2])

    def test_all_examples(self):
        for guide in sorted((ROOT/"parts").glob("*/README_AI.md")):
            code, = re.findall(r"```python\n(.*?)\n```",guide.read_text(encoding="utf-8"),re.S)
            self.assertIn(guide.parent.name,code)
            exec(compile(code,str(guide),"exec"),{})

