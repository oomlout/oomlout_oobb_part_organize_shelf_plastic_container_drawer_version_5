"""Drill-axis drawings from the validated guide positions in the installed shelf."""
import csv
import json
import numpy as np
import trimesh
import fitz
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A3, landscape
from presentation.scripts.lib.panel_saw_sheets import FONT, fonts, rect, rule
from working_tool_assembly import COLOUR
from working_cabinet import ROOT, BUILD


INK = "#15343d"
MUTED = "#46636a"
ACCENT = "#00757a"
PAPER = "#f0f4f3"
RIM = "#865909"
SKIP = "#aa3733"
LIGHT = "#ffe691"


def text(c,x,y,value,size=12,bold=False,colour=INK,align="left"):
    c.setFillColor(HexColor(colour))
    c.setFont(FONT["bold" if bold else "text"],size)
    {"left":c.drawString,"right":c.drawRightString,"centre":c.drawCentredString}[align](x,y,str(value))


def sections(mesh,depth):
    cut = mesh.section(plane_origin=[0,0,depth],plane_normal=[0,0,1])
    if cut is None:
        return []
    return [loop[:,:2] for loop in cut.discrete]


def views(**kwargs):
    cabinet = kwargs["cabinet"]
    cab = kwargs["cab"]
    parts = kwargs["parts"]
    samples = kwargs["samples"]
    items = json.loads((BUILD/(cabinet.name+".json")).read_bytes())
    rows = list(csv.DictReader((cabinet/"brackets.csv").read_text().splitlines()))
    boards, brackets, guides = [], {}, {}
    for item in items:
        if item["role"]=="board":
            board = trimesh.creation.box(item["size"])
            boards.append(board.apply_translation(np.array(item["matrix"])[:3,3]+np.array(item["size"])/2))
        if item["role"]=="bracket":
            key = tuple(np.array(item["matrix"])[:3,3])
            brackets[key] = trimesh.load_mesh(ROOT/item["mesh"]).apply_transform(item["matrix"])
    for folder,record in parts:
        if record["oobb_type"]=="drawer_drill_guide":
            guides[folder.name] = (record["drill"],trimesh.load_mesh(folder/"3dpr.stl"))
    ddict_views = []
    for sample in samples:
        index = sample["seat_number"]
        row = rows[index-1]
        d,guide = guides[sample["part"]]
        centre = np.array(sample["centre"])
        joint = np.array(sample["joint"])
        if not np.allclose(centre,[float(row[k]) for k in ("x_from_left_mm","y_from_front_mm","z_from_floor_mm")]):
            raise ValueError(f"Wrong bracket position at row {index}")
        # Viewed towards the MDF. Keep the same upright order across each side of the shelf.
        mat = np.array(sample["pose"])
        axis = mat[:3,2]
        right = np.array([1 if row["face"]=="front" else -1,0,0])
        up = np.cross(right,axis)
        local = np.eye(4)
        local[:3,:3] = np.vstack([right,up,axis])
        local[:3,3] = -local[:3,:3]@centre
        def transform(mesh):
            return mesh.copy().apply_transform(local)
        bracket = transform(brackets[tuple(joint)])
        disc = guide.copy().apply_transform(local@mat)
        near = d["nub_length_mm"]-.1
        far = d["fence_depth_mm"]-.1
        stock = [loop for b in boards for loop in sections(transform(b),far)]
        outline = sections(bracket,near)
        stop = sections(disc,far)
        tip = sections(disc,near)
        if not all((stock,outline,stop,tip)):
            raise ValueError(f"Incomplete section at row {index}")
        kind = row["bracket"].split("_")[0]
        delta = centre-joint
        omit = None
        if row["entry"]=="edge":
            group = ("corner_tab" if row["bracket"]=="corner" else "mirror_tab") if kind=="corner" else "tee_tab"
        else:
            if kind=="tee":
                group = "tee_left" if delta@right<0 else "tee_right"
            else:
                group = "corner_arm"
            # The crossing hole lies one pitch from the joint, towards the upright.
            point = joint-centre
            omit = (point@right,point@up+cab["hardware"]["offset_mm"]*(1 if row["level"]=="bottom" else -1))
        ddict_views.append(dict(index=index,group=group,row=row,guide=d,stock=stock,
                                bracket=outline,stop=stop,tip=tip,omit=omit))
    return ddict_views


def plot(**kwargs):
    c = kwargs["canvas"]
    v = kwargs["view"]
    x,y,w,h = kwargs["box"]
    radius = v["guide"]["boss_mm"]/2
    bounds = np.vstack([*v["bracket"],[-radius,-radius],[radius,radius]])
    if "window" in kwargs:
        bounds = np.asarray(kwargs["window"])
    low,high = bounds.min(axis=0),bounds.max(axis=0)
    scale = min((w-14)/(high[0]-low[0]),(h-14)/(high[1]-low[1]))
    cx,cy = np.array([x+w/2,y+h/2])-scale*(low+high)/2
    c.saveState()
    rect(c,x,y,w,h,PAPER,None)
    window = c.beginPath()
    window.rect(x,y,w,h)
    c.clipPath(window,stroke=0)
    c.translate(cx,cy)
    c.scale(scale,scale)
    c.setLineJoin(1)
    def layer(key,colour,border=INK):
        path = c.beginPath()
        for loop in v[key]:
            path.moveTo(*loop[0])
            for point in loop[1:]:
                path.lineTo(*point)
            path.close()
        c.setFillColor(HexColor(colour))
        c.setStrokeColor(HexColor(border))
        c.setLineWidth(.7/scale)
        c.drawPath(path,stroke=1,fill=1,fillMode=0)
    layer("stock",COLOUR["board"],"#865d38")
    layer("bracket",COLOUR["teal"])
    layer("tip",LIGHT)
    layer("stop",COLOUR["yellow"])
    c.setStrokeColor(HexColor(RIM))
    c.setLineWidth(1/scale)
    c.setDash(3/scale,2/scale)
    c.circle(0,0,radius)
    c.setDash()
    if v["omit"] is not None:
        ox,oy = v["omit"]
        c.setStrokeColor(HexColor(SKIP))
        c.setLineWidth(1.8/scale)
        for sign in (1,-1):
            c.line(ox-3,oy-3*sign,ox+3,oy+3*sign)
    c.setFillColor(HexColor("#ffffff"))
    c.setStrokeColor(HexColor(INK))
    c.setLineWidth(1.2/scale)
    c.circle(0,0,v["guide"]["bit_clearance_mm"]/2,fill=1)
    c.setFillColor(HexColor(INK))
    c.circle(0,0,1.1,stroke=0,fill=1)
    for a,b in ((1,0),(0,1),(-1,0),(0,-1)):
        c.line(4*a,4*b,7*a,7*b)
    c.restoreState()



def legend(c,w,y,d):
    labels = [(COLOUR["yellow"],f'{d["fence_depth_mm"]} mm stop'),(LIGHT,"Tip / step"),
              (COLOUR["teal"],"Bracket"),(COLOUR["board"],"MDF"),(RIM,"Disc rim"),(INK,"Drill here"),(SKIP,"Leave empty")]
    for i,(colour,name) in enumerate(labels):
        x = 28+i*(w-56)/len(labels)
        if i==4:
            c.setStrokeColor(HexColor(RIM))
            c.setLineWidth(1.5)
            c.setDash(3,2)
            c.line(x,y+4,x+14,y+4)
            c.setDash()
        elif i==5:
            c.setStrokeColor(HexColor(INK))
            c.setFillColor(HexColor(INK))
            c.circle(x+6,y+4,5)
            c.circle(x+6,y+4,2,stroke=0,fill=1)
        elif i==6:
            c.setStrokeColor(HexColor(SKIP))
            c.setLineWidth(2)
            c.line(x,y-1,x+10,y+9)
            c.line(x,y+9,x+10,y-1)
        else:
            rect(c,x,y-2,13,13,colour,None)
        text(c,x+20,y,name,11,True)


def overview(**kwargs):
    c = kwargs["canvas"]
    views = kwargs["views"]
    w,h = landscape(A3)
    c.setPageSize((w,h))
    text(c,28,h-34,"SYSTEMPAK 218     /     DRILL GUIDES",12,True,ACCENT)
    text(c,w-28,h-34,f"{len(views)} guided positions per shelf",13,True,ACCENT,"right")
    text(c,27,h-74,"How the drill guides sit on each bracket",32,True)
    text(c,28,h-100,"Look down the drill axis. The grip is hidden so you can see where the yellow stops meet the bracket and MDF.",14)
    legend(c,w,h-133,views[0]["guide"])
    rule(c,28,h-151,w-28)
    cases = [
        ("corner_tab","Front L, left tab","Wrap the front and left edges."),
        ("mirror_tab","Front L, right tab","Turn the disc to wrap the right corner."),
        ("tee_tab","T tab, front or rear","Catch both ends inside the yellow stops."),
        ("corner_arm","Front L arm","Straddle the end of the arm."),
        ("tee_left","T left arm","Slide the U over the left end."),
        ("tee_right","T right arm","Slide the U over the right end.")]
    total = 0
    width = (w-56-28)/3
    for i,(group,title,note) in enumerate(cases):
        choices = [v for v in views if v["group"]==group]
        total += len(choices)
        v = next(v for v in choices if v["row"]["level"]==("top" if i<3 else "bottom")
                 and (v["row"]["face"]=="front" or "tee" not in group))
        d = v["guide"]
        x,y = 28+(i%3)*(width+14),h-183-(i//3)*304
        text(c,x,y,title,17,True)
        text(c,x+width,y+1,f'{len(choices)} holes',12,True,ACCENT,"right")
        text(c,x,y-21,f'{d["boss_mm"]} mm disc   /   {d["nub_length_mm"]} mm tip',13,True,MUTED)
        plot(canvas=c,view=v,box=(x,y-253,width,221))
        text(c,x,y-272,note,12.5)
    if total!=len(views):
        raise ValueError("Missing guide arrangement")
    rule(c,28,72,w-28)
    text(c,28,51,"Use the guides for front L brackets and all T brackets. The triangular rear braces need a separate drilling setup.",15,True)
    text(c,28,31,"Keep the crossed upright hole empty. Seat the disc flat and secure the guide and work before drilling.",13)
    text(c,28,13,"CAD views at different scales. Verify the fit on scrap MDF.",10,False,MUTED)
    c.showPage()


def detail(**kwargs):
    c = kwargs["canvas"]
    views = kwargs["views"]
    level,side = kwargs["level"],kwargs["side"]
    rear = side=="rear"
    w,h = landscape(A3)
    c.setPageSize((w,h))
    selected = [v for v in views if v["row"]["level"]==level and v["row"]["face"]==side]
    uprights = sorted({int(v["row"]["upright"]) for v in selected},reverse=rear)
    text(c,28,h-34,"SYSTEMPAK 218     /     DRILL GUIDES",12,True,ACCENT)
    text(c,w-28,h-34,f'{len(selected)} positions     /     {c.getPageNumber():02}',13,True,ACCENT,"right")
    text(c,28,h-69,("Rear T brackets" if rear else "Front brackets")+" on the "+level+" panel",26,True)
    text(c,28,h-92,"Columns follow the uprights as seen from the "+side+". Look straight into each hole. Numbers match the data rows in brackets.csv.",13)
    legend(c,w,h-119,selected[0]["guide"])
    rule(c,28,h-133,w-28)
    width = (w-56+12)/len(uprights)-12
    row_height = (h-215)/3
    names = dict(corner_tab="L tab",mirror_tab="L tab",tee_tab="T tab",corner_arm="L arm",
                 tee_left="Left arm",tee_right="Right arm")
    order = list(names)
    for i,u in enumerate(uprights):
        x = 28+i*(width+12)
        text(c,x,h-157,f'U{u:02}',15,True,ACCENT)
        column = [v for v in selected if int(v["row"]["upright"])==u]
        for j,v in enumerate(sorted(column,key=lambda v:order.index(v["group"]))):
            y = h-177-j*row_height
            d = v["guide"]
            text(c,x,y,f'{v["index"]:02}   {names[v["group"]]}',12,True)
            text(c,x+width,y,f'{d["boss_mm"]} mm disc',12,True,ACCENT,"right")
            plot(canvas=c,view=v,box=(x,y-row_height+22,width,row_height-29))
    rule(c,28,45,w-28)
    text(c,28,22,"The upper drawing in each column shows the tab on the broad MDF face. The other drawings show the narrow edges. Clamp the guide and work securely.",12)
    c.showPage()
    return [v["index"] for v in selected]


def tee_closeup(**kwargs):
    views = kwargs["views"]
    dest = kwargs["dest"]
    v = next(v for v in views if v["group"]=="tee_tab" and v["row"]["level"]=="top"
             and v["row"]["face"]=="front")
    d = v["guide"]
    half = d["tee_span_mm"]/2
    rim = d["boss_mm"]/2
    depth = d["tee_end_check_mm"]
    pdf = BUILD/"guide-tee.pdf"
    c = Canvas(str(pdf),pagesize=(1000,392),invariant=1)
    text(c,24,355,"How the stops wrap around the T tab",26,True)
    text(c,976,356,f'{d["fence_clearance_mm"]} mm clearance per end',16,True,ACCENT,"right")
    text(c,24,326,"View down the drill axis with the grip hidden. The enlarged views show the yellow stops just outside the teal bracket.",14)
    rule(c,24,310,976)
    for x,sign,title in ((24,-1,"Left end"),(760,1,"Right end")):
        text(c,x+108,284,title+"   /   enlarged",14,True,ACCENT,"centre")
        mid = sign*half
        plot(canvas=c,view=v,box=(x,55,216,215),window=((mid-8,-depth-8),(mid+8,-depth+8)))
    text(c,500,284,f'{d["boss_mm"]} mm disc   /   {d["tee_span_mm"]} mm tab',14,True,INK,"centre")
    plot(canvas=c,view=v,box=(252,55,496,215),window=((-rim,-rim),(rim,rim)))
    text(c,500,24,"Keep the locating tip centred in the bare hole. Both ends should fit inside the stops without forcing the disc.",14,True,INK,"centre")
    c.save()
    with fitz.open(pdf) as doc:
        doc[0].get_pixmap(dpi=120).save(dest/"guide-tee.png")


def main(**kwargs):
    from working_drawer import records
    parts = kwargs.get("parts") or list(records())
    samples = kwargs.get("samples") or json.loads((BUILD/"drill_setups.json").read_bytes())
    dest = kwargs.get("dest",ROOT/"showcase")
    cabinet,cab = next((f,d) for f,d in parts if d["oobb_type"]=="drawer_cabinet")
    drawings = views(cabinet=cabinet,cab=cab,parts=parts,samples=samples)
    fonts()
    tee_closeup(views=drawings,dest=dest)
    pdf = dest/"guide-alignments.pdf"
    c = Canvas(str(pdf),pagesize=A3,invariant=1)
    c.setTitle("SystemPAK 218 drill guide alignment")
    overview(canvas=c,views=drawings)
    plotted = []
    for side in ("front","rear"):
        for level in ("top","bottom"):
            plotted.extend(detail(canvas=c,views=drawings,level=level,side=side))
    if sorted(plotted)!=sorted(s["seat_number"] for s in samples):
        raise ValueError("Check drill guide drawing coverage")
    c.save()
    with fitz.open(pdf) as doc:
        doc[0].get_pixmap(dpi=144).save(dest/"guide-alignments.png")


if __name__=="__main__":
    main()
