# Renewal in ordinary action and after a change in the task

Clef's target is an organization whose self-maintenance is part of how it solves a physical problem. Continual renewal could change which transformations are available as the world changes. Surviving a severed link is one perturbation test. Adjusting to a new mechanical relationship with all links intact tests a different requirement. Shadmehr and Mussa-Ivaldi used changed forces to investigate adaptation of human action. Closure of constraints supplies the further criterion that the capacities enabling adaptation must themselves be maintained by other processes in the organization. [Adaptive motor dynamics](https://pubmed.ncbi.nlm.nih.gov/8182467/) · [Closure of constraints](https://montevil.org/publications/articles/2015-mm-organisation-closure-constraints/)

## Protocol

Use the gain-limited success from the [previous milestone](RENEWAL_LIMITS.md), standard start seed 138, under each schedule. Fork the whole world and controller at 750 ms and 1.5 s, preserving the pending force command, queues, and recurrent histories. Cross four conditions with three renewal interventions:

- **World and substrate conditions.** Continue as-is, increase cart mass by 50%, decrease cart mass to 67% of baseline, or permanently cut the directed pole-path link from site 6 to motor site 7. Changing mass alters how the world responds to a push. The same labels, landmarks, and command format apply throughout. The class computes total mass from its constituent masses every physics step. A link cut permits earlier packets to finish crossing and clears the remote held value after one hop. It leaves the reverse link and other outgoing routes available.
- **Local renewal interventions.** Leave ordinary local renewal active, stop renewal while allowing decay, or hold the three incoming senders' gains at their fork values. These controls apply to the three senders into the pole-path motor site. The other sites continue to update and pay normal costs. The interventions were supplied by the observer. A hold preserves current local signal paths while removing their further adaptation.

Record exit time, both force contributions, local outgoing gains, and every held input to the pole-path motor site. Use the earlier joint-retention tolerance band relative to the intact sham trajectory for departures and re-entry. Balance under a changed mass is the primary behavioral result. A branch can balance without following the original trajectory, so lack of re-entry alone is not failure.

## Results

The [records](task_adaptation_results.json) contain two baseline runs and 48 live branches. Both baseline runs reached three seconds. Every intact sham exactly reproduced the source suffix. Local hold branches preserved the scoped gains, and the severed edge contributed zero after its one-hop clearing delay.

| Intact patch, changed task | Mass changes at 0.75 s reaching 3 s | Mass changes at 1.5 s reaching 3 s | Link cuts reaching 3 s |
| --- | ---: | ---: | ---: |
| Normal renewal | 3/4 | 0/4 | 0/4 |
| Local renewal cut | 2/4 | 0/4 | 0/4 |
| Local gains held | 3/4 | 0/4 | 0/4 |

The early lighter-cart case under local arrivals passed with ordinary renewal and with the scoped gains held. Cutting renewal alone shortened it to 2.605 s while those gains decayed. The early heavier-cart case under arrivals failed in all three arms. Ordinary renewal extended it to 2.250 s versus 2.155 s with the scoped gains held. No condition demonstrated that changes in the scoped gains were necessary to solve the altered task. Ordinary renewal changed local gain distributions relative to the intact sham, but those changes alone do not show that it found a new functional organization. All four local link cuts fell and none re-entered the sham tolerance band in the scored interval.

The next design comparison needs a local rule responsive to what a downstream process needs, with a test that can change that need while leaving the hardware pathways intact. The current renewal follows aggregate incoming activity. Its ability to keep a useful organization viable does not yet show that it can reorganize to solve a changed sensory-motor relationship. A candidate should earn credit by sustaining action under at least two different mechanical conditions, losing that capability when reorganization is selectively held, and showing a reproducible change in causal contributions across paths. A separate maintenance intervention should then establish what keeps the capacity for reorganization available.

```powershell
python -m experiments.local_upkeep.task_adaptation experiments/local_upkeep/task_adaptation_results.json
python -m unittest experiments.local_upkeep.test_timing experiments.local_upkeep.test_patch experiments.organism_boundary.test_boundary experiments.streaming_body.test_body
```
