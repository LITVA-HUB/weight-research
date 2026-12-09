"""Generate the README figures from the public measurement ledger (Python 3.10+).
Usage: python scripts/render_figures.py [--check]
--check verifies the committed SVGs byte for byte without modifying them.
"""
from pathlib import Path
import argparse
import csv
from html import escape

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures"
INK = "#172a39"
MUTED = "#41596a"
GRID = "#d7e3ea"
TEAL = "#08786c"
BLUE = "#385fa7"
SLATE = "#637988"
ORANGE = "#ae4a21"

with (ROOT / "data" / "weight_metrics.csv").open(encoding="utf-8-sig", newline="") as f:
    ROWS = list(csv.DictReader(f))

def value(exp, arm, metric, cohort=None, *, unit=None):
    rows = [r for r in ROWS if r["experiment"] == exp and r["arm"] == arm
            and r["metric"] == metric and (cohort is None or r["cohort"] == cohort)]
    if len(rows) != 1 or (unit is not None and rows[0]["unit"] != unit):
        raise ValueError(f"Expected one matching measurement: {exp}/{arm}/{metric}/{cohort}/{unit}")
    return float(rows[0]["value"])

class Figure:
    def __init__(self, no, title, note, alt, height):
        self.title, self.alt, self.height = title, alt, height
        self.v = []
        self.rect(0, 0, 900, height, "#ffffff", 15)
        self.rect(0, 0, 900, 8, TEAL)
        self.txt(36, 44, f"WEIGHT RESEARCH   /   FIGURE {no:02d}", 13, TEAL, bold=True)
        self.txt(36, 82, title, 30, bold=True)
        self.txt(36, 109, note, 16, MUTED)

    def txt(self, x, y, s, size=16, fill=INK, bold=False, anchor="start"):
        weight = 700 if bold else 400
        self.v.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{fill}" font-weight="{weight}">{escape(str(s))}</text>')

    def rect(self, x, y, w, h, color, radius=0):
        self.v.append(f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" fill="{color}" rx="{radius}"/>')

    def line(self, x, y, endx, endy, color=GRID, width=1):
        self.v.append(f'<line x1="{x:.3f}" y1="{y:.3f}" x2="{endx:.3f}" y2="{endy:.3f}" stroke="{color}" stroke-width="{width}"/>')

    def circle(self, x, y, color, radius=7):
        self.v.append(f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{color}"/>')

    def axis(self, x, y, w, start, end, ticks, top=None, fmt=str):
        scale = lambda v: x + w * (v-start)/(end-start)
        for t in ticks:
            xx = scale(t)
            self.line(xx, y if top is None else top, xx, y+6)
            self.txt(xx, y+26, fmt(t), 13, MUTED, anchor="middle")
        self.line(x,y,x+w,y,MUTED)
        return scale

    def footer(self, text):
        y = self.height - 44
        self.line(36, y-11, 864, y-11)
        self.txt(36, y+15, text, 14, MUTED)

    def emit(self):
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="900" '
                f'height="{self.height}" viewBox="0 0 900 {self.height}" '
                'role="img" aria-labelledby="title description" font-family="Arial, Helvetica, sans-serif">\n'
                f'<title id="title">{escape(self.title)}</title><desc id="description">{escape(self.alt)}</desc>\n'
                + "\n".join(self.v) + "\n</svg>\n")

def workflow():
    f=Figure(1,"What Weight produces","Experimental pipeline • conceptual diagram, not a result",
             "Source checkpoints train Weight. Weight proposes weights, an exported Nano is validated independently. Three different usages are full export, initialization, and targeted patch.",420)
    data=[("01  INPUT","Checkpoint bank","Known models and runs"),
          ("02  GENERATOR","Weight","Learns from model weights"),
          ("03  OUTPUT","Nano or patch","Export, initialize or refine"),
          ("04  EVALUATION","Held-out tests","Compare with fixed controls")]
    for j,(k,t,s) in enumerate(data):
        x=36+j*212
        f.rect(x,153,190,115,"#edf5f5" if j in (1,2) else "#eef3f8",10)
        f.txt(x+13,179,k,12,TEAL,bold=True); f.txt(x+13,212,t,19,bold=True); f.txt(x+13,240,s,13,MUTED)
        if j<3: f.txt(x+199,219,"→",18,SLATE,anchor="middle")
    for j,(k,s) in enumerate([("Full export","No individual Nano training"),("Warm start","Then ordinary training"),("Targeted patch","Needs a starting checkpoint")]):
        x=36+j*282
        f.txt(x,310,k,17,bold=True); f.txt(x,335,s,14,MUTED)
    f.footer("Interpret these three output modes separately; a patch is not generation from noise.")
    return f

def warm():
    e="WarmStart"; c="threshold 1.35"
    w,m=(value(e,a,"median_steps",c,unit="steps") for a in ["weight","mean"])
    reached=[int(value(e,a,"reached",c,unit="count")) for a in ("weight","mean","random")]
    f=Figure(2,"Weight reaches the same loss in fewer steps",
             "WarmStart · median training steps to 1.35 nats/byte · lower is better",
             f"Weight initialization {w:.0f} steps; mean weights {m:.0f}; random initialization did not reach the threshold by step 300.",410)
    s=f.axis(250,300,555,0,320,[0,50,100,150,200,250,300],top=146)
    for name,val,y,col,count in [("Weight initialization",w,165,TEAL,reached[0]),("Mean weights",m,214,SLATE,reached[1])]:
        f.txt(36,y+6,name,17,bold=True)
        f.rect(250,y-12,s(val)-250,23,col,4)
        f.txt(s(val)+12,y+6,f"{val:.0f}  ·  {count}/9 reached",17,col,bold=True)
    f.txt(36,269,"Random initialization",17,bold=True)
    f.line(250,263,s(300),263,SLATE,1)
    f.circle(s(300),263,ORANGE)
    f.rect(466,246,258,26,"#ffffff",5)
    f.txt(483,264,f"{reached[2]}/9 reached by step 300",15,ORANGE,bold=True)
    f.footer(f"{m/w:.2f}× as many steps for mean weights. Excludes the cost of training Weight.")
    return f

def wiki():
    v=lambda a,c:value("TextBrief final Wiki",a,"test_bpb",c,unit="BPB")
    multi=[("Frozen Global2",v("Global2","held Wiki"),SLATE),("360-step warm control",v("360-step warm","held Wiki"),BLUE),("Weight export",v("generation","held Wiki"),TEAL)]
    one=[("1,200-step warm control",v("1200-step warm","selected Wiki layout"),BLUE),("Nano v102 export",v("v102","selected Wiki layout"),TEAL)]
    f=Figure(3,"Weight export on held-out Wikipedia text","Language modeling · bits per byte (BPB) · lower is better",
             "Four-layout mean: frozen Global2 4.2556, 360-step control 2.7072, Weight 2.5585. Single layout: 1,200-step control 2.5600, Nano v102 2.4891.",460)
    s=f.axis(275,361,505,0,4.6,[0,1,2,3,4],top=146)
    for title,items,start in [("A  /  FOUR LAYOUTS · MEAN",multi,151),("B  /  ONE DEV-SELECTED LAYOUT",one,270)]:
        f.rect(32,start-19,240,26,"#ffffff")
        f.txt(36,start,title,12,TEAL,bold=True)
        for j,(lab,bpb,col) in enumerate(items):
            y=start+27+j*26
            f.txt(36,y+5,lab,15,bold=True)
            f.rect(275,y-8,s(bpb)-275,16,col,3)
            f.txt(s(bpb)+9,y+5,f"{bpb:.4f}",15,col,bold=True)
    f.footer("Different layout sets in A and B. These are not measurements of reasoning or factual accuracy.")
    return f

def tasks():
    labels=[("GSM8K","256 math problems"),("CRUXEval-O","256 Python outputs"),("ARC-Easy","320 science items"),("ARC-Challenge","320 science items")]
    arms=[("Nano v33","Nano v33",TEAL),("Qwen2.5","Qwen2.5-0.5B Base",BLUE),("Qwen3","Qwen3-0.6B Base",SLATE)]
    f=Figure(4,"Nano v33 against two Qwen baselines","Correct answers (%) · identical test subsets within each benchmark · higher is better",
             "Nano v33, Qwen2.5 and Qwen3 compared on four benchmarks. Nano is close to Qwen2.5 on these subsets. Qwen3 leads Nano across all four benchmarks.",540)
    s=f.axis(277,457,481,0,70,[0,10,20,30,40,50,60,70],top=137)
    for i,(task,sub) in enumerate(labels):
        yy=159+i*68
        f.txt(36,yy+3,task,16,bold=True); f.txt(36,yy+23,sub,13,MUTED)
        for j,(_,arm,col) in enumerate(arms):
            val=value("NanoV33Bench",arm,"accuracy",task,unit="%")
            y=yy-12+17*j
            f.rect(277,y,s(val)-277,12,col,3)
            f.txt(s(val)+9,y+11,f"{val:.1f}%",13,col,bold=True)
        if i<3: f.line(36,yy+44,844,yy+44)
    for j,(lab,_,col) in enumerate(arms):
        x=277+j*148
        f.rect(x,416,13,13,col,2); f.txt(x+20,428,lab,14,bold=True)
    f.footer("CRUXEval-O predicts function output; it does not measure generation of working code.")
    return f

def uran():
    v=lambda m:value("200k search","v26 patch",m)
    f=Figure(5,"More search did not improve URAN","Weight proposes patch coefficients; a cheap score screens them before full AP evaluation",
             "200,000 screened, 32 fully re-evaluated, and one finalist on the dev gate. The finalist scored 47.09 AP versus the 48.59 baseline.",427)
    boxes=[(f'{v("screened"):,.0f}','Proposals screened','Approximate score only'),
           (f'{v("rescored"):,.0f}','Full rescoring','Separate 230-photo split'),
           ('1','Finalist tested','300-photo development set')]
    for j,(n,t,sub) in enumerate(boxes):
        x=36+284*j
        f.rect(x,142,255,109,"#edf5f5" if j<2 else "#fff2ec",11)
        f.txt(x+16,179,n,31,TEAL if j<2 else ORANGE,bold=True)
        f.txt(x+16,211,t,17,bold=True); f.txt(x+16,233,sub,14,MUTED)
        if j<2: f.txt(x+269,201,"→",18,SLATE,anchor="middle")
    b,c=v("gate_base"),v("gate_candidate")
    f.txt(36,292,"FULL AP ON DEVELOPMENT SPLIT ↑",13,TEAL,bold=True)
    f.txt(36,333,f"Baseline {b:.2f} AP",27,bold=True)
    f.txt(341,333,f"Finalist {c:.2f} AP",27,ORANGE,bold=True)
    f.txt(712,333,f"−{b-c:.2f} AP",26,ORANGE,bold=True)
    f.footer("These are search trials, not separately trained models. No improvement on this holdout.")
    return f

def uran_model():
    f=Figure(6,"URAN: one face image, two output types","Computer vision • the face and marks below are illustrative, not model predictions",
             "URAN input is one RGB face photo. The visual encoder emits features for nine presence scores and five coarse localization maps.",430)
    f.rect(36,136,218,232,"#edf5f5",12)
    f.txt(53,163,"01  /  INPUT",13,TEAL,bold=True)
    f.v.append('<ellipse cx="145" cy="248" rx="50" ry="62" fill="#eed8c1" stroke="#794d3d" stroke-width="2"/>')
    f.v.append('<path d="M95 237 Q96 184 144 185 Q188 183 195 232 Q179 200 157 204 Q122 220 95 237Z" fill="#3c3742"/>')
    f.v.append('<path d="M112 241 Q120 235 128 241 M160 241 Q168 235 176 241 M145 245 L140 264 L150 264 M129 280 Q145 288 160 280" stroke="#794d3d" fill="none" stroke-width="2" stroke-linecap="round"/>')
    for x,y in [(116,262),(122,268),(169,269),(176,262),(162,275)]: f.circle(x,y,ORANGE,3.8)
    f.txt(145,332,"RGB face image",16,bold=True,anchor="middle")
    f.txt(275,261,"→",22,SLATE,anchor="middle")
    f.rect(298,159,225,182,"#eef3f8",12)
    f.txt(317,186,"02  /  MODEL",13,BLUE,bold=True)
    f.txt(317,220,"Visual encoder",22,bold=True)
    f.txt(317,251,"Extracts face features",15,MUTED)
    f.txt(317,274,"Mono branch: one encoder",14,MUTED)
    f.txt(317,306,"Weight may propose a patch.",14,TEAL,bold=True)
    f.txt(545,261,"→",22,SLATE,anchor="middle")
    f.rect(566,136,298,232,"#edf5f5",12)
    f.txt(586,163,"03  /  OUTPUTS",13,TEAL,bold=True)
    f.txt(586,198,"Presence scores",20,bold=True)
    f.txt(586,221,"How likely a visible feature is",14,MUTED)
    f.txt(586,242,"9 features",14,TEAL,bold=True)
    f.line(586,258,843,258)
    f.txt(586,288,"Coarse zone maps",20,bold=True)
    f.txt(586,310,"Where the visual signal is",14,MUTED)
    f.txt(586,332,"5 features • 64 × 64 grid",14,TEAL,bold=True)
    f.footer("Research image analysis only. The output is not a diagnosis or lesion-level segmentation.")
    return f

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    outputs={"01-weight-pipeline.svg":workflow(), "02-warm-start.svg":warm(), "03-wiki-export.svg":wiki(),
             "04-qwen-benchmarks.svg":tasks(),"05-uran-search.svg":uran(),"06-uran-model.svg":uran_model()}
    if not args.check: OUT.mkdir(exist_ok=True)
    for name,graph in outputs.items():
        p=OUT/name
        expected=graph.emit().encode("utf-8")
        if args.check:
            if not p.exists() or p.read_bytes()!=expected:
                raise SystemExit(f"Figure out of date: {p.name}")
        else: p.write_bytes(expected)
    print(f"{'Verified' if args.check else 'Wrote'} {len(outputs)} figures.")

if __name__=="__main__": main()
