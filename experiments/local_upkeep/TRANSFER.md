# Synthetic-to-live CartPole transfer

Clocked layout 23 passed all five new synthetic force tests and failed both live trials in the adaptation campaign. This diagnostic asks whether the relative force mismatch is due to inadequate magnitude, wrong direction, or a consistent delay. Sequential control precedent motivates observing histories produced by both the candidate and the reference. Human postural-control experiments motivate separating force magnitude from corrective timing. We borrow the experimental distinctions while keeping the reflex strictly as an observer-side comparator and takeover control. [Ross, Gordon and Bagnell](https://proceedings.mlr.press/v15/ross11a.html) · [Peterka](https://journals.physiology.org/doi/full/10.1152/JN.2002.88.3.1097)

## Protocol

Use the original clocked layout, traffic upkeep at quarter decay, and six worlds. Seeds 13 and 103 reproduce the original runs. Seeds 14 and 104–106 extend this layout's evaluation. Record visual landmarks and applied force from both native-patch and independent-reflex runs up to first exit or three seconds.

Drive fresh copies with each recorded visual stream. Assess both landmarks together and each landmark alone, holding the other at its first observed value. The isolation intervention changes the input available to the patch during replay. It does not simulate a different plant. Cross fixed gains and waived motor debit on the full streams and in independent live runs. Fixing gains also removes renewal expenditure. In all cases the patch receives only the two visual landmarks. Log both requested and applied force so a missing target can be distinguished from actuator delay.

Report direction agreement when the full-input reflex applied at least 0.5 N and classify the patch as same, opposite, or below that threshold. The early and late windows are the first and last 100 ms of each seed's shared comparison interval, which ends at the earlier native exit. Look for a positive patch delay from 0 to 50 ms in 5 ms steps using identical reference ticks at every offset. Replaying an alternate force does not feed it into the donor world. For a separate live intervention let the reflex take over after 50, 150, 250, or 350 ms. The reflex sees the visual stream in parallel. Takeover inherits the current actuator force and pending command, then computes future commands from its own visual history.

## Results and architectural decision

The [records](transfer_results.json) contain 12 native trajectories, 72 replay combinations, 18 live reserve/gain controls, and 24 live takeovers. Both overlapping native exits and all same-controller full-stream replays reproduced their original force measurements. Every takeover preserved the native force through the queued command at the switching tick.

The native patch fell in all six worlds in 0.475–1.020 s. The native reflex and all 24 takeovers reached three seconds. In the last 100 ms on the failing visual histories, the reflex on replay produced at least 0.5 N in every sample. The normal patch was below 0.5 N on all 120 of those samples. Its motor reserve hit zero by the end in all six worlds. Waiving motor debit alone still left zero terminal reserve in every case. Fixing gains preserved 0.512–0.676 terminal reserve, implicating the coupled gain and renewal dynamics in reserve loss. The control changes both gain evolution and the cost of renewing gains, so the two effects remain coupled.

| Full-view replay on failing histories | Same-direction force | Opposite-direction force | Force below 0.5 N |
| --- | ---: | ---: | ---: |
| Normal | 0 | 0 | 120 |
| Motor debit waived | 0 | 0 | 120 |
| Gains fixed | 0 | 98 | 22 |
| Both protections | 0 | 120 | 0 |

The protected patch's sustained force commands also disagreed in sign with the reference. Crediting force that arrived up to 50 ms after the reference restored zero same-direction samples in the predeclared alignment interval. All 18 live reserve/gain controls fell. Together these observations expose an action-formation issue upstream of the shared actuator and a separate reserve-collapse issue. They do not prove the reflex force is the unique viable response. On the successful reflex trajectories, the reference rarely exceeded 0.5 N in the matched late window, limiting the evidence from one-landmark isolation.

Before changing primitive dynamics again, measure local causal sensitivity to recent pivot and tip histories on these live-state windows. Vary direction of motion at matched poses and compare trajectories with ordinary and fixed gains. Track where the response sign changes between the sensory sites, recurrent activity, and motor target. This will guide whether the next candidate should change the internal routing and integration of the two visual streams or the force readout. Treat reserve as a separate dependency to retest once a directional capacity works on live histories.

```powershell
python -m experiments.local_upkeep.transfer experiments/local_upkeep/transfer_results.json
python -m unittest experiments.local_upkeep.test_timing experiments.local_upkeep.test_patch experiments.organism_boundary.test_boundary experiments.streaming_body.test_body
```
