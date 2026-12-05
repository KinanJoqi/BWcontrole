import json
import unittest

from fahrplan.feed import load
from fahrplan.web import application


class WebTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = staticmethod(application(load("examples/fahrplan")))

    def call(self, path, query="", method="GET"):
        result = []
        data = self.app(dict(PATH_INFO=path, QUERY_STRING=query, REQUEST_METHOD=method),
                        lambda status, headers: result.append(status))
        return result[0], b"".join(data).decode()

    def test_journey_and_reachability(self):
        status, data = self.call("/api/journey", "origin=HA&destination=UN&time=08:00")
        self.assertEqual(status, "200 OK")
        self.assertEqual(json.loads(data)["arrival"], "08:15")
        self.assertEqual(self.call("/api/reachable", "origin=HA&time=08:00&budget=15")[0], "200 OK")

    def test_input_and_methods(self):
        for query in ("", "origin=HA&origin=MA&time=08:00", "origin=HA&destination=X&time=08:00"):
            self.assertTrue(self.call("/api/journey", query)[0].startswith("400"))
        self.assertTrue(self.call("/", method="POST")[0].startswith("405"))
        self.assertTrue(self.call("/missing")[0].startswith("404"))

    def test_assets_and_station_list(self):
        for asset in ("/", "/app.js", "/app.css"):
            self.assertEqual(self.call(asset)[0], "200 OK")
        self.assertEqual(len(json.loads(self.call("/api/stations")[1])), 12)
        self.assertIn(["HA", "MA", "S5"], json.loads(self.call("/api/network")[1])["tracks"])
