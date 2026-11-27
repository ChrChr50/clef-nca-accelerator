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
