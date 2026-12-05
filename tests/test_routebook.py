import io
import json
import unittest
from pathlib import Path

from fahrplan.feed import load
from fahrplan.routebook import distance, inspect_csv
from fahrplan.web import application


class StudioTests(unittest.TestCase):
    def test_duplicates_and_nearby_names(self):
        report = inspect_csv(Path("examples/fahrplan/studio.csv").read_text())
        self.assertEqual(len(report["routes"]),4)
        self.assertEqual(report["repeated_ids_within_state"],[dict(id="S5",state="BW",rows=2)])
        mark = [x for x in report["transfer_candidates"] if x["station"] == "Marktplatz"]
        self.assertEqual(len(mark),1)
        self.assertLess(mark[0]["meters"], 50)

    def test_antimeridian_and_same_point(self):
        self.assertLess(distance((179.9,0),(-179.9,0)),25)
        self.assertEqual(distance((9,48),(9,48)),0)

    def test_endpoint_and_size_limit(self):
        app = application(load("examples/fahrplan"))
        for raw, size, expected in [(b"bad",3,"400"), (b"",2000001,"413")]:
            status = []
            payload = app(dict(PATH_INFO="/api/route-audit",REQUEST_METHOD="POST",CONTENT_LENGTH=str(size),
                               **{"wsgi.input":io.BytesIO(raw)}),lambda s,h: status.append(s))
            self.assertTrue(status[0].startswith(expected))
            self.assertIn("error",json.loads(b"".join(payload)))
