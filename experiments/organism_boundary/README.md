# CartPole world and organism boundary

## Runtime contract

| Direction | Signal | Owner |
| --- | --- | --- |
| World to patch | An acquisition timestamp in seconds and two integer landmarks from the idealized 2D view, at 1,000 pixels/m | The world renders observations. The patch interprets them and retains any useful history. |
| Patch to world | Signed applied horizontal force in newtons, bounded to ±10 N | The patch generates and shapes the force. The world integrates it. |

At each 5 ms logical tick the world samples its pose, the patch advances from that sample, and the world integrates the applied force for that interval. The reference patch has one tick of actuator lag and a 200 N/s slew limit. Force can reverse or reach zero. Zero leaves the plant evolving under its own dynamics. The comparator's proprioceptive force sample comes from its own motor state, quantized to 0.1 N. Neither hidden velocity nor a score or terminal flag is passed into the patch. The test harness can read hidden plant state for scoring. The 5 ms tick is a simulated timing contract.

### Supplied capacities in this milestone

The world still supplies idealized landmark rendering, including camera geometry and association of each landmark with the cart or pole. Raw exposure and acquisition by a receptor organization are future work. The reference patch is supplied with engineered temporal filtering, a feedback law or a frozen recurrent grid, a fixed force decoder, an actuator delay queue and slew law. The monitor defines the balance envelope and deadline outside the candidate. These are disclosed comparator provisions. A candidate patch must demonstrate its own means of interpreting stimulation and producing and maintaining a physical force path.

## Assay and controls

Every exposure lasts 600 ticks, even after the first exit from the balance envelope. Past that exit, the same CartPole equations continue without an automatic reset or a physical end stop. Exit records behavior. It does not gate the controller. At the endpoint, four independent copies see idealized approach histories with a common final observation. The probe passes when forces from the two left approaches are leftward, forces from the right approaches are rightward, and faster approaches produce larger forces on each side. The probe includes 300 ms of neutral observations before the approach. It can measure reusable response after settling. Its sensitivity to short-lived capacities and the chosen force inequalities is limited.

- **Live** permits reciprocal coupling. **Disconnected** suppresses force at the plant while leaving the patch and its internal force feedback running. **Yoked** additionally substitutes the live sister run's recorded vision. Both interventions are external diagnostic configurations.
- **Blind** holds the visual signal at a neutral pose during exposure. **Quiet** inhibits the entire patch exchange during exposure. Each receives normal probe input afterward.
- **Motor cut** is an artificial cut of the measured output during endpoint probing, on copies of balanced and failed exposures. It calibrates an impaired outcome without altering the preceding pole trajectory. The intact and cut probes are instrument calibration. They establish neither a mechanism linking balance to organization survival nor reciprocal maintenance.
- The engineering comparison uses six familiar seeds. Reflex and eight-epoch NCA run live on both the old and new interfaces. Other exposure arms use the reflex. This keeps the effect of the assay distinct from candidate resource laws and runtime repair.

Run from the repository root with the frozen model2 export available.

```powershell
python -m unittest experiments.streaming_body.test_body experiments.organism_boundary.test_boundary
python -m experiments.organism_boundary.run MODEL2_DIRECTORY experiments/organism_boundary/results.json
```

The result includes the checkpoint digest, first balance exits, work counts, applied impulse and endpoint forces. Baseline summaries are measured up to the first exit or the common horizon. End-of-exposure totals always cover the common horizon. Impulse is measured in N·s. The output carries per-trial results for all arms, including all failures.

## Results

All 12 live baseline summaries match the saved streaming experiment exactly through first exit or cutoff, including grid epochs, release counts and absolute impulse. Reflex reached the horizon on six seeds. Eight-epoch NCA reached it on five. The live NCA issued 1,600 grid epochs per simulated second, matching its prior workload. The reference model and test inputs have not been timed on a board.

| Controller and exposure | Upright through three seconds | Graded motion probe passed |
| --- | ---: | ---: |
| Reflex, live | 6/6 | 6/6 |
| Reflex, disconnected | 0/6 | 6/6 |
| Reflex, yoked | 0/6 | 6/6 |
| Reflex, blind | 0/6 | 6/6 |
| Reflex, quiet | 0/6 | 6/6 |
| Eight-epoch NCA, live | 5/6 | 1/6 |
| Reflex, live with endpoint motor cut | 6/6 | 0/6 |
| Reflex, disconnected with endpoint motor cut | 0/6 | 0/6 |

The calibration exercises all four combinations of exposure and probe outcomes. The engineered reflex retains its ability to track motion even when it spent the exposure quiet or with a fallen pole. The NCA demonstrates why survival alone is insufficient evidence of the specified graded response. Its result applies to these scripted histories and one force sample per history. It leaves open other demonstrations of history-sensitive control. See [per-trial data](results.json).

- **Embodied action** now has a calibrated visual-history and graded-force probe, with tests for coast, onset, release and reversal. Adaptation and rehearsal remain research questions.
- **Functional closure** now has a capacity assay independent of exposure survival. Mechanisms for upkeep, recruitment and renewal remain to be implemented. A simulated motor cut exercises the assay, with no evidence of recovery claimed.
- **Architecture** now has an executable two-stream contract and exact software baseline parity. Future patches can share the observer-side tests. Physical acquisition timing, FPGA layout and bridge timing remain unmeasured.
- **Product value** now has an edge-control test of behavior alongside work counts. Hardware energy and the warehouse-scale hypothesis of solving problems by generating and exploring alternatives require further experiments.
