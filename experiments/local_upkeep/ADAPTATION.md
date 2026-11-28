# Slow local feedback in the fast substrate

This experiment follows the finding that direction remained decodable across visual contexts while speed and native force were weak. It tests whether a second local timescale improves the fast sensing-to-action capacity before revisiting reciprocal maintenance.

Baccus and Meister observed fast and slow adaptation in retinal responses. Bellec and colleagues used activity-dependent thresholds to extend temporal capacity in trained spiking networks. These precedents motivate a lagged counterweight to persistent activity. Clef uses a signed scalar trace and no trained readout in its action path. The 50 ms time constant and 0.5 feedback coefficient are engineering choices made before running the benchmark. They do not come from the biological measurements. [Retinal adaptation](https://pubmed.ncbi.nlm.nih.gov/12467594/) · [Adaptive spiking networks](https://papers.nips.cc/paper_files/paper/2018/hash/c203d8a151612acf12457e4d67635a95-Abstract.html)

## Comparison

- **Original:** the current recurrent transition.
- **Instant:** subtract half of the site's previous activity from the input to its transition. This lowers the immediate recurrent contribution without adding a history variable.
- **Slow:** at each wake, integrate the site's previous held activity into a 50 ms exponential trace over the elapsed time, then subtract half the trace from the transition input. This has the same feedback coefficient and the same steady trace for constant activity as the instant control, with a different transient. Every site follows the same law.

All arms reuse the same wiring, initial gains, sensory and motor ports, deadlines, link delay, message precision, and publication threshold. The extra trace is one local scalar per site and requires arithmetic on each wake. Only the measured visits, edge checks and messages are comparable as work counts. No FPGA estimate, energy measurement, or real-time timing claim follows from this model.

Synthetic replays use the [context diagnostic](CONTEXT.md) with fixed gains and waived motor debit. It scores force and a held-lead-in external decoder over the same four motion histories. Layouts 9, 10 and 18 and the prior waveform panel serve as references. The primary comparison uses four fresh layouts (20–23) and five fresh, nonneutral lead-in amplitudes. The new panel shares the same waveform family. Live trials use world seeds 13 and 103 with the three-second horizon and both the arrival and common-clock schedules. Each arm runs with the protected settings from the synthetic test and with ordinary motor debit and traffic upkeep at quarter decay. A candidate earns further development by improving native force under different lead-ins and improving live balance. Improved decoding alone establishes information availability under this assay.

```powershell
python -m experiments.local_upkeep.adaptation experiments/local_upkeep/adaptation_results.json
python -m unittest experiments.local_upkeep.test_timing experiments.local_upkeep.test_patch experiments.organism_boundary.test_boundary experiments.streaming_body.test_body
```

## Results and decision

The [corrected campaign](adaptation_results.json) contains 1,680 synthetic histories and 168 live trials. Verification caught a replay setup error where the prior lead-in could affect the next fork. After fixing the copy boundary and rerunning, all six overlapping original layout/schedule references reproduced the earlier context results exactly. The reflex passed all five evaluation lead-ins.

| Law | Force passes on new layouts and contexts | Decoded speed magnitude | Median live time to first exit | Median live neighbor messages |
| --- | ---: | ---: | ---: | ---: |
| Original | 5/40 | 99/160 | 0.508 s | 6,498 |
| Instant feedback | 0/40 | 90/160 | 0.580 s | 3,770 |
| 50 ms feedback | 0/40 | 93/160 | 0.558 s | 27,102 |

The live medians cover 16 normal-debit, normal-upkeep trials per law on the new layouts. No arm balanced for three seconds in any of the 168 live trials. The slow trace increased normal arrival-driven median messages from 7,704 to 74,131 on the new layouts. It added traffic and failed the native force criterion even with upkeep frozen and motor debit waived. The instant control extended median balance slightly and sent fewer messages, while also failing the force criterion. These results do not justify making either feedback law the default.

The five original force passes all came from clocked layout 23, with margins of 0.133–0.338 N. This is a useful comparison because the same layout exited the live envelope at 0.475 and 0.550 s. Use that case to test transfer from the synthetic probe to real visual histories. Replay paired windows near live failure and on the independent reflex's trajectory. Check how the patch responds to combined pivot and tip motion and how its actual signed force arrives relative to the independent reference. This can distinguish a benchmark coverage issue from a timing or actuation mismatch before selecting another primitive.
