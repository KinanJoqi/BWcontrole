import argparse
import csv
import json
import sys
from pathlib import Path

from .feed import load, minutes
from .planner import geojson, journey, reachable
from .scenario import apply, impact


def main():
    parser = argparse.ArgumentParser(description="Offline service-day timetable explorer")
    parser.add_argument("feed", type=Path)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check")
    trip = sub.add_parser("journey")
    trip.add_argument("origin")
    trip.add_argument("destination")
    trip.add_argument("departure")
    trip.add_argument("--geojson", action="store_true")
    reach = sub.add_parser("reachable")
    reach.add_argument("origin")
    reach.add_argument("departure")
    reach.add_argument("--minutes", type=int, required=True)
    changes = sub.add_parser("impact")
    changes.add_argument("scenario", type=Path)
    changes.add_argument("origin")
    changes.add_argument("departure")
    changes.add_argument("--minutes", type=int, required=True)
    args = parser.parse_args()
    try:
        net = load(args.feed)
        if args.command == "check":
            result = {"stations": len(net.stations), "trips": len(net.trips),
                      "calls": sum(len(x) for x in net.trips.values()),
                      "footpaths": sum(len(x) for x in net.walks.values())}
        elif args.command == "impact":
            changed = apply(net, json.loads(args.scenario.read_text(encoding="utf-8")))
            result = impact(net, changed, args.origin, minutes(args.departure), args.minutes)
        elif args.command == "reachable":
            result = reachable(net, args.origin, minutes(args.departure), args.minutes)
        else:
            result = journey(net, args.origin, args.destination, minutes(args.departure))
            if result is None:
                print(json.dumps({"journey": None}))
                return 1
            if args.geojson:
                result = geojson(net, result)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except (ValueError, csv.Error, OSError) as exc:
        print(exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
