# Reciprocal mesh v0: cue-guided reaching

Run python experiments/reciprocal_mesh/assay.py experiments/reciprocal_mesh/results.json
and python -m unittest discover -s experiments/reciprocal_mesh.

Nine identical cells share a 3×3 four-neighbor substrate with initially
different positive directed gains. The designer fixes sensor and motor ports,
the topology of possible links, the neural update and the local maintenance
law. Cells have no functional-role labels. Sensation is signed target error;
movement changes the next error. The target lies one unit away. Each probe
allows nine visible ticks then eleven blind ticks. The external score is final
position times target sign, averaged over opposite targets on separate copies.
Constant drift cancels. This measures cumulative reach including the visible
period; it cannot independently certify a memory capacity during occlusion.

Repeated opposite reaches condition the system. External paired ablation ranks
adjacent internal pairs by loss of assay score. Cuts remove one neighbor's
contribution to maintenance while leaving signal delivery intact. Lesions
permanently disable two cells; a frozen sister run tests existing routes.
When the intact assay is already at floor, selecting the minimum just ranks
noise or ties: the selected pair has no established functional identity.
The maintenance law itself is externally supplied and never regenerated.

In eight seeded initializations, fresh frozen meshes averaged 0.541 signed
reach. After conditioning every directed gain saturated at 0.65 and both cues
drove rightward movement of approximately 0.889. The balanced pre-lesion score
was 0.00000236. No directional cut changed the intact reach score. Adaptive
and frozen lesioned scores agreed within 0.000001. There is no positive
repair, reciprocal functional maintenance, or repair-of-repair result here.
