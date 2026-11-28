# Two-region software reference

First bounded experiment toward ENCA-SOC-SPEC-001 rev 1.2 §27.3–4.
This is a separate, hand-specified recurrent model; the frozen CartPole rule
and the FPGA mailbox are unchanged. Region A receives cart position divided
by 2.4, B receives pole angle divided by the termination angle. Both start
with zero state and zero peer inbox. Each computes drive = input + 0.25 ×
latest peer state, then requests service with priority |drive - own state|.
The arbiter grants at most one update per tick (alternating ties; idle at
zero). A granted region writes 0.5 × own state + 0.5 × tanh(drive) and sends
its new state to the other region for the next tick. A held state can still
help generate future requests. No starvation bound is imposed.

The dense oracle runs the same transition on both regions each tick from
the pre-tick snapshot. RMSE weights both states and all ticks equally.
Round-robin, shuffled grant order and largest absolute input are controls.
All sparse schedules perform the same number of updates per case; shuffled
also preserves grants per region. Request scoring, arbitration and messages
are overhead and were not costed. The two zero-delay 40-tick CartPole traces
are offline inputs, not closed-loop decisions by this model. Six synthetic
160-tick streams alternate which input is most active every 20 ticks and
deliberately probe localized activity. Results are descriptive.

From repository root:

    python experiments/two_region/reference.py experiments/two_region/results.json
    python -m unittest discover -s experiments/two_region

Per-case results include RMSE and grant counts. The next causal test is to
feed the same readout/controller from each schedule in closed-loop trials,
compare against the dense model, and count event-detection and routing work.

## Closed-loop control experiment

Run from the repository root:

    python -m experiments.two_region.closed_loop MODEL2_DIRECTORY experiments/two_region/closed_loop_results.json

Each region is an observation front end. Its output replaces cart position or
pole angle after restoring physical units. Both velocity channels pass through
untouched. Frozen model2 with accepted fidelity32 remains the action controller
in all conditions. Raw bypasses both regions, dense updates both, and the four
sparse arms share one update slot per plant tick. Fixed alternates; shuffled
uses a seeded permutation of the full-horizon alternating schedule; input-only
chooses the largest normalized input magnitude; local chooses the largest
local mismatch. At early termination the shuffled prefix can have unequal
grant totals. Every executed update sends one scalar peer message. A positive
local score counts as one request; scoring and dispatch are distinct costs.

The plant advances every 20 ms, with action zero at startup and one tick of
service delay for every condition. A new observation cannot backlog at this
service rate. This experiment runs in software. Per-seed reset state, initial
neural grid and logical mask draws are paired. Each trajectory evolves under
its own applied actions. Seeds 10–15 are familiar benchmark seeds. Survival
is capped at 60 ticks (1.2 simulated seconds); observed durations include the
terminal tick. Absence of a fall is right-censoring. Hashes cover applied
actions. The final pending decision does not act before the run ends.

All 36 runs completed. Local and dense had identical per-seed survival (5/6 reached the cap); their action hashes matched on two seeds. Local issued 688 positive requests for 344 grants and 344 messages. Dense used 688 updates and messages. Shuffled and input-only reached the cap on 6/6. Fixed reached it on 5/6, falling on seed 10 at tick 29. Raw matched the prior fixed-20-ms control when truncated at this horizon. No overall control advantage or energy result is established.

## Threshold and matched-budget experiment

    python -m experiments.two_region.threshold MODEL2_DIRECTORY experiments/two_region/threshold_results.json

The single trial threshold is 0.05 in normalized region-drive units. Both
regions evaluate their mismatch every tick. A region requests only above
threshold; if neither requests, both hold state and no update message is sent.
The higher requesting score wins. The NCA and plant still run every tick.

Fresh seeds 100–103 run up to 150 ticks (3 simulated seconds). Each seed uses
the same initial state and random draw order in four closed-loop conditions:
ungated local, thresholded local, fixed alternation on replayed local service
ticks, and fixed alternation on evenly spaced ticks. The last comparator
receives the same grant count per period as the thresholded run, using an
integer accumulator. Replayed and periodic schedules are diagnostic controls
with an offline budget informed by the thresholded episode. After a fall no
further work is charged, so total counts can differ. An episode that outlives
the source schedule cycles that schedule. The replay comparator isolates
recipient choice; the periodic comparator changes timing and recipient choice.

Requests count positive region scores; evaluations count all scores examined.
Updates and peer messages are counted independently. Counts omit gate-level
switching, energy, and the cost of the unchanged fidelity32 controller.

Measured: gated and ungated local reached 150 ticks on all four seeds. Thresholding reduced 600 updates/messages to 268 and 1,200 positive requests to 272, with 1,200 detector evaluations in both conditions. Fixed recipient replay reached the cap on three seeds; evenly spaced fixed alternation on one. This is a bounded software result.
