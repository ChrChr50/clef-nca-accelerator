import unittest

import numpy as np

from reference.original_nca.cartpole import CartPole
from sw.cartpole.continuous import simulate
from sw.cartpole.deployment import ControllerDecision


def right(_):
    return ControllerDecision(1, (0., 1.))


class MailboxTests(unittest.TestCase):
    def run_case(self, policy, delay, limit=8):
        return simulate(CartPole(np.zeros(4)), right, policy, delay, limit, capacity=2)

    def test_zero_delay_matches_direct_plant(self):
        plant = CartPole(np.zeros(4))
        for row in self.run_case("latest", 0):
            np.testing.assert_array_equal(row["observation"], plant.state.astype(np.float32))
            self.assertEqual(row["applied_seq"], row["tick"])
            plant.step(1)

    def test_latest_replaces_pending_only(self):
        trace = self.run_case("latest", 3)
        self.assertEqual([r["action"] for r in trace[:4]], [0, 0, 0, 1])
        self.assertEqual(trace[3]["published_seq"], 0)
        self.assertEqual(trace[3]["consumed_seq"], 3)
        self.assertEqual(trace[3]["overwritten_seq"], 2)
        self.assertEqual(trace[6]["published_seq"], 3)

    def test_fifo_full_rejects_arrival_before_dispatch(self):
        trace = self.run_case("fifo", 3)
        self.assertEqual(trace[3]["rejected_seq"], 3)
        self.assertEqual(trace[3]["consumed_seq"], 1)
        self.assertEqual(trace[6]["published_seq"], 1)

    def test_terminal_stops_with_request_in_flight(self):
        trace = self.run_case("latest", 100, 100)
        self.assertTrue(trace[-1]["terminal"])
        self.assertTrue(all(r["applied_seq"] is None for r in trace))
