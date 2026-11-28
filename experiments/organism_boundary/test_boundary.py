import unittest

from experiments.organism_boundary.run import (HORIZON, Comparator, World,
                                               expose, probe)
from experiments.streaming_body.run import Actuator


class BoundaryTests(unittest.TestCase):
    def test_sensory_alias_and_unforced_motion(self):
        first, second = World(10), World(10)
        first.plant.state[:] = [0., .5, 0., 0.]
        second.plant.state[:] = [0., -.5, 0., 0.]
        self.assertEqual(first.sense(), second.sense())
        first.advance(0.)
        second.advance(0.)
        self.assertGreater(first.sense().pivot_pixel, 0)
        self.assertLess(second.sense().pivot_pixel, 0)

    def test_balance_and_endpoint_capacity_can_vary_independently(self):
        for condition in ("live", "disconnected"):
            patch, _, early, result = expose(10, "reflex", condition=condition)
            self.assertEqual(early["fell"], condition == "disconnected")
            self.assertEqual(result["exposure_ticks"], HORIZON)
            self.assertTrue(probe(patch)["passed"])
            self.assertFalse(probe(patch, motor_cut=True)["passed"])

    def test_probe_does_not_intervene_on_original(self):
        patch = Comparator(10, "reflex")
        self.assertTrue(probe(patch)["passed"])
        self.assertIsNone(patch.control.observer.previous)
        self.assertEqual(patch.motor.force, 0.)
        self.assertEqual(patch.releases, 0)

    def test_force_onset_release_and_reversal(self):
        motor = Actuator()
        waveform = [motor.advance(target) for target in (4., 4., 0., 0., -4., -4., -4.)]
        self.assertEqual(waveform, [0., 1., 2., 1., 0., -1., -2.])
