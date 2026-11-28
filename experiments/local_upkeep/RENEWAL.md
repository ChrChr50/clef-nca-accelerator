# Renewal from recent local change

The expansion spec calls for local change estimates, bounded connectivity updates, and recovery tests under finite resources. This experiment gives every incoming neighbor link a 30 ms moving baseline of its own held drive. Each site integrates the absolute difference between held drive and baseline over the elapsed local interval, caps its contribution at one unit per nominal step, and uses the sum to request renewal of outgoing gains. A sustained signal eventually earns little renewal. Each receipt affects the following interval, with no retroactive contribution. The existing traffic rule requests renewal from the magnitude available at the wake. Both use the same initial reserve, reserve supply, costs, maximum request per link per nominal step, allocation preferences, and gain bounds. Actual renewal expenditure is a measured outcome. The change rule adds two local scalars per incoming link and extra arithmetic on every wake.

Both laws run on the same two schedulers from the earlier [timing experiment](TIMING.md). All trials use quarter decay, the previously tested rate at which one arrival-driven traffic layout had a measurable fresh response. Layouts 1 and 9 provide reference cases. Layouts 10–15 and world seeds 12 and 102 were excluded from the prior timing panel. The baseline timescale and lesion below were chosen before inspecting outcomes. No search over rule parameters was performed.

For every pairing, record the fresh probe and run the actual closed loop for three seconds. In a second run, replay visual landmarks from the same reflex-generated trace for both laws. At 1.5 seconds, fork this exposure and halve all four outgoing gains at interior site 5 on one copy. The sham copy continues. Previously transmitted signals remain in flight or held. Both copies receive the same remaining frames. We probe copies at the fork and the endpoint, so probing does not alter exposure. A measurable recovery requires a passing response before damage, loss after damage, and a passing damaged endpoint with a passing sham endpoint. The probe itself includes time for local adaptation and motor settling. Quantitative changes below criterion can indicate sensitivity to the lesion.

World and device still exchange visual landmarks and applied force only. The candidate has no tilt velocity, episode score, target push, repair instructions, or lesion flag. The sensor and motor sites, physical neighbor graph, and plasticity law are fixed. Counters cover the full exposure, including time after first exit in live runs. These are simulated work and state counts. The experiment does not measure FPGA area, memory bandwidth, energy, or real-time latency.

```powershell
python -m experiments.local_upkeep.renewal experiments/local_upkeep/renewal_results.json
python -m unittest experiments.local_upkeep.test_timing experiments.local_upkeep.test_patch experiments.organism_boundary.test_boundary experiments.streaming_body.test_body
```

## Results

The [raw records](renewal_results.json) contain 64 live trials and 64 paired replay exposures. None balanced for three seconds. Both rules passed the fresh graded-motion test on evaluation layouts 10 and 12 under both schedules. By 1.5 seconds, no sham replay passed the same 0.1 N criterion. Every live and replay endpoint also fell below it. The lesion was therefore applied after measurable capability had already been lost. The recovery test had zero eligible cases.

Medians for the 12 live evaluation runs in each arm:

| Scheduler | Upkeep | Time until first exit | Site updates | Neighbor messages | Reserve spent on upkeep |
| --- | --- | ---: | ---: | ---: | ---: |
| Common clock | Traffic | 0.738 s | 9,600 | 5,692 | 8.84 |
| Common clock | Local change | 0.573 s | 9,600 | 4,370 | 3.57 |
| Local arrivals | Traffic | 0.748 s | 10,902 | 9,482 | 8.80 |
| Local arrivals | Local change | 0.573 s | 9,635 | 7,123 | 3.64 |

The change rule reduced communication and renewal expenditure under the matched budget caps. It added per-link arithmetic and history and shortened median balance time under both schedulers. This is a negative result for this upkeep rule at the tested parameters. Actual power and total implementation cost require a hardware estimate or measurement.

The next proposed experiment is to sample response and state on copies earlier during exposure, and compare ordinary upkeep with fixed gains and with the existing motor reserve debit disabled in an observer-side control. This can test whether response disappears even before links change substantially, and identify a viable window for disturbing an actually responsive patch. Transfer the assay to unseen layouts before using it to guide a new mechanism.
