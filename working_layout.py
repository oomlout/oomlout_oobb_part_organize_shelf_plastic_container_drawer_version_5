"""Nest two matching short cabinets. Blade travel and labels come from OOBB base."""
from math import floor, isclose
from presentation.scripts.lib.panel_saw import eligible as check_panel, outputs, schedule


def layout(**kwargs):
    stock = kwargs.get("stock", {})
    guide = kwargs.get("saw_guide", {})
    jig = kwargs.get("jig", {})
    runner = kwargs.get("runner", {})
    gauge = kwargs.get("gauge", {})
    tub = kwargs.get("container", {})
    hw = kwargs.get("hardware", {})
    width,length = stock["sheet_mm"]
    k,t = stock["kerf_mm"], runner["stock_mm"]
    cap,u,d = stock["cap_mm"],stock["upright_mm"],stock["depth_mm"]
    sets = guide["sets"]
    pitch = jig["pitch_mm"]
    count = round((cap+gauge["span_mm"])/(t+gauge["span_mm"]))
    bays = count-1
    if len(sets)!=2 or not isclose(bays*gauge["span_mm"]+count*t,cap,abs_tol=1e-5):
        raise ValueError("Check the two sets, gauge span and stock thickness")
    if not isclose(len(sets)*(u+k)+cap,length,abs_tol=1e-6):
        raise ValueError("Two upright cuts must leave the exact top or bottom length")
    if u%stock["upright_increment_mm"] or any(v%stock["preferred_increment_mm"] for v in (d,cap)):
        raise ValueError("Off-grid saw setting or workshop target")
    # The long upright arms pass alongside the pot. Only the horizontal arm spans the bay.
    lip = hw["channel_mm"]/2 + hw["wall_mm"] - t/2
    headroom = tub["high_mm"]-tub["lip_height_mm"]+lip+stock["min_bracket_gap_mm"]
    rows = floor((u-headroom)/pitch)
    if rows<1 or d<runner["stop_face_mm"]+runner["stop_thickness_mm"]:
        raise ValueError("Check runner and container clearance")
    ddict_sheets = []
    ddict_sheets.append(dict(id=guide["sheet"],w=length,h=width,thickness=t))
    ddict_splits = []
    targets = {}
    src = guide["sheet"]
    roles = guide["panel_roles"]
    caps = [f"{unit}-{panel}" for unit in sets for panel in roles]
    for i in range(count):
        strip = f"R{i+1:02}"
        rem = f"R{i+count+1:02}" if i<count-1 else "K01"
        ddict_splits.append(dict(source=src,axis="y",setting_mm=d,first=strip,second=rem,operation="Long rip"))
        src = rem
        tail = f"R{2*count+i:02}"
        for j,unit in enumerate(sets):
            key = f"{unit}-U{i+1:02}"
            end = caps[i] if i<len(caps) else "K02"
            ddict_splits.append(dict(source=strip if j==0 else tail,axis="x",setting_mm=u,first=key,
                                     second=tail if j==0 else end,operation="Crosscut"))
            targets[key] = [u,d]
        if i<len(caps):
            targets[end] = [cap,d]
    # This order has a confirmed local strip exception. Retain the published limits in stock.
    if d!=stock["approved_strip_mm"]:
        raise ValueError("Check local strip agreement")
    local = dict(stock,min_panel_mm=[stock["min_panel_mm"][0],d])
    saw = schedule(stock=local,sheets=ddict_sheets,splits=ddict_splits,integer=False)
    for row in saw:
        row["station"] = guide["store"]
        for key,w,h,_ in outputs(row):
            if key in targets and [w,h]!=targets[key]:
                raise ValueError("Check finished panel "+key)
    # Cut the remaining wide strip separately, leaving the narrow waste in the workshop.
    wide = guide["wide_offcut"]
    pieces = wide["quantity"]
    src = wide["source"]
    w,h = next((w,h) for row in saw for key,w,h,_ in outputs(row) if key==src)
    increment = stock["preferred_increment_mm"]
    setting = floor((w/pieces-k)/increment)*increment
    if setting<=0:
        raise ValueError("Check stock and workshop trim allowances")
    ddict_offcut = []
    for i in range(pieces):
        step = len(saw)+i+1
        last = i==pieces-1
        rem = "W01" if last else f"KR{i+1:02}"
        ddict_offcut.append(dict(step=step,station=guide["finishing_station"],operation="Wide offcut",
            sheet=guide["sheet"],stock_mm=t,source=src,source_w_mm=w,source_h_mm=h,
            setting_mm=setting,datum="left",divide_mm=w,other_mm=h,span_mm=h,
            first=f'{wide["source"]}-{i+1:02}',first_mm=setting,kerf_mm=k,second=rem,remainder_mm=w-setting-k,
            first_next_step=None,second_next_step=None if last else step+1))
        src,w = rem,w-setting-k
    return dict(bays=bays,rows=rows,capacity=bays*rows,width_mm=cap,height_mm=u+2*t,upright_mm=u,
                depth_mm=d,length_mm=length,width_stock_mm=width,sets=sets,saw=saw,offcut=ddict_offcut,finish_mm={},
                yield_percent=round(100*(len(sets)*(count*u+2*cap)*d+pieces*setting*h)/(width*length),2),
                centres_mm=[t/2+n*(gauge["span_mm"]+t) for n in range(count)],
                bearing_mm=[round(pitch*n,5) for n in range(1,rows+1)])

