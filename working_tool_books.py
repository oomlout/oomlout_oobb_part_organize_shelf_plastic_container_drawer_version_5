"""Assembly books and offline viewers for the shelf workshop tools."""
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

import fitz
import oomp
import trimesh
from PIL import Image
from reportlab.graphics import renderPDF
from reportlab.pdfgen.canvas import Canvas
from svglib.svglib import svg2rlg
from working_guide import (ROOT,W,H,fonts,rect,label,para,picture,foot,cell,icon,
    draw_parts_page,draw_workshop_page,page_plan,publish_offline_guide,write_csv,records)
from working_tool_assembly import solid,COLOUR,SOURCE,BUILD


def mark(**kwargs):
    raw = kwargs["raw"]
    source = SOURCE/"oomlout-LOGO-unshaded-vector.svg"
    path = ET.parse(source).find(".//{*}path").attrib["d"]
    symbol = "z".join(re.split("[zZ]",path)[:3])+"z"
    out = raw/"assets"
    out.mkdir(exist_ok=True)
    target = out/"symbol.svg"
    target.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="70" height="40" viewBox="0 0 17.5 10"><path d="{symbol}" fill="#000"/></svg>')
    (out/"logo.sha256").write_text(hashlib.sha256(source.read_bytes()).hexdigest())
    return svg2rlg(str(target))


def inventory(**kwargs):
    folder, data, scene = kwargs["folder"],kwargs["data"],kwargs["scene"]
    raw = folder/"assembly"
    d = data.get("tool") or data["drill"]
    ddict_printed = []
    ddict_hardware = []
    inventory = {}
    steps = []
    parent = oomp.alpha_identifiers(folder.name)["md5_6_alpha"]
    def add(role,name,qty,model,colour,source,code="",file=""):
        key = str(len(inventory)+1)
        part = dict(key=key,name=name,quantity=qty,identity_source=source)
        if code:
            part.update(md5_6_alpha=code,short_url="https://oom.lt/a/"+code)
        (ddict_printed if file else ddict_hardware).append(part)
        inventory[role] = dict(number=key,role=role,name=name,quantity=qty,file=file,reference=source,code=code)
        icon(raw/f"part_{key}.png",model,COLOUR[colour])
    meshes = json.loads((folder/"checks.json").read_bytes())
    row_map = {r["role"]:r for r in scene["rows"]}
    paths = {k:v["file"] for k,v in meshes.get("pieces",{}).items()}
    if "drill" in data:
        paths = {"body":"3dpr.stl"}
    sequence = [k for step in d["steps"] for k in step]
    for k in sequence:
        if k not in paths:
            continue
        file = paths[k]
        n = len(inventory)+1
        shade = row_map.get(k,{}).get("shade","teal")
        add(k,k.replace("_"," ").title(),d.get("pieces",{}).get(k,1),trimesh.load_mesh(folder/file),shade,
            kwargs["repo"]+"/tree/main/parts/"+folder.name+"/"+file,parent+"_"+str(n),file)
    mapping = {}
    for key in sequence:
        if key in paths:
            continue
        if key=="clamp":
            model = trimesh.util.concatenate([solid(r) for r in scene["rows"] if r["role"] in ("jaw","head","bar","pad")])
            add(key,d["model"],1,model,"blue",d["source"])
        elif key=="bush":
            add(key,f'M{d["thread_major_mm"]} x {d["thread_pitch_mm"]} steel bush, {d["bit_mm"]} mm bore',1,
                trimesh.load_mesh(folder/"bushing.stl"),"steel",d["listing"])
        else:
            code = "m3" if key in ("keeper_nut","wheel_nut") else "m6" if key in ("tower","jam") else key
            mapping[key]=code
            if code in inventory:
                continue
            ident = d[code]
            file = SOURCE/(ident+".stl")
            qty = sum(Path(r.get("file","")).stem==ident for r in scene["rows"])
            source = d["screws_url" if code in ("short","long") else "bolts_url"]+"/tree/main/parts/"+ident
            names = dict(m6="M6 nut",m3="M3 nut",short=f'M3 x {d["wheel_screw_mm"]} countersunk',
                         long=f'M3 x {d["keeper_screw_mm"]} countersunk',drive=f'M6 x {d["drive_length_mm"]} fully threaded hex bolt')
            add(code,names[code],qty,trimesh.load_mesh(file),"steel",source,oomp.alpha_identifiers(ident)["md5_6_alpha"])
    totals = {k:0 for k in inventory}
    for step in d["steps"]:
        group = []
        for role in step:
            code = mapping.get(role,role)
            n = sum(r["role"]==role for r in scene["rows"]) or 1
            group.append((inventory[code]["number"],n))
            totals[code]+=n
        steps.append(group)
    if totals!={k:r["quantity"] for k,r in inventory.items()}:
        raise ValueError(f"Step counts disagree with parts: {totals}")
    write_csv(raw/"parts.csv",list(inventory.values()))
    return steps,dict(style=dict(page_mm=[297,210],margin_mm=6,border_width_pt=3,component_border_width_pt=1.1,
                gutter_mm=4,font_body_pt=10,quantity_pt=10,font_url_prefix_pt=5,font_code_pt=7),
                configuration_title=kwargs["title"],book=dict(parts_title="Parts",summary_title="Print",hardware_title="Supply"),
                summary_inventory=dict(printed=ddict_printed,hardware=ddict_hardware))


def book(**kwargs):
    folder,data,scene = kwargs["folder"],kwargs["data"],kwargs["scene"]
    repo = kwargs["repo"]
    raw = folder/"assembly"
    raw.mkdir(exist_ok=True)
    kind = scene["kind"]
    heading = dict(screw="M6 corner clamp",quick="Quick-Grip corner jaws",edge="Broad-face corner guide",face="MDF edge guide")[kind]
    d = data.get("tool") or data["drill"]
    caption = dict(screw="Captive double nuts / two independent drives",quick="IRWIN 300 mm Medium-Duty / trial fit",
                   edge="Short tip / front L corners and both ends of T tabs",face="Long tip / both sides of 18 mm board")[kind]
    caution = d["fit_check"] if "drill" in data else d["evidence"]
    instructions = d["instructions"]
    steps,summary = inventory(title=heading,**kwargs)
    pdf = folder/"assembly_instructions.pdf"
    c = Canvas(str(pdf),pagesize=(W,H),invariant=1)
    c.setTitle(heading)
    plan = page_plan(step_count=len(steps))
    slides = []
    logo = mark(raw=raw)
    for num,page in enumerate(plan,1):
        role = page["kind"]
        numbers = []
        if role in ("cover","summary","back"):
            rect(c,17,17,W-34,H-34,weight=3,radius=9)
        if role=="cover":
            renderPDF.draw(logo,c,32,H-83)
            label(c,116,H-62,heading,28,"bold")
            label(c,117,H-86,caption,13)
            picture(c,folder/"installed.png",45,56,W-90,H-158)
            label(c,39,34,repo.split("/")[-1],10)
            c.linkURL(repo,(36,27,W-30,48))
        elif role=="details":
            label(c,32,H-56,"Before assembly",25,"bold")
            y=H-92
            for i,action in enumerate(instructions,1):
                label(c,34,y,str(i),14,"mono")
                y=para(c,60,y,370,action,12)-16
            picture(c,folder/"exploded.png",446,115,367,400)
            para(c,34,95,750,data["build_note"],11)
            foot(c)
        elif role=="parts":
            draw_parts_page(c,data=summary,raw=raw)
        elif role=="instructions":
            for i,group in enumerate(steps):
                numbers.append(i+1)
                w,h=cell(c,i)
                label(c,10,h-32,i+1,23,"mono")
                picture_path = raw/f"cards/step_{i+1:02}.png"
                if i==0 and kind in ("edge","face"):
                    picture_path = folder/"working.jpg"
                picture(c,picture_path,31,10,w-105,h-20)
                for j,(key,n) in enumerate(group):
                    stride = min(56,(h-12)/max(len(group),1))
                    y = h-6-stride*(j+1)
                    picture(c,raw/f"part_{key}.png",w-73,y,43,stride-4)
                    if n>1:
                        label(c,w-27,y+3,f"x{n}",10,"bold")
                c.restoreState()
        elif role=="summary":
            label(c,32,H-52,page["number"],25,"mono")
            picture(c,folder/"installed.png",54,40,W-108,H-75)
        elif role=="spacer":
            draw_workshop_page(c,data=summary,page=page)
        else:
            renderPDF.draw(logo,c,32,H-85)
            label(c,45,H-133,"Fit checks",19,"bold")
            y=para(c,45,H-177,350,caution,12)-15
            para(c,45,y,350,d.get("alignment",d["material"]),12)
            picture(c,folder/"print_plate_01.png",435,134,345,345)
            label(c,44,58,"AI-generated CAD. Check the hardware on scrap before use.",11,"bold")
            label(c,44,36,repo,9)
            c.linkURL(repo,(42,30,722,50))
        slides.append(dict(id=f"page-{num:02}",number=num,label=role.title(),kind=role,steps=numbers))
        c.showPage()
    c.save()
    (raw/"assembly_manifest.json").write_text(json.dumps(dict(pages=plan,steps=steps,parts_summary_page=3),indent=2))
    (raw/"pages").mkdir(exist_ok=True)
    sheet = Image.new("RGB",(1264,1800),"#f2f3f3")
    with fitz.open(pdf) as doc:
        for i,page in enumerate(doc):
            path = raw/f"pages/page_{i+1:02}.png"
            page.get_pixmap(dpi=110).save(path)
            with Image.open(path) as page_image:
                page_image.thumbnail((622,440))
                sheet.paste(page_image,(i%2*632+5,i//2*450+5))
        count = sum(len(p.get_links()) for p in doc)
    sheet.save(raw/"contact_sheet.png")
    (raw/"validation.json").write_text(json.dumps(dict(parts_reconciled=True,pages=len(slides),pdf_links=count,
        redirect_check="Not verified",physical_fit="Not tested"),indent=2))
    publish_offline_guide(pdf=pdf,title=heading,project_url=repo,slides=slides,step_count=len(steps),
                          dpi=110,attachments={"Parts":raw/"parts.csv"})


def main(**kwargs):
    parts = kwargs.get("parts") or list(records())
    repo = next(d["project_url"] for f,d in parts if d["oobb_type"]=="drawer_cabinet")
    fonts()
    scenes = json.loads((BUILD/"tool_scenes.json").read_bytes())
    overview = Image.new("RGB",(1152,478*((len(scenes)+1)//2)),"#f6f5f0")
    for i,scene in enumerate(sorted(scenes,key=lambda s:s["part"])):
        f,d = next((f,d) for f,d in parts if f.name==scene["part"])
        book(folder=f,data=d,scene=scene,repo=repo)
        with Image.open(f/"installed.png") as src:
            preview = src.convert("RGBA")
            preview.thumbnail((570,472))
            overview.paste(preview,(576*(i%2),478*(i//2)),preview)
    overview.save(ROOT/"showcase/tool-overview.jpg",quality=92)


if __name__=="__main__":
    main()
