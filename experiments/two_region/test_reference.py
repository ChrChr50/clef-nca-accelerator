import math
import unittest

from reference import measure, run


class TwoRegionTests(unittest.TestCase):
    def test_quiet_and_reawaken(self):
        grants, states = run([(0, 0), (1, 0), (0, 0)])
        self.assertEqual(grants[:2], [(), (0,)])
        self.assertGreater(states[1][0], 0)
        self.assertEqual(states[1][1], 0)

    def test_message_delayed_one_tick(self):
        _, states = run([(1, 0), (0, 0)], [(0, 1), (1,)])
        first = 0.5 * math.tanh(1)
        self.assertEqual(states[0], (first, 0))
        self.assertAlmostEqual(states[1][1], 0.5 * math.tanh(0.25 * first))

    def test_equal_service_budget(self):
        metrics = measure([(0, 0), (0.1, -0.5), (0.4, 0.2)] * 10, 11)
        self.assertEqual(len({v["updates"] for v in metrics.values()}), 1)
        self.assertEqual(metrics["local"]["grants"], metrics["shuffled"]["grants"])
