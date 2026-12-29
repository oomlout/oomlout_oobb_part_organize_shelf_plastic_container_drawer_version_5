"""Schedule labelled guillotine splits by blade travel, independently of drawing order.

Adapted from oomlout_oobb_part_organize_shelf_unit_version_5/working_cutting.py.
Lengths are millimetres. A split names both outputs and consumes exactly one blank.
"""
from math import isfinite


def eligible(stock, length, height, thickness):
    a, b = sorted((length,height), reverse=True)
    lo, hi = stock["min_panel_mm"], stock["max_panel_mm"]
    if not (lo[0] <= a <= hi[0] and lo[1] <= b <= hi[1] and 0 < thickness <= hi[2]):
        raise ValueError(f"Outside panel saw limits: {length:g} x {height:g} x {thickness:g}")


def schedule(**kwargs):
    stock = kwargs.get("stock", {})
    sheets = kwargs.get("sheets", [])
    splits = kwargs.get("splits", [])
    integer = kwargs.get("integer", False)
    k = stock["kerf_mm"]
    if not isfinite(k) or k <= 0:
        raise ValueError("A positive measured kerf is required")
    live = {}
    for sheet in sheets:
        name = sheet["id"]
        if name in live:
            raise ValueError("Repeated sheet ID")
        live[name] = (sheet["w"],sheet["h"],sheet["thickness"],name)
    seen = set(live)
    waiting = {}
    for split in splits:
        src = split["source"]
        if src in waiting or split["axis"] not in ("x","y"):
            raise ValueError(f"Duplicate source or invalid axis for {src}")
        waiting[src] = split
    ddict_steps = []
    while waiting:
        previous = ddict_steps[-1] if ddict_steps else {}
        def priority(name):
            row = waiting[name]
            span = live[name][1 if row["axis"]=="x" else 0]
            return (-span,row["setting_mm"]!=previous.get("setting_mm"),
                    name not in (previous.get("first"),previous.get("second")),name)
        ready = waiting.keys() & live.keys()
        if not ready:
            raise ValueError(f"Unreachable or already consumed stock: {list(waiting)}")
        src = min(ready,key=priority)
        row = waiting.pop(src)
        w,h,t,sheet = live.pop(src)
        x = row["axis"]=="x"
        length,span = (w,h) if x else (h,w)
        setting = row["setting_mm"]
        remainder = round(length-setting-k,6)
        for size in (length,setting,remainder):
            eligible(stock,size,span,t)
        if integer and any(v%1 for v in (length,span,setting,remainder,k)):
            raise ValueError("Expected whole millimetres")
        for role,side in (("first",setting),("second",remainder)):
            key = row[role]
            if key in seen:
                raise ValueError(f"Repeated output {key}")
            seen.add(key)
            live[key] = (side,span,t,sheet) if x else (span,side,t,sheet)
        ddict_steps.append(dict(step=len(ddict_steps)+1,setting_mm=setting,
             datum="left" if x else "bottom",source=src,source_w_mm=w,source_h_mm=h,
             span_mm=span,first=row["first"],second=row["second"],kerf_mm=k,
             sheet=sheet,stock_mm=t,operation=row.get("operation",""),
             divide_mm=length,other_mm=span,first_mm=setting,remainder_mm=remainder))
    recall = {row["source"]:row["step"] for row in ddict_steps}
    for row in ddict_steps:
        for side in ("first","second"):
            row[side+"_next_step"] = recall.get(row[side])
    return ddict_steps


def outputs(row):
    for side,dim in (("first",row["setting_mm"]),("second",row["remainder_mm"])):
        span = row["span_mm"]
        w,h = (dim,span) if row["datum"]=="left" else (span,dim)
        yield row[side],w,h,row[side+"_next_step"]

