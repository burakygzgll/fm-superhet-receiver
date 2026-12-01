<div align="center">

# FM Band (88–108 MHz) Superheterodyne Receiver & 24-Bit I2S ADC

**Single-board 4-layer RF + Analog Mixed-Signal + Embedded PCB: 88–108 MHz Chebyshev BPF, `MAR-6+` MMIC LNA, `Si5351A` hybrid LO, `SA605D` 10.7 MHz superheterodyne demodulator, `OPA1656` AAF, `PCM1808` 24-bit ADC, and `ESP32-S3` USB-C live FFT streaming.**

[English](README.md) · [Türkçe](README.tr.md)

![Cadence AWR](https://img.shields.io/badge/Cadence-AWR%2022.1-E60000?style=flat-square)
![LTspice](https://img.shields.io/badge/LTspice-26.0.2-0067B9?style=flat-square)
![KiCad](https://img.shields.io/badge/KiCad-9.0.6-314CB0?style=flat-square&logo=kicad&logoColor=white)
![ESP32-S3](https://img.shields.io/badge/MCU-ESP32--S3-E7352C?style=flat-square)
![Status](https://img.shields.io/badge/Status-Fab--Ready%20%2F%20Pre--Bringup-brightgreen?style=flat-square)
[![License](https://img.shields.io/badge/License-MIT%20%2F%20CERN--OHL--P%20v2-blue?style=flat-square)](LICENSE)

<br />

<img src="kicad/fab_jlcpcb/Proje1B_3D_Top.png" alt="FM Superheterodyne Receiver 4-Layer PCB 3D Top Render" width="760" />

</div>

---

<details>
<summary><b>Table of Contents</b></summary>

- [Overview](#overview)
- [Key Engineering Specifications](#key-engineering-specifications)
- [System Architecture](#system-architecture)
- [Notable Design Decisions & Trade-Offs](#notable-design-decisions--trade-offs)
- [Simulation & Analysis (Cadence AWR & LTspice)](#simulation--analysis-cadence-awr--ltspice)
- [Hardware Design (Schematics & 4-Layer PCB)](#hardware-design-schematics--4-layer-pcb)
- [Digital Signal Processing (24-Bit I2S FFT)](#digital-signal-processing-24-bit-i2s-fft)
- [Repository Structure](#repository-structure)
- [Getting Started & Reproduction](#getting-started--reproduction)
- [Hardware Status & Bench Validation Plan](#hardware-status--bench-validation-plan)
- [AI-Assisted Workflow Transparency](#ai-assisted-workflow-transparency)
- [License](#license)
- [Contact](#contact)

</details>

## Overview

This repository contains the complete RF simulation, analog filter verification, 4-layer KiCad 9 PCB fabrication package, `ESP32-S3` firmware, and Python live FFT analyzer for a **single-board 88–108 MHz FM superheterodyne receiver with 24-bit digital audio capture**.

The signal chain integrates a finite-$Q$ 5th-order Chebyshev LC bandpass filter, a 50 Ω MMIC LNA (`MAR-6+`), an I2C-synthesized local oscillator (`Si5351A`) with firmware-controlled hybrid Low/High-Side injection, a 10.7 MHz IF/FM demodulator (`SA605D`), a 22 kHz Butterworth Sallen-Key anti-aliasing filter (`OPA1656`), a 24-bit I2S audio ADC (`PCM1808`), and an onboard `ESP32-S3-WROOM-1` (Wi-Fi/BLE disabled in firmware to preserve RF noise floor) streaming real-time 24-bit audio frames over USB-C.

## Key Engineering Specifications

| Domain | Architecture & Verified Performance | Tool / Verification |
| :--- | :--- | :--- |
| **88–108 MHz 5th-Order LC BPF** | E12 standard SMD (`330/560/18 nH`, `8.2/4.7/150 pF`, $Q_L = 70$ @ 100 MHz): **IL = 1.74 dB** @ 98 MHz, **$S_{11} < -13.8\ \text{dB}$**, **48.7 dB** image rejection @ 66.6 MHz | Cadence AWR 22.1 |
| **MMIC LNA + 6 dB Pi-Pad** | Official Mini-Circuits `MAR-6+_16mA_Plus25.s2p` + Bias-Tee (`2.2 µH / 91 Ω`) + 6 dB Pi-pad (`150/39/150 Ω`): **+15.66 dB** gain (`0.03 dB` flatness), $S_{11} = -33.5\ \text{dB}$, $S_{22} = -50.3\ \text{dB}$, **$K_{\min} = 2.79$**, **$\mu_{1,\min} = 5.12$** (`10 MHz–3 GHz`) | Cadence AWR 22.1 |
| **50 Ω → 1.5 kΩ Matching** | Absorbs `SA605D` `3.0 pF` input parasitic (`430 nH` + `2.7 pF`): **IL = 0.39 dB**, **$S_{11} = -19.1\ \text{dB}$** @ 98 MHz | Cadence AWR 22.1 |
| **Cascaded RF Front-End** | End-to-end `50 Ω` Antenna → `1.5 kΩ` Mixer: **+13.54 dB** @ 98 MHz, Antenna **$S_{11} < -13.59\ \text{dB}$**, Reverse Isolation **$S_{12} < -32.4\ \text{dB}$**; Hybrid LO (`>102 MHz` HS) yields **39.6 dB** upper-band image rejection | Cadence AWR 22.1 |
| **22 kHz Anti-Aliasing Filter** | Single `+5V_ANA` (`VREF = 2.5 V`), 2nd-order Butterworth Sallen-Key (`OPA1656`, `4.7 kΩ / 2.2 nF / 1.1 nF`): **$f_c = 21.77\ \text{kHz}$**, integrated noise **$1.97\ \mu\text{V}_{\text{rms}}$** (**114.6 dB SNR** vs. `3.0 Vpp` `PCM1808` FS) | LTspice 26.0.2 |
| **4-Layer PCB (`100 × 80 mm`)** | JLCPCB `JLC04161H-7628` (`0.362 mm` 50 Ω microstrip), unbroken `In1.Cu` Solid GND, 4 split power islands on `In2.Cu` (`+5V_RF`, `+5V_ANA`, `+3V3_LO`, `+3V3_DIG`), `39` GND fence vias, `Laird BMI-S-105` RF Shield Can, **0 ERC errors/warnings**, **0 unconnected nets** | KiCad 9.0.6 + Schemalyzer 220+ + Zonenberg 15-Cat |
| **Embedded & Live DSP** | `ESP32-S3` (Wi-Fi/BLE OFF) + `Si5351A` + `PCM1808` 24-bit I2S → USB-C CDC → Python 7-term Blackman-Harris FFT (**SNR = 97.85 dB**, **THD = −91.78 dB**, **SFDR = 93.75 dBc**, **ENOB = 14.79 bits** in synthetic verification) | PlatformIO + Python |

## System Architecture

```mermaid
flowchart LR
    ANT["SMA 50 Ω Antenna (J1)"] --> BPF["5th-Order LC BPF (88–108 MHz)"]
    BPF --> LNA["MAR-6+ MMIC LNA + 6 dB Pi-Pad"]
    LNA --> MATCH["50 Ω → 1.5 kΩ Match + VNA Tap (J2)"]
    MATCH --> MIX["SA605D Mixer & 10.7 MHz IF Demod"]
    LO["Si5351A Hybrid LO (I2C)"] --> MIX
    MIX --> AAF["OPA1656 22 kHz Sallen-Key AAF"]
    AAF --> ADC["PCM1808 24-Bit I2S ADC"]
    ADC --> MCU["ESP32-S3-WROOM-1 (Wi-Fi/BLE OFF)"]
    MCU --> USB["USB-C CDC → Python Live FFT"]
```

## Notable Design Decisions & Trade-Offs

1. **Finite-$Q$ BPF Guard-Banding (AWR):** Ideal 88–108 MHz Chebyshev values suffered `3.8–7.6 dB` insertion loss with $Q_L = 45$ inductors. Guard-banding to `84–112 MHz` with standard E12 wirewound inductors ($Q_L = 70$) reduced midband insertion loss to **1.74 dB** with `< 0.6 dB` passband droop.
2. **Smart Hybrid LO Injection:** With Low-Side LO at 108 MHz, the image sits at 86.6 MHz (`1.4 MHz` below passband). Switching the `Si5351A` in firmware to High-Side LO ($f_{\text{RF}} + 10.7\ \text{MHz}$) above 102 MHz shifts the image to 129.4 MHz, gaining **39.6 dB** rejection with zero hardware cost.
3. **Zero-Switching 4-Rail Linear PDN:** Pre-ferrite `2.2 µF` stability capacitors on all 4 LDOs (`MIC5219-5.0` ×2, `LP5907-3.3`, `NCP1117-3.3` SOT-223 for digital thermal margin) plus `FB1–FB4` Pi-filters and `1A PTC + SS34 + SMBJ15A` input protection.
4. **Modular VNA & IF Testability:** Dedicated `0 Ω` bridge (`R5`/`R6`) with SMA VNA test port (`J2`) to characterize the RF front-end independently, plus a `10.7 MHz` IF SMA tap (`J3`) and 10 gold test points (`TP1–TP10`).

## Simulation & Analysis (Cadence AWR & LTspice)

### Cadence AWR 22.1 — RF Front-End S-Parameters & Stability

| 88–108 MHz 5th-Order BPF (`Ideal` vs. `Real Q=70` E12) | Full Cascaded RF Chain (`S21`, `S11`, `S22`, `S12`) |
| :---: | :---: |
| <img src="docs/awr_graphs/G1_BPF_Ideal_vs_RealQ.png" alt="BPF S11/S21" width="420" /> | <img src="docs/awr_graphs/G6_Full_RF_FrontEnd_Chain.png" alt="Full RF Chain" width="420" /> |

| `MAR-6+` MMIC LNA + 6 dB Pi-Pad S-Parameters | Broadband Stability ($K > 2.79$, $\mu_1 > 5.12$, `10 MHz–3 GHz`) |
| :---: | :---: |
| <img src="docs/awr_graphs/G2_LNA_MAR6_SParams.png" alt="LNA S-Params" width="420" /> | <img src="docs/awr_graphs/G3_LNA_Stability_3GHz.png" alt="LNA Stability" width="420" /> |

## Hardware Design (Schematics & 4-Layer PCB)

### KiCad 9 Hierarchical Schematics (Root + 5 Sub-Sheets)

> Full printable vector schematic set: **[`kicad/fab_jlcpcb/Proje1B_Schematics.pdf`](kicad/fab_jlcpcb/Proje1B_Schematics.pdf)**

#### Sheet 1 — RF Front-End (88–108 MHz BPF, `MAR-6+` LNA, 50 Ω → 1.5 kΩ Match & VNA Tap)

<p align="center">
  <img src="kicad/fab_jlcpcb/sch_svg/Proje1B_FM_Receiver_ADC-01_RF_FrontEnd.svg" alt="Sheet 1 RF Front-End Schematic" width="850" />
</p>

<details>
<summary><b>Expand Remaining Schematic Sheets (Root Hierarchy + Sheets 2–5)</b></summary>

#### Root — System Block Hierarchy
<img src="kicad/fab_jlcpcb/sch_svg/Proje1B_FM_Receiver_ADC.svg" alt="Root Schematic Sheet" width="850" />

#### Sheet 2 — `Si5351A` Local Oscillator, `SA605D` Mixer & 10.7 MHz IF Demodulator
<img src="kicad/fab_jlcpcb/sch_svg/Proje1B_FM_Receiver_ADC-02_LO_Mixer_IF.svg" alt="Sheet 2 LO Mixer IF" width="850" />

#### Sheet 3 — `OPA1656` 22 kHz Butterworth AAF, `PCM1808` 24-Bit I2S ADC & Audio Out
<img src="kicad/fab_jlcpcb/sch_svg/Proje1B_FM_Receiver_ADC-03_Analog_ADC_Audio.svg" alt="Sheet 3 Analog ADC Audio" width="850" />

#### Sheet 4 — `ESP32-S3-WROOM-1`, USB-C, OLED & Rotary Encoder UI
<img src="kicad/fab_jlcpcb/sch_svg/Proje1B_FM_Receiver_ADC-04_MCU_UI_USB.svg" alt="Sheet 4 MCU UI USB" width="850" />

#### Sheet 5 — 4-Rail Linear PDN (`+5V_RF`, `+5V_ANA`, `+3V3_LO`, `+3V3_DIG`) & Input Protection
<img src="kicad/fab_jlcpcb/sch_svg/Proje1B_FM_Receiver_ADC-05_Power_PDN.svg" alt="Sheet 5 Power PDN" width="850" />

</details>

### PCB Layout & 3D Renders

| 3D Top View (RF Shield Can & Layout) | 3D Bottom View (Unbroken Reference Architecture) |
| :---: | :---: |
| <img src="kicad/fab_jlcpcb/Proje1B_3D_Top.png" alt="PCB 3D Top" width="420" /> | <img src="kicad/fab_jlcpcb/Proje1B_3D_Bottom.png" alt="PCB 3D Bottom" width="420" /> |

| 2D Top Copper & Silkscreen (`F.Cu`) | 2D Bottom Copper & Silkscreen (`B.Cu`) |
| :---: | :---: |
| <img src="kicad/fab_jlcpcb/Proje1B_PCB_Top.svg" alt="PCB 2D Top" width="420" /> | <img src="kicad/fab_jlcpcb/Proje1B_PCB_Bottom.svg" alt="PCB 2D Bottom" width="420" /> |

### Stackup & Fabrication Specs

| Property | Value |
| :--- | :--- |
| EDA Tool | KiCad 9.0.6 |
| Board Dimensions & Stackup | `100 × 80 mm`, 4-Layer JLCPCB `JLC04161H-7628` (`Signal / Solid GND / 4 Split Power Islands / Signal`) |
| Controlled Impedance | `0.362 mm` `50 Ω` microstrip on `F.Cu` over `In1.Cu` GND |
| RF Isolation | `Laird BMI-S-105` RF shield can + `39` GND fence vias |
| Bill of Materials & CPL | [`bom/BOM_phase1.md`](bom/BOM_phase1.md) (~$47 BOM) · [`kicad/fab_jlcpcb/Proje1B_BOM.csv`](kicad/fab_jlcpcb/Proje1B_BOM.csv) · [`kicad/fab_jlcpcb/Proje1B_CPL.csv`](kicad/fab_jlcpcb/Proje1B_CPL.csv) |
| Gerbers & Drills | [`kicad/fab_jlcpcb/gerbers/`](kicad/fab_jlcpcb/gerbers/) |

## Digital Signal Processing (24-Bit I2S FFT)

<p align="center">
  <img src="docs/phase4_fft_demo_verification.png" alt="24-Bit I2S FFT SNR THD SFDR Verification" width="760" />
</p>

## Repository Structure

```text
fm-superhet-receiver/
├── DESIGN_SPEC.md                          # Locked system architecture & stack-up
├── README.md                               # English documentation
├── README.tr.md                            # Turkish documentation
├── awr/
│   ├── Proje1B_FM_FrontEnd.emp             # Cadence AWR 22.1 project (6 schematics, 6 graphs)
│   └── models/MAR-6+/                      # Official Mini-Circuits MAR-6+ S2P Touchstone files
├── ltspice/                                # 22 kHz Butterworth Sallen-Key AC, Noise, Transient decks
├── kicad/
│   ├── Proje1B_FM_Receiver_ADC.kicad_pro   # KiCad 9.0.6 4-layer project (Root + 5 sub-sheets)
│   ├── Proje1B.kicad_sym / Proje1B.pretty/ # Local graphical symbols & custom RF footprints
│   └── fab_jlcpcb/                         # Production Gerbers, Drills, BOM, CPL, PDF, 2D SVGs, 3D PNGs
├── firmware/                               # PlatformIO ESP32-S3 firmware (Si5351A + PCM1808 + OLED + EC11)
├── scripts/
│   ├── rf_link_budget.py                   # Cascaded NF/IIP3/SFDR link budget & microstrip calculator
│   └── live_fft_analyzer.py                # USB-C 24-bit I2S FFT / SNR / THD / SFDR / ENOB analyzer
├── bom/BOM_phase1.md                       # Verified local/global stock BOM & cost breakdown (~$47)
└── docs/                                   # Phase 1–4 reports, AWR graphs, Schemalyzer & Zonenberg reviews
```

## Getting Started & Reproduction

```bash
# Offline 24-bit synthetic verification (models PCM1808 + OPA1656 AAF)
python scripts/live_fft_analyzer.py --demo --save docs/phase4_fft_demo_verification.png

# Live hardware capture over ESP32-S3 USB-C CDC
python scripts/live_fft_analyzer.py --port COM5 --tune 98.4 --frames 16 --save docs/measured_fft.png
```

- **Firmware (`ESP32-S3`):** Open `firmware/` in PlatformIO and run `pio run -t upload`.
- **RF & Analog Simulations:** Open `awr/Proje1B_FM_FrontEnd.emp` in Cadence AWR 22.1 or run the `.cir` decks in `ltspice/` with LTspice 26.x.

## Hardware Status & Bench Validation Plan

> **Status: Design Complete — Scheduled for PCB Fabrication & Physical Bench Testing**
>
> Planned hardware bring-up and characterization (detailed in [`docs/phase4_bringup_and_test_plan.md`](docs/phase4_bringup_and_test_plan.md)):
> - [ ] Staged 4-rail LDO power-up and thermal/ripple verification (`TP1–TP10`).
> - [ ] Standalone RF front-end VNA S-parameter sweep (`S11`/`S21`, `88–108 MHz`) via `J1` → `J2` (`0 Ω` bridge).
> - [ ] `10.7 MHz` IF & `Si5351A` hybrid Low/High-Side LO spectrum verification on `J3`.
> - [ ] Live over-the-air FM reception and 24-bit I2S USB-C FFT (`SNR`/`THD`/`SFDR`/`ENOB`) measurement.

## AI-Assisted Workflow Transparency

This project explores **minimal, targeted AI assistance** in hardware engineering—using **Google Antigravity** strictly as a supporting tool while keeping core RF/analog design work human-driven:

- **Manual Core Engineering:** All **Cadence AWR 22.1** RF simulations (BPF finite-$Q$ sweeps, `MAR-6+` S2P stability/gain analysis, Smith Chart matching) and **KiCad 9.0.6** schematic capture, component placement, and RF-critical microstrip layout (with **Freerouting** used only for non-RF digital/control traces).
- **Minimal AI Scope:** Python helper scripts (`rf_link_budget.py`, `live_fft_analyzer.py`), `ESP32-S3` firmware scaffold, `ltspice` MCP netlist verification of the `OPA1656` AAF, **Schemalyzer 220+** / **Zonenberg 15-category** pre-fab audits, and live BOM stock/pricing lookup via `e-komponent` & `ozdisan` MCPs.

## License

- **Hardware / Schematics / PCB / RF & Circuit Models (`kicad/`, `awr/`, `ltspice/`, `bom/`):** Licensed under the **CERN Open Hardware Licence Version 2 — Permissive (CERN-OHL-P v2)**. See [LICENSE-HARDWARE](LICENSE-HARDWARE).
- **Firmware, Scripts & Documentation (`firmware/`, `scripts/`):** Licensed under the **MIT License**. See [LICENSE](LICENSE).

## Contact

**Burak Yağız Güllü** — [LinkedIn](https://www.linkedin.com/in/gulluburakyagiz/) · [GitHub](https://github.com/burakygzgll) · `gulluburakyagiz@gmail.com`
