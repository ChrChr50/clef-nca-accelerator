# Quartus DE1-SoC flow

Run `quartus_sh -t flows/fpga/quartus/de1_soc/g5_map.tcl` from the source root on a workstation with Cyclone V device support. This creates a fresh analysis-and-synthesis project under `artifacts/quartus/de1_soc/` for the default fidelity32 epoch core. The project uses the Quartus device ID `5CSEMA5F31C6`, as in the [DE1-SoC reference project](https://github.com/fpgacademy/Design_Examples/blob/main/Computer_Systems/DE1-SoC/src/DE1_SoC_NiosVm_Computer/DE1_SoC_NiosVm_Computer.qsf).

This checkpoint measures synthesis mapping. A board top level with a narrow host interface, real pin/clock constraints, fitting and timing analysis is a later deliverable. The core has wide host ports, so its top-level I/O count is not a board pin plan. Use the map report for initial resource/inference review and the later fitted project for physical signoff.

Save the Quartus version, console output and `output_files/g5_map.map.rpt` and `.map.summary` if generated. Generated Quartus databases and reports are ignored.

The first run on Quartus Prime Lite 18.1 Build 625 stopped during convolution
elaboration with Error 114016 after 23m 35s. `quartus_map` reported 128,192 MB
used. The retry limits compilation to two processors and uses the RTL revision
with fixed output-word register assignments and bounded row-stage counters.
Rerun from the retry bundle so both changes are present. Mapping memory and
device fit are pending measurements from the lab.

## Resource-mapping follow-up

Run these modes from the extracted resource-retry bundle:

```powershell
& $quartusSh -t .\flows\fpga\quartus\de1_soc\g5_map.tcl grid
& $quartusSh -t .\flows\fpga\quartus\de1_soc\g5_map.tcl epoch16
```

`grid` maps only the fidelity32 state store. Check for inferred block memory
and compare register usage against 197,385 registers in the earlier full-core
grid hierarchy. `epoch16` maps the full fidelity32 core with 16 convolution
lanes, 24 Dense 1 lanes and eight Dense 2 lanes. Its name refers to the
convolution lane count. Both modes use 32-bit state, and the epoch mode uses
24-bit weights and 62-bit bias/accumulator arithmetic. The optional
`epoch32` mode uses the same revised sources with 32 convolution lanes.
Each run prints its separate output path and produces mapping reports.

The `quartus18` bundle revision declares generate-loop variables separately
from the loop headers after Quartus Prime Lite 18.1 rejected the inline
declarations in the original resource-retry bundle. If the isolated grid
already reported 196,608 block-memory bits, resume with `epoch16`.

## Banked feature-row candidate

From the banked-feature bundle, run:

```powershell
& $quartusSh -t .\flows\fpga\quartus\de1_soc\g5_map.tcl epoch8banked
```

This maps the fidelity32 epoch core with eight MAC lanes in each stage.
Inspect `g5_map.map.rpt` for the 196,608 grid bits and additional RAM
under `convolution` and `dense_one`. Record the register, ALUT and DSP
counts and the RAM mode and width/depth for those hierarchies. Save the
summary and report from the printed output directory. This is the same
mapping checkpoint as the prior run, with fitting and timing still open.
