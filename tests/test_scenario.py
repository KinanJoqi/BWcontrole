import unittest

from fahrplan.feed import load, minutes
from fahrplan.planner import journey
from fahrplan.scenario import apply, impact


class ScenarioTests(unittest.TestCase):
    def setUp(self):
        self.net = load("examples/fahrplan")

    def test_connections_after_cancellation_or_delay(self):
        changed = apply(self.net, {"cancel":["loc0"], "delay_minutes":{"x0810":6}})
        result = impact(self.net, changed, "HA", minutes("08:00"), 30)
        campus = next(r for r in result["stations"] if r["station"] == "UN")
        self.assertEqual((campus["before"],campus["after"],campus["delta_min"]), ("08:15","08:25",10))
        self.assertEqual(journey(self.net,"HA","UN",480)["arrival"], "08:15")

    def test_budget_lost_and_no_change(self):
        changed = apply(self.net, {"cancel":["loc0"],"delay_minutes":{}})
        result = impact(self.net, changed, "HA", 480, 15)
        self.assertGreater(result["counts"]["lost"], 0)
        self.assertEqual(impact(self.net,self.net,"HA",480,15)["counts"]["lost"], 0)

    def test_invalid_scenarios(self):
        for config in ({"cancel":["missing"],"delay_minutes":{}}, {"cancel":["loc0"],"delay_minutes":{"loc0":2}},
                       {"cancel":[],"delay_minutes":{"loc0":True}}, {"cancel":[],"delay_minutes":{"night":2000}}):
            with self.assertRaises(ValueError):
                apply(self.net, config)
