"""Illustrated instructions for the optional Fiesta carrier and printed bin."""
import csv
from reportlab.pdfgen.canvas import Canvas
from working_guide import (W,H,ROOT,fonts,label,title,foot,para,picture,guide,
    publish_offline_guide,records)


def main(**kwargs):
    parts = kwargs.get("parts") or list(records())
    for folder,data in parts:
        if data["oobb_type"]!="drawer_fiesta_cabinet":
            continue
        bom = list(csv.DictReader((folder/"bom.csv").read_text().splitlines()))
        for row in bom:
            row["quantity"]=int(row["quantity"])
        if not kwargs.get("accessories_only",False):
            guide(folder=folder,data=data,bom=bom)
        fonts()
        carrier = ROOT/"parts"/data["carrier_source"]
        tub = ROOT/"parts"/data["tub_source"]
        accessories(carrier=carrier,tub=tub,data=data,bin_spec=next(d["tub"] for f,d in parts if f==tub))


def accessories(**kwargs):
    carrier,tub = kwargs["carrier"],kwargs["tub"]
    data = kwargs["data"]
    grip = data["carrier"]
    bin_spec = kwargs["bin_spec"]
    for part in (carrier,tub):
        pdf = part/"assembly_instructions.pdf"
        c = Canvas(str(pdf),pagesize=(W,H),invariant=1)
        pages = []
        if part==carrier:
            pages.append(("Print the carrier","empty.jpg","Put the flat rim and narrow top of the pull on the bed. Clear any support from the pocket below the grip. Keep the running surfaces flat.",
                          f'The pull widens from {grip["handle_top_width_mm"]} to {grip["handle_land_width_mm"]} mm at the finger edge. The label recess takes a landscape 3 × 2 inch adhesive label.'))
            pages.append(("Seat the tub","exploded.jpg","Lower the tub through the ring from above. Check that the lip rests flat all the way round. Leave the tub removable.",
                          "Try one real tub with the lid fitted. Centre it and check that the front clears the pull. Keep the label inside its recess."))
            pages.append(("Try one drawer","installed.jpg","Place both long edges of the ring on the runners. Slide the drawer back gently until it meets the stops.",
                          "Check that it slides freely under the next drawer. Pull horizontally with your fingertips under the grip. Support the base when taking it out."))
        else:
            pages.append(("Print the open tub","working.jpg",f'Print base down with {bin_spec["wall_loops"]} wall loops. The {bin_spec["wall_mm"]} mm walls taper to a {bin_spec["floor_mm"]} mm floor. Support the underside of the rim from the bed.',
                          "Remove the support carefully. Check the flange lies flat on both runners. Slide it all the way in and back out unloaded first."))
            pages.append(("Fit the optional pull","installed.jpg","Lower the tub into the carrier. Its lip rests on the ring. Slide the ring onto the runners and check the row above clears.",
                          "Use the open tub for dry workshop parts. Support the base on removal. No lid fit or seal has been tested."))
        slides = []
        for i,(heading,image,first,second) in enumerate(pages,1):
            title(c,heading,f"Fiesta DM183    /    Optional {part.name.split('_')[-1]}    /    {i} of {len(pages)}")
            picture(c,part/image,32,71,418,405)
            para(c,475,421,312,first,15)
            para(c,475,255,312,second,15)
            label(c,32,48,"AI-generated prototype. Test one drawer before printing a batch.",11)
            foot(c)
            slides.append(dict(id=f"page-{i:02}",number=i,label=heading,kind="cover" if i==1 else "instructions",steps=[i]))
            c.showPage()
        c.save()
        publish_offline_guide(pdf=pdf,title=pages[0][0],project_url=data["project_url"],slides=slides,
                              step_count=len(pages),dpi=110,attachments={})


if __name__=="__main__":
    main()
