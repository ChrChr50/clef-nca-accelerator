# ADR-0019 — Logical-time reference for the observation mailbox

2026-11-27. Adopted for this software experiment.

One 20 ms plant tick samples four float32 values as an atomic, sequenced packet.
Within a tick retire the previous result, admit the sample, dispatch if idle,
then advance physics with the held action. A full four-entry FIFO rejects the
new arrival, including on a simultaneous dispatch tick. Latest-pending replaces
only the waiting sample. Dispatch snapshots its input. A zero-delay result can
apply immediately. Startup holds action zero (left force). Episode termination
discards outstanding work. Sequence equals sample tick; the trace records the
dispatch, scheduled readiness, publication and applied source through every hold.

Model2 and fidelity32 use the existing integer controller and qualification
draw sequence per dispatch. Execution time is injected in whole ticks. This
isolates mailbox age from Python speed. The software contract leaves register
addresses, bridge timing, CDC and physical transport for board integration.
Reproduce with Python from repository root:

    python -m sw.cartpole.continuous MODEL2_DIRECTORY trace.json
    python -m unittest sw.cartpole.tests.test_continuous

The bounded experiment uses seeds 10 and 12, a 40-tick horizon and delays of
0, 1 and 3 ticks. The checkpoint stays local. Published-age ticks equal
publication tick minus published sequence. A nonterminal final tick is censored.
