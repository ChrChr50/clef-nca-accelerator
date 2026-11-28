# Motion information across visual contexts

The retention diagnostic implicated fast state as a group. This experiment asks whether the patch preserves motion information across earlier visual histories and whether its existing actuation path uses that information.

Maass, Natschläger and Markram distinguish the ability of a recurrent substrate to separate input histories from the ability of a readout to use the resulting state. We therefore score an external decoder and the patch's own force independently. Baccus and Meister observed distinct fast and slow responses to contrast changes in retinal circuitry. This motivates controlling prior visual context while matching recent motion, without borrowing retinal timing constants. Beer perturbed a persistent organization and used its responses to characterize its domain of viable interactions. The interventions here use that logic at the level of an attempted sensing-to-action capacity. [Liquid state machines](https://doi.org/10.1162/089976602760407955) · [Retinal adaptation](https://pubmed.ncbi.nlm.nih.gov/12467594/) · [Perturbing a persistent organization](https://pubmed.ncbi.nlm.nih.gov/24494612/)

## Protocol

- Five 125 ms visual lead-ins contain either rest or a signed pivot and pole-tip excursion. All return to the same pose. Each is crossed with four recent pole-tip histories, approaching that pose at two speeds from either direction. The patch sees timestamped landmarks alone. Force and neural activity are scored 10 ms after the common terminal pose first arrives.
- The patch retains the frozen gains and waived motor debit used in the prior diagnostic. At the start of the shared suffix, matched copies preserve fast state, clear recurrent activity, clear held and pending neighbor messages, or reset the motor queue and applied force. Clearing messages also clears publication caches while preserving local timers. The interventions act only once. Normal primitive dynamics resume immediately.
- The original reflex comparator calibrates the force criterion on all five contexts. The score requires correct directions and at least 0.1 N of signed force and fast–slow separation. A ridge classifier trained on the other four lead-ins scores the held-out lead-in, separately per layout, schedule, and intervention. It uses the endpoint activity vector and has no connection to the running patch. The balanced guessing references are 25% for the four-way label and 50% each for direction and magnitude.

## Results and architectural decision

The [records](context_results.json) contain 1,120 synthetic replays across seven layouts, two schedules, four intervention arms, five lead-ins, and four motion histories. The reflex passed all five contexts with a minimum margin of 1.363 N. The intact patch passed 3/70 layout–schedule–context combinations. All three passes followed the neutral lead-in. No layout passed across contexts.

| Intact patch | Force criterion | Decode direction | Decode magnitude | Decode all four histories |
| --- | ---: | ---: | ---: | ---: |
| Arrival and clock pooled | 3/70 | 252/280 | 150/280 | 146/280 |
| Layouts 16–19 only | 1/40 | 150/160 | 88/160 | 86/160 |

The observed activity carried direction reliably on this stimulus panel. The magnitude classifier scored only modestly above its balanced guessing reference. These repeated synthetic trials are descriptive and do not establish generalization to natural CartPole histories. A recurrent-activity reset moved a force margin by up to 2.023 N and improved arrival-driven outcomes from 2/35 to 4/35 passing contexts. Clearing transport changed some margins but left total passing counts unchanged. Motor reset left measured endpoint force margins and decoding scores unchanged on this panel. These interventions locate some context sensitivity upstream of the motor after this suffix duration. They do not exhaust motor effects at earlier times or identify which recurrent interaction produces the effect.

Do not resume upkeep tuning or substitute the evaluation decoder for the patch's actuation path. The next proposed experiment compares a generic fast/slow local adaptive response with the current recurrent primitive under the same wiring, ports, and control horizon. Test whether it preserves speed information under held-out lead-ins, yields context-robust forces, and improves a live loop before measuring reciprocal maintenance. The literature motivates a timescale distinction. A silicon implementation and evidence that its sensing and actuation roles are maintained endogenously remain open.

```powershell
python -m experiments.local_upkeep.context experiments/local_upkeep/context_results.json
python -m unittest experiments.local_upkeep.test_timing experiments.local_upkeep.test_patch experiments.organism_boundary.test_boundary experiments.streaming_body.test_body
```
