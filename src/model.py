"""Minute-resolution FIFO flow shop for one coated-fabric product family."""
from dataclasses import dataclass
from random import Random

STATIONS = ("weaving", "coating", "fabrication")
WINDOW = 12 * 480
SCENARIOS = {"Current": (None, 24), "Capped release": (4, 24),
             "Shorter setup": (None, 10), "Combined": (4, 10)}

@dataclass(frozen=True)
class Order:
    batch: int
    arrival: int
    process: tuple
    rework: int
    coating_setup_offset: int

def demand(seed):
    rng = Random(seed)
    orders = []
    for shift in range(12):
        for slot in range(7):
            arrival = shift * 480 + slot * 58 + rng.randint(0, 15)
            process = (rng.randint(29, 41), rng.randint(39, 51), rng.randint(22, 32))
            rework = rng.randint(12, 23) if rng.random() < 0.16 else 0
            orders.append(Order(len(orders)+1, arrival, process, rework, rng.randint(-3, 3)))
    return orders

def simulate(orders, scenario):
    """Drain after cutoff for a separate full-cohort check. Intervals are [start,end)."""
    cap, coating_setup = SCENARIOS[scenario]
    available = [0, 0, 0]
    receipts = []
    events = []
    batches = []
    for o in orders:
        release = o.arrival
        if cap and len(receipts) >= cap:
            # FIFO at every station means receipt order equals release order.
            release = max(release, receipts[-cap])
        events.append((o.batch, "planning", "release_hold", o.arrival, release))
        time = release
        for j, station in enumerate(STATIONS):
            setup_start = max(time, available[j])
            setup = (6, coating_setup + o.coating_setup_offset, 4)[j]
            process_start = setup_start + setup
            end = process_start + o.process[j]
            events.extend([(o.batch, station, "queue", time, setup_start),
                           (o.batch, station, "setup", setup_start, process_start),
                           (o.batch, station, "process", process_start, end)])
            if station == "coating" and o.rework:
                events.append((o.batch, station, "rework", end, end + o.rework))
                end += o.rework
            available[j] = time = end
        receipts.append(time)
        batches.append((o.batch, o.arrival, release, time, int(bool(o.rework))))
    return batches, events
