"""Validate a BWcontrole route CSV and export GeoJSON LineStrings."""
import argparse
import csv
import json
import math
import re
import sys

COLUMNS = ["id", "name", "bundesland", "color", "stops"]
STATES = set("BW BY BE BB HB HH HE MV NI NW RP SL SN ST SH TH".split())


def coordinate(raw, limit):
    value = float(raw)
    if not math.isfinite(value) or abs(value) > limit:
        raise ValueError(f"coordinate must be within {-limit}..{limit}")
    return value


def feature(row):
    if len(row) != len(COLUMNS):
        raise ValueError(f"expected {len(COLUMNS)} columns, found {len(row)}")
    route_id, name, state, color, stops = (field.strip() for field in row)
    if not route_id or not name:
        raise ValueError("id and name are required")
    if state not in STATES:
        raise ValueError(f"unknown Bundesland {state!r}")
    if not re.fullmatch(r"#[a-fA-F0-9]{6}", color):
        raise ValueError("color must have the form #RRGGBB")
    labels, points = [], []
    for index, stop in enumerate(stops.split(";"), 1):
        try:
            label, lat, lon = (part.strip() for part in stop.split("|"))
            if not label:
                raise ValueError("missing stop name")
            points.append([coordinate(lon, 180), coordinate(lat, 90)])
            labels.append(label)
        except ValueError as exc:
            raise ValueError(f"stop {index}: {exc}") from exc
    if len(points) < 2:
        raise ValueError("at least two stops required")
    return {"type": "Feature", "properties": {"id": route_id, "name": name, "bundesland": state,
            "color": color, "stops": labels}, "geometry": {"type": "LineString", "coordinates": points}}


def convert(stream):
    reader = csv.reader(stream, strict=True)
    if next(reader, None) != COLUMNS:
        raise ValueError("expected header " + ",".join(COLUMNS))
    features, errors = [], []
    for row in reader:
        if not row:
            continue
        try:
            features.append(feature(row))
        except ValueError as exc:
            errors.append(f"line {reader.line_num}: {exc}")
    if errors:
        raise ValueError("\n".join(errors))
    return {"type": "FeatureCollection", "features": features}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["check", "geojson"])
    parser.add_argument("csv")
    args = parser.parse_args()
    try:
        with open(args.csv, newline="", encoding="utf-8-sig") as file:
            data = convert(file)
    except (csv.Error, OSError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 2
    if args.command == "check":
        print(f'{len(data["features"])} routes valid')
    else:
        print(json.dumps(data, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
