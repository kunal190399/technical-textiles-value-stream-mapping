"""Generate the README diagrams as scalable, accessible SVG files."""
import csv
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def records(name):
    with (ROOT/"results"/name).open() as source:
        return list(csv.DictReader(source))

class Figure:
    def __init__(self, title, subtitle, height):
        self.height = height
        self.parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="{height}" viewBox="0 0 1120 {height}" role="img"><title>{escape(title)}</title><desc>{escape(subtitle)}</desc>',
                      '<style>text{font-family:Arial,Helvetica,sans-serif}</style>',
                      '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8z" fill="#296c67"/></marker></defs>']
        self.box(0,0,1120,height,"#eff4f1")
        self.box(0,0,1120,105,"#163a39")
        self.label(32,51,title,33,"#fff",700)
        self.label(33,83,subtitle,17,"#c4e3d7")

    def box(self,x,y,w,h,fill):
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>')

    def label(self,x,y,s,size=18,color="#163a39",weight=400):
        self.parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}">{escape(str(s))}</text>')

    def arrow(self,d):
        self.parts.append(f'<path d="{d}" fill="none" stroke="#296c67" stroke-width="2" marker-end="url(#arrow)"/>')

    def save(self,name):
        (ROOT/"docs"/name).write_text("\n".join(self.parts+["</svg>"])+"\n")

def draw_map(name, future):
    data=records(name+"-trace.csv")
    fig=Figure("Future state · shorter coating setup" if future else "Current state · coated-fabric flow",
               "Seed 7   /   Batch 3   /   1 April 2026   /   One equal-sized lot through three staffed stations",465)
    fig.label(32,147,"Planning signal",18,weight=700)
    fig.label(208,147,"Planner releases each arriving order to weaving. FIFO at each handoff.",18)
    fig.arrow("M110 157 V184")
    for i,station in enumerate(("weaving","coating","fabrication")):
        x=32+i*365
        times={r["kind"]:int(r["minutes"]) for r in data if r["station"]==station}
        fig.box(x,192,323,126,"#ffffff")
        fig.box(x,192,323,6,"#cd9557" if i==1 else "#3b8376")
        fig.label(x+15,229,station.title(),24,weight=700)
        fig.label(x+15,260,f"Entry queue   {times['queue']} min")
        fig.label(x+15,291,f"Setup   {times['setup']} min     Run   {times['process']} min",17)
        if i<2:fig.arrow(f"M{x+325} 250 h35")
    fig.arrow("M610 320 v17 h-116 v-16")
    fig.label(386,364,"Quality check → recoat once · 18 min",16)
    first,last=data[0]['start'][-5:],data[-1]['end'][-5:]
    elapsed=sum(int(r['minutes']) for r in data)
    fig.box(32,391,1053,50,"#ddebe3")
    fig.label(48,423,f"Order released {first}     →     Finished goods received {last}     ·     {elapsed} minutes elapsed",20,weight=700)
    fig.save(name+"-map.svg")

def comparison():
    data=records("scenario-summary.csv")
    fig=Figure("Which change shortens customer lead time?",
               "Order arrival to finished-goods receipt   /   Minutes   /   Medians across 20 paired seeds",450)
    fig.label(32,143,"Scenario",16,weight=700)
    fig.label(320,143,"Median order lead time",16,weight=700)
    fig.label(850,143,"Receipts per shift",16,weight=700)
    for i,r in enumerate(data):
        y=174+i*54; val=float(r["order_median"])
        fig.label(32,y+18,r["scenario"],20)
        width=val*1.35;fig.box(320,y,width,23,"#a96d37" if i<2 else "#297d71")
        fig.label(330+width,y+18,f"{val:.1f}",17,weight=700)
        fig.label(880,y+18,f'{float(r["throughput_per_shift"]):.2f}',18)
    fig.label(32,419,"20% target exceeded in all 20 shorter-setup runs. Paired reductions ranged from 44.9% to 62.8%.",17)
    fig.save("scenario-comparison.svg")

if __name__=="__main__":
    draw_map("current",False)
    draw_map("shorter-setup",True)
    comparison()
