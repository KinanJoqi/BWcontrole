"""Apply a service-day cancellation/delay scenario and compare reachable arrivals."""
from collections import defaultdict
from dataclasses import replace

from .feed import clock
from .planner import search


def apply(net, configuration):
    if not isinstance(configuration, dict) or set(configuration) != {"cancel", "delay_minutes"}:
        raise ValueError("scenario expects cancel and delay_minutes")
    cancelled, shifts = configuration["cancel"], configuration["delay_minutes"]
    if not isinstance(cancelled, list) or not all(isinstance(x, str) for x in cancelled):
        raise ValueError("cancel must be an array of trip IDs")
    if len(set(cancelled)) != len(cancelled) or not isinstance(shifts, dict):
        raise ValueError("duplicate cancellation or invalid delay_minutes")
    if not (set(cancelled) | set(shifts)) <= net.trips.keys():
        raise ValueError("scenario references an unknown trip")
    if set(cancelled) & shifts.keys():
        raise ValueError("a cancelled trip cannot also have a delay")
    if not all(type(v) is int and v >= 0 for v in shifts.values()):
        raise ValueError("delays must be whole nonnegative minutes")
    trips, departures = {}, defaultdict(list)
    for run, calls in net.trips.items():
        if run in cancelled:
            continue
        shift = shifts.get(run, 0)
        if calls[-1].departure + shift >= 48 * 60:
            raise ValueError(f"{run}: delay exceeds the supported service day")
        adjusted = [replace(c, arrival=c.arrival + shift, departure=c.departure + shift) for c in calls]
        trips[run] = adjusted
        for seq, c in enumerate(adjusted[:-1]):
            departures[c.station].append((c.departure, run, seq))
    for options in departures.values():
        options.sort()
    return replace(net, trips=trips, lines={r: net.lines[r] for r in trips}, departures=departures)


def impact(net, updated, origin, departure, budget):
    if budget < 0:
        raise ValueError("budget must be nonnegative")
    deadline = departure + budget
    old, _ = search(net, origin, departure, until=deadline)
    new, _ = search(updated, origin, departure, until=deadline)
    rows = []
    counts = dict.fromkeys(("unchanged", "later", "earlier", "lost", "gained", "unreachable"), 0)
    for key in sorted(net.stations):
        state = ("station", key, 0)
        a, b = old.get(state), new.get(state)
        if a is None:
            status = "unreachable" if b is None else "gained"
        elif b is None:
            status = "lost"
        elif a == b:
            status = "unchanged"
        else:
            status = "later" if b > a else "earlier"
        counts[status] += 1
        rows.append({"station": key, "status": status, "before": None if a is None else clock(a),
                     "after": None if b is None else clock(b),
                     "delta_min": b - a if a is not None and b is not None else None})
    return {"origin": origin, "departure": clock(departure), "budget_min": budget, "counts": counts, "stations": rows}
