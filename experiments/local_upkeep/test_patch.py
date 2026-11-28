import unittest
from copy import deepcopy

import numpy as np

from experiments.organism_boundary.run import Sensation
from experiments.local_upkeep.run import Patch


class PatchTests(unittest.TestCase):
    def test_one_hop_per_tick(self):
        patch = Patch(0)
        patch.exchange(Sensation(0., 100, 0))
        self.assertEqual(np.flatnonzero(patch.activity).tolist(), [0])
        patch.exchange(Sensation(.005, 0, 0))
        self.assertEqual(np.flatnonzero(patch.activity).tolist(), [0, 1, 4])
        self.assertEqual(patch.link.sum(), 48)

    def test_cut_targets_renewal_and_charges_local_stock(self):
        patch = Patch(4)
        patch.activity[:] = .2
        cut = deepcopy(patch)
        cut.upkeep = "cut"
        sample = Sensation(0., 0, 0)
        self.assertEqual(patch.exchange(sample), cut.exchange(sample))
        np.testing.assert_array_equal(patch.activity, cut.activity)
        extra_gain = (patch.gain-cut.gain).sum(axis=1)
        self.assertTrue(np.all(extra_gain > 0))
        np.testing.assert_allclose(cut.reserve-patch.reserve, extra_gain)
        self.assertTrue(np.all(patch.gain[~patch.link] == 0))

    def test_silence_and_fixed_connections(self):
        patch = Patch(0, "frozen")
        original = patch.gain.copy()
        for tick in range(25):
            self.assertEqual(patch.exchange(Sensation(tick*.005, 0, 0)), 0.)
        np.testing.assert_array_equal(patch.gain, original)
        self.assertEqual(patch.writes, 0)
