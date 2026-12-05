import unittest

from fahrplan.feed import load, minutes
from fahrplan.planner import geojson, journey, reachable


class PlannerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.net = load("examples/fahrplan")

    def test_same_vehicle_needs_no_transfer(self):
        route = journey(self.net, "HA", "UN", minutes("08:00"))
        self.assertEqual(route["arrival"], "08:15")
        self.assertEqual(route["legs"][0]["stops"], ["HA", "MA", "KA", "UN"])

    def test_later_departure_can_overtake_local(self):
        route = journey(self.net, "HA", "UN", minutes("08:01"))
        self.assertEqual(route["arrival"], "08:19")
        self.assertEqual(route["legs"][0]["trip"], "x0810")

    def test_night_and_empty_route(self):
        self.assertEqual(journey(self.net, "WE", "UN", minutes("23:57"))["arrival"], "24:19")
        self.assertEqual(journey(self.net, "HA", "HA", 0)["legs"], [])
        self.assertIsNone(journey(self.net, "IN", "HA", minutes("35:00")))

    def test_reachability_and_geojson(self):
        for row in reachable(self.net, "HA", minutes("08:00"), 20):
            route = journey(self.net, "HA", row["station"], minutes("08:00"))
            self.assertEqual(row["arrival"], route["arrival"])
            self.assertLessEqual(row["elapsed_min"], 20)
        trip = journey(self.net, "HA", "UN", minutes("08:00"))
        self.assertEqual(geojson(self.net, trip)["features"][0]["geometry"]["coordinates"][0], [8.7, 48.89])

    def test_walk_and_transfer(self):
        route = journey(self.net, "DE", "UN", minutes("23:45"))
        self.assertEqual([x["kind"] for x in route["legs"]], ["walk", "ride"])
        self.assertIsNone(journey(self.net, "DE", "UN", minutes("23:48")))

    def test_clock_limits(self):
        for raw in ("1:05", "48:00", "12:60"):
            with self.assertRaises(ValueError):
                minutes(raw)
