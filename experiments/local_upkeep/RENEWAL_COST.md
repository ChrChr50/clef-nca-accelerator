# Gain evolution and the reserve cost of renewal

The [joint action experiment](JOINT_RETENTION.md) recovered three-second balance on seed 131 by fixing gains while retaining the motor debit. Fixing gains also removed renewal charges. This experiment crosses the two interventions. The distinction follows the organizational question of whether a process keeps a constraint functional and what resources it consumes in doing so. It supplies a test for a maintenance dependency, while leaving the production of the maintenance process itself open. [Closure of constraints](https://montevil.org/publications/articles/2015-mm-organisation-closure-constraints/) · [Experimental separation of circuit contributions](https://pubmed.ncbi.nlm.nih.gov/20610748/)

## Protocol

Keep the same two recurrent histories, signed linear combiner, sensor boundary, actuator, base supply, and motor debit. Cross whether the active gains evolve and whether the site pays renewal charges:

| Arm | Effective gain update | Renewal charge |
| --- | --- | --- |
| Evolve and pay | Ordinary | Ordinary |
| Evolve and waive | Ordinary update, limited by currently available reserve | Waived |
| Freeze and pay | Hold effective gain. Evolve an observer-only shadow gain with the ordinary law. | Pay the actual increase of shadow gain over its decayed value. |
| Freeze and waive | Hold effective gain | Disabled |

Each site derives its renewal request from the same local signals. In the shadow arm the shadow gains are used only to calculate recurrence of renewal charges and have no signal fanout. Link occupancy and traffic costs use the effective gains in every arm. Waiving charges changes future available reserve and can therefore change the gain trajectory. The comparison concerns the resulting feedback mechanisms. It does not hold entire conductance trajectories or charge histories artificially equal.

Run the four standard-start seeds from the joint-action diagnostic under both the clock and local-arrival schedules. Replay visual histories from the ordinary and frozen no-renewal live arms into all four controllers. Compare cumulative motor-site renewal debit, effective gain change, each path's force contribution, and reserve on the same observed frames. Compare only native runs when reporting balance.

## Results

The [records](renewal_cost_results.json) contain 32 live runs and 64 matched-input replays. The original and fixed-gain clocked controls reproduced all saved force, reserve, and exit traces. All freeze arms held effective gains exactly, all waived arms recorded zero renewal expenditure, and same-controller replays matched their live readouts.

| Seed 131 configuration | Clocked balance | Arrival-driven balance |
| --- | ---: | ---: |
| Evolve and pay | 0.965 s | 0.985 s |
| Evolve and waive | 0.905 s | 0.920 s |
| Freeze and pay | 1.895 s | 1.655 s |
| Freeze and waive | Reached 3 s | Reached 3 s |

On the normal clocked visual stream at the original failure, the pole pathway's contribution was effectively zero in the ordinary arm. Waiving renewal charges left 0.600 reserve and produced a +0.147 N pole contribution, opposite in sign to the −0.466 N frozen, uncharged control on the same frames. Freezing gains while still charging left only 0.136 reserve and produced −0.091 N. The arrival-driven comparison showed the same direction of effect. On the full successful visual stream, even the evolving uncharged arm eventually emptied both motor-site reserves. Its occupancy, traffic, and motor expenses were still active. Neither change alone reproduced the three-second run. None of the other three seeds reached the horizon in any arm.

The useful joint response requires conditions on both conductance and reserve. A candidate for the next bounded experiment is a local renewal rule that limits both total outgoing gain and the fraction of available reserve that can be spent on renewal. Test each limit by itself and jointly against the observer controls. Measure whether the new law sustains the two force contributions on the same input and survives in a live loop with all costs active before asking whether the sustaining capacity itself is reciprocally maintained.

```powershell
python -m experiments.local_upkeep.renewal_cost experiments/local_upkeep/renewal_cost_results.json
python -m unittest experiments.local_upkeep.test_timing experiments.local_upkeep.test_patch experiments.organism_boundary.test_boundary experiments.streaming_body.test_body
```
