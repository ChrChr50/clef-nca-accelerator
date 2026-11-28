# Local renewal eligibility during strain relief

The [viability pressure experiment](VIABILITY_PRESSURE.md) made sustained displacement draw down reserve. Receiver demand advertised that a site needed support without distinguishing which pathway might relieve its strain. This experiment tests delayed credit for recent pathway activity. Yagishita and colleagues found a window in which activity could make a synapse sensitive to a later modulatory signal. The timing constants and strain signal here come from the engineering experiment. Di Paolo's adaptivity criterion motivates testing whether the change actually improves the organism's relation to its conditions of viability. [Plasticity timing experiment](https://pubmed.ncbi.nlm.nih.gov/25258080/) · [Adaptivity and viability](https://ezequieldipaolo.net/wp-content/uploads/2011/10/autopoiesis_teleology_2005.pdf)

## Protocol

All arms retain the sensory load, gain caps, motor debit, and paid renewal. A site's strain is the mean of the magnitude of its held direct sensory input and its normalized reserve deficit. A 40 ms trace of previous strain supplies a reference. If present strain is lower, the positive difference can be sent back to neighbors through the existing demand-event transport. The message still takes one hop, with publication deadband 0.02. An outgoing link earns a bonus on top of its existing activity-based preference, proportional to received relief times a 25 ms trace of its own recent sent drive magnitude. This redistributes the existing renewal budget. It does not add to it. These are local quantities. Coincidence between a trace and relief is a candidate eligibility signal.

Compare load alone, load plus urgency demand, relief messages with the original allocation, and relief-weighted allocation. The messages-only arm controls for changes in scheduling due to feedback traffic. Test live and force-disconnected versions of seed 138. The disconnected world receives zero applied force while the patch continues simulating its internal actuator and cost. Replay the exact live visual stream into a fresh copy and check that its forces and resource counters reproduce. That exact replay is intentionally indistinguishable to the patch, so it cannot by itself identify action-caused relief. The disconnected world and an externally released visual displacement test whether the rule allocates to a qualifying path when it could not have caused the relief.

The live evaluation uses six fresh seeds and all four start types under both schedulers, with the same visual and actuation interfaces. Record force effects through live survival and include relief traffic in total message counts. Count the amount paid on links with a positive returned relief value and prior drive. This counts spending meeting the observer's eligibility test, including the ordinary allocation. It is not a measurement of causal contribution to relief.

```powershell
python -m experiments.local_upkeep.relief experiments/local_upkeep/relief_results.json
python -m unittest experiments.local_upkeep.test_timing experiments.local_upkeep.test_patch experiments.organism_boundary.test_boundary experiments.streaming_body.test_body
```

## Results and decision

The [campaign](relief_results.json) includes 192 new-start runs, eight live and disconnected reference pairs with exact visual replay checks, eight held or released exposure probes, and 24 reflex controls. The original load and urgency-demand reference arms reproduced their previously recorded work and exit times. The first implementation inadvertently replaced the activity preference with a uniform fallback between relief events. Correcting it to add a bonus to the existing preference removed that confound before the saved campaign.

| Arm | New starts reaching 3 s | Median first exit | Median messages per frame |
| --- | ---: | ---: | ---: |
| Exposure load | 0/48 | 0.590 s | 20.70 |
| Urgency demand | 0/48 | 0.598 s | 26.83 |
| Relief messages, existing allocation | 0/48 | 0.590 s | 20.70 |
| Relief-weighted allocation | 0/48 | 0.590 s | 20.70 |

The reflex balanced on all 24 starts. On seed 138, the two relief arms and load-only arm reached three seconds under both schedules. Cutting the action-to-world connection caused every arm to fall at 1.075 s. In that common interval, neither the live nor disconnected relief-weighted arm had spending on links meeting the received-relief eligibility criterion. The reference live arm did show such spending later. Copies replaying the exact visual samples reproduced all forces and resource counters, as expected for deterministic local dynamics.

Externally releasing the held tilted pose caused about 0.032 units of renewal spending on relief-eligible links under both schedules, despite there being no world for the patch to influence. Keeping the displacement constant produced zero under the same test. Thus the rule responds to a decrease in strain and recent drive, but can assign renewal on relief with an external origin. Across the new-start panel only eight of the 48 relief-weighted runs spent on relief-eligible links. The median control and communication measures showed no improvement over load alone.

The next causal assay should hold the initial world and patch state fixed, vary whether a short, already generated push reaches the world, and compare strain relief over the same ensuing window. This lets the observer identify actually effective adjustments and test whether local signals distinguish them from equally large externally supplied changes. The observer's comparison must stay outside the operating patch. The architectural target is that resource renewal and pathway selection participate in ongoing problem solving, and that the local processes enabling that selection sustain one another.
