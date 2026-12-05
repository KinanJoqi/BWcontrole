"""Earliest arrivals in a timetable with station change times and directed footpaths."""
from bisect import bisect_left
from heapq import heappop, heappush
from itertools import count

from .feed import clock


def edges(net, state, time):
    kind, key, seq = state
    if kind == "station":
        yield ("board", key, 0), time + net.stations[key].transfer, None
        for other, duration in net.walks.get(key, ()):
            yield ("station", other, 0), time + duration, {
                "kind": "walk", "origin": key, "destination": other, "start": time, "end": time + duration}
    elif kind == "board":
        choices = net.departures.get(key, [])
        first = bisect_left(choices, (time,))
        for pos in range(first, len(choices)):
            _, run, index = choices[pos]
            yield ("vehicle", run, index), net.trips[run][index].departure, None
    else:
        calls = net.trips[key]
        here = calls[seq]
        yield ("station", here.station, 0), time, None
        if seq + 1 < len(calls):
            later = calls[seq + 1]
            yield ("vehicle", key, seq + 1), later.arrival, {
                "kind": "ride", "trip": key, "line": net.lines[key], "origin": here.station,
                "destination": later.station, "start": here.departure, "end": later.arrival}


def search(net, origin, departure, until=None, target=None):
    if origin not in net.stations or target is not None and target not in net.stations:
        raise ValueError("unknown station ID")
    if until is not None and until < departure:
        raise ValueError("deadline precedes departure")
    station = ("station", origin, 0)
    board = ("board", origin, 0)
    times = {station: departure, board: departure}
    predecessor = {}
    order = count()
    queue = [(departure, next(order), station), (departure, next(order), board)]
    while queue:
        now, _, state = heappop(queue)
        if now != times[state]:
            continue
        if target is not None and state == ("station", target, 0):
            break
        for other, arrival, leg in edges(net, state, now):
            if until is not None and arrival > until:
                continue
            if arrival < times.get(other, float("inf")):
                times[other] = arrival
                predecessor[other] = (state, leg)
                heappush(queue, (arrival, next(order), other))
    return times, predecessor


def journey(net, origin, target, departure):
    times, previous = search(net, origin, departure, target=target)
    state = ("station", target, 0)
    if state not in times:
        return None
    arrival = times[state]
    segments = []
    while state in previous:
        state, segment = previous[state]
        if segment:
            segments.append(segment)
    legs = []
    for segment in reversed(segments):
        if (segment["kind"] == "ride" and legs and legs[-1].get("trip") == segment["trip"]
                and legs[-1]["destination"] == segment["origin"]):
            legs[-1].update(destination=segment["destination"], end=segment["end"])
            legs[-1]["stops"].append(segment["destination"])
        else:
            legs.append({**segment, "stops": [segment["origin"], segment["destination"]]})
    for leg in legs:
        leg["start"], leg["end"] = clock(leg["start"]), clock(leg["end"])
    return {"origin": origin, "destination": target, "requested": clock(departure),
            "arrival": clock(arrival), "elapsed_min": arrival - departure, "legs": legs}


def reachable(net, origin, departure, budget):
    if budget < 0:
        raise ValueError("budget must be nonnegative")
    times, _ = search(net, origin, departure, until=departure + budget)
    found = [(value, key) for (kind, key, _), value in times.items() if kind == "station"]
    return [{"station": key, "name": net.stations[key].name, "arrival": clock(value),
             "elapsed_min": value - departure} for value, key in sorted(found)]


def geojson(net, route):
    features = []
    for leg in route["legs"]:
        coords = [[net.stations[k].lon, net.stations[k].lat] for k in leg["stops"]]
        features.append({"type": "Feature", "properties": leg,
                         "geometry": {"type": "LineString", "coordinates": coords}})
    return {"type": "FeatureCollection", "features": features}
