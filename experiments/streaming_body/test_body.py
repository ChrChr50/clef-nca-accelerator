import unittest
import numpy as np

from experiments.streaming_body.run import CartPole, Frame, Observer, observe


class BodyTests(unittest.TestCase):
    def test_hidden_rates_indistinguishable_in_single_frame(self):
        a = CartPole(np.array([.12, 3., .08, -2.]))
        b = CartPole(np.array([.12, -4., .08, 2.]))
        self.assertEqual(observe(a, 4, 1.3), observe(b, 4, 1.3))

    def test_history_distinguishes_approach_at_same_angle(self):
        estimates = []
        for previous in (-5, 5):
            observer = Observer()
            observer.update(Frame(0., 0, previous, 0.))
            estimates.append(observer.update(Frame(.005, 0, 0, 0.))[3])
        self.assertGreater(estimates[0], 0)
        self.assertLess(estimates[1], 0)

    def test_released_cart_coasts(self):
        plant = CartPole(np.array([0., .5, 0., 0.]), force_mag=0.)
        plant.step(1)
        self.assertAlmostEqual(plant.state[0], .5 * plant.tau)
        self.assertAlmostEqual(plant.state[1], .5)
