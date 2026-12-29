"""Search straight rips with arbitrary crosscuts, all dimensions in mm."""
from math import floor


def layout(**kwargs):
    stock = kwargs.get("stock", {})
    fraction = kwargs.get("sheet_fraction", 1)
    jig = kwargs.get("jig", {})
    runner = kwargs.get("runner", {})
    gauge = kwargs.get("gauge", {})
    tub = kwargs.get("container", {})
    a, b = stock["sheet_mm"]
    k, d = stock["kerf_mm"], stock["depth_mm"]
    if fraction == 0.5:
        b = (b-k)/2
    elif fraction != 1:
        raise ValueError("Select a whole sheet or one equal crosscut half")
    t, span = runner["stock_mm"], gauge["span_mm"]
    start = jig["first_gap_mm"] + runner["height_mm"]
    end = start + tub["high_mm"] + stock["top_gap_mm"]
    pitch = jig["pitch_mm"]
    trim = stock["edge_allowance_mm"]
    best = None
    ddict_trials = []
    for length, width in ((a,b), (b,a)):
        usable = length - 2*trim
        strips = floor((width-2*trim+k)/(d+k))
        for rows in range(1, 2 + floor((usable-end)/pitch)):
            h = end + (rows-1)*pitch
            for bays in range(1, 1+floor((usable-t)/(span+t))):
                w = bays*(span+t)+t
                # Exactly two caps, either together or on separate strips.
                for caps in ([2], [1,1]):
                    if len(caps) > strips or max(caps)*(w+k)-k > usable:
                        continue
                    runs = []
                    remaining = bays+1
                    for count in caps + [0]*(strips-len(caps)):
                        posts = min(remaining, floor((usable+k-count*(w+k))/(h+k)))
                        remaining -= posts
                        if posts+count:
                            runs.append("C"*count + "U"*posts)
                    if remaining:
                        continue
                    area = d*(w*2+h*(bays+1))
                    rank = (bays*rows, area, -len(runs), usable)
                    ddict_trials.append(dict(bays=bays, rows=rows, capacity=bays*rows,
                                             rip_length_mm=length, used_strips=len(runs)))
                    if best is None or rank > best:
                        best = rank
                        result = dict(bays=bays, rows=rows, capacity=bays*rows,
                                      width_mm=w, height_mm=h+2*t, upright_mm=h,
                                      length_mm=length, width_stock_mm=width, strips=runs,
                                      yield_percent=round(100*area/(length*width),2),
                                      centres_mm=[t/2+n*(span+t) for n in range(bays+1)],
                                      bearing_mm=[start+n*pitch for n in range(rows)])
    if best is None:
        raise ValueError("No complete frame fits this stock")
    result["feasible_patterns"] = len(ddict_trials)
    return result

