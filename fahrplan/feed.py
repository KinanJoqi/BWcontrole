"""Read the documented three-table service-day format."""
import csv
import re
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from routes import coordinate


@dataclass(frozen=True)
class Station:
    name: str
    lat: float
    lon: float
    transfer: int


@dataclass(frozen=True)
class Call:
    station: str
    arrival: int
    departure: int


@dataclass
class Network:
    stations: dict
    trips: dict
    lines: dict
    departures: dict
    walks: dict


def minutes(value):
    if not re.fullmatch(r"[0-9]{2}:[0-5][0-9]", value):
        raise ValueError(f"invalid service-day time: {value}")
    hour, minute = map(int, value.split(":"))
    if hour > 47:
        raise ValueError("service day ends at 47:59")
    return hour * 60 + minute


def clock(value):
    return f"{value // 60:02}:{value % 60:02}"


def integer(raw, minimum):
    if not re.fullmatch(r"[0-9]+", raw) or int(raw) < minimum:
        raise ValueError(f"expected integer >= {minimum}, got {raw!r}")
    return int(raw)


def rows(folder, name, columns):
    with (folder / name).open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file, strict=True)
        if next(reader, None) != columns.split():
            raise ValueError(f"{name}: expected header {columns}")
        for row in reader:
            if not row:
                continue
            values = [value.strip() for value in row]
            if len(values) != len(columns.split()) or not all(values):
                raise ValueError(f"{name}:{reader.line_num}: missing or extra field")
            yield values


def load(folder):
    folder = Path(folder)
    stations, trips, lines = {}, defaultdict(list), {}
    departures, walks = defaultdict(list), defaultdict(list)
    for key, name, lat, lon, transfer in rows(folder, "stations.csv", "id name lat lon transfer_min"):
        if key in stations:
            raise ValueError(f"duplicate station {key}")
        stations[key] = Station(name, coordinate(lat, 90), coordinate(lon, 180), integer(transfer, 0))
    if not stations:
        raise ValueError("empty station table")
    for run, line, seq, stop, arr, dep in rows(folder, "calls.csv", "trip line seq station arrival departure"):
        if stop not in stations or lines.setdefault(run, line) != line:
            raise ValueError(f"{run}: unknown station or changing line")
        call = Call(stop, minutes(arr), minutes(dep))
        if call.departure < call.arrival:
            raise ValueError(f"{run}: departure precedes arrival")
        trips[run].append((integer(seq, 1), call))
    ordered = {}
    for run, unsorted in trips.items():
        ordered_rows = sorted(unsorted, key=lambda x: x[0])
        calls = [call for _, call in ordered_rows]
        if len(calls) < 2 or len(set(seq for seq, _ in ordered_rows)) != len(calls):
            raise ValueError(f"{run}: needs two distinct sequence numbers or more")
        for index, (here, later) in enumerate(zip(calls, calls[1:])):
            if here.departure > later.arrival:
                raise ValueError(f"{run}: arrival precedes previous departure")
            departures[here.station].append((here.departure, run, index))
        ordered[run] = calls
    for start, end, duration in rows(folder, "walks.csv", "origin destination minutes"):
        if start not in stations or end not in stations or start == end:
            raise ValueError(f"invalid footpath {start} -> {end}")
        walks[start].append((end, integer(duration, 1)))
    for choices in departures.values():
        choices.sort()
    return Network(stations, ordered, lines, departures, walks)
