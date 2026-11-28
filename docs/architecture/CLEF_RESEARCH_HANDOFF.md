# Clef research handoff

## Scope and baseline

Research for the two-system CartPole architecture on `codex/enactive-soc-expansion`. The implementation baseline is `976d151dbbe02783308d62844768bfeb8c866e89`. The user requested investigation before prototype implementation. The design-space research report is complete as of 28 November 2026. Read [Research basis for the Clef organism prototype](CLEF_AUTOPOIESIS_RESEARCH.md) first. The prototype and its proposed assays remain unimplemented.

Read `EXPANSION_DIRECTION.md`, the branch results in `experiments/streaming_body`, `experiments/reciprocal_mesh`, and `experiments/two_region`, and sections 26–27 of `C:/Users/skywa/Downloads/ENACTIVE_NCA_SOC_EXPANSION_SPEC_REV1_2.md`. The user's subsequent two-interface directive governs the autonomous candidate. The theory audit is `C:/Users/skywa/Documents/ChatGPT/Clef Processor/audit/Clef_Background_Audit.md`, especially sections 4 and 17. The original transcript is `C:/Users/skywa/Downloads/Rosen_Clef_Entire_Thread_Reference.txt`.

## Research questions

1. What distinguishes production of functional capacities from recurrent signaling, adaptation, and component replacement?
2. What local mechanisms could sustain an embodied organization through turnover without supplying its task policy or its repair procedure?
3. Which published systems come closest, which elements do they supply externally, and what experiments would distinguish Clef?
4. How should one explore candidate designs, account for partial observation and timing, and measure sparse work and full-system cost?
5. What independent evidence would connect this experiment to robot skill or internal rehearsal, and what can finite experiments say about Medium Rosen?

## Record of the literature search

This was a targeted cross-disciplinary primary-source review. Searches paired the mechanisms below with the terms “CartPole,” “FPGA,” “local,” “autopoiesis,” “control,” or “repair,” plus targeted searches for 2025–2026 work. Followed candidate hits to the authors' papers, proceedings, journal abstracts, institutional copies, or technical reports. The main report cites the evidence beside the claim. A web search of academic literature cannot certify priority or patent novelty. This pass did not include a patent search, a meta-analysis, or independent reproductions of published results.

| Question searched | Most useful evidence and where to resume |
| --- | --- |
| Closure, assembly and computability | Hofmeyr's three classes of efficient cause, Vega's alternative semiotic construction, and Montévil and Mossio on constraints and timescales. Cross-read the opposing arguments by Mossio and colleagues, Louie, and Cárdenas and colleagues. The local background audit preserves the project's specific quantifiers. |
| Minimal autopoiesis and a maintained boundary | McMullin and Varela on the missing chain-inhibition rule. Egbert and colleagues on metabolism-dependent behavior. Hamon and colleagues on sensorimotor Lenia, especially the figure showing the external search loop. Flow-Lenia on conserved mass and transported parameters. |
| Local learning, memory and sensorimotor timing | Kramar and Alim on competing tube diameters, Zenke and colleagues on instability, Oja and SORN on normalization, Dillavou and colleagues on globally imposed boundary conditions, Dambre and colleagues on memory capacity. Human stick balancing and event-driven pendulum studies motivate timing probes. |
| Hardware, development and false positives for closure | Variengien for the original NCA, Najarro for a locally grown CartPole controller, Pérez-Peña for a physical visual FPGA balancer, Mange for engineered spare-column recovery, Moreno and colleagues for hardware NCA damage detection. These are particularly important comparison systems. |
| Experiment design and causal inference | Segura's October 2026 formal paper on partial experimental profiles, consulted through the author's institutional abstract. Kolchinsky and Wolpert on correlation scrambling. Jonas and Kording on reverse engineering a known processor. Morris and MAP-Elites provide different tools for candidate screening. |
| Hardware and product scale | Terasic device specification, Plasticine, NeuroBench, and the 2026 Loihi 2 robot-control methods. SmolVLA and real-time action chunking set a relevant efficiency/latency comparison. DreamerV3 and prospective hippocampal sequences motivate later rehearsal tests. Richter et al.'s August 2026 language-model paper explicitly labels its multi-chip performance comparison a projection. |

Current-source anchors include the published [physical cellular bricks](https://pubmed.ncbi.nlm.nih.gov/42443180/), [experimental closure semantics](https://researchers.unab.cl/en/publications/experimental-probes-of-autopoietic-self-maintenance/), [on-chip robot-control methods](https://arxiv.org/html/2602.13747v1), and [event-driven language-model preprint](https://arxiv.org/abs/2608.30439). Preserve the distinction between physical experiments, qualitative models, formal arguments, and projected performance when extending the review. Use the original methods or full paper before importing a numerical parameter. Some literature entries were checked at the primary abstract or author-report level.

## Decisions and unresolved questions

- **Runtime boundary.** The world owns CartPole physics. The physical patch receives the sensory stream and produces the applied force waveform. It owns the functional transduction and force pathways. Host-side telemetry, labels, repair maps, privileged state, and rewards cannot act on it during an autonomous trial. The patch substrate and the changing organism within it are distinct.
- **Microstate fidelity.** Preserve primitive physics, timing, and all random inputs for replay. Infer capacities through external interventions. Several useful higher-level descriptions can be recoverable. Medium Rosen remains the conjecture that a fixed computable account cannot exhaust evolving functional semantics across the relevant histories.
- **Open design choice.** Finite local upkeep, action costs, and sensory perturbations are a candidate way of aligning organization survival with balancing. The association could have either sign. An honest negative outcome is a self-maintaining patch that does just as well with the pole lying down. Neither layout, primitive inventory, resource law, nor coupling has been selected for deployment.
- **First campaign.** Independently measure pole survival and continued capacity to discriminate motion and produce graded pushes. Score new probes on matched copies after a common elapsed interval, including after a fall where dynamics are defined. Run live, action-disconnected/yoked, blinded, and frozen controls. Evaluate an explicit fixed-feedback solution for performance and an engineered spare-route solution for false claims of closure.
- **Higher evidence.** Fault experiments need lagged maintenance cuts, independent capacity assays, irreversible loss of old sites, diagnostic rescues on copies, and a second fresh lesion after recovery. Probe the sensory and motor boundaries. Resetting a simulation between interventions can erase the very dependency being tested, so distinguish independent sister runs from sequential challenges on one history.
- **What would change the plan.** If score thresholds reward inactivity, revisit the physics of the sensory/actuator coupling first. If all candidate paths saturate, examine resource competition and feedback timescales. If a fixed or prewired-spare control passes the closure assays, improve the discrimination panel. If hardware timing dominates, characterize the two-stream transport independently.

## Resuming after a context reset

Open this file and the linked research report in the expansion worktree. Compare the current branch and implementation baseline before treating the November observations as current. Follow the most recent user instruction about research versus implementation. For further research, prioritize a quantitative feasibility envelope for delayed, partially observed CartPole and an explicit model class in which the proposed maintenance cuts separate fixed redundancy from endogenous renewal. For implementation, the first proposed deliverable is the two-stream contract and the balanced/failed pole × competent/impaired patch experiment. Use the report's controls and record all inherited mechanisms before expanding the mesh. Carry the edge-robot benefit and the later warehouse rehearsal hypothesis as independently assessed goals.
