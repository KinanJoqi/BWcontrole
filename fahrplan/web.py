"""Serve the local demonstration network using the same router as the CLI."""
import argparse
import csv
from pathlib import Path
import json
from importlib.resources import files
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server

from .feed import load, minutes
from .planner import journey, reachable
from .routebook import inspect_csv

ASSETS = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
          "/app.css": ("app.css", "text/css"),
          "/studio": ("routes.html","text/html"), "/routes.js": ("routes.js","text/javascript")}


def application(network):
    def handle(environ, start_response):
        path = environ.get("PATH_INFO", "/")
        status, content_type = "200 OK", "application/json"
        try:
            if path == "/api/route-audit" and environ.get("REQUEST_METHOD") == "POST":
                size = int(environ.get("CONTENT_LENGTH") or "0")
                if size > 2000000:
                    status, result = "413 Content Too Large", {"error":"CSV exceeds 2 MB"}
                elif size <= 0:
                    raise ValueError("CSV body required")
                else:
                    result = inspect_csv(environ["wsgi.input"].read(size).decode("utf-8-sig"))
            elif environ.get("REQUEST_METHOD", "GET") != "GET":
                status, result = "405 Method Not Allowed", {"error": "GET required"}
            elif path in ASSETS:
                name, content_type = ASSETS[path]
                result = files("fahrplan").joinpath("static", name).read_text(encoding="utf-8")
            elif path == "/example.csv":
                content_type = "text/csv"
                result = (Path(__file__).resolve().parents[1] / "examples/fahrplan/studio.csv").read_text(encoding="utf-8")
            elif path == "/api/network":
                track = {(here.station, there.station, network.lines[run]) for run, calls in network.trips.items()
                         for here, there in zip(calls, calls[1:])}
                result = {"tracks": sorted(track), "walks": sorted((a,b) for a, links in network.walks.items()
                                                                   for b,_ in links)}
            elif path == "/api/stations":
                result = [{"id": key, "name": obj.name, "lat": obj.lat, "lon": obj.lon}
                          for key, obj in network.stations.items()]
            elif path in ("/api/journey", "/api/reachable"):
                query = parse_qs(environ.get("QUERY_STRING", ""), max_num_fields=8, strict_parsing=True)
                def param(name):
                    if name not in query or len(query[name]) != 1:
                        raise ValueError(f"expected a single {name}")
                    return query[name][0]
                origin, start = param("origin"), minutes(param("time"))
                if path == "/api/journey":
                    result = journey(network, origin, param("destination"), start)
                else:
                    budget = int(param("budget"))
                    result = reachable(network, origin, start, budget)
            else:
                status, result = "404 Not Found", {"error": "unknown path"}
        except (ValueError, csv.Error) as exc:
            status, content_type, result = "400 Bad Request", "application/json", {"error": str(exc)}
        text = json.dumps(result, ensure_ascii=False) if content_type == "application/json" else result
        data = text.encode("utf-8")
        headers = [("Content-Type", content_type + "; charset=utf-8"), ("Content-Length", str(len(data)))]
        if status.startswith("405"):
            headers.append(("Allow", "GET"))
        start_response(status, headers)
        return [data]
    return handle


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("feed")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    network = load(args.feed)
    with make_server("127.0.0.1", args.port, application(network)) as server:
        print(f"Fahrplanlabor: http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
