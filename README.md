# Task 19 — VSDBabySoC: Gate-Level Simulation and Multi-Corner STA

**Student:** Vidya Shree  
**GitHub:** [vaishno311004-sketch](https://github.com/vaishno311004-sketch)

## Results at a glance

| Focus corner | Setup slack | Hold slack | WNS | TNS |
|---|---:|---:|---:|---:|
| `ff_n40C_1v65`, reference | 0.9603 ns | 0.2551 ns | 0 ns | 0 ns |
| `ff_n40C_1v65`, assigned | **3.9603 ns** | **0.2351 ns** | **0 ns** | **0 ns** |

**13 corners compared · 4 plots · 5 original handwritten photographs.**


> **Reproduction note:** The original 17 MB DAC GDS and 13 MB TT Liberty file are stored losslessly in split compressed parts. From the repository root, run `bash dependencies/restore.sh` to restore both original paths and verify their SHA-256 checksums. The required reports, scripts, netlist, waveforms and graphs are already available directly.

## Objective

To verify the functional behavior of VSDBabySoC before and after synthesis, perform static timing analysis (STA) of the same TT-synthesized netlist across 13 SKY130 process, voltage and temperature (PVT) corners, predict the effect of changing clock constraints, and compare the prediction with measured timing results.

## Assigned parameters

| Parameter | Value |
|---|---|
| Standard-cell library used for synthesis | `sky130_fd_sc_hd__tt_025C_1v80.lib` |
| Clock source | `pll/CLK` |
| Reference clock period | 10 ns |
| Assigned clock period | 13.25 ns |
| Setup uncertainty | 0.25 ns |
| Hold uncertainty | 0.02 ns |
| Focus corner | `ff_n40C_1v65` |
| Simulation checkpoint | 56.11 µs = 56,110 ns |
| Number of required corners | 13 |

**Tools:** Ubuntu, Yosys, Icarus Verilog, GTKWave, OpenSTA 3.2.0 (796cda403f), Python 3 and Matplotlib.

## GLS and STA flow

The RTL and testbench are simulated to generate the reference waveform. Yosys maps the RTL to SKY130 standard cells using the TT library. The synthesized netlist is then used for gate-level simulation (GLS) with the standard-cell Verilog models and for STA with the corner-specific Liberty files and SDC constraints.

**Compulsory hand-drawn flow diagram:** [Photo of the paper drawing](task19/handwritten/flow_diagram.jpg).


![Hand-drawn GLS and STA flow diagram](task19/handwritten/flow_diagram.jpg)

## Step 1 — Synthesis and gate-level simulation

### 1.1 Synthesis

The existing VSDBabySoC netlist was synthesized using Yosys and the TT library. The synthesis script performs technology mapping with `dfflibmap` and ABC, followed by flattening and netlist generation. The unchanged synthesized netlist was used for all reference and assigned STA runs.

- [Original Yosys script](src/script/yosys.ys)
- [RTL top module](src/module/vsdbabysoc.v)
- [Original testbench](src/module/testbench.v)
- [Synthesized netlist](output/synth/vsdbabysoc.synth.v)

To reproduce GLS from the project root, using the existing synthesized netlist:

```bash
mkdir -p task19/waveforms
iverilog -o task19/waveforms/post_synth_sim.out \
  -DPOST_SYNTH_SIM -DFUNCTIONAL '-DUNIT_DELAY=#1' \
  src/module/testbench.v \
  -I src/include -I src/module -I src/gls_model -I output/synth
(cd task19/waveforms && vvp post_synth_sim.out)
```

The pre-synthesis simulation uses the RTL and compiled TLV files; the original project Makefile provides the pre-synthesis simulation target.

```bash
gtkwave output/pre_synth_sim/pre_synth_sim.vcd
gtkwave task19/waveforms/post_synth_sim.vcd
```

Open these in separate terminals and inspect the same signals at the assigned checkpoint.

### 1.2 RTL versus GLS checkpoint comparison

| Signal | Pre-synthesis RTL | Post-synthesis GLS | Result |
|---|---:|---:|---|
| RV_TO_DAC[9:0] (hex) | 0x114 | 0x114 | Match |
| RV_TO_DAC (decimal) | 276 | 276 | Match |
| OUT | 0 | 0 | Match |

The displayed values match in the supplied waveforms near the assigned checkpoint. The RTL marker was at 56.1104 µs and the GLS marker at 56.1109 µs; both required signals appeared stable around 56.11 µs. Exact timestamp extraction from the VCD files has not yet been confirmed, so the evidence is a visual checkpoint comparison, not an exhaustive functional equivalence proof.

**Pre-synthesis waveform:**

![RTL waveform near 56.11 microseconds](task19/screenshots/rtl_checkpoint.webp)

**Post-synthesis waveform:**

![GLS waveform near 56.11 microseconds](task19/screenshots/gls_checkpoint.webp)

### 1.3 Initial X values and reset behavior

At the beginning of simulation, uninitialized registers can contain unknown (X) values. Reset and subsequent clock cycles initialize the design, allowing valid data to propagate. GLS may exhibit additional initialization differences or transition delays due to the standard-cell functional models and the unit-delay setting. These differences do not by themselves imply a functional mismatch.

![Initial RTL waveform](task19/screenshots/rtl_initial.webp)

![Post-initialization GLS waveform (500–1300 ns)](task19/screenshots/gls_initial.webp)

## Step 2 — Reference STA (10 ns)

The reference SDC contains only a clock constraint, with no clock uncertainty and no input/output delays:

```tcl
create_clock [get_pins {pll/CLK}] -name clk -period 10
```

OpenSTA loads one corner's standard-cell Liberty file, the PLL and DAC macro libraries, the original synthesized netlist, and the SDC. Both setup (maximum-delay) and hold (minimum-delay) paths are reported, together with setup WNS and TNS.

- [Reference SDC](task19/scripts/reference.sdc)
- [Common STA Tcl](task19/scripts/run_sta.tcl)
- [Reference automation script](task19/scripts/run_reference.sh)
- [Reference reports](task19/reports/reference/)
- [Reference focus-corner report](task19/reports/reference_ff_n40C_1v65.txt)

The installed PDK exposed 18 libraries, including CCS-noise variants. The runs covered all available libraries; the following table and the final plots select only the required 13 Day 19 corners in the specified order.

### Reference results (measured)

All timing metrics are in nanoseconds. Negative setup or hold slack indicates a timing violation. WNS is the worst negative setup slack (zero if no negative setup slack exists); TNS aggregates negative setup endpoint slack.

| PVT corner | Worst setup | Worst hold | WNS | TNS |
|---|---:|---:|---:|---:|
| tt_025C_1v80 | -0.0419 | 0.3096 | -0.0419 | -4.3450 |
| ff_100C_1v65 | 1.3464 | 0.2491 | 0.0000 | 0.0000 |
| ff_100C_1v95 | 2.7659 | 0.1960 | 0.0000 | 0.0000 |
| ff_n40C_1v56 | -0.0622 | 0.2915 | -0.0622 | -8.0679 |
| **ff_n40C_1v65** | **0.9603** | **0.2551** | **0.0000** | **0.0000** |
| ff_n40C_1v76 | 1.8565 | 0.2243 | 0.0000 | 0.0000 |
| ss_100C_1v40 | -14.4015 | 0.9053 | -14.4015 | -9215.7197 |
| ss_100C_1v60 | -7.5384 | 0.6420 | -7.5384 | -3904.4185 |
| ss_n40C_1v28 | -77.8905 | 1.8296 | -77.8905 | -40451.4297 |
| ss_n40C_1v35 | -46.5748 | 1.3475 | -46.5748 | -25919.9082 |
| ss_n40C_1v40 | -34.2707 | 1.1249 | -34.2707 | -19447.3887 |
| ss_n40C_1v44 | -28.3124 | 0.9909 | -28.3124 | -15705.5146 |
| ss_n40C_1v76 | -5.7641 | 0.5038 | -5.7641 | -2906.1963 |

At the reference period, 9 of the 13 required corners violate setup timing, while all 13 meet hold timing.

![Reference STA report snapshot](task19/screenshots/reference_sta.png)

## Step 3 — Handwritten predictions

For the focus corner `ff_n40C_1v65`, the measured reference setup slack is 0.9603 ns and hold slack is 0.2551 ns.

Assuming the same netlist, paths, ideal clock relationships and cell delays, the predicted setup slack is:

```text
New setup slack = Reference setup slack + (New period − Reference period) − Setup uncertainty
                = 0.9603 + (13.25 − 10) − 0.25
                = 3.9603 ns
```

For the same-edge hold check, the clock-period change does not affect the hold requirement; hold uncertainty tightens it:

```text
New hold slack = Reference hold slack − Hold uncertainty
               = 0.2551 − 0.02
               = 0.2351 ns
```

The expected setup-slack-versus-corner curve retains the reference curve's shape, shifted upward by 3.00 ns. The expected hold slack decreases uniformly by 0.02 ns. Both predicted focus-corner slacks are positive.

**Handwritten evidence:** [Prediction equations](task19/handwritten/prediction.jpg) and [predicted setup graph sketch](task19/handwritten/flow_diagram.jpg).

![Handwritten prediction equations](task19/handwritten/prediction.jpg)

**Correction to the original handwritten sheet:** the boxed hold result contains an arithmetic transcription error. The expression 0.2551 − 0.02 evaluates to **0.2351 ns**, which matches the measured result. The original photograph is preserved. The graph sketch is shown on the hand-drawn flow page.

The assignment requires this paper prediction before Step 4. The numerical prediction was calculated before the assigned STA results were supplied; completion of the paper work at that time has not been confirmed. The original photograph is included; the timing of the handwritten work is not independently verified.

## Step 4 — Assigned STA (13.25 ns)

The assigned constraints were:

```tcl
create_clock [get_pins {pll/CLK}] -name clk -period 13.25
set_clock_uncertainty -setup 0.25 [get_clocks clk]
set_clock_uncertainty -hold 0.02 [get_clocks clk]
```

The same netlist was analyzed, changing only the SDC constraints relative to the reference run.

- [Assigned SDC](task19/scripts/assigned.sdc)
- [Assigned automation script](task19/scripts/run_assigned.sh)
- [Assigned timing reports](task19/reports/assigned/)
- [Complete 13-corner comparison CSV](task19/graphs/sta_comparison.csv)

### Assigned results (measured, in ns)

| PVT corner | Worst setup | Worst hold | WNS | TNS |
|---|---:|---:|---:|---:|
| tt_025C_1v80 | 2.9581 | 0.2896 | 0.0000 | 0.0000 |
| ff_100C_1v65 | 4.3464 | 0.2291 | 0.0000 | 0.0000 |
| ff_100C_1v95 | 5.7659 | 0.1760 | 0.0000 | 0.0000 |
| ff_n40C_1v56 | 2.9378 | 0.2715 | 0.0000 | 0.0000 |
| **ff_n40C_1v65** | **3.9603** | **0.2351** | **0.0000** | **0.0000** |
| ff_n40C_1v76 | 4.8565 | 0.2043 | 0.0000 | 0.0000 |
| ss_100C_1v40 | -11.4015 | 0.8853 | -11.4015 | -6510.3911 |
| ss_100C_1v60 | -4.5384 | 0.6220 | -4.5384 | -1871.6808 |
| ss_n40C_1v28 | -74.8905 | 1.8096 | -74.8905 | -37505.2266 |
| ss_n40C_1v35 | -43.5748 | 1.3275 | -43.5748 | -23000.9102 |
| ss_n40C_1v40 | -31.2707 | 1.1049 | -31.2707 | -16528.6875 |
| ss_n40C_1v44 | -25.3124 | 0.9709 | -25.3124 | -12832.1016 |
| ss_n40C_1v76 | -2.7641 | 0.4838 | -2.7641 | -943.3405 |

### Comparison with the prediction

| Metric at focus corner | Reference | Predicted | Measured assigned | Absolute prediction error |
|---|---:|---:|---:|---:|
| Worst setup slack (ns) | 0.9603 | 3.9603 | 3.9603 | 0.0000 |
| Worst hold slack (ns) | 0.2551 | 0.2351 | 0.2351 | 0.0000 |

The prediction matches the measured values to the reported precision of four decimal places.

![Assigned STA report snapshot](task19/screenshots/assigned_sta.png)

### Four comparison graphs

Plots compare the reference and assigned runs on the same axes for the 13 required corners. [Python plotting script](task19/scripts/plot_sta.py).

#### 1. Worst setup slack vs corner

![Worst setup slack vs PVT corner](task19/graphs/setup_slack.png)

Setup slack increases by 3.00 ns at each corner. The TT and `ff_n40C_1v56` violations are eliminated; the seven required SS corners still violate setup timing.

#### 2. Worst hold slack vs corner

![Worst hold slack vs PVT corner](task19/graphs/hold_slack.png)

Hold slack decreases by 0.02 ns at every corner but remains positive throughout.

#### 3. Worst negative slack (WNS) vs corner

![Worst negative slack vs PVT corner](task19/graphs/wns.png)

WNS improves at the violating setup corners. Meeting setup timing implies WNS is zero, even when worst setup slack is positive.

#### 4. Total negative slack (TNS) vs corner

![Total negative slack vs PVT corner](task19/graphs/tns.png)

TNS becomes less negative at the remaining violating corners, reflecting reduced aggregate setup violations.

## Step 5 — Focus-corner deep dive: ff_n40C_1v65

The detailed assigned-constraint reports were generated using:

```tcl
report_checks -path_delay max -fields {slew cap input_pins fanout} -digits 4
report_checks -path_delay min -fields {slew cap input_pins fanout} -digits 4
```

- [Focus-corner Tcl script](task19/scripts/focus_corner.tcl)
- [Full measured setup and hold timing report](task19/reports/focus_corner_detailed.txt)

### 5.1 Worst setup path (maximum delay)

- Startpoint: `_10392_`, rising-edge flip-flop clocked by clk
- Endpoint: `_10042_`, rising-edge flip-flop clocked by clk
- Path group: clk; path type: max

| Instance / pin | Cell (SKY130 HD) | Incremental delay (ns) | Arrival (ns) | Fanout | Slew (ns) |
|---|---|---:|---:|---:|---:|
| `_10392_/Q` | dfxtp_1 | 4.1031 | 4.1031 | 253 | 5.6381 |
| `_8062_/A → Y` | clkinv_1 | 4.2707 | 8.3738 | 260 | 1.6027 |
| `_8767_/B1 → Y` | o211ai_1 | 0.5695 | 8.9433 | 1 | 0.2787 |
| `_10042_/D` | dfxtp_1 | 0.0000 | 8.9433 | — | 0.2787 |

Data arrival time = 4.1031 + 4.2707 + 0.5695 = **8.9433 ns**.  
Data required time = 13.25 − 0.25 − 0.0964 = **12.9036 ns**.  
Setup slack = 12.9036 − 8.9433 = **3.9603 ns (MET)**.

The launch flip-flop and inverter have fanouts of 253 and 260; their large loads contribute to the unusually long delays on this path. Clock network delays are ideal in this analysis.

![Hand-drawn worst setup path](task19/handwritten/setup_path.jpg)

The final combinational gate contributes 0.5695 ns, as shown in the calculation and detailed report.

![Detailed setup report snapshot](task19/screenshots/focus_setup.png)

### 5.2 Worst hold path (minimum delay)

- Startpoint: `_9423_`, rising-edge flip-flop clocked by clk
- Endpoint: `_10265_`, rising-edge flip-flop clocked by clk
- Path group: clk; path type: min

| Instance / pin | Cell (SKY130 HD) | Incremental delay (ns) | Arrival (ns) | Fanout |
|---|---|---:|---:|---:|
| `_9423_/Q` | dfxtp_1 | 0.2304 | 0.2304 | 1 |
| `_10265_/D` | dfxtp_1 | 0.0000 | 0.2304 | — |

The path has no intermediate combinational cells.

Data arrival time = **0.2304 ns**.  
Data required time = 0.02 + (−0.0247) = **−0.0047 ns**.  
Hold slack = 0.2304 − (−0.0047) = **0.2351 ns (MET)**.

The negative library hold-time value is taken directly from the reported timing model; it is not a hold violation.

![Hand-drawn worst hold path](task19/handwritten/hold_path.jpg)

The direct path has a launch clock-to-Q delay of 0.2304 ns, as shown in the calculation and detailed report.

![Detailed hold report snapshot](task19/screenshots/focus_hold.png)

## Step 6 — Think and answer

### Would synthesizing with the focus-corner library produce a different netlist and slack?

Potentially, yes. Yosys and ABC use the provided Liberty library for technology mapping, including timing characteristics and cell choices. The fast-fast library has different cell delays and slew/load behavior than the TT library. Re-synthesizing with it may change the selected cells, gate sizes, or mapped logic structure, and hence critical path delays and setup/hold slack. A different netlist or better slack is not guaranteed. Here the TT-synthesized netlist was held constant; only analysis libraries and constraints changed.

### Why does the hint repository's per-corner table show setup slack almost always just above zero?

A near-zero positive setup slack is consistent with choosing a clock period close to the minimum feasible period at each corner, or optimizing the design to just meet the target setup requirement. In a simple single-cycle register-to-register path, the minimum period is approximately the clock-to-Q delay plus combinational delay and setup time (with appropriate uncertainty and clock effects). If the period is only slightly larger, slack will be slightly positive. This is a plausible explanation for the table, not proof of the exact procedure used to generate it; the Day 19 loop itself does not explicitly show per-corner period adjustment. In this assignment the period is fixed across all corners, so STA shows the large delay differences caused by PVT conditions.

![Handwritten theory answers](task19/handwritten/theory_answers.jpg)

## Reproduction and source files

From the VSDBabySoC project root:

```bash
bash task19/scripts/run_reference.sh
# Complete the handwritten prediction before the assigned run.
bash task19/scripts/run_assigned.sh
python3 task19/scripts/plot_sta.py
~/OpenSTA-new/build/sta -exit task19/scripts/focus_corner.tcl
```

The local STA binary and SKY130 PDK paths in the scripts may need adjustment on another computer. The original OpenSTA 2.0.17 could not parse the generated netlist; upgrading to OpenSTA 3.2.0 resolved the parser errors. Separate [PLL](task19/lib/avsdpll.lib) and [DAC](task19/lib/avsddac.lib) Liberty copies were used after stripping full-line double-slash comments. The original netlist was retained for the successful STA runs; the unsuccessful converted netlist was not used.

| File or directory | Contents |
|---|---|
| [Yosys synthesis script](src/script/yosys.ys) | TT-library synthesis and mapping |
| [Testbench](src/module/testbench.v) | RTL and post-synthesis simulation |
| [scripts/](task19/scripts/) | SDC constraints, STA Tcl, run scripts and plotting code |
| [reports/reference/](task19/reports/reference/) | Reference corner reports |
| [reports/assigned/](task19/reports/assigned/) | Assigned corner reports |
| [Detailed report](task19/reports/focus_corner_detailed.txt) | Focus-corner analysis |
| [graphs/](task19/graphs/) | Four plots and comparison CSV |
| [screenshots/](task19/screenshots/) | RTL/GLS and STA screenshots |
| [handwritten/](task19/handwritten/) | Required paper photographs |

Avoid committing virtual environments, temporary conversion artifacts, executables and large VCD files. Preserve the required code, text reports, screenshots and graphs.

## Evidence status

- [x] Synthesized netlist and successful reference/assigned STA results.
- [x] All 13 required corners measured; all 104 CSV timing metrics match the 26 required original reports.
- [x] Focus-corner detailed setup and hold report generated.
- [x] Visual RTL/GLS comparison near 56.11 µs.
- [ ] Exact VCD timestamp independently verified at 56.11 µs.
- [x] Waveform screenshots and four report snapshots included.
- [x] Five original photographs of handwritten work included.
- [ ] Confirm the README images render and all linked code/reports are present on GitHub.

The STA report snapshots can be rendered from the saved report text using [this script](task19/scripts/report_snapshots.py). These are report renderings, not live terminal screenshots. Unchecked items indicate evidence or repository checks not yet confirmed; update them only after completing the corresponding work.

## Conclusion

At the focus corner, predicted and measured setup and hold slacks agree to four decimal places: 3.9603 ns and 0.2351 ns respectively.  
The longer clock period improves setup slack by 3.00 ns after setup uncertainty, while hold uncertainty reduces hold slack by 0.02 ns.  
Both timing checks meet the assigned requirement at the focus corner; seven required slow-slow corners retain setup violations and all 13 meet hold timing.  
RTL and GLS waveforms visibly agree near 56.11 µs, with RV_TO_DAC = 0x114 and OUT = 0; the exact VCD timestamp check remains to be confirmed.

## References

- [OpenSTA](https://github.com/The-OpenROAD-Project/OpenSTA)
- [Day 19 — STA and graph script reference](https://github.com/arunkpv/vsd-hdp/blob/main/docs/Day_19.md)
