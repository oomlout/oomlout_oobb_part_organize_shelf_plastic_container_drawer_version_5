"""Resolve links between full-ID source records before OOMP builds the CAD kwargs."""
from copy import deepcopy
from part_details import definition_id
from working_layout import layout


def main(**kwargs):
    extras = kwargs.get("extras", [])
    records = {definition_id(p): p for p in extras}
    for part in extras:
        if "cabinet_source" in part:
            parent = records[part["cabinet_source"]]
            for key, value in parent.items():
                if key.endswith("_source") or key in ("stock", "hardware", "container"):
                    part.setdefault(key, deepcopy(value))
        for group in ("runner", "gauge", "jig"):
            key = group + "_source"
            if key in part:
                part[group] = deepcopy(records[part[key]][group])
        if part.get("oobb_type") == "drawer_cabinet":
            for key, side in (("runner_source", "left"), ("opposite_source", "right")):
                rail = records[part[key]]
                if rail["hand"] != side:
                    raise ValueError(f"Wrong hand for {key}")
                part[side + "_holes_mm"] = rail["hole_centres_from_front_mm"]
            part["layout"] = layout(**part)

