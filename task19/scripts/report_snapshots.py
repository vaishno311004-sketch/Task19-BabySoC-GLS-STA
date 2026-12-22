from pathlib import Path
import re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
base = Path(__file__).resolve().parent.parent
out = base / "screenshots"
def read(p):
    t = (base / "reports" / p).read_text()
    if re.search(r"^Error:", t, re.M):
        raise ValueError(p)
    return t
def render(title, body, name):
    lines = body.strip().splitlines()
    h = max(2.5, len(lines)*0.19+1.2)
    w = max(8, max(map(len,lines))*0.09+0.8)
    fig = plt.figure(figsize=(w,h),facecolor="white")
    fig.text(.03,1-.25/h,title,fontsize=13,weight="bold",va="top")
    fig.text(.03,1-.52/h,"Rendered from saved OpenSTA report text",fontsize=9,va="top")
    fig.text(.03,1-.82/h,"\n".join(lines),fontsize=10,family="monospace",va="top")
    fig.savefig(out/name,dpi=160)
    plt.close(fig)
    print("Created",name)
for mode,period in [("reference","10 ns"),("assigned","13.25 ns")]:
    p=mode+"/ff_n40C_1v65.txt"
    s=read(p)
    lines=re.findall(r"^.*(?:slack \((?:MET|VIOLATED)\)|^wns max|^tns max).*$",s,re.M)
    if len(lines)!=4:
        raise ValueError("Unexpected metrics in "+p)
    body="Setup: "+lines[0].strip()+"\nHold:  "+lines[1].strip()+"\n"+"\n".join(lines[2:])
    render(mode.capitalize()+" STA - ff_n40C_1v65 - "+period,body,mode+"_sta.png")
s=read("focus_corner_detailed.txt")
a,b=s.split("===== WORST SETUP PATH =====",1)[1].split("===== WORST HOLD PATH =====",1)
render("Worst setup path - ff_n40C_1v65",a,"focus_setup.png")
render("Worst hold path - ff_n40C_1v65",b,"focus_hold.png")
