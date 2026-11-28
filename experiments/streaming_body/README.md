# Streaming-body experimental controller

Run from the repository root with the restricted model2 directory available:

    python -m experiments.streaming_body.run MODEL_DIR results.json
    python -m experiments.streaming_body.run MODEL_DIR probes.json --probes
    python -m unittest experiments.streaming_body.test_body

The idealized side-view sensor delivers cart pivot position and horizontal
pole-tip offset at 1000 pixels/m, an acquisition timestamp, and applied force
quantized to 0.1 N. Geometry assumes a 1 m pole and small upright angles.
Quantized landmarks stand in for visual perception. Two sensors with the same
visible pose return the same frame regardless of simulator velocities. First
visible-frame velocities start at zero; subsequent causal finite differences
are low-pass filtered. The estimator and signed-force decoder are engineered.

The recurrent grid persists throughout the episode. Every 5 ms of simulated
time it accepts a new observation and can revise its output after one or
eight epochs. Positive right-minus-left score requests rightward force through
a bounded tanh decoder. Commands below 0.12 N in magnitude request release.
The software actuator applies an older command after the configured latency,
limits force to ±10 N and force change to 200 N/s. Its continuing force enters
the existing CartPole equations at 5 ms intervals. On release, force ramps to
zero and the body retains momentum. The reflex control uses visual estimates
and force feedback. Hybrid adds a bounded NCA contribution. Pure NCA uses
estimated velocities and landmark history, with no explicit fifth force input.

The synthesizable nca_body_stream interface samples latest coherent landmarks
at epoch boundaries and accepts signed force targets in decinewtons. Bench
tb.sv tests arrival/dispatch collision, arrivals during computation, clipping
and release. Software trials use floating point targets; this RTL primitive
has separate simulation evidence. Board mapping and full FPGA action control
are pending.

Six paired seeds 10–15, 3 simulated seconds, initial 0 N. Results include
every fall and the sum of absolute applied force multiplied by elapsed time
(absolute impulse, not energy). Compare with fixed20/latest in
experiments/mailbox_delay_sweep.json. Multiple design factors change together:
sensing, integration step, command latency, neural cadence, startup and force.
One-seed probes omit vision from 0.50 to 0.55 seconds and/or raise command lag
from 5 to 20 ms. The observer extrapolates through the gap. These conditions
probe resilience and cannot establish learned anticipation.

The reforms advance embodied control on the experimental software path.
Reciprocal maintenance and internal rehearsal remain separate research aims.
RTL timing, energy, and real-world sensor performance are unmeasured.
