# Learned local action response and upright duration

The [trend experiment](TREND_RELIEF.md) detected more useful pushes and more external or opposing pushes. This experiment asks whether the sensory site can use repeated observations to estimate a signed relationship between its recent action and departures from the visual trend. Internal-model work motivates estimating the consequence of an action. The tested mechanism is a single local coefficient with no learned plant model, supervised target, world velocity, or observer label in the operating patch. [Sensorimotor internal model precedent](https://pubmed.ncbi.nlm.nih.gov/7569931/)

## Protocol

Compare original local relief, the previous delayed-action gate, and a learned action-effect estimate. All use the same gain cap, sensor pressure, paid renewal, and ordinary motor debit. The latter two use the same visual-history length and internal action delays. The learned arm records the mean signed motor action in the delayed window and the residual from its extrapolated signed visual position. It discounts the means, covariance, and variance over 200 ms and estimates one bounded slope with regularization. Only prior encounters contribute to the slope used on the current frame. Relief credit is bounded by both the predicted improvement relative to the trend and the improvement observed. The learned component remains silent with negligible action variance. Correlation of action and feedback under closed-loop conditions does not guarantee a causal slope.

Use the same source histories, starting states, and applied force variants from the matched push assay. Preserve those mechanical comparisons while warming each internal estimator on the same visual prefix. Score the relief-eligible renewal with delivered, withheld, reversed, and external forces. Then compare the operating arms on six unused seeds and four start types under clock and arrivals. The independent reflex provides live task calibration.

The primary performance endpoint remains **time until the first exit from the live balance envelope**. That envelope is ±12° of pole angle and ±2.4 m of cart travel. Record which limit was reached. Also count (within the first three seconds or until exit) total time within ±3° of upright and the longest uninterrupted interval in that band. Keep the original three-second pass criterion. Continue survivors up to ten seconds as a separate ceiling. Even a ten-second survivor remains duration-censored. Compare messages and site updates over the original scoring window, and account separately for the additional estimator state and internal action path.

```powershell
python -m experiments.local_upkeep.learned_relief experiments/local_upkeep/learned_relief_results.json
python -m unittest experiments.local_upkeep.test_timing experiments.local_upkeep.test_patch experiments.organism_boundary.test_boundary experiments.streaming_body.test_body
```

## Results and decision

The [records](learned_relief_results.json) contain the same 52 causal windows, 144 new-start live trials, six seed-138 references, and 24 reflex controls. Mechanical contrasts and both prior rule readouts reproduced exactly in the causal assay.

| Renewal rule | Helpful pulses with increased renewal, of 31 | Matched external pulses with increased renewal | Counterpushes with increased renewal | Median balance on fresh starts | Median total within ±3° |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original relief | 4 | 4 | 1 | 0.603 s | 0.178 s |
| Action-gated trend | 20 | 17 | 16 | 0.603 s | 0.178 s |
| Learned effect | 5 | 4 | 4 | 0.603 s | 0.178 s |

All increased-renewal counts are relative to withholding the push. Each arm fell on all 48 fresh starts, due to the pole angle limit. Every independent reflex run passed three seconds and reached the ten-second observation limit. On known seed 138, the learned arm kept the pole in the ±12° envelope for 4.265 s clocked and 3.130 s under arrivals, exactly matching the original relief arm's durations. The corresponding tight-band times within the first three seconds were 3.0 s and 2.6 s. This makes explicit what the former three-second horizon left censored.

The learned arm assigned fewer credits to external and counterpush branches than the magnitude gate. It also lost most of the gate's helpful credits. Median messages per scored frame were 20.07 for original relief, 19.80 for the gate and 19.95 for the learned rule. These comparable software counters omit the extra estimator state and cost of a physical action-copy path. The learned coefficient supplies no live control improvement on this panel.

The next diagnostic should provide a clearer action/feedback comparison by testing modest, bounded paired variation while the patch is still inside its balance envelope. Verify whether a local estimate that sees distinguishable action choices can learn something about their effects. Maintain the live upright-duration benchmark, and keep the observer's withheld and external force labels outside the patch. Reaching a useful relation across ordinary task changes is a prerequisite to asking whether the organization endogenously produces and maintains it.
