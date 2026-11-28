"""Rebuild all CSV outputs with Python and SQLite. Run from any directory."""
import csv
import math
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from statistics import mean, median
from model import demand, simulate, SCENARIOS, WINDOW

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
START = datetime(2026, 4, 1, 6)
SEEDS = range(7, 27)

def quantile(values, p):
    values = sorted(values)
    i = p * (len(values)-1)
    return values[math.floor(i)] + (values[math.ceil(i)]-values[math.floor(i)])*(i%1)

def save(name, rows):
    with (OUT / name).open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

def stamp(minute):
    return (START + timedelta(minutes=minute)).isoformat(timespec="minutes")

def evaluate(seed, scenario):
    orders = demand(seed)
    batches, events = simulate(orders, scenario)
    with sqlite3.connect(":memory:") as db:
        db.row_factory = sqlite3.Row
        db.executescript("CREATE TABLE batches(batch INTEGER PRIMARY KEY,arrival,release,receipt,reworked);"
                         "CREATE TABLE events(batch,station,kind,start_min,end_min);")
        db.executemany("INSERT INTO batches VALUES (?,?,?,?,?)", batches)
        db.executemany("INSERT INTO events VALUES (?,?,?,?,?)", events)
        db.executescript((ROOT/"sql/analysis.sql").read_text())
        rows = [dict(r) for r in db.execute("SELECT * FROM batch_times ORDER BY batch")]
        if seed == 7 and scenario == "Current":
            save("station-times.csv", [dict(r) for r in db.execute("SELECT * FROM station_times ORDER BY station,kind")])
    done = [r for r in rows if r["receipt"] <= WINDOW]
    assert len(rows) == len(orders) and done
    last = {o.batch:o.arrival for o in orders}
    busy = {}
    for batch, station, kind, start, end in events:
        assert last[batch] == start <= end
        last[batch] = end
        if kind in ("setup","process","rework"):
            assert start >= busy.get(station,0)
            busy[station] = end
    for r in rows:
        assert last[r["batch"]] == r["receipt"]
        assert r["order_lead"] == sum(r[k] for k in ("hold_min","queue_min","setup_min","process_min","rework_min"))
    changes = sorted([(r["release"],1) for r in rows]+[(r["receipt"],-1) for r in rows])
    cap = SCENARIOS[scenario][0]
    current = 0
    for _, delta in changes:
        current += delta
        assert 0 <= current and (cap is None or current <= cap)
    if seed == 7 and scenario in ("Current","Shorter setup"):
        # Timestamped full-cohort sample, including the drain period.
        example = 3  # Same reworked order in both seed-7 maps.
        save(scenario.lower().replace(" ", "-")+"-trace.csv",
             [dict(batch=b,station=s,kind=k,start_min=a,end_min=z,start=stamp(a),end=stamp(z),minutes=z-a)
              for b,s,k,a,z in events if b==example])
        if scenario == "Current":
            save("baseline-events.csv",[dict(batch=b,station=s,kind=k,start_min=a,end_min=z,start=stamp(a),end=stamp(z)) for b,s,k,a,z in events])
    def clipped(start,end):
        return max(0,min(end,WINDOW)-min(start,WINDOW))
    metrics=dict(seed=seed,scenario=scenario,received=len(done),unfinished=len(rows)-len(done),
                 floor_median=median(r["floor_lead"] for r in done),
                 floor_p90=quantile([r["floor_lead"] for r in done],.9),
                 order_median=median(r["order_lead"] for r in done),
                 order_p90=quantile([r["order_lead"] for r in done],.9),
                 cohort_order_median=median(r["order_lead"] for r in rows),
                 throughput_per_shift=len(done)/12,first_pass_pct=100*mean(1-r["reworked"] for r in done),
                 floor_wip=sum(clipped(r["release"],r["receipt"]) for r in rows)/WINDOW,
                 planner_backlog=sum(clipped(r["arrival"],r["release"]) for r in rows)/WINDOW)
    return metrics

def run():
    OUT.mkdir(exist_ok=True)
    runs=[]
    for seed in SEEDS:
        baseline=evaluate(seed,"Current")
        for scenario in SCENARIOS:
            r=baseline.copy() if scenario=="Current" else evaluate(seed,scenario)
            for key in ("floor_median","order_median","cohort_order_median"):
                r[key+"_reduction_pct"]=100*(1-r[key]/baseline[key])
            runs.append(r)
    save("paired-runs.csv",runs)
    summary=[]
    for scenario in SCENARIOS:
        group=[r for r in runs if r["scenario"]==scenario]
        row={"scenario":scenario}
        for key in group[0]:
            if key not in ("seed","scenario"):row[key]=round(median(r[key] for r in group),3)
        reductions=[r["order_median_reduction_pct"] for r in group]
        row.update(min_reduction=round(min(reductions),2),max_reduction=round(max(reductions),2),
                   target_hits=sum(v>=20 for v in reductions))
        summary.append(row)
    save("scenario-summary.csv",summary)

if __name__=="__main__":
    run()
