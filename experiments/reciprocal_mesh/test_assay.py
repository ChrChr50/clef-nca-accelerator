import unittest
import numpy as np
from copy import deepcopy
from assay import Mesh, reach


class MeshTests(unittest.TestCase):
    def test_sign_symmetric_initial_probe(self):
        mesh = Mesh(1)
        self.assertAlmostEqual(reach(deepcopy(mesh), -1, True), reach(mesh, 1, True))

    def test_block_affects_maintenance_before_signalling(self):
        mesh = Mesh(2)
        mesh.x[:] = .35
        cut = deepcopy(mesh)
        cut.block[0, 1] = True
        mesh.step(0)
        cut.step(0)
        np.testing.assert_array_equal(mesh.x, cut.x)
        self.assertLess(cut.w[1].sum(), mesh.w[1].sum())

    def test_lesion_persists(self):
        mesh = Mesh(3)
        mesh.lesion([1, 2])
        reach(mesh, 1)
        self.assertFalse(mesh.w[[1, 2], :].any() or mesh.w[:, [1, 2]].any())
