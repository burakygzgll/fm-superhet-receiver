# FM Band (88–108 MHz) RF Front-End, Superheterodyne Receiver & 24-Bit I2S ADC Board

A single-board **RF + Analog Mixed-Signal + Embedded 4-Layer PCB** combining an 88–108 MHz Chebyshev LC bandpass filter, a 50 Ω MMIC LNA (`MAR-6+`), an I2C-synthesized LO (`Si5351A`), a 10.7 MHz superheterodyne IF/FM demodulator (`SA605D`), a 22 kHz Butterworth Sallen-Key anti-aliasing filter (`OPA1656`), a 24-bit I2S audio ADC (`PCM1808`), and an onboard `ESP32-S3-WROOM-1` (Wi-Fi/BLE disabled in firmware) streaming live 24-bit audio over USB-C for real-time Python FFT analysis.

![3D Top Render](kicad/fab_jlcpcb/Proje1B_3D_Top.png)

---

## Key Engineering Highlights

| Domain | Architecture & Verified Performance | Tool / Verification |
|---|---|---|
| **88–108 MHz 5th-Order LC BPF** | E12 standard SMD (`330/560/18 nH`, `8.2/4.7/150 pF`, $Q_L = 70$ @ 100 MHz): **IL = 1.74 dB** @ 98 MHz, **$S_{11} < -13.8\ \text{dB}$**, **48.7 dB** image rejection @ 66.6 MHz | Cadence AWR 22.1 |
| **MMIC LNA + 6 dB Pi-Pad** | Official Mini-Circuits `MAR-6+_16mA_Plus25.s2p` + Bias-Tee (`2.2 µH / 91 Ω`) + 6 dB Pi-pad (`150/39/150 Ω`): **+15.66 dB** gain (0.03 dB flatness), $S_{11} = -33.5\ \text{dB}$, $S_{22} = -50.3\ \text{dB}$, **$K_{\min} = 2.79$**, **$\mu_{1,\min} = 5.12$** (10 MHz–3 GHz) | Cadence AWR 22.1 |
| **50 Ω → 1.5 kΩ Matching** | Absorbs `SA605D` `3.0 pF` input parasitic (`430 nH` + `2.7 pF`): **IL = 0.39 dB**, **$S_{11} = -19.1\ \text{dB}$** @ 98 MHz | Cadence AWR 22.1 |
| **Cascaded RF Front-End** | End-to-end 50 Ω Antenna → 1.5 kΩ Mixer: **+13.54 dB** @ 98 MHz, Antenna **$S_{11} < -13.59\ \text{dB}$**, Reverse Isolation **$S_{12} < -32.4\ \text{dB}$**; Hybrid Low/High-Side LO (`>102 MHz` HS) yields **39.6 dB** upper-band image rejection | Cadence AWR 22.1 |
| **22 kHz Anti-Aliasing Filter** | Single `+5V_ANA` (`VREF = 2.5 V`), 2nd-order Butterworth Sallen-Key (`OPA1656`, `4.7 kΩ / 2.2 nF / 1.1 nF`): **$f_c = 21.77\ \text{kHz}$**, integrated noise **$1.97\ \mu\text{V}_{\text{rms}}$** (**114.6 dB SNR** vs. 3.0 Vpp `PCM1808` FS) | LTspice 26.0.2 |
| **4-Layer PCB (`100 × 80 mm`)** | JLCPCB `JLC04161H-7628` (`0.362 mm` 50 Ω microstrip), unbroken `In1.Cu` Solid GND, 4 split power islands on `In2.Cu` (`+5V_RF`, `+5V_ANA`, `+3V3_LO`, `+3V3_DIG`), `39` GND fence vias, `Laird BMI-S-105` RF Shield Can, **0 ERC errors/warnings**, **0 unconnected nets**, **0 schematic parity** | KiCad 9.0.6 + Schemalyzer 220+ + Zonenberg 15-Cat |
| **Embedded & Live DSP** | `ESP32-S3` (Wi-Fi/BLE OFF) + `Si5351A` + `PCM1808` 24-bit I2S → USB-C CDC → Python 7-term Blackman-Harris FFT (**SNR = 97.85 dB**, **THD = −91.78 dB**, **SFDR = 93.75 dBc**, **ENOB = 14.79 bits** in synthetic verification) | PlatformIO + Python |

---

## Notable Design Decisions & Trade-Offs Solved

1. **Finite-$Q$ BPF Guard-Banding (AWR):** Ideal 88–108 MHz Chebyshev values suffered 3.8–7.6 dB insertion loss with $Q_L = 45$ inductors. Guard-banding the design to 84–112 MHz with standard E12 wirewound inductors ($Q_L = 70$) brought midband insertion loss down to **1.74 dB** with `< 0.6 dB` passband droop.
2. **Smart Hybrid LO Injection:** With Low-Side LO at 108 MHz, the image sits at 86.6 MHz (1.4 MHz below passband). Switching the `Si5351A` in firmware to High-Side LO (`f_RF + 10.7 MHz`) above 102 MHz shifts the image to 129.4 MHz, gaining **39.6 dB** rejection with zero hardware cost.
3. **Zero-Switching 4-Rail Linear PDN:** Pre-ferrite `2.2 µF` stability capacitors on all 4 LDOs (`MIC5219-5.0` ×2, `LP5907-3.3`, `NCP1117-3.3` SOT-223 for digital thermal margin) plus `FB1–FB4` Pi-filters and `1A PTC + SS34 + SMBJ15A` input protection.
4. **Modular VNA & IF Testability:** Dedicated 0 Ω bridge (`R5`/`R6`) with SMA VNA test port (`J2`) to characterize the RF front-end independently, plus a 10.7 MHz IF SMA tap (`J3`) and 10 gold test points (`TP1–TP10`).

---

## Verification Visuals

### Cadence AWR 22.1 — RF Front-End Simulation Results

| 88–108 MHz 5th-Order BPF (`Ideal` vs. `Real Q=70` E12) | Full Cascaded RF Chain (`S21`, `S11`, `S22`, `S12`) |
|---|---|
| ![BPF S11/S21](docs/awr_graphs/G1_BPF_Ideal_vs_RealQ.png) | ![Full RF Chain](docs/awr_graphs/G6_Full_RF_FrontEnd_Chain.png) |

| `MAR-6+` MMIC LNA + 6 dB Pi-Pad S-Parameters | Broadband Stability (`K > 2.79`, `μ1 > 5.12`, 10 MHz–3 GHz) |
|---|---|
| ![LNA S-Params](docs/awr_graphs/G2_LNA_MAR6_SParams.png) | ![LNA Stability](docs/awr_graphs/G3_LNA_Stability_3GHz.png) |

---

### KiCad 9 Hierarchical Schematics (5 Sub-Sheets)

Full printable vector schematic set: **[`Proje1B_Schematics.pdf`](kicad/fab_jlcpcb/Proje1B_Schematics.pdf)**

#### Sheet 1 — RF Front-End (88–108 MHz BPF, `MAR-6+` LNA, 50 Ω → 1.5 kΩ Match & VNA Tap)
![Sheet 1 RF Front-End](kicad/fab_jlcpcb/sch_svg/Proje1B_FM_Receiver_ADC-01_RF_FrontEnd.svg)

<details>
<summary><strong>Expand Remaining Schematic Sheets (Root Hierarchy + Sheets 2–5)</strong></summary>

#### Root — System Block Hierarchy
![Root Sheet](kicad/fab_jlcpcb/sch_svg/Proje1B_FM_Receiver_ADC.svg)

#### Sheet 2 — `Si5351A` Local Oscillator, `SA605D` Mixer & 10.7 MHz IF Demodulator
![Sheet 2 LO Mixer IF](kicad/fab_jlcpcb/sch_svg/Proje1B_FM_Receiver_ADC-02_LO_Mixer_IF.svg)

#### Sheet 3 — `OPA1656` 22 kHz Butterworth AAF, `PCM1808` 24-Bit I2S ADC & Audio Out
![Sheet 3 Analog ADC Audio](kicad/fab_jlcpcb/sch_svg/Proje1B_FM_Receiver_ADC-03_Analog_ADC_Audio.svg)

#### Sheet 4 — `ESP32-S3-WROOM-1`, USB-C, OLED & Rotary Encoder UI
![Sheet 4 MCU UI USB](kicad/fab_jlcpcb/sch_svg/Proje1B_FM_Receiver_ADC-04_MCU_UI_USB.svg)

#### Sheet 5 — 4-Rail Linear PDN (`+5V_RF`, `+5V_ANA`, `+3V3_LO`, `+3V3_DIG`) & Input Protection
![Sheet 5 Power PDN](kicad/fab_jlcpcb/sch_svg/Proje1B_FM_Receiver_ADC-05_Power_PDN.svg)

</details>

---

### 24-Bit I2S FFT / SNR / THD / SFDR Verification
![FFT Verification](docs/phase4_fft_demo_verification.png)

### 4-Layer PCB Bottom View (Unbroken Solid Reference Plane Architecture)
![3D Bottom Render](kicad/fab_jlcpcb/Proje1B_3D_Bottom.png)

---

## Repository Structure

```text
01b-fm-band-lna-adc-pcb/
├── DESIGN_SPEC.md                          # Locked system architecture & stack-up
├── awr/
│   ├── Proje1B_FM_FrontEnd.emp             # Cadence AWR 22.1 project (6 schematics, 6 graphs)
│   └── models/MAR-6+/                      # Official Mini-Circuits MAR-6+ S2P Touchstone files
├── ltspice/                                # 22 kHz Butterworth Sallen-Key AC, Noise, Transient decks
├── kicad/
│   ├── Proje1B_FM_Receiver_ADC.kicad_pro   # KiCad 9.0.6 4-layer project (Root + 5 sub-sheets)
│   ├── Proje1B.kicad_sym / Proje1B.pretty/ # Local graphical symbols & custom RF footprints (WW107, 4-SMD)
│   └── fab_jlcpcb/                         # Production Gerbers, PTH/NPTH Drills, BOM, CPL, PDF, 3D PNGs
├── firmware/                               # PlatformIO ESP32-S3 firmware (Si5351A + PCM1808 + OLED + EC11)
├── scripts/
│   ├── rf_link_budget.py                   # Cascaded NF/IIP3/SFDR link budget & microstrip calculator
│   └── live_fft_analyzer.py                # USB-C 24-bit I2S FFT / SNR / THD / SFDR / ENOB analyzer
├── bom/BOM_phase1.md                       # Verified local/global stock BOM & cost breakdown (~$47)
└── docs/                                   # Phase 1–4 reports, Schemalyzer 220+ & Zonenberg PCB reviews
```

---

## Quick Start (Live FFT Analyzer)

```bash
# Offline 24-bit synthetic verification (models PCM1808 + OPA1656 AAF)
python scripts/live_fft_analyzer.py --demo --save docs/phase4_fft_demo_verification.png

# Live hardware capture over ESP32-S3 USB-C CDC
python scripts/live_fft_analyzer.py --port COM5 --tune 98.4 --frames 16 --save docs/measured_fft.png
```

---

## Hardware Status & Bench Validation Plan

> **Status: Design Complete — Scheduled for PCB Fabrication & Physical Bench Testing**
>
> This board is not a simulation-only exercise: the JLCPCB 4-layer fabrication pack (`kicad/fab_jlcpcb/`) is ready to be ordered, hand-assembled, and physically tested on the bench. Planned hardware bring-up and characterization (detailed in [`docs/phase4_bringup_and_test_plan.md`](docs/phase4_bringup_and_test_plan.md)) include:
> - Staged 4-rail LDO power-up and thermal/ripple verification (`TP1–TP10`),
> - Standalone RF front-end VNA S-parameter sweep (`S11`/`S21`, 88–108 MHz) via `J1` → `J2` (0 Ω bridge),
> - 10.7 MHz IF & `Si5351A` hybrid Low/High-Side LO spectrum verification on `J3`,
> - Live over-the-air FM reception and 24-bit I2S USB-C FFT (`SNR`/`THD`/`SFDR`/`ENOB`) measurement.
>
> Real bench measurements and photos will be appended to this repository after assembly and bring-up.

---

## AI-Assisted Engineering Workflow & Transparency

This project is also a **new, experimental test** exploring **minimal, targeted AI assistance** in hardware engineering—using **Google Antigravity** strictly as a supporting tool while keeping core RF/analog design work human-driven:

- **Manual Core Engineering:** All **Cadence AWR 22.1** RF simulations (BPF finite-$Q$ sweeps, `MAR-6+` S2P stability/gain analysis, Smith Chart matching) and **KiCad 9.0.6** schematic capture, component placement, and RF-critical microstrip layout were performed manually (with the **Freerouting** plugin used only for non-RF digital/control trace routing).
- **Minimal AI Scope (Python, LTspice, Reviews & BOM):**
  - **Python Tooling & Firmware Scaffold:** Helper Python scripts (`rf_link_budget.py`, `live_fft_analyzer.py`) and the `ESP32-S3` firmware scaffold were authored with AI assistance in Google Antigravity and verified deterministically.
  - **`ltspice` MCP (LTspice 26.0.2):** AI-assisted netlist verification and parallel AC, Noise, and Transient simulation of the `OPA1656` 22 kHz Butterworth Sallen-Key anti-aliasing filter.
  - **AI-Assisted Design Reviews:** Automated pre-fabrication review passes using the **Schemalyzer 220+** schematic audit checklist and the **Zonenberg 15-category / 42 Pre-Fab** PCB layout review methodology.
  - **`e-komponent` & `ozdisan` MCPs:** Live supplier stock and pricing verification for hand-solderable SMD components (`BOM_phase1.md`).

