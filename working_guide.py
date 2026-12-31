"""Use the same labelled sheet, print meshes and installed assembly as the cabinet."""
import json
import subprocess
from pathlib import Path

import fitz
import numpy as np
import trimesh
from PIL import Image, ImageDraw
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen.canvas import Canvas
from presentation.scripts.lib.assembly_book_pages import page_plan
from presentation.scripts.lib.assembly_book_sheets import draw_parts_page, draw_workshop_page
from presentation.scripts.lib.assembly_offline import publish_offline_guide
from presentation.scripts.lib.panel_saw import outputs
from presentation.scripts.lib.panel_saw_sheets import (
    fonts, label, rect, rule, title, foot, cell, panel, register, stickers,
    W, H, FONT, INK, TEAL, LIGHT, YELLOW, FILL, tint)
from working_drawer import records
from working_cabinet import cut_list, write_csv
import working_3mf

ROOT = Path(__file__).resolve().parent
WOOD = "#DFBD95"
DARK = "#252F33"


def bill(**kwargs):
    data = kwargs.get("data", {})
    test = kwargs.get("test", "")
    p,r,h = data["layout"],data["runner"],data["hardware"]
    n = p["capacity"]
    tees = 4*(p["bays"]-1)
    fixings = 4*2+4*4+tees*3
    ddict_bom = []
    def include(qty,part,filename="",note=""):
        ddict_bom.append(dict(quantity=qty,item=part,file=filename,note=note))
    short = int("short_left_source" in data)
    for key,role,count in (("runner_source","Left rail",n-short),
                           ("gauge_source","Width gauge",data["gauge"]["quantity"]),
                           ("jig_source","Height gauge",data["jig"]["quantity"])):
        include(count,role,"../"+data[key]+"/3dpr.stl")
    include(test[1],"Lip test sample","../"+test[0]+"/3dpr.stl","Trial only")
    def fitting(role,count):
        name = h["bracket_names"].get(role,"adapter" if role=="seat" else role)
        include(count,h["fastener"]+" "+name,"../../source_file/hardware/"+h[role]+".stl")
    for role,count in (("corner",2),("tee",tees),("corner_mirror",2),("seat",fixings),("cap",fixings)):
        fitting(role,count)
    include(4*n,f'{r["screw_mm"]} x {r["screw_length_mm"]} mm countersunk wood screw',note="Runner")
    include(fixings,f'{h["screw_diameter_mm"]} x {h["screw_length_mm"]} mm Confirmat screw',
            note=f'Bracket fixing, {h["hex_key_mm"]} mm hex key. Trial length')
    include(n,data["container"].get("brand","SystemPAK")+" "+data["container"]["sku"],note="Clear, with lid")
    include(n-short,"Right rail","../"+data["right_source"]+"/3dpr.stl")
    fitting("brace",2)
    fitting("brace_mirror",2)
    for side in (("left","right") if short else ()):
        include(1,"Short "+side+" rail","../"+data["short_"+side+"_source"]+"/3dpr.stl","Top outer upright only")
    d = data["drill"]
    include(d["quantity"],"Corner guide","../"+data["drill_source"]+"/3dpr.stl","Short tip for front L and T tabs.")
    include(1,"MDF edge guide","../"+data["face_source"]+"/3dpr.stl","Long tip for L and T arms")
    include(1,f'M{d["thread_major_mm"]} x {d["thread_pitch_mm"]} / {d["bit_mm"]} mm bush',note="Steel drill bushing. "+d["listing"])
    return ddict_bom


def picture(c,path,x,y,w,h):
    c.drawImage(str(path),x,y,w,h,preserveAspectRatio=True,mask="auto")


def para(c,x,y,w,text,size=12):
    for line in simpleSplit(text,FONT["text"],size,w):
        label(c,x,y,line,size)
        y -= size*1.38
    return y


def cut_summary(c,data,subject):
    p = data["layout"]
    u,length,t,k,d,n,cap,trim,waste = (p["upright_mm"],p["length_mm"],data["runner"]["stock_mm"],
        data["stock"]["kerf_mm"],p["depth_mm"],p["bays"]+1,p["width_mm"],p["plate_waste_mm"],p["strip_waste_mm"])
    title(c,subject+"   /   Two identical shelves",
          f'{length} x {u} x {t} mm MDF      /      {k} mm kerf      /      Each frame {cap} wide x {u+2*t} high x {d} deep      /      {p["yield_percent"]}% used')
    x0 = 54
    scale = (W-2*x0)/length
    y = 103
    top = y+u*scale
    step = (d+k)*scale
    colours = ("#AAE5D4","#FFE08D")
    strip = d*scale
    for j,unit in enumerate(("A","B")):
        x = x0+j*n*step
        label(c,x+(n*step-k*scale)/2,top+9,f"SHELF {unit}     /     {n} uprights",12,"bold","centre")
        for i in range(n):
            left = x+i*step
            rect(c,left,y,strip,u*scale,colours[j],weight=.55)
            label(c,left+strip/2,top-24,f"{unit}-U{i+1:02}",12,"mono","centre")
            c.saveState()
            c.translate(left+strip/2,y+u*scale/2)
            c.rotate(90)
            label(c,0,-5,f"{u} × {d} mm",16,"bold","centre")
            c.restoreState()
            label(c,left+strip/2,y+14,f"{j*n+i+1:02}",10,"mono","centre")
        left = x0+(2*n+j)*step
        label(c,left+strip/2,top+9,unit+" plates",11,"bold","centre")
        for i,role in enumerate(("Bottom","Top")):
            low = y+i*(cap+k)*scale
            mid = low+cap*scale/2
            rect(c,left,low,strip,cap*scale,colours[j],weight=.55)
            label(c,left+strip/2,mid+24,unit+"-C0"+str(i+1),11,"mono","centre")
            label(c,left+strip/2,mid+4,role,12,"bold","centre")
            label(c,left+strip/2,mid-17,f"{cap} × {d}",11,"mono","centre")
        rect(c,left,top-trim*scale,strip,trim*scale,FILL["K"],weight=.4)
    rect(c,x0+(2*n+2)*step,y,waste*scale,u*scale,FILL["K"],weight=.55)
    for x,txt in ((x0-14,f"{u} mm"),(W-x0-waste*scale/2,f"{waste} mm offcut")):
        c.saveState()
        c.translate(x,y+u*scale/2)
        c.rotate(90)
        label(c,0,-3,txt,11,"bold","centre")
        c.restoreState()
    label(c,x0,80,f"1    Set saw to {d} mm",15,"bold")
    label(c,x0,61,f"Cut {2*n+2} strips across the {u} mm width.",11)
    label(c,x0,45,f"Keep the first {2*n} full length. Finish strip {2*n+2} in the workshop.",10)
    x = W/2+4
    label(c,x,80,f"2    Set saw to {cap} mm",15,"bold")
    label(c,x,61,"Cut two plates from each of the last two strips.",11)
    label(c,x,45,f"Each strip    {cap} + {k} + {cap} + {k} + {trim} offcut = {u} mm",10,"mono")
    label(c,x0,17,"Check actual sheet dimensions and blade kerf before cutting.",9)
    label(c,W-x0,17,c.getPageNumber(),9,"mono","right")


def saw_register(c,data,subject):
    plan,spec = data["layout"],data["saw_guide"]
    rows = plan["saw"]
    shop = sum(row["station"]==spec["store"] for row in rows)
    register(c,rows,data["stock"],subject,row_pitch=22,note="")
    label(c,32,81,f'Cuts 1 to {shop}   /   {spec["store"]} with the agreed {plan["depth_mm"]} mm strips. Keep the {rows[shop-1]["remainder_mm"]} mm remainder.',12,"bold")
    label(c,32,59,f'Cuts {shop+1} to {len(rows)}   /   Workshop. Finish the last strip, then cut C01 (bottom) and C02 (top) for each shelf.',11)
    label(c,32,40,f'The last cut on each plate strip leaves {plan["plate_waste_mm"]} mm of waste. Check the actual kerf before sizing the second plate.',10)


def drill_chart(c,data):
    p,r,j = data["layout"],data["runner"],data["jig"]
    title(c,"Runner positions","Measure from the bottom and front of the loose upright. All dimensions in mm. Use both countersunk holes.")
    for x,name in ((32,"Row"),(88,"Rail bottom"),(204,"Screw"),(295,"Bearing")):
        label(c,x,463,name,13,"bold")
    spacing = min(35,324/p["rows"])
    for i,z in enumerate(p["bearing_mm"]):
        y = 433-i*spacing
        rule(c,32,y+16,364)
        for x,value in ((32,i+1),(88,z-r["height_mm"]),(204,z-r["height_mm"]+r["hole_axis_mm"]),(295,z)):
            label(c,x,y,f"{value:g}",13,"mono")
    label(c,32,99,f'Pitch   {j["pitch_mm"]} mm     /     Gauge span   {j["pitch_mm"]-r["height_mm"]:g} mm',14,"bold")
    para(c,32,75,330,"Use the inside faces of the ends and both faces of each divider. Check each height before advancing.",11)
    hw = data["hardware"]
    label(c,397,462,"Two holes per runner",16,"bold")
    for i,side in enumerate(("left","right")):
        y = 415-i*112
        holes = data[side+"_holes_mm"]
        label(c,397,y,side.capitalize()+" side of bay",12,"bold")
        rail(c,data,399,y-49,1.95,holes)
        for x in holes:
            label(c,399+x*1.95,y-68,x,11,"mono","centre")
    para(c,398,198,395,f'Use {r["screw_mm"]} x {r["screw_length_mm"]} mm countersunk wood screws. Keep heads flush. Test the pilot and seating on scrap first.')
    if "short_left_source" in data:
        short = p["depth_mm"]-hw["grip_mm"]-hw["runner_end_gap_mm"]
        para(c,398,135,395,f'Keep the rail front flush with the MDF. Row {p["rows"]} only, use the {short} mm left rail on U01 and the short right rail on U05. Keep the full rail opposite each short one so the rear stop catches the tub.')
    else:
        para(c,398,135,395,f'Set every rail front {r["front_mm"]} mm back for bracket clearance. Point the stop to the rear. Install one left and one right rail per row in each bay. Check a real lid between the bracket grips.')
    foot(c)


def board_chart(c,data):
    p = data["layout"]
    w,h,t = p["width_mm"],p["height_mm"],data["runner"]["stock_mm"]
    title(c,"Upright spacing","Use the same positions for sets A and B. Dimensions are from the left end of each cap.")
    scale = 424/h
    for i,y in enumerate((52,52+(h-t)*scale)):
        rect(c,57,y,w*scale,t*scale,WOOD)
        label(c,49,y+1,f"C0{i+1}",9,"mono","right")
    for i,x in enumerate(p["centres_mm"]):
        rect(c,57+(x-t/2)*scale,52+t*scale,t*scale,(h-2*t)*scale,WOOD)
        label(c,57+x*scale,30,f"U{i+1:02}",10,"mono","centre")
        if i<p["bays"]:
            for z in p["bearing_mm"]:
                for edge in (x+t/2,p["centres_mm"][i+1]-t/2-data["runner"]["projection_mm"]):
                    rect(c,57+edge*scale,52+(t+z-data["runner"]["height_mm"])*scale,
                         data["runner"]["projection_mm"]*scale,data["runner"]["height_mm"]*scale,DARK)
    for x,name in ((394,"Board"),(516,"Left face (mm)"),(673,"Centre (mm)")):
        label(c,x,452,name,13,"bold")
    for i,x in enumerate(p["centres_mm"]):
        y = 415-i*35
        rule(c,394,y+21,808)
        for a,value in ((394,f"U{i+1:02}"),(516,f"{x-t/2:g}"),(673,f"{x:g}")):
            label(c,a,y,value,14,"mono")
    label(c,394,224,f'Clear opening   {data["gauge"]["span_mm"]} mm',17,"bold")
    para(c,394,189,390,"Check the actual board thickness. Use both width gauges against bare MDF, one high and one low. Clamp the divider square and remove both gauges before fitting the front and rear tees.")
    hw = data["hardware"]
    para(c,394,117,401,f'Fit tabs on the top or bottom. Set corner screws {hw["front_edge_setback_mm"]} mm from the front or {hw["rear_edge_setback_mm"]} mm from the rear. Set T screws {hw["tee_edge_setback_mm"]} mm from either edge. Skip the {hw["offset_mm"]} mm upright hole that crosses its screw. Use all other holes. Test pilots on scrap. Fit a flat adapter, seat the screw with a {hw["hex_key_mm"]} mm hex key and press on the cap.',11)
    foot(c)

def rail(c,data,x,y,scale,holes):
    r = data["runner"]
    a,b,h = r["stop_face_mm"],r["stop_thickness_mm"],r["height_mm"]
    drop = r["stop_drop_mm"]
    rect(c,x+r["front_mm"]*scale,y,(a-r["front_mm"])*scale,h*scale,DARK,radius=1)
    rect(c,x+a*scale,y,b*scale,(h-drop)*scale,"#506367",radius=1)
    for offset in holes:
        for diam,colour in ((r["sink_mm"],"#DBE0E1"),(r["bore_mm"],INK)):
            c.setFillColor(HexColor(colour))
            c.circle(x+offset*scale,y+r["hole_axis_mm"]*scale,diam*scale/2,fill=1,stroke=0)


def gauge_view(c,data,step):
    p,j,r,g = (data[k] for k in ("layout","jig","runner","gauge"))
    x,y,s = 86,46,1.06
    t = g["thickness_mm"]
    gap = j["pitch_mm"]-r["height_mm"]
    rect(c,x,y if step<3 else 14,p["depth_mm"]*s,190 if step<3 else 222,WOOD)
    if step<3:
        rect(c,x+12,y-t*s,g["span_mm"]*s,t*s,YELLOW,radius=1)
    if step==1:
        for a in (x+27,x+124):
            rect(c,a,y-19,10,33,DARK,radius=2)
            rect(c,a-7,y+12,24,7,TEAL)
            rect(c,a-7,y-21,24,7,TEAL)
        return
    pair = data["left_holes_mm"]
    if step==3:
        rail(c,data,x,y-r["height_mm"]*s,s,pair)
    rect(c,x,y,j["reach_mm"]*s,gap*s,YELLOW,radius=4)
    rim = j["rim_mm"]
    for i in range(2):
        a = (gap-3*rim)/2
        rect(c,x+rim*s,y+(rim+i*(a+rim))*s,(j["reach_mm"]-2*rim)*s,a*s,WOOD,radius=9)
    rect(c,x-j["fence_mm"]*s,y-j["nose_mm"]*s,j["fence_mm"]*s,(gap+2*j["nose_mm"])*s,YELLOW,radius=1)
    if j.get("setback_mm"):
        for dy in (-j["nose_mm"],gap):
            rect(c,x,y+dy*s,j["setback_mm"]*s,j["nose_mm"]*s,YELLOW)
    rail(c,data,x,y+gap*s,s,pair)


def icon(path,mesh,colour):
    # A small orthographic projection of each actual printable part.
    direction = np.array([.36,-.62,.82])
    direction /= np.linalg.norm(direction)
    right = np.cross(direction,[0,0,1])
    right /= np.linalg.norm(right)
    vertices = mesh.vertices @ np.array([right,np.cross(right,direction),direction]).T
    xy = vertices[:,:2]
    xy -= xy.min(axis=0)
    xy *= 600/max(xy.max(axis=0))
    img = Image.new("RGBA",tuple(np.ceil(xy.max(axis=0)).astype(int)+8))
    draw = ImageDraw.Draw(img)
    light = np.clip(.66+.34*(mesh.face_normals @ [-.3,-.4,.84]),.42,1)
    rgb = np.frombuffer(bytes.fromhex(colour[1:]),dtype=np.uint8)
    for i in np.argsort(vertices[mesh.faces,2].mean(axis=1)):
        if mesh.face_normals[i] @ direction>0:
            draw.polygon([tuple(pt+4) for pt in xy[mesh.faces[i]]],tuple((light[i]*rgb).astype(int)))
    img.thumbnail((340,340),Image.Resampling.LANCZOS)
    img.save(path)


def inventory(**kwargs):
    folder = kwargs["folder"]
    data = kwargs["data"]
    bom = kwargs["bom"]
    raw = folder/"assembly"
    raw.mkdir(exist_ok=True)
    ddict_printed = []
    ddict_hardware = []
    p,r = data["layout"],data["runner"]
    for i,row in enumerate(bom):
        if not row["quantity"]:
            continue
        path = raw/f"part_{i}.png"
        item = dict(key=str(i),name=row["item"],quantity=row["quantity"])
        if row["file"]:
            colour = TEAL if i in (4,5,6,13,14) else DARK if i in (0,3,12) or row["item"].endswith("rail") else YELLOW
            icon(path,trimesh.load_mesh(folder/row["file"]),colour)
            ddict_printed.append(item)
        else:
            if row["note"].startswith("Steel drill"):
                icon(path,trimesh.load_mesh(ROOT/"build/drawer/bushing.stl"),"#8E9699")
            elif row["note"].startswith("Bracket fixing"):
                screw = trimesh.load_mesh(ROOT/"source_file/hardware"/(data["hardware"]["screw"]+".stl"))
                screw.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,1,0]))
                icon(path,screw,"#8E9699")
            elif row["note"].startswith("Clear"):
                icon(path,trimesh.load_mesh(folder/"body.stl"),"#A3C9D4")
            else:
                # Schematic screw silhouette for the two suggested wood screws.
                img = Image.new("RGBA",(345,90))
                draw = ImageDraw.Draw(img)
                draw.polygon([(6,4),(54,28),(289,28),(339,45),(289,62),(54,62),(6,86)],"#687276")
                for x in range(68,284,18):
                    draw.line((x,23,x+13,67),fill="#28333C",width=5)
                img.save(path)
            ddict_hardware.append(item)
    for key,name,n,length in (("upright","Upright",p["bays"]+1,p["upright_mm"]),("panel","Top and bottom",2,p["width_mm"])):
        icon(raw/f"part_{key}.png",trimesh.creation.box([length,p["depth_mm"],r["stock_mm"]]),WOOD)
        ddict_hardware.append(dict(key=key,name=f'{name}  {length} × {p["depth_mm"]} mm',quantity=n))
    return dict(style=dict(page_mm=[297,210],margin_mm=6,border_width_pt=3,component_border_width_pt=1.1,
                gutter_mm=4,font_body_pt=9,quantity_pt=9,font_url_prefix_pt=4.8,font_code_pt=6.4),
                configuration_title=data["container"].get("brand","SystemPAK")+" "+data["container"]["sku"],
                book=dict(parts_title="Parts for one shelf",summary_title="Print",hardware_title="Cut and supply"),
                summary_inventory=dict(printed=ddict_printed,hardware=ddict_hardware))


def assembly_panel(c,folder,data,index,n):
    w,h = cell(c,index)
    label(c,12,h-34,n,27,"mono")
    action = data["assembly_steps"][n-1]["action"]
    raw = folder/"assembly"
    groups = dict(test=[(3,2),(1,1)],first=[(2,1),(0,1),(9,2)],repeat=[(2,1),(0,data["layout"]["capacity"]-2),(12,data["layout"]["capacity"]-1),(15,1),(16,1),(9,4*data["layout"]["capacity"]-2)],
                  frame=[("panel",2),("upright",2),(4,2),(6,2),(13,2),(14,2),(7,24),(10,24),(8,24)],
                  divider=[("upright",1),(5,4),(7,12),(10,12),(8,12)],load=[(11,data["layout"]["capacity"])])
    if "short_left_source" not in data:
        count = data["layout"]["capacity"]
        groups["repeat"] = [(2,1),(0,count-1),(12,count),(9,4*count-2)]
    items = groups[action]
    if n<=3:
        gauge_view(c,data,n)
    else:
        picture(c,folder/"working.jpg" if action=="load" and n>8 else raw/f"step_{n:02}.png",37,4,w-116,h-8)
    for i,(key,count) in enumerate(items):
        stride = min(42,(h-8)/len(items))
        y = h-4-(i+1)*stride
        picture(c,raw/f"part_{key}.png",w-76,y,44,stride-6)
        label(c,w-29,y+5,"×"+str(count),10,"bold")
    c.restoreState()


def guide(**kwargs):
    folder = kwargs["folder"]
    data = kwargs["data"]
    bom = kwargs["bom"]
    p,r,s = data["layout"],data["runner"],data["stock"]
    cuts = cut_list(**data)
    steps = data["assembly_steps"]
    saw = p["saw"]
    fiesta = data["oobb_type"]=="drawer_fiesta_cabinet"
    subject = data["container"].get("brand","SystemPAK")+" "+data["container"]["sku"]
    fonts()
    book = inventory(**kwargs)
    pdf = folder/"assembly_instructions.pdf"
    c = Canvas(str(pdf),pagesize=(W,H),invariant=1)
    c.setTitle(subject+" drawer shelf")
    c.setViewerPreference("PrintScaling","None")
    groups = (len(saw)+3)//4
    pages = page_plan(step_count=len(steps),cut_sheet_count=3+groups)
    ddict_slides = []
    for num,page in enumerate(pages,1):
        kind = page["kind"]
        caption = kind.title()
        numbers = []
        if kind=="cover":
            rect(c,17,17,W-34,H-34,weight=3,radius=9)
            picture(c,folder/"working.jpg",412,34,392,528)
            label(c,45,468,subject,34,"bold")
            label(c,45,417,"Drawer shelf",42,"bold")
            rule(c,46,390,386,INK)
            label(c,46,342,f'{p["bays"]} bays × {p["rows"]} rows',23,"bold")
            label(c,46,305,f'{p["width_mm"]} × {p["height_mm"]} × {p["depth_mm"]} mm',18,"mono")
            para(c,46,242,320,"Cut two matching sets from one sheet. Build each shelf using the same eight steps.",16)
            label(c,46,100,"Cutting guide starts on page 4",13,"bold")
            label(c,46,62,"AI-generated prototype. Check physical fit before use.",10)
        elif kind=="details":
            caption = "Build sequence"
            title(c,caption,"Build one shelf at a time. Use the same panel numbers for A and B. The illustrations on the assembly pages follow these steps.")
            for i,step in enumerate(steps):
                y = 463-i*54
                label(c,34,y,i+1,19,"mono")
                para(c,77,y,725,step["text"],13)
            foot(c)
        elif kind=="parts":
            draw_parts_page(c,data=book,raw=folder/"assembly")
        elif kind=="cut_list":
            caption = "Cut list for two sets"
            cut_summary(c,data,subject)
        elif kind=="cut_sheet":
            i = page["number"]
            if i==1:
                caption = "Saw settings"
                saw_register(c,data,subject)
            elif i<=groups+1:
                start = (i-2)*4
                caption = f"Cuts {start+1} to {min(start+4,len(saw))}"
                for index,row in enumerate(saw[start:start+4]):
                    panel(c,row,index,p["finish_mm"])
            elif i==groups+2:
                caption = "Upright spacing"
                board_chart(c,data)
            else:
                caption = "Runner positions"
                drill_chart(c,data)
        elif kind=="instructions":
            start = page["group"]*4+1
            numbers = list(range(start,min(start+4,len(steps)+1)))
            caption = f"Assembly {start} to {numbers[-1]}"
            for index,n in enumerate(numbers):
                assembly_panel(c,folder,data,index,n)
        elif kind=="summary":
            caption = "Finished shelf"
            rect(c,17,17,W-34,H-34,weight=3,radius=9)
            label(c,31,H-53,page["number"],27,"mono")
            picture(c,folder/("full_unit.jpg" if fiesta else "assembly/step_08.png"),42,48,372,H-100)
            picture(c,folder/"assembly/rear.png",427,48,372,H-100)
            label(c,226,40,"Optional carriers" if fiesta else "Front",13,"bold","centre")
            label(c,610,40,"Rear with pots removed",13,"bold","centre")
        elif kind=="spacer" and fiesta:
            caption = "Optional accessories"
            title(c,caption,"The carrier and printed tub have separate files. Neither is included in the shelf project.")
            for i,key in enumerate(("carrier_source","tub_source")):
                path = ROOT/"parts"/data[key]
                picture(c,path/"working.jpg",32+395*i,155,380,317)
                para(c,37+395*i,126,358,("Apply a 3 × 2 inch label to the front. Lower the clear pot into the ring and check the lip sits flat.",
                     "Print the open tub base down. Remove the support below the rim before using it alone or with the carrier.")[i],13)
            foot(c)
        elif kind=="spacer":
            draw_workshop_page(c,data=book,page=page)
        elif kind=="back" and fiesta:
            caption = "Printing"
            title(c,"Print one shelf","Check the real lip, the fasteners and the finished bay width before committing to the full run.")
            picture(c,folder/"print_plate_01.png",465,121,319,319)
            for i,(name,note) in enumerate((("Plate 1","Gauges, guides and two trial sections. Use a steel 5 mm guide bushing and test pilot depth on scrap."),
                 ("Plates 2 to 5",f'Print {p["capacity"]} left rails on plates 2 and 3 and {p["capacity"]} right rails on plates 4 and 5. Repeat plates 2 to 9 for the second cabinet.'),
                 ("Plates 6 to 8","Front tees, rear tees, then deep front corners and flat rear braces."),
                 ("Plate 9","Fit a flat adapter and matching cap at each Confirmat fixing. Check seating before adding the cap."))):
                label(c,32,457-98*i,name,15,"bold")
                para(c,32,430-98*i,405,note,12)
            label(c,32,49,"Brace and secure the shelf before loading. Physical fit and capacity have not been tested.",12,"bold")
            foot(c)
        elif kind=="back":
            caption = "Print and fit checks"
            title(c,caption,"Use working.3mf for one cabinet. Reuse the gauges and trial pieces on the second.")
            picture(c,folder/"print_plate_01.png",473,191,318,286)
            label(c,36,459,data["printing"]["printer"],17,"bold")
            y = 420
            d = data["drill"]
            for text in (f'Plate 1 carries the spacers and two one-piece guides. Print both M14 openings down. Use the short tip on front L and T tabs, the long tip on their arms. Exclude rear braces. Hand-fit the M{d["thread_major_mm"]} x {d["thread_pitch_mm"]} steel bush for a {d["bit_mm"]} mm bit. Seat the nub in the bare bracket. Clamp the guide and work. Test on scrap first.',
                 f'Plates 2 to 5 each carry {data["printing"]["pairs_per_plate"]} pairs for {p["capacity"]} tubs. Test the two samples on plate 2. Reserve the two short rails on plate 5 for the top outside positions.',
                 "Plate 6 holds deep front corners and front tees. Plate 7 holds the flat rear braces and plate 8 the rear slotted tees. Plate 9 holds adapters and caps. For a second shelf repeat plates 2 to 9 without the samples.",
                 "Check the lip, intact tab, screw heads and bracket fit on real stock. The clear containers illustrate an estimated moulding. No physical load test has been performed."):
                y = para(c,36,y,400,text,12)-14
            label(c,526,164,"Plate 1     /     Reusable gauges",12,"bold")
            rule(c,32,105,W-32)
            label(c,36,73,"Project files and rebuild instructions",13,"bold")
            label(c,36,48,data["project_url"],11)
            c.linkURL(data["project_url"],(33,44,660,91))
        ddict_slides.append(dict(id=f"page-{num:02}",number=num,label=caption,kind=kind,steps=numbers))
        c.showPage()
    c.save()
    actions = {r["piece"]:r["role"]+" for "+r["unit"] for r in cuts}
    stickers(steps=saw,path=folder/"labels.pdf",finishes=p["finish_mm"],actions=actions)
    with fitz.open(pdf) as doc, fitz.open() as cutting:
        cutting.insert_pdf(doc,from_page=3,to_page=6+groups)
        for index in (0,1,len(cutting)-2,len(cutting)-1):
            sheet = cutting[index]
            sheet.draw_rect(fitz.Rect(W-50,H-32,W-16,H-7),color=None,fill=(1,1,1))
            sheet.insert_text((W-40,H-17),str(index+1),fontsize=9)
        cutting.save(folder/"cutting.pdf",garbage=4,deflate=True)
        cutting[0].get_pixmap(dpi=120).save(folder/"cutting.png")
    # Preserve links to the original cut study using the current production files.
    import shutil
    alias = ROOT/"output/full_sheet_preview"/("fiesta" if fiesta else "systempak")
    alias.mkdir(exist_ok=True,parents=True)
    for name in ("cutting.pdf","cutting.png","saw.csv"):
        shutil.copyfile(folder/name,alias/name)
    (folder/"assembly_manifest.json").write_text(json.dumps(ddict_slides,indent=2),encoding="utf8")
    publish_offline_guide(pdf=pdf,title=subject+" drawer shelf",project_url=data["project_url"],
        slides=ddict_slides,step_count=len(steps),dpi=110,attachments={"Cut sheet":folder/"cutting.pdf",
        "Cut list":folder/"cut_list.csv","Saw order":folder/"saw.csv","Labels":folder/"labels.pdf"})


def cabinet_bills(**kwargs):
    parts = kwargs["parts"]
    samples = {f.name:d["quantity"] for f,d in parts if d["oobb_type"] in ("drawer_test","drawer_fiesta_test")}
    jobs = []
    for folder,data in parts:
        if data["oobb_type"] not in ("drawer_cabinet","drawer_fiesta_cabinet"):
            continue
        sample = data.get("test_source") or next(f.name for f,d in parts if d["oobb_type"]=="drawer_test")
        bom = bill(data=data,test=(sample,samples[sample]))
        for row in bom:
            if row["file"] and not (folder/row["file"]).exists():
                raise FileNotFoundError(row["file"])
        write_csv(folder/"bom.csv",bom)
        jobs.append((folder,data,bom))
    return jobs


def main(**kwargs):
    render = kwargs.get("render_blender",False)
    slice_profiles = kwargs.get("slice_profiles",False)
    parts = list(records(**kwargs))
    jobs = cabinet_bills(parts=parts)
    working_3mf.main(slice_profiles=slice_profiles)
    tools_missing = any(not (f/"installed.png").is_file() for f,d in parts
                        if d["oobb_type"] in ("drawer_drill_guide","drawer_corner_tool")) or any(not (f/"working.jpg").exists() for f,d in parts if d["oobb_type"].startswith("drawer_fiesta"))
    if render or tools_missing or any(not (f/"assembly/step_08.png").exists() for f,_,_ in jobs):
        command = json.loads((ROOT/"showcase/brief.json").read_bytes())["render"]
        subprocess.run(command,cwd=ROOT,check=True)
    for folder,data,bom in jobs:
        guide(folder=folder,data=data,bom=bom)
    import working_tool_books
    working_tool_books.main(parts=parts)
    import working_fiesta_book
    working_fiesta_book.main(parts=parts,accessories_only=True)


if __name__=="__main__":
    main()

