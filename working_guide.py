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
    for key,role,count in (("runner_source","Left rail",n-1),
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
    include(n,"SystemPAK "+data["container"]["sku"],note="Clear, with lid")
    include(n-1,"Right rail","../"+data["right_source"]+"/3dpr.stl")
    fitting("brace",2)
    fitting("brace_mirror",2)
    for side in ("left","right"):
        include(1,"Short "+side+" rail","../"+data["short_"+side+"_source"]+"/3dpr.stl","Top outer upright only")
    return ddict_bom


def picture(c,path,x,y,w,h):
    c.drawImage(str(path),x,y,w,h,preserveAspectRatio=True,mask="auto")


def para(c,x,y,w,text,size=12):
    for line in simpleSplit(text,FONT["text"],size,w):
        label(c,x,y,line,size)
        y -= size*1.38
    return y


def cut_summary(c,data,cuts):
    p,s = data["layout"],data["stock"]
    saw = p["saw"]
    u,d,a = p["upright_mm"],p["depth_mm"],p["width_mm"]
    title(c,"One sheet for two shelves",f'{p["length_mm"]} × {p["width_stock_mm"]} × {data["runner"]["stock_mm"]} mm {s["material"]}     /     {s["kerf_mm"]} mm kerf     /     {len(cuts)-len(p["offcut"])} panels + {len(p["offcut"])} offcut pieces     /     {p["yield_percent"]}% finished area')
    label(c,32,469,data["saw_guide"]["store"]+" panel saw",18,"bold")
    n = p["bays"]+1
    for i,(setting,count,what) in enumerate(((d,n,"Rip the full length each time. Save the wider strip K01 for the workshop."),
              (u,2*n,f"Crosscut each strip twice. Keep all five {a} mm ends."))):
        y = 400-i*67
        rect(c,32,y,235,55,"#BDEAE6",weight=1.2,radius=6)
        label(c,46,y+19,f"Set saw to {setting} mm",20,"bold")
        label(c,287,y+29,f"{count} cuts",15,"bold")
        label(c,287,y+10,what,12)
    extra = p["offcut"]
    start,end = extra[0],extra[-1]
    label(c,32,305,f'Each strip    /    {u} + {s["kerf_mm"]} + {u} + {s["kerf_mm"]} + {a} = {p["length_mm"]} mm',13,"mono")
    label(c,32,277,f'Keep four {a} × {d} mm ends for two tops and two bottoms. No trimming needed. Save the fifth as K02.',13,"bold")
    rule(c,32,259,W-32)
    label(c,32,231,f'{start["station"]}    /    Wide offcut K01 only',17,"bold")
    rect(c,32,159,235,55,"#BDEAE6",weight=1.2,radius=6)
    label(c,46,178,f'Set saw to {start["setting_mm"]} mm',20,"bold")
    label(c,287,188,f'Cuts {start["step"]}–{end["step"]}    Four equal pieces from K01',14,"bold")
    label(c,287,168,f'Cut the {start["source_w_mm"]} × {start["span_mm"]} mm strip into four {start["setting_mm"]} × {start["span_mm"]} mm pieces.',12)
    for i,unit in enumerate(p["sets"]):
        y = 112-i*20
        label(c,32,y,f"Shelf {unit}",13,"bold")
        label(c,139,y,f'{n} uprights   {u} × {d} mm',12)
        for x,row in zip((370,596),[r for r in cuts if r["unit"]==unit and r["panel"] in data["saw_guide"]["panel_roles"]]):
            label(c,x,y,f'{row["piece"]}   {row["role"]}   {a} × {d} mm',12)
    label(c,32,65,f'K01   /   {len(extra)} × {start["setting_mm"]} mm + {len(extra)} × {s["kerf_mm"]} mm kerfs + {end["remainder_mm"]} mm waste = {start["source_w_mm"]} mm.     Spare K02   /   {saw[-1]["remainder_mm"]:g} × {d} mm.',11,"bold")
    label(c,32,39,f'Locally agreed {d} mm strips. Published minimum {s["min_panel_mm"][0]} × {s["min_panel_mm"][1]} mm. Check sheet size and kerf before cutting.',10)
    foot(c)


def cut_map(c,data,cuts):
    p = data["layout"]
    title(c,"Sheet layout","Mark A and B before separating the sets. The top strip shows the four finished K01 pieces. Dimensions in mm.")
    scale = 750/p["length_mm"]
    for r in cuts:
        key = r["piece"]
        w,h = r["blank_length_mm"],r["blank_depth_mm"]
        x,y = 46+r["x_mm"]*scale,95+r["y_mm"]*scale
        rect(c,x,y,w*scale,h*scale,tint(key,None,p["finish_mm"]),weight=.8)
        caption = key+"   "+r["role"] if r["panel"] in data["saw_guide"]["panel_roles"] else key
        label(c,x+w*scale/2,y+38,caption,15,"mono","centre")
        label(c,x+w*scale/2,y+21,f"{w:g} × {h:g}",12,"text","centre")
    for row in p["saw"]:
        key,w,h,_ = list(outputs(row))[-1]
        if not key.startswith("K") or key==p["offcut"][0]["source"]:
            continue
        x = 46+(p["length_mm"]-w)*scale
        y = 95+p["bays"]*(p["depth_mm"]+row["kerf_mm"])*scale
        rect(c,x,y,w*scale,h*scale,FILL["K"])
        label(c,x+w*scale/2,y+37,key,16,"mono","centre")
        label(c,x+w*scale/2,y+16,f"{w:g} × {h:g}",12,"text","centre")
    for i,(colour,name) in enumerate(((FILL["P"],"Finished"),(FILL["K"],"Offcut and spare"),("#FCE9A7","Cut again at store"))):
        rect(c,46+i*250,52,18,18,colour)
        label(c,72+i*250,55,name,12,"bold")
    foot(c)


def trim_cell(c,index,extra):
    w,h = cell(c,index)
    start,end = extra[0],extra[-1]
    label(c,14,h-34,f'{start["step"]}–{end["step"]}    Set saw to {start["setting_mm"]} mm',19,"bold")
    label(c,14,h-57,f'{start["station"]} only    /    K01   {start["source_w_mm"]} × {start["span_mm"]} mm',13,"bold")
    label(c,14,h-78,"Cut four equal pieces. Keep the blade on the waste side.",11)
    for i,row in enumerate(extra):
        x = 14+i*(w-28)/len(extra)
        rect(c,x,130,(w-28)/len(extra)-2,46,FILL["P"])
        label(c,x+7,157,row["first"],10,"mono")
        label(c,x+7,139,f'{row["setting_mm"]} × {row["span_mm"]}',10,"bold")
    label(c,14,105,"Length remaining after each cut",12,"bold")
    for i,row in enumerate(extra):
        x,y = 14+i%2*184,78-i//2*24
        rect(c,x,y,10,10)
        label(c,x+16,y,f'Cut {row["step"]}    {row["remainder_mm"]} mm',11,"mono")
    label(c,14,20,f'Allow {start["kerf_mm"]} mm per cut. Discard the last {end["remainder_mm"]} mm.',11)
    c.restoreState()


def drill_chart(c,data):
    p,r,j = data["layout"],data["runner"],data["jig"]
    title(c,"Runner positions","Measure from the bottom of the loose upright and its front edge. All dimensions in mm.")
    for x,name in ((40,"Row"),(122,"Screw height"),(262,"Lip support")):
        label(c,x,462,name,13,"bold")
    for i,z in enumerate(p["bearing_mm"]):
        y = 422-i*35
        rule(c,36,y+23,365)
        for x,value in ((40,i+1),(122,z-r["height_mm"]+r["hole_axis_mm"]),(262,z)):
            label(c,x,y,value,14,"mono")
    label(c,40,187,f'Pitch   {j["pitch_mm"]} mm',16,"bold")
    para(c,40,157,300,"Fit the outer uprights on their inside faces only. Fit the three middle uprights on both faces. Keep the stop at the rear below the lip.")
    hw = data["hardware"]
    short = p["depth_mm"]-hw["grip_mm"]-hw["runner_end_gap_mm"]
    para(c,40,85,320,f'Top row only. Use the {short} mm left rail on U01 and the short right rail on U05. Keep a full rail opposite each one.',11)
    label(c,397,462,"Two holes per runner",16,"bold")
    for i,side in enumerate(("left","right")):
        y = 415-i*115
        holes = data[side+"_holes_mm"]
        label(c,397,y,side.capitalize()+" side of bay",12,"bold")
        rail(c,data,399,y-49,1.95,holes)
        for x in holes:
            label(c,399+x*1.95,y-68,x,11,"mono","centre")
    para(c,398,185,395,f'Both {r["screw_mm"]} mm bores have {r["sink_mm"]} mm countersinks at {r["included_angle_deg"]}°. Use {r["screw_mm"]} × {r["screw_length_mm"]} mm screws. Test pilot size and head seating on scrap.')
    para(c,398,100,395,f'The rear stop meets the pot wall {r["stop_drop_mm"]} mm below the rim at {r["stop_face_mm"]} mm from the front. Check the lid finishes flush with the rear edge.')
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
    rect(c,x,y,a*scale,h*scale,DARK,radius=1)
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
            colour = TEAL if i in (4,5,6,13,14) else DARK if i in (0,3,12,15,16) else YELLOW
            icon(path,trimesh.load_mesh(folder/row["file"]),colour)
            ddict_printed.append(item)
        else:
            if row["note"].startswith("Bracket fixing"):
                screw = trimesh.load_mesh(ROOT/"source_file/hardware"/(data["hardware"]["screw"]+".stl"))
                screw.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,1,0]))
                icon(path,screw,"#8E9699")
            elif row["note"].startswith("Clear"):
                icon(path,trimesh.load_mesh(ROOT/"build/drawer/body.stl"),"#A3C9D4")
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
                configuration_title="SystemPAK "+data["container"]["sku"],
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
    items = groups[action]
    if n<=3:
        gauge_view(c,data,n)
    else:
        picture(c,raw/f"step_{n:02}.png",37,4,w-116,h-8)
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
    subject = "SystemPAK "+data["container"]["sku"]
    fonts()
    book = inventory(**kwargs)
    pdf = folder/"assembly_instructions.pdf"
    c = Canvas(str(pdf),pagesize=(W,H),invariant=1)
    c.setTitle(subject+" drawer shelf")
    c.setViewerPreference("PrintScaling","None")
    groups = (len(saw)+3)//4
    pages = page_plan(step_count=len(steps),cut_sheet_count=4+groups)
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
            cut_summary(c,data,cuts)
        elif kind=="cut_sheet":
            i = page["number"]
            if i==1:
                caption = "Saw settings"
                register(c,saw,s,data["saw_guide"]["store"],row_pitch=21,note="")
                label(c,33,125,f'Keep four {p["width_mm"]} × {p["depth_mm"]} mm ends for the tops and bottoms. K02 is the spare.',13,"bold")
                batch = p["offcut"]
                first = batch[0]
                rect(c,32,32,W-64,72,"#E1F6F3",weight=1,radius=5)
                label(c,46,79,f'{first["station"]}    /    Set saw to {first["setting_mm"]} mm',13,"bold")
                label(c,364,79,f'K01 only    /    Four equal pieces. Final waste {batch[-1]["remainder_mm"]} mm',12)
                for j,row in enumerate(batch):
                    x = 46+190*j
                    rect(c,x,49,11,11)
                    label(c,x+16,49,f'{row["step"]}   {row["first"]}   {row["setting_mm"]} × {row["span_mm"]}',11,"mono")
            elif i==2:
                caption = "Sheet layout"
                cut_map(c,data,cuts)
            elif i<=groups+2:
                start = (i-3)*4
                caption = f"Cuts {start+1} to {min(start+4,len(saw))}"
                if start+4>=len(saw):
                    caption = f'Cuts {start+1} to {p["offcut"][-1]["step"]}'
                for j in range(4):
                    if start+j<len(saw):
                        panel(c,saw[start+j],j,p["finish_mm"])
                    elif j>=2:
                        trim_cell(c,j,p["offcut"])
            elif i==groups+3:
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
            picture(c,folder/"assembly/step_08.png",42,48,372,H-100)
            picture(c,folder/"assembly/rear.png",427,48,372,H-100)
            label(c,226,40,"Front",13,"bold","centre")
            label(c,610,40,"Rear with pots removed",13,"bold","centre")
        elif kind=="spacer":
            draw_workshop_page(c,data=book,page=page)
        elif kind=="back":
            caption = "Print and fit checks"
            title(c,caption,"Use working.3mf for one cabinet. Reuse the gauges and trial pieces on the second.")
            picture(c,folder/"print_plate_01.png",473,191,318,286)
            label(c,36,459,data["printing"]["printer"],17,"bold")
            y = 420
            for text in ("Plate 1 carries both width gauges and the height gauge. Print flat with the fence up.",
                 "Plates 2 to 5 each carry six pairs. Test the two samples on plate 2. Reserve the two short rails on plate 5 for the top outside positions.",
                 "Plate 6 holds deep front corners and front tees. Plate 7 holds the flat rear braces and plate 8 the rear slotted tees. Plate 9 holds adapters and caps. For a second shelf repeat plates 2 to 9 without the samples.",
                 "Check the lip, intact tab, screw heads and bracket fit on real stock. The clear containers illustrate an estimated moulding. No physical load test has been performed."):
                y = para(c,36,y,400,text,13)-18
            label(c,526,164,"Plate 1     /     Reusable gauges",12,"bold")
            rule(c,32,105,W-32)
            label(c,36,73,"Project files and rebuild instructions",13,"bold")
            label(c,36,48,data["project_url"],11)
            c.linkURL(data["project_url"],(33,44,660,91))
        ddict_slides.append(dict(id=f"page-{num:02}",number=num,label=caption,kind=kind,steps=numbers))
        c.showPage()
    c.save()
    keys = {key for row in saw for key,_,_,_ in outputs(row)}
    actions = {row["first"]:"Wide strip piece" for row in p["offcut"]}
    actions.update({r["piece"]:r["role"]+" for shelf "+r["unit"] for r in cuts
                    if r["panel"] in data["saw_guide"]["panel_roles"]})
    actions[p["offcut"][0]["source"]] = f'Cut {len(p["offcut"])} at {p["offcut"][0]["setting_mm"]} mm'
    stickers(steps=saw+p["offcut"],path=folder/"labels.pdf",finishes=p["finish_mm"],
             keep_only=keys | set(actions),actions=actions)
    with fitz.open(pdf) as doc, fitz.open() as cutting:
        cutting.insert_pdf(doc,from_page=3,to_page=7+groups)
        for index in (0,1,2,len(cutting)-2,len(cutting)-1):
            sheet = cutting[index]
            sheet.draw_rect(fitz.Rect(W-50,H-32,W-16,H-7),color=None,fill=(1,1,1))
            sheet.insert_text((W-40,H-17),str(index+1),fontsize=9)
        cutting.save(folder/"cutting.pdf",garbage=4,deflate=True)
        cutting[3].get_pixmap(dpi=120).save(folder/"cutting.png")
    (folder/"assembly_manifest.json").write_text(json.dumps(ddict_slides,indent=2),encoding="utf8")
    publish_offline_guide(pdf=pdf,title=subject+" drawer shelf",project_url=data["project_url"],
        slides=ddict_slides,step_count=len(steps),dpi=110,attachments={"Cut sheet":folder/"cutting.pdf",
        "Cut list":folder/"cut_list.csv","Saw order":folder/"saw.csv","Labels":folder/"labels.pdf"})


def main(**kwargs):
    render = kwargs.get("render_blender",False)
    slice_profiles = kwargs.get("slice_profiles",False)
    parts = list(records(**kwargs))
    test = next((f.name,d["quantity"]) for f,d in parts if d["oobb_type"]=="drawer_test")
    jobs = []
    for folder,data in parts:
        if data["oobb_type"]!="drawer_cabinet":
            continue
        bom = bill(data=data,test=test)
        for row in bom:
            if row["file"] and not (folder/row["file"]).exists():
                raise FileNotFoundError(row["file"])
        write_csv(folder/"bom.csv",bom)
        jobs.append((folder,data,bom))
    working_3mf.main(slice_profiles=slice_profiles)
    if render or any(not (f/"assembly/step_08.png").exists() for f,_,_ in jobs):
        command = json.loads((ROOT/"showcase/brief.json").read_bytes())["render"]
        subprocess.run(command,cwd=ROOT,check=True)
    for folder,data,bom in jobs:
        guide(folder=folder,data=data,bom=bom)


if __name__=="__main__":
    main()

