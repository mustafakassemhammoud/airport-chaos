import csv
import random

from .timeutil import fmt_ts, parse_ts

AIRLINES = ("AA", "AC", "AS", "B6", "BA", "DL", "F9", "NK", "UA", "WN")
AIRPORTS = ("ATL", "BOS", "CLT", "DEN", "DFW", "IAD", "JFK", "LAS", "LAX", "MIA", "ORD", "PHX", "SEA", "SFO")
HEADER = ("flight_id", "airline", "origin", "destination", "runway",
          "start_time", "end_time", "priority", "status")
DAY = 24 * 60


def _split_gaps(rng, total, parts):
    cuts = sorted(rng.randint(0, total) for _ in range(parts - 1))
    gaps = []
    previous = 0
    for c in cuts:
        gaps.append(c - previous)
        previous = c
    gaps.append(total - previous)
    return gaps


def _runway_schedule(rng, count, day0, min_duration, max_duration):
    durations = [rng.randint(min_duration, max_duration) for _ in range(count)]
    busy = sum(durations)
    days = 1
    while days * DAY < busy:
        days += 1
    gaps = _split_gaps(rng, days * DAY - busy, count + 1)
    slots = []
    t = day0 + gaps[0]
    for i in range(count):
        slots.append((t, t + durations[i]))
        t += durations[i] + gaps[i + 1]
    return slots


def generate_rows(flights=1000, runways=5, date="2026-11-27", seed=2026,
                  min_duration=3, max_duration=8, order="shuffled"):
    if min_duration < 1 or max_duration < min_duration:
        raise ValueError("durations must satisfy 1 <= min_duration <= max_duration")
    rng = random.Random(seed)
    day0 = parse_ts(f"{date} 00:00")
    per_runway = [flights // runways + (1 if r < flights % runways else 0) for r in range(runways)]
    used_ids = set()
    rows = []
    for r in range(runways):
        for start, end in _runway_schedule(rng, per_runway[r], day0, min_duration, max_duration):
            airline = rng.choice(AIRLINES)
            while True:
                fid = f"{airline}{rng.randrange(10000, 99999)}"
                if fid not in used_ids:
                    used_ids.add(fid)
                    break
            origin = rng.choice(AIRPORTS)
            destination = rng.choice(AIRPORTS)
            while destination == origin:
                destination = rng.choice(AIRPORTS)
            rows.append((fid, airline, origin, destination, f"R{r + 1}", fmt_ts(start),
                         fmt_ts(end), str(rng.choice((1, 2, 2, 3, 3, 3))), "SCHEDULED"))
    if order == "time":
        rows.sort(key=lambda row: (row[5], row[4]))
    elif order == "shuffled":
        rng.shuffle(rows)
    return rows


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(HEADER)
        for row in rows:
            writer.writerow(row)
