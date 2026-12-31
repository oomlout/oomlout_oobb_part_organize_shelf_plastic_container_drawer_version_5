"""Resolve links between full-ID source records before OOMP builds the CAD kwargs."""
from copy import deepcopy
from part_details import definition_id
from working_layout import layout


def main(**kwargs):
    extras = kwargs.get("extras", [])
    records = {definition_id(p): p for p in extras}
    for part in extras:
        if "hardware_source" in part:
            part["hardware"] = deepcopy(records[part["hardware_source"]]["hardware"])
        if "cabinet_source" in part:
            parent = records[part["cabinet_source"]]
            for key, value in parent.items():
                if key.endswith("_source") or key in ("stock", "hardware", "container"):
                    part.setdefault(key, deepcopy(value))
        if "bracket_source" in part:
            cabinet = records[part["bracket_source"]]
            part["hardware"] = deepcopy(cabinet["hardware"])
            part["printing"] = deepcopy(cabinet["printing"])
            part["stock_mm"] = records[cabinet["runner_source"]]["runner"]["stock_mm"]
        for group in ("runner", "gauge", "jig", "drill", "carrier", "container"):
            key = group + "_source"
            if key in part:
                part[group] = deepcopy(records[part[key]][group])
        if "face" in part:
            part["drill"].update(part["face"])
        if part.get("short"):
            cabinet = records[part["clearance_source"]]
            hw = cabinet["hardware"]
            part["short_length_mm"] = cabinet["stock"]["depth_mm"]-hw["grip_mm"]-hw["runner_end_gap_mm"]
            part["hole_centres_from_front_mm"] = deepcopy(records[part["pattern_source"]]["hole_centres_from_front_mm"])
        if part.get("oobb_type") in ("drawer_cabinet","drawer_fiesta_cabinet"):
            for side,key in (("left","runner_source"),("right","right_source")):
                record = records[part[key]]
                if record["hand"]!=side:
                    raise ValueError("Check the runner hand")
                part[side+"_holes_mm"] = record["hole_centres_from_front_mm"]
            part["layout"] = layout(**part)
