"""Full sheet, two matching frames. The factory sheet width sets the upright height."""
from presentation.scripts.lib.panel_saw import eligible, schedule, outputs

check_panel = eligible


def layout(**kwargs):
    data = kwargs
    spec = kwargs.get("saw_guide", {})
    s = data["stock"]
    u,length = s["sheet_mm"]
    t,k,d = data["runner"]["stock_mm"],s["kerf_mm"],s["depth_mm"]
    n = s["bays"]+1
    cap = n*t+(n-1)*data["gauge"]["span_mm"]
    jig,tub,hw = data["jig"],data["container"],data["hardware"]
    count,pitch = s["rows"],jig["pitch_mm"]
    overhead = tub["high_mm"]-tub["lip_height_mm"]+data.get("carrier",{}).get("band_mm",0)
    bracket = hw["channel_mm"]/2+hw["wall_mm"]-t/2
    minimum = s.get("minimum_top_mm",bracket+s.get("min_bracket_gap_mm",0))
    if (cap != s["cap_mm"] or d!=s["approved_strip_mm"] or u!=s["upright_mm"]
        or len(spec["sets"])!=2 or cap%s.get("preferred_cap_mm",s.get("preferred_increment_mm",1))
        or d%5 or u%s.get("upright_increment_mm",s.get("increment_mm",1))):
        raise ValueError("Check opening width, stock dimensions and approved strip size")
    if (count*pitch+overhead+minimum>u or pitch<tub["high_mm"]+data.get("carrier",{}).get("band_mm",0)
        or pitch<s.get("min_pitch_mm",0) or pitch-tub["lip_height_mm"]<bracket
        or d<data["runner"]["stop_face_mm"]+data["runner"]["stop_thickness_mm"]):
        raise ValueError("Check row pitch, bracket and stop clearances")
    cap = int(cap)
    ddict_sheets = []
    ddict_sheets.append(dict(id=spec["sheet"],w=length,h=u,thickness=t))
    ddict_splits = []
    units = spec["sets"]
    strips = [(f"{unit}-U{i:02}",u) for unit in units for i in range(1,n+1)]
    strips.extend((f"{unit}-P",cap) for unit in units)
    src = spec["sheet"]
    for i,(piece,_) in enumerate(strips,1):
        rem = f"R{i:02}" if i<len(strips) else "K01"
        ddict_splits.append(dict(source=src,axis="x",setting_mm=d,first=piece,second=rem,operation="Full-width strip"))
        src = rem
    for i,unit in enumerate(units,2):
        ddict_splits.append(dict(source=unit+"-P",axis="y",setting_mm=cap,first=unit+"-C01",
                                 second=unit+"-R",operation="Bottom"))
        ddict_splits.append(dict(source=unit+"-R",axis="y",setting_mm=cap,first=unit+"-C02",
                                 second=f"K{i:02}",operation="Top"))
    # Workshop trim pieces can be narrower than the store's local strip agreement.
    rows = schedule(stock=dict(s,min_panel_mm=[1,1]),sheets=ddict_sheets,splits=ddict_splits,integer=True)
    store_limits = dict(s,min_panel_mm=[s["min_panel_mm"][0],d])
    for row in rows:
        row["station"] = spec["finishing_station"]
        if row["step"]<len(strips):
            for size in (row["divide_mm"],row["setting_mm"],row["remainder_mm"]):
                eligible(store_limits,size,row["span_mm"],t)
            row["station"] = spec["store"]
    waste = length-len(strips)*(d+k)
    trim = u-2*(cap+k)
    useful = 2*(n*u+2*cap)*d
    sawdust = k*sum(row["span_mm"] for row in rows)
    assert useful+sawdust+waste*u+2*trim*d==length*u
    final = {key:(w,h) for row in rows for key,w,h,nxt in outputs(row) if not nxt}
    for unit in units:
        assert sorted(v for key,v in final.items() if key.startswith(unit))==[(d,cap)]*2+[(d,u)]*n
    return dict(bays=n-1,rows=count,capacity=(n-1)*count,width_mm=cap,height_mm=u+2*t,upright_mm=u,
                depth_mm=d,length_mm=length,width_stock_mm=u,sets=units,saw=rows,offcut=[],finish_mm={},
                yield_percent=round(100*useful/(length*u),2),strip_waste_mm=waste,plate_waste_mm=trim,
                centres_mm=[t/2+i*(data["gauge"]["span_mm"]+t) for i in range(n)],
                bearing_mm=[round(pitch*i,5) for i in range(1,count+1)])
