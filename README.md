# Technical textiles | Value stream mapping

**Pilot a shorter coating changeover.** In a simulated coated-fabric line, cutting nominal setup from 24 to 10 minutes reduced median customer lead time by **56.4%** across 20 paired runs. All 20 exceeded the 20% target. A four-batch floor limit reduced work in progress (WIP) but moved waiting upstream to the planner. These are synthetic results for selecting a pilot. The achievable changeover time and its quality impact need measurement on the line.

## Current state

![Current-state value stream from planner release through weaving, coating, rework and fabrication to receipt](docs/current-map.svg)

Batch 3 was released at 08:09 and received at 11:01. Its **172 minutes** comprised 100 minutes of first-pass processing, 31 minutes of setup, 23 minutes waiting for coating and 18 minutes of corrective coating. Across all 84 seed-7 orders, coating accounted for 19,716 queue minutes, weaving for one and fabrication for zero. The linked event log includes the final orders’ time after the observation cutoff.

[Worked batch timeline](results/current-trace.csv) · [Full baseline event log](results/baseline-events.csv) · [SQL station totals](results/station-times.csv)

## Future state

![Future-state map for the same order, showing zero coating queue and a seven-minute coating setup](docs/shorter-setup-map.svg)

For the **same batch**, the coating station was ready when weaving finished. Setup fell from 21 to 7 minutes, and the 23-minute queue disappeared. The same rework still took 18 minutes. Receipt moved forward to 10:24, saving **37 minutes**. This single-batch saving and the across-run median answer different questions.

[Future-state timeline](results/shorter-setup-trace.csv)

## Scenario comparison

![Four simulated release and changeover policies, with median lead time and completed batches per shift](docs/scenario-comparison.svg)

| Policy | Median order lead | P90 order lead | Floor WIP | Planner backlog | Receipts / shift | First-pass yield |
|---|---:|---:|---:|---:|---:|---:|
| Current | 308.3 min | 398.8 min | 4.40 | 0.00 | 6.58 | 84.1% |
| Cap floor WIP at four batches | 308.3 min | 398.8 min | 3.68 | 0.71 | 6.58 | 84.1% |
| Shorter coating setup | 135.0 min | 156.9 min | 2.01 | 0.00 | 6.92 | 84.3% |
| Both changes | 135.0 min | 156.9 min | 2.01 | 0.00 | 6.92 | 84.3% |

Values are medians of the 20 run-level statistics. The target uses the percentage change between each seed’s baseline and alternative before aggregation. The shorter-setup reduction ranged from **44.9% to 62.8%**. Under the cap alone, the median release-to-receipt reduction was **10.5%** while arrival-to-receipt reduction was **0%**. This is why the pilot tracks both clocks.

Baseline finished a median 79 of 84 orders inside the window. Shorter setup finished 83. Counting the full cohort through final receipt still gives a **57.0%** median paired reduction in customer lead time. Rework assignments are fixed per order across policies. The slight difference in observed first-pass yield reflects which orders finished by cutoff. The model cannot establish a quality benefit from faster setup.

[Scenario summary](results/scenario-summary.csv) · [All 80 runs](results/paired-runs.csv) · [One-shift pilot and rollback plan](docs/pilot.md)

## Reproduce the analysis

Use Python 3.10 or later with its standard SQLite module. Run from the repository root:

```sh
python src/analyse.py
python src/figures.py
python -m unittest discover -s tests -v
```

The first command generates the event log, runs the SQL interval calculations, validates the event sequence and regenerates the scenario CSVs. The second redraws the three figures. CI repeats the build and checks for differences in the published results.

### Observation and counting rules

- **Demand and staffing.** Each run starts empty at 06:00 on 1 April 2026. Twelve consecutive eight-hour shifts receive seven equal-sized orders each on a staggered schedule. Each station has one resource. Shifts abut, with no breaks, transport delay, downtime, scrap or carry-in inventory. Times are simulated local minutes.
- **Flow.** One batch travels FIFO through weaving, coating and fabrication. Setup occupies the station before each batch. A failed coating inspection adds one immediate rework on the same station. Each alternative uses the same seeded arrivals, run times and quality outcomes. The four-batch cap counts released orders through receipt. The planner holds arriving orders when that cap binds.
- **Clock and denominator.** The fixed observation window ends at 06:00 on 5 April. Receipts at the cutoff count. Lead-time percentiles and first-pass yield use received orders. Throughput is receipts divided by 12 shifts. Floor WIP and planner backlog are time-weighted counts, including the observed portions of unfinished orders. A separate full-cohort metric follows every order to receipt. P90 uses linear interpolation.
- **Scope.** The 20 paired seeds measure variability under these assumptions. The 10-minute nominal setup is a trial hypothesis. Preparation labour, product mix, breakdowns and any change in defect probability require plant observations before scaling.

[Simulation](src/model.py) · [SQL interval calculations](sql/analysis.sql) · [Original project roadmap](ROADMAP.md)
