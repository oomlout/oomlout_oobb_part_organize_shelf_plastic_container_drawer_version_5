"""Landscape cut panels adapted from oomlout_oobb_part_organize_shelf_unit_version_5/working_cutting_pdf.py."""
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pathlib import Path

if __package__:
    from .panel_saw import outputs
else:
    from panel_saw import outputs

W,H=landscape(A4)
INK="#000000"
TEAL="#00B1B7"
LINE="#9DADAE"
LIGHT="#F1F5F5"
YELLOW="#FEC601"
FILL={"P":"#AAE5D4","R":YELLOW,"B":TEAL,"C":"#ACDFE3","K":"#E4E6E7","S":"#FBFAF6"}
LABEL={"P":"Finished","R":"Return to saw","B":"CNC blank","C":"CNC region","K":"Set aside","S":"Sheet"}
FONT={"text":"Helvetica","bold":"Helvetica-Bold","mono":"Courier-Bold"}


def fonts():
    for role,name in (("text","segoeui"),("bold","seguisb"),("mono","consolab")):
        path=Path("C:/Windows/Fonts")/(name+".ttf")
        if path.exists():
            if name not in pdfmetrics.getRegisteredFontNames():
                pdfmetrics.registerFont(TTFont(name,str(path)))
            FONT[role]=name


def label(c,x,y,text,size=11,font="text",align="left",limit=None):
    s=str(text)
    face=FONT[font]
    if limit and pdfmetrics.stringWidth(s,face,size)>limit:
        while s and pdfmetrics.stringWidth(s+"...",face,size)>limit:
            s=s[:-1]
        s+="..."
    c.setFillColor(HexColor(INK))
    c.setFont(face,size)
    {"left":c.drawString,"right":c.drawRightString,"centre":c.drawCentredString}[align](x,y,s)


def rect(c,x,y,w,h,fill=None,edge=INK,weight=.8,radius=0):
    c.setLineWidth(weight)
    c.setStrokeColor(HexColor(edge or INK))
    if fill:
        c.setFillColor(HexColor(fill))
    c.roundRect(x,y,w,h,radius,stroke=int(bool(edge)),fill=int(bool(fill)))


def rule(c,x,y,end,colour=LINE):
    rect(c,x,y,end-x,.55,colour,None)


def dims(p):
    return f'{p["w"]:g} × {p["h"]:g}'


def title(c,s,sub):
    label(c,32,H-55,s,28,"bold")
    label(c,33,H-78,sub,12)
    rule(c,32,H-93,W-32)


def foot(c):
    label(c,32,17,"AI-generated CAD images and instructions. Errors possible.",8)
    label(c,W-32,17,c.getPageNumber(),9,"mono","right")



def cell(c,i):
    c.saveState()
    c.translate((6+144.5*(i%2))*mm,(6+101*(1-i//2))*mm)
    w,h=140.5*mm,97*mm
    rect(c,0,0,w,h,edge=INK,weight=3,radius=3*mm)
    return w,h


def tint(key,recall,finishes):
    if recall:
        return "#FCE9A7"
    if key in finishes:
        return "#ACDFE3"
    return FILL["K"] if key.startswith("K") else FILL["P"]


def panel(c,row,index,finishes):
    """One blade pass. The kept setting leads. Return information is secondary."""
    w,h = cell(c,index)
    label(c,12,h-34,row["step"],27,"mono")
    label(c,62,h-31,f'Set saw to {row["setting_mm"]:g} mm',19,"bold")
    left = row["datum"]=="left"
    a,b = row["source_w_mm"],row["source_h_mm"]
    label(c,14,h-54,f'{row["source"]}    {a:g} × {b:g} mm',11,"mono")
    label(c,w-14,h-54,f'Keep from the {row["datum"]} edge',11,"bold","right")
    rule(c,14,h-63,w-14)
    scale = min((w-44)/a,106/b)
    u,v = (w-a*scale)/2,149-b*scale/2
    cut = row["setting_mm"]*scale
    for i,(key,l,d,next_step) in enumerate(outputs(row)):
        x = u if not i or not left else u+(a-l)*scale
        y = v if not i or left else v+(b-d)*scale
        fill = tint(key,next_step,finishes)
        rect(c,x,y,l*scale,d*scale,fill,weight=.6)
        c.saveState()
        c.translate(x+l*scale/2,y+d*scale/2)
        if l*scale<45 and d>l:
            c.rotate(90)
        if min(l,d)*scale>11:
            label(c,0,-3.1,key,9,"mono","centre")
        c.restoreState()
        box_x = 12+i*(w/2-7)
        rect(c,box_x,29,w/2-17,52,weight=1.1,radius=3)
        rect(c,box_x+6,36,50,38,fill,weight=.5)
        label(c,box_x+31,52,key,10,"mono","centre")
        label(c,box_x+63,59,f"{l:g} × {d:g}",11,"mono")
        if next_step:
            action = "Use next" if next_step==row["step"]+1 else f"Return at step {next_step}"
        elif key in finishes:
            action = "Workshop trim"
        else:
            action = "Set aside" if key.startswith("K") else "Finished"
        label(c,box_x+63,41,action,9)
    c.setStrokeColor(HexColor(INK))
    c.setLineWidth(1.4)
    c.setDash(3,2)
    if left:
        c.line(u+cut,v-4,u+cut,v+b*scale+4)
    else:
        c.line(u-4,v+cut,u+a*scale+4,v+cut)
    c.setDash()
    label(c,14,11,f'Blade travel   {row["span_mm"]:g} mm',9)
    label(c,w-14,11,f'Kerf   {row["kerf_mm"]:g} mm',9,"text","right")
    c.restoreState()


def register(c,rows,stock,store,**kwargs):
    row_pitch = kwargs.get("row_pitch",27)
    note = kwargs.get("note","All dimensions in mm. Set aside K pieces. Complete workshop trims separately.")
    title(c,"Saw settings",f'{store}    {stock["material"]}    {rows[0]["stock_mm"]:g} mm thick.   Keep the stated size. The blade takes its kerf from the remainder.')
    for x,text in zip((57,106,246,385,500,646),("Cut","Set saw to","Source","Keep from","First piece","Remainder")):
        label(c,x,476,text,11,"bold")
    for j,row in enumerate(rows):
        y=446-j*row_pitch
        rule(c,32,y+18,W-32)
        rect(c,33,y,10,10)
        label(c,57,y,row["step"],11,"mono")
        label(c,106,y,f'{row["setting_mm"]:g} mm',13,"bold")
        label(c,246,y,f'{row["source"]}  {row["source_w_mm"]:g} × {row["source_h_mm"]:g}',10,"mono")
        label(c,385,y,row["datum"]+" edge",10)
        for x,(key,w,h,recall) in zip((500,646),outputs(row)):
            label(c,x,y,f'{key}  {w:g} × {h:g}',10,"mono")
    if note:
        label(c,33,47,note,10)
    foot(c)


def stickers(**kwargs):
    steps = kwargs.get("steps",[])
    path = kwargs["path"]
    finishes = kwargs.get("finishes",{})
    keep_only = kwargs.get("keep_only")
    actions = kwargs.get("actions",{})
    fonts()
    c = canvas.Canvas(str(path),pagesize=(108,72),invariant=1)
    c.setViewerPreference("PrintScaling","None")
    for row in steps:
        for key,w,h,recall in outputs(row):
            if keep_only is not None and key not in keep_only:
                continue
            label(c,6,51,key,15,"mono")
            label(c,102,53,f'Cut {row["step"]}',9,"text","right")
            rule(c,5,45,103)
            label(c,6,30,f"{w:g} × {h:g} mm",11,"mono")
            if key in finishes:
                action = f'Trim to {finishes[key][0]:g} × {finishes[key][1]:g}'
            elif recall:
                action = f'Use at cut {recall}'
            else:
                action = "Set aside" if key.startswith("K") else "Finished"
            label(c,6,12,actions.get(key,action),9,"bold")
            c.showPage()
    c.save()

