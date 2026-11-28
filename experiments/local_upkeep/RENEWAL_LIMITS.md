# Local limits on gain and renewal spending

The [renewal-cost experiment](RENEWAL_COST.md) found that unrestricted gain evolution could reverse a useful pole-path contribution and ordinary renewal could drain reserve. This test asks whether two locally enforced constraints let that useful action persist with the actual expenditures charged. Homeostatic synaptic scaling motivates regulating an aggregate measure while allowing individual connections to differ. Closure of constraints asks a stronger question about which other processes sustain the capacity that exercises a constraint. The implemented limits are supplied primitive rules. They test local regulation on the way to that stronger claim. [Synaptic scaling](https://www.nature.com/articles/36103) · [Closure of constraints](https://montevil.org/publications/articles/2015-mm-organisation-closure-constraints/)

## Test design

Use the same two recurrent histories and signed linear merge. At every site, independently enable either or both limits:

- **Gain budget.** Cap aggregate outgoing gain at its initial sum. When old gain decays, the resulting headroom can be spent on any outgoing link through the existing allocation rule. Individual gains can change.
- **Renewal budget.** Over a nominal 5 ms interval, renewal may spend up to 10% of reserve above 0.20. Scale the allowed fraction exponentially with the elapsed wake interval. Other expenses occur first and can spend below 0.20. This is a constraint on renewal expenditure.

The four combinations leave ordinary traffic, occupancy, motor debit, gain decay, and renewal charges active. Each limit uses only stored site state. The initial aggregate budgets and numerical constants are design provisions fixed before the results. No balance score, target action, or route assignment is supplied by either limit.

For standard seed 131, compare native control and matched visual replay under both schedulers. Replay both ordinary and frozen successful input histories. Keep the frozen configuration as an observer-protected reference. In a separate live panel, cross six new seeds with the four earlier start types and both schedulers, and track first exit together with site updates and messages. The independent reflex calibrates whether the proposed worlds are viable using the given sensory and motor envelope.

```powershell
python -m experiments.local_upkeep.renewal_limits experiments/local_upkeep/renewal_limits_results.json
python -m unittest experiments.local_upkeep.test_timing experiments.local_upkeep.test_patch experiments.organism_boundary.test_boundary experiments.streaming_body.test_body
```

## Results and architectural direction

The [saved campaign](renewal_limits_results.json) includes 192 new-start live runs, 24 reflex controls, 10 reference live runs, 20 matched-input replays, and exploratory follow-ups on every new-start success. Ordinary and frozen reference traces reproduce the prior records exactly. All 24 reflex controls survived three seconds.

| Local limits | Seed 131 reference, clock / arrival | New starts through 3 s | New-start median |
| --- | ---: | ---: | ---: |
| Neither | 0.965 / 0.985 s | 0/48 | 0.553 s |
| Gain | 2.275 / 2.045 s | 2/48 | 0.593 s |
| Renewal reserve | 1.015 / 1.015 s | 0/48 | 0.558 s |
| Both | 2.260 / 2.045 s | 1/48 | 0.593 s |

All three passes were the same previously unseen standard world, seed 138. The gain limit alone passed under both schedules. Its gains were still changing, both paths paid renewal, and the motor debit was active. On the same start, freezing gains with charges disabled fell after 2.105 s clocked and 2.130 s with arrivals. Muting either request in the gain-limited runs also caused exits before three seconds. That is evidence for useful ongoing gain evolution and joint action in this tested configuration, with replication across schedules on one world. All challenged starts fell.

The gain limit also preserved the negative pole contribution and motor reserve on the reference world’s identical visual stream at its ordinary exit. On the new-start panel, its median neighbor traffic was 19.4 messages per simulated frame versus 38.2 with ordinary upkeep. This counter does not measure energy. The renewal reserve guard provided no clear added performance benefit on this panel.

This milestone replaces an observer-held link configuration with a testable local maintenance law on one world. The fixed substrate, two-stream interface, and graded action preserve the embodied objective. The law can change the strength of participating paths while the cart balances. The sensing and acting sites, merge signs, aggregate caps, and background supply are still supplied by the designer. The patch has yet to recruit an alternate path or regenerate the mechanism that keeps paths available. The next causal test should disturb a working pathway or selectively cut its renewal support during a successful run. Track the surviving output, local reorganization and restoration of the capacity to maintain it. This distinguishes ordinary feedback compensation from endogenous production of a functional organization.
