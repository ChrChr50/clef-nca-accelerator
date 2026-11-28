# DE1-SoC NCA laboratory testing procedure

Prepared 2026-11-05 for the Cornell/Hunter lab workflow and the current shared-row
CartPole NCA accelerator. This is a setup and integration plan. Physical steps
require the board and lab workstation. Hardware execution has yet to be measured.

## Starting point and target

The repository has a tested epoch engine with five production SystemVerilog
modules listed in `rtl/core/files.f`. The G5 analysis-and-synthesis entry point
is `flows/fpga/quartus/de1_soc/g5_map.tcl`. Run it with `quartus_sh -t` on the
lab desktop for the first mapping report. This step can proceed before the
physical board is available. The remaining deliverables include the fitted
board project, board wrapper, transport/register wrapper and host test program. Full
CartPole testing additionally requires the 50–59-epoch action controller and its
readout/argmax. G5/ADR-0018 is proposed and unaccepted.

Recommended first integration uses the lab's working HPS/Linux system and an
Avalon-MM control/data interface. This matches the published lab environment.
The exact interface and memory map remain G5 decisions. Start with fidelity32.

```text
Laptop                       Lab desktop                 DE1-SoC
Python integer reference     Quartus + Programmer  --USB-Blaster--> FPGA image
Test data preparation        Serial terminal       --USB-UART----> ARM console
Result comparison            SSH/SFTP              --Ethernet----> ARM Linux
                                                             |
                                                    Native C test program
                                                             |
                                                    HPS-to-FPGA bridge
                                                             |
                                                    NCA bus wrapper + core
```

The programming cable carries FPGA configuration. The console cable terminates
at the HPS UART. Runtime NCA transfers in the recommended route pass through
the HPS bridge. Python runs on the laptop or a suitable desktop environment.
The old lab Linux image may have Python 2.7, so use its native GCC for the small
HPS-side access program. [Cornell HPS notes](https://people.ece.cornell.edu/land/courses/ece5760/DE1_SOC/HPS_peripherials/linux_index.html)

## 1. Collect matching lab assets

1. Record board revision and full FPGA marking. The project target is
   `5CSEMA5F31C6N`.
2. Record the lab desktop OS and Quartus edition/version from Help > About.
   Confirm Cyclone V device support and that Programmer is available.
3. Ask Hunter for a working image or pre-imaged microSD, the matching HPS/Qsys
   reference project, board constraints and assigned wired MAC/IP values.
4. Obtain the approved power supply, USB-Blaster data cable, console USB cable,
   Ethernet cable and an SD reader if imaging is necessary.
5. Photograph the board revision and SW10/MSEL position before changing anything.

The supplied rev. E manual identifies normal Type-B USB for USB-Blaster and
Mini-B USB for the HPS console. Confirm the connector on the actual board. VGA
is optional for our first NCA test. The laptop can display later CartPole plots.
Audio belongs to the lab's other exercises.

## 2. Prepare the microSD and boot selection

6. Prefer the lab's known-working card. If it needs imaging, obtain the exact
   image linked from Hunter's setup page, extract its disk image and record a
   SHA-256 checksum. The Box download could not be inspected during this review,
   so its filename, size and contents need verification at download time.
7. Back up an existing lab card before overwriting it. In the image writer,
   identify the removable card by capacity and drive letter, select the image,
   write it, verify it if supported, and safely eject it. Writing the disk image
   creates the necessary partitions. Copying an `.img` file onto a formatted
   card does not perform this operation.
8. Use the MSEL setting prescribed for that exact image and board revision.
   The rev. E manual's Table 3-2 lists `10010` for default flash boot, `01010`
   for Linux FPGA-manager configuration and `00000` for its U-Boot/framebuffer
   images. The 2015 UP Linux PDF specifies `01010` for its own image. Cornell's
   later HPS page advises retaining a working switch configuration and mentions
   a six-position physical pattern. SW10 has five MSEL signals plus an unused
   sixth position on rev. E. Ask Hunter which setting matches the supplied card.
   Change switches with power off and preserve the original setting.

The research sources describe different image versions. This procedure therefore
uses the lab's matched image/project/switch combination as the starting point.
[Hunter setup](https://vanhunteradams.com/DE1/Lorenz/Getting_Started.html) and
[UP Linux tutorial, sections 2.1–2.3](https://people.ece.cornell.edu/land/courses/ece5760/DE1_SOC/DE1-SoC-UP-Linux/Linux.pdf)

## 3. Connect and establish Linux access

9. With power off, connect the HPS console USB cable and USB-Blaster cable to
   the lab desktop. Connect Ethernet to the assigned lab wired network, insert
   the card and connect the approved power supply. A VGA monitor is optional.
10. Find the console COM port in Device Manager, or its tty device on Linux.
    Open PuTTY or the lab terminal at 115200 baud, 8 data bits, one stop bit,
    parity none and flow control none. Then power on and capture the boot log.
11. Log in using the lab-provided initial credentials. Change the root password
    with `passwd` through the console. Keep the console open for recovery.
12. Record the running environment with the following read-only commands.

```sh
uname -a
cat /etc/os-release
gcc --version
python --version
ifconfig -a
```

If `/etc/os-release` is absent, use the lab image's available release file.
The lab instructions and the UP tutorial document console setup and initial boot.
[Hunter setup](https://vanhunteradams.com/DE1/Lorenz/Getting_Started.html)

## 4. Configure the assigned lab network

13. Back up `/etc/network/interfaces`, then edit it through the serial console.
    Put every directive on its own line. Replace the two angle-bracket fields
    below with Hunter's assigned values. Confirm gateway and DNS with the lab.

```text
auto eth0
iface eth0 inet static
    hwaddress ether <ASSIGNED_MAC>
    address <ASSIGNED_IP>
    netmask 255.255.255.0
    gateway 10.253.17.1
    dns-nameservers 132.236.56.250 128.253.180.2 192.35.82.50
```

14. Run `/etc/init.d/networking restart` from the console. If the image reports
    an eth0 failure, follow the lab's reboot procedure. Verify the address and
    MAC with `ifconfig eth0`.
15. From the wired lab desktop, connect with `ssh root@<ASSIGNED_IP>` or PuTTY.
    Confirm an SFTP transfer with a small text file. Laptop access depends on
    the lab's VPN/routing policy. The Cornell instructions explicitly restrict
    direct wireless access to this 10space network.

These network values apply to this Cornell lab network. Use the local lab's
assignments when working elsewhere. [Hunter network instructions](https://vanhunteradams.com/DE1/Lorenz/Getting_Started.html)

**Checkpoint A** — serial boot, changed credentials, assigned Ethernet address,
SSH and a file transfer all work.

## 5. Establish JTAG and a known-good HPS/FPGA example

16. On the lab desktop, open Quartus > Tools > Programmer. Select USB-Blaster II
    in Hardware Setup, choose JTAG mode and run Auto Detect. Select the FPGA
    corresponding to the board's actual part. Save the detected chain.
17. If the cable is absent, inspect the device/driver status. Windows drivers
    for this cable are supplied under the Quartus `drivers/usb-blaster-ii`
    directory. Driver installation may require the lab administrator.
18. Obtain the lab's matching HPS/FPGA LED or PIO example, compile it if needed,
    select its `.sof` on the FPGA entry, enable Program/Configure and click Start.
    Verify the expected LEDs and then the example's HPS-to-FPGA access program.
19. Stop any running program that accesses FPGA registers before replacing its
    FPGA image. Use the reference project's bridge/reset procedure for that image.
    Programming must finish before enabling access to the new design.

Cornell specifically selects USB-Blaster/Quartus for FPGA loading in its HPS
workflow. For this initial procedure, use volatile `.sof` programming and retain
the card's working boot files. [Cornell loading instructions](https://people.ece.cornell.edu/land/courses/ece5760/DE1_SOC/HPS_peripherials/linux_index.html),
[Quartus Programmer help](https://resources.altera.com/quartushelp/current/program/pgm/pgm_image.htm) and
[USB-Blaster II driver guide](https://docs.altera.com/r/docs/683719/current/intel-fpga-download-cable-ii-user-guide/installing-the-intel-fpga-download-cable-ii-driver-on-windows-7/8/10/11-systems)

**Checkpoint B** — the desktop programs the FPGA and a matching ARM program can
read/write the reference design's known registers.

## 6. Prepare the NCA source and local test assets

20. On the lab desktop, clone the public `main` source and record its commit.

```sh
git clone --branch main https://github.com/ChrChr50/clef-nca-accelerator.git
cd clef-nca-accelerator
git rev-parse HEAD
```

21. Keep the existing Python reference environment on the laptop. A Windows
    virtual environment cannot be copied to the ARM Linux board. Copy or
    regenerate local model2 test assets on an approved lab machine, recording
    their checksums. The upstream checkpoint and generated `artifacts/` files
    are excluded from Git. Synthetic tests can provide an initial hardware check,
    followed by frozen-model2 tests before claiming learned-model operation.
22. An existing laptop command can regenerate and verify the three-epoch
    model2 smoke-test vectors when the local checkpoint and Icarus are available.

```powershell
.venv-p05\Scripts\python.exe tb/row_pipeline/run.py --restricted --format fidelity32 --mask-skip 1
```

This writes signed hex images and expected grids beneath
`artifacts/row_pipeline/restricted_fidelity32_skip1/`. These include kernel and
bias images, `initial.hex`, masks, observations and expected grids. Their exact
ordering/widths must be handled by the eventual loader. This command verifies
RTL in simulation and prepares data. It does not generate a Quartus project.

## 7. Build the required integration deliverables

This work must exist before the NCA can be programmed and exercised. It is the
current P10/G5 physical-candidate work and subsequent P11–P13 integration.

23. Create a Quartus project for `5CSEMA5F31C6N` using the lab's working HPS
    template and matching generated handoff. Retain its HPS DDR/pin, clock,
    reset and bridge configuration. Add the five files in `rtl/core/files.f`.
24. Add a board top-level wrapper, matching pin assignments, actual clock
    constraints and reset handling. An incoming 50 MHz clock requires a 20 ns
    input-clock constraint. A slower compute clock requires a correctly described
    derived clock or clock-enable scheme. Start with the lab's proven clock tree.
25. Add an Avalon-MM wrapper for NCA configuration, grid load/readback, mask and
    observation loading, epoch start, status and diagnostics. The wrapper must
    assemble wider core words from bus transactions and handle backpressure.
    Preserve the core's 768-bit/four-cell grid beat and 62-bit bias/configuration
    word correctly across the bus. Commit a beat/configuration word only after
    all of its pieces are available.
26. Connect that wrapper to an HPS bridge in Platform Designer/Qsys, assign a
    unique address range, regenerate the system and export the exact register
    map for the C program. Begin with one clock domain where practical. Test the
    wrapper's load/start/readback protocol in simulation before board access.
27. Provide an ARM-native C test utility that reads an image/version identifier,
    loads data, polls completion with a timeout, reads the grid and writes a
    comparison file. Use the generated address map and the lab's bridge procedure.
    Arbitrary accesses to an absent FPGA slave can hang the bus. The published
    LED example's register address belongs to that example.

The lightweight HPS bridge is a reasonable first implementation for staged
control and test data. Future throughput measurements can justify another path.
This recommendation still needs the recorded G5 disposition and a tested ABI.
[Cornell Qsys guide](https://people.ece.cornell.edu/land/courses/ece5760/DE1_SOC/HPS_peripherials/Qsys_index.html) and
[Cyclone V design guidelines](https://docs.altera.com/r/docs/683360/18.0/an-796-cyclone-v-and-arria-v-soc-device-design-guidelines/lightweight-hps-to-fpga-bridge)

## 8. Obtain a complete implementation result

28. Run Analysis and Synthesis, inspect inferred memory and multiplier mapping,
    then run the Fitter, Assembler and timing analysis. Retain the resource,
    clock, slack and unconstrained-path reports with the source hash/tool version.
29. Inspect ALM/register use as well as total memory bits. The captured feature
    rows and programmable coefficient tables can be expensive if implemented as
    registers or replicated memory. Keep configuration/load/readback functional
    in the test wrapper so the core remains exercised and observable.
30. Resolve fit or timing failures before proceeding. Return the evidence to G5
    if lane scheduling, memory realization or another tradeoff is required.
    Row16 remains a separate numerical candidate with a recorded control failure.
31. Produce the exact NCA `.sof` from the successful build and record its hash.
    The project's top-level, constraints, register header and `.sof` must match.

**Checkpoint C** — the complete test system fits the device, has reviewed timing
constraints/results and produces a matched programming image and host utility.

## 9. Program and run the first NCA epoch

32. Boot the lab Linux image, keep the console open and stop FPGA-access clients.
    Select the NCA `.sof` in Quartus Programmer and program the FPGA over JTAG.
    Bring the bridge into its required state using the matched lab procedure.
33. Transfer the generated register header, C source and test data to an HPS
    directory through SFTP. Compile the actual delivered source with native GCC
    using the flags specified with that program. Its filename and ABI will be
    fixed when that integration deliverable exists.
34. First read the wrapper's identifier and status. Check reset state, then
    load/commit the three layers' 1,916 kernel/bias values. Load the full grid,
    one epoch mask and eight already-scaled observation words. The initial
    fidelity32 grid is 24,576 bytes, the mask 128 bytes and observations 32 bytes.
35. Start one epoch. The wrapper captures the core's one-cycle `done` pulse in
    software-visible status. Wait with a timeout, inspect diagnostics, and read
    back all 6,144 signed 32-bit state values. Compare every word with the
    corresponding Python integer expected grid on the laptop. Normalize NHWC
    order and signed representation before hashes or wider-container comparison.
36. Repeat the zero/full/mixed-mask tests and persistent multi-epoch sequence.
    Check source input rewrites and output marker increments, all row commits,
    resets, saturation labels and cycle/transfer counts. The source engine's
    43,326-cycle result was measured under testbench stalls, so measure the
    actual wrapper's cycles independently.

**Checkpoint D** — the actual board produces exact expected epoch states with
the pinned model, precision, inputs and protocol. Save the first mismatch if any.

## 10. Expand to the CartPole demonstration

37. Complete the action controller and P12 tests for 50–59 persistent epochs,
    source draw assignment, observation hold, score readout and FPGA-side
    lowest-index argmax. Use exact supplied-mask replay for initial integration.
38. Connect the laptop Python plant to the HPS forwarding utility over the agreed
    network protocol. Submit one observation, wait for one completed FPGA action,
    then advance the plant once. Preserve the grid between actions and initialize
    it only at the declared episode boundary.
39. Compare saved action replays before running separate live closed-loop plants.
    Record first divergence, completion/terminal results and timing. P14/G6 covers
    the final demonstration and performance/quality disposition.
40. At session end, stop clients, save logs and run `shutdown -h now` through
    Linux. Wait for shutdown before removing board power.

This procedure review performed source/document inspection only. The Box image
and lab workstation were unavailable for direct inspection. No board test,
synthesis measurement, gate acceptance or hardware implementation is claimed.
