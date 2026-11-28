# Earlier visual trend and delayed actuator activity

The [causal push assay](ACTION_RELIEF.md) found that useful actions often slowed worsening without reducing the absolute pole offset. This experiment asks whether a local forecast can detect such an effect and whether making the signal conditional on recent actuator activity improves its usefulness. Work on internal models in motor control motivates relating action to later sensory consequences. The test implements a short extrapolation, with no fitted plant model or simulator velocity input. [Internal models for motor control](https://pubmed.ncbi.nlm.nih.gov/9949827/)

## Protocol

- At each receiving sensory site retain thirteen visual samples at 5 ms intervals. Extrapolate the signed trend between the samples from 60 ms and 40 ms before the current frame. Project that trend 40 ms forward. Compare the magnitude of this prediction with the current observed magnitude. A useful deviation can be positive even while the observed magnitude is increasing. Scale by six and clip to the existing feedback range.
- In the action-gated variant, multiply by a bounded function of recent actuator force magnitude. Use copies of internally computed force old enough to account for a nominal four-hop delay from motor site 7 to the cart port and five hops to the pole port. Both use retained samples from the forecast interval. The experiment supplies this internal delay and route. The viewed world still supplies only visual landmarks and receives only force. The action copy does not reveal a hidden intervention or whether the world actually received the push.
- At a sensory-site wake use the greater of ordinary relief and the forecast-derived cue. Reuse the existing eligibility trace, publication deadband, return path, and bounded renewal budget. All other sites retain the previous relief rule. Integrate a new sample only once simulation time reaches its timestamp. If a trend-only observation arrives without another triggering event, the next ordinary site wake can publish the cue.
- Compare original relief, forecast without the action gate, and action-gated forecast. On the earlier 52 causal assay windows, run all patches on identical visual prefixes and use the original relief arm to drive the shared source world. Each observer then forks the same physical state and applies the same recorded delivered, withheld, external and inverted forces. This avoids selecting a different set of windows for a candidate. Also evaluate closed-loop balance and all messages on six unused seeds, four contexts, and both schedulers. Use the independent reflex as a task calibration.

```powershell
python -m experiments.local_upkeep.trend_relief experiments/local_upkeep/trend_relief_results.json
python -m unittest experiments.local_upkeep.test_timing experiments.local_upkeep.test_patch experiments.organism_boundary.test_boundary experiments.streaming_body.test_body
```

## Results and decision

The [saved campaign](trend_relief_results.json) covers the same 52 causal windows, 144 new-start runs, and 24 reflex controls. All three variants reproduced the exact mechanical comparisons in the causal assay. The original relief arm reproduced the prior renewal measurements exactly.

| Arm | Helpful windows with more renewal than withholding, of 31 | External pulses with more renewal than withholding, of 31 | Live three-second passes, of 48 | Median live elapsed time |
| --- | ---: | ---: | ---: | ---: |
| Original relief | 4 | 4 | 0 | 0.565 s |
| Visual trend | 21 | 16 | 0 | 0.565 s |
| Action-gated trend | 20 | 17 | 0 | 0.565 s |

The visual forecast crossed the pole feedback threshold in all 31 helpful windows where the older sensory cue had not crossed it. In both forecast arms, 16 of the corresponding counterpushes also increased relief-eligible renewal relative to withholding. The presence of recent internally computed action was therefore insufficient to identify external effects or to exclude reinforcement during a counterpush. Both forecast arms produced eligible renewal in withheld branches as well. The external actuator can still mimic exact observable histories, so causal confidence must remain conditional on the available information.

The reflex reached three seconds in all 24 control cases. Median messages per live frame including receiver feedback rose from 20.99 to 22.83 with the visual trend and 23.33 with the action-gated trend. Those totals omit the extra sample history and the implementation cost of transporting the internal motor copy. The tested forecasts made the patch more sensitive to post-action changes while failing to improve median live balance or communication cost.

Keep the forecast variants as controls. The next focused question is whether the patch can estimate a reliable relationship between its action and subsequent strain over multiple encounters, with a matched sham or external intervention for evaluation. A single temporal coincidence has limited power to select productive pathways. An action-conditioned prediction can be considered as an intermediate engineering mechanism. Endogenous organization must still take on and maintain that capability within the substrate.
