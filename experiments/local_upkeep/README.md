# CartPole local upkeep experiment

A 4 × 4 software patch uses the existing two-stream world. Forty-eight possible directed links join orthogonal neighbors. A tick advances signals one hop. Two corner sites receive scaled visual landmarks, and a boundary site drives the inherited delayed, slew-limited motor. Eight seeded layouts assign signs, initial gains and four different activity decay constants. Layout and pole seeds vary independently. Each site has a finite stock with a constant background supply. Maintaining outgoing links, carrying traffic and driving the motor cost stock. Gains decay. Incoming traffic permits a site to spend stock on renewing its outgoing gains, sharing its budget across neighbors according to their activity. The renewal law, local supply, ports, landmark encoding and actuator remain designer provisions. The fabric has continuous effective gains and a fixed set of possible links.

The live patch has no angle, velocity, uprightness score, preferred action, repair label or host policy. All arms run 600 logical ticks at 5 ms, including after the first balance failure. Plant seeds are 10, 11, 100 and 101. The live, disconnected and visually blind arms share the same patch laws. In the blind arm a neutral frame produces silence from the zero initial activity. In the disconnected arm the world receives zero force. In a separate diagnostic an external reflex controls the plant while the patch senses that world and pays for its own motor commands. Frozen gains and disabled renewal are two further comparisons. Frozen gains remove both decay and renewal spending. The disabled-renewal arm retains decay. The simulated stock is dimensionless.

The endpoint test reuses the prior four-history probe on cloned patches. Its strict score requires pushes in both correct directions and both fast/slow distinctions. We also require at least 0.1 N for each sign and each fast/slow separation to call the response measurable. This is an experimental resolution choice. The saved raw forces allow rescoring. The 300 ms neutral lead-in continues to advance local state. This measures capacity after settling. Structural changes during probing are possible. The same probe on fresh copies checks for inherited capacity before exposure.

| Exposure | Poles upright at 3 s | Measurable graded response | Median final local stock averaged over sites |
| --- | ---: | ---: | ---: |
| Live candidate | 0/32 | 0/32 | 0.068 |
| Disconnected motor | 0/32 | 0/32 | 0.068 |
| Blind | 0/32 | 0/32 | 1.000 |
| Reflex controls the world | 32/32 | 0/32 | 0.107 |
| Frozen gains | 0/32 | 0/32 | 0.343 |
| Renewal cut | 0/32 | 0/32 | 0.984 |

Each row covers eight layouts and four paired plant seeds. These repeat each plant seed across layouts and the reflex sees four distinct initial conditions. One fresh layout passed before exposure. All four of its live runs lost that capacity. Blind patches retained a full stock while the pole fell. Eight blind trials met the sign/order test only, with a best margin below 0.00003 N. The distinction matters for physical control. Resource availability depends on activity, but neither a full stock nor seeing a balanced pole ensured a functioning patch. Live runs had a median of 28,652 nonzero link transmissions and 28,800 gain changes out of 28,800 possible edge-ticks. This candidate incurred nearly dense local work. Values are software counters and do not establish FPGA power or timing.

On the one initially capable layout, observer-side interventions restored fresh gains, fresh reserves, both, or fresh fast activity and motor state on separate endpoint copies. None of those four interventions restored the 0.1 N margin on any seed. Restoring all groups together reproduced the fresh margin of 0.1157 N in all four cases. The untested combinations of fast state with either reserves or gains could also suffice. These post-hoc diagnostics suggest testing interactions and saturation before adding hardware. They establish no autonomous repair.

Reproduce from the repo root with the following commands.

```powershell
python -m unittest experiments.local_upkeep.test_patch experiments.organism_boundary.test_boundary experiments.streaming_body.test_body
python -m experiments.local_upkeep.run experiments/local_upkeep/results.json
```

The tests cover causal one-hop timing, valid neighbors, bounded force timing in the shared reference, and a matched renewal cut that preserves immediate signals and accounts for the local stock spent. See [trial results](results.json) for exposure metrics, fresh scores and endpoint responses. The patch supplies a first substrate for the DE1-SoC goal. Evidence of internally maintained sensorimotor roles, physical resource savings, reciprocal maintenance and internal rehearsal remains open.
