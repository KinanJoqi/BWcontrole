"""Inspect the existing route-editor format using row-based route identities."""
import io
import math
from collections import Counter, defaultdict
from itertools import product
from unicodedata import normalize

from routes import convert


def distance(first, second):
    lon1, lat1, lon2, lat2 = map(math.radians, (*first, *second))
    a = math.sin((lat2-lat1)/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin((lon2-lon1)/2)**2
    return 6371.0088 * 2 * math.asin(math.sqrt(min(1.0, max(0.0, a))))


def tile(point):
    lon, lat = map(math.radians, point)
    radius = 6371008.8
    xyz = (math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat))
    return tuple(math.floor(radius * component / 250) for component in xyz)


def closest_pairs(group):
    # A spherical distance <= 250 m implies a Cartesian separation <= 250 m
    # on every axis. Inspect the containing tile and its 26 neighbours.
    cells, seen, best = defaultdict(list), set(), {}
    for route, seq, name, point in group:
        identity = (route, *point)
        if identity in seen:
            continue
        seen.add(identity)
        x, y, z = tile(point)
        for dx, dy, dz in product((-1, 0, 1), repeat=3):
            for other, seq_a, name_a, prev in cells.get((x+dx,y+dy,z+dz), ()):
                if other == route:
                    continue
                separation = distance(prev, point) * 1000
                key = (other, route)
                if separation <= 250 and (key not in best or separation < best[key][0]):
                    best[key] = (separation, name_a, seq_a, seq)
        cells[(x,y,z)].append((route,seq,name,point))
    return best


def inspect_csv(raw):
    data = convert(io.StringIO(raw.removeprefix("\ufeff"), newline=""))
    rows, by_name, candidates = [], defaultdict(list), []
    for row_id, feature in enumerate(data["features"], 1):
        props, coords = feature["properties"], feature["geometry"]["coordinates"]
        lengths = [distance(a, b) for a, b in zip(coords, coords[1:])]
        rows.append({"row": row_id, "id": props["id"], "name": props["name"], "state": props["bundesland"],
                     "stops": len(coords), "km": round(sum(lengths), 3),
                     "longest_segment_km": round(max(lengths), 3),
                     "stationary_segments": [i for i, d in enumerate(lengths, 1) if d == 0]})
        for i, (name, point) in enumerate(zip(props["stops"], coords), 1):
            normalized = " ".join(normalize("NFKC", name).casefold().split())
            by_name[normalized].append((row_id, i, name, point))
    # Aggregate repeated calls at a transfer by route pair and normalized name.
    for group in by_name.values():
        for (a,b), (meters, name, sa, sb) in sorted(closest_pairs(group).items()):
            candidates.append({"station":name,"rows":[a,b],"stop_numbers":[sa,sb],"meters":round(meters,1)})
    counts = Counter((r["id"],r["state"]) for r in rows)
    return {"routes":rows, "transfer_candidates":candidates, "geojson":data,
            "repeated_ids_within_state":[{"id":k[0],"state":k[1],"rows":v}
                                         for k,v in sorted(counts.items()) if v>1]}
