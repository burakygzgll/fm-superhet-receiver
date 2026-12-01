"""
Proje 1B — FM Band (88–108 MHz) RF Front-End + Superheterodyne Receiver + 24-Bit I2S ADC
Faz 1 Sistem Hesaplayicisi:
  1. Cascaded RF Link Budget (Friis NF, Gain, IIP3, MDS, SFDR) — MAR-6+ vs SPF5189Z karsilastirmasi
  2. 88–108 MHz 5. Derece Chebyshev LC BPF (0.1 dB ripple) baslangic degerleri (AWR girisi)
  3. 50 Ohm -> 1.5 kOhm L-Network Empedans Uyumu (98 MHz, LNA -> SA605/SA615 Mikser)
  4. JLCPCB 4-Katman JLC04161H-7628 50 Ohm Mikroserit Genislik Hesabi (Hammerstad-Jensen)
  5. 22 kHz 2. Derece Butterworth Sallen-Key Anti-Aliasing Filtre (OPA1656 -> PCM1808)
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
DOCS.mkdir(exist_ok=True)


@dataclass
class Stage:
    name: str
    gain_db: float
    nf_db: float
    iip3_dbm: float


def db_to_lin(db: float) -> float:
    return 10.0 ** (db / 10.0)


def lin_to_db(lin: float) -> float:
    return 10.0 * math.log10(lin)


def cascade_rf(stages: list[Stage], bw_hz: float = 200e3) -> dict:
    """Computes cascaded gain, Friis noise figure, cascaded IIP3, MDS, and SFDR."""
    cum_gain_lin = 1.0
    cum_f_lin = 0.0
    inv_iip3_sum = 0.0
    rows = []

    for idx, st in enumerate(stages):
        g_lin = db_to_lin(st.gain_db)
        f_lin = db_to_lin(st.nf_db)
        iip3_mw = db_to_lin(st.iip3_dbm)

        if idx == 0:
            cum_f_lin = f_lin
        else:
            cum_f_lin += (f_lin - 1.0) / cum_gain_lin

        inv_iip3_sum += cum_gain_lin / iip3_mw
        cum_gain_lin *= g_lin

        rows.append(
            {
                "stage": st.name,
                "gain_db": st.gain_db,
                "nf_db": st.nf_db,
                "iip3_dbm": st.iip3_dbm,
                "cum_gain_db": lin_to_db(cum_gain_lin),
                "cum_nf_db": lin_to_db(cum_f_lin),
                "cum_iip3_dbm": lin_to_db(1.0 / inv_iip3_sum),
            }
        )

    total_gain_db = lin_to_db(cum_gain_lin)
    total_nf_db = lin_to_db(cum_f_lin)
    total_iip3_dbm = lin_to_db(1.0 / inv_iip3_sum)

    # Thermal noise floor at 290 K: -174 dBm/Hz
    noise_floor_dbm = -174.0 + 10.0 * math.log10(bw_hz) + total_nf_db
    # FM quieting threshold (~12 dB CNR in 200 kHz IF BW)
    fm_sensitivity_dbm = noise_floor_dbm + 12.0
    # Spurious-Free Dynamic Range: SFDR = (2/3) * (IIP3 - NoiseFloor)
    sfdr_db = (2.0 / 3.0) * (total_iip3_dbm - noise_floor_dbm)

    return {
        "rows": rows,
        "total_gain_db": total_gain_db,
        "total_nf_db": total_nf_db,
        "total_iip3_dbm": total_iip3_dbm,
        "noise_floor_dbm": noise_floor_dbm,
        "fm_sensitivity_dbm": fm_sensitivity_dbm,
        "sfdr_db": sfdr_db,
    }


def synthesize_chebyshev_5th_bpf(f_low: float = 88e6, f_high: float = 108e6, r0: float = 50.0):
    """5th-order 0.1 dB ripple Chebyshev LC BPF (series-first topology)."""
    g = [1.1468, 1.3712, 1.9750, 1.3712, 1.1468]  # 0.1 dB ripple N=5
    f0 = math.sqrt(f_low * f_high)
    bw = f_high - f_low
    w0 = 2.0 * math.pi * f0
    fbw = bw / f0

    elements = []
    for i, gk in enumerate(g, start=1):
        if i % 2 == 1:
            # Series LC resonator
            L = (gk * r0) / (w0 * fbw)
            C = fbw / (w0 * gk * r0)
            topo = "Series LC"
        else:
            # Shunt LC resonator
            C = gk / (w0 * fbw * r0)
            L = (fbw * r0) / (w0 * gk)
            topo = "Shunt LC"
        elements.append((i, topo, L * 1e9, C * 1e12))  # nH, pF

    return f0, bw, fbw, elements


def l_network_match(r_src: float = 50.0, r_load: float = 1500.0, f0: float = 98e6):
    """Low-pass L-network matching R_src (50 Ohm) -> R_load (1500 Ohm) at f0."""
    q = math.sqrt(r_load / r_src - 1.0)
    x_series = q * r_src       # Inductive series reactance
    x_shunt = r_load / q       # Capacitive shunt reactance
    w0 = 2.0 * math.pi * f0
    l_nh = (x_series / w0) * 1e9
    c_pf = (1.0 / (w0 * x_shunt)) * 1e12
    return q, l_nh, c_pf


def microstrip_50ohm_width(h_mm: float = 0.2104, er: float = 4.6, t_mm: float = 0.035, z_target: float = 50.0):
    """Solves Hammerstad-Jensen microstrip width for Z0 = 50 Ohm."""
    def z0_calc(w_mm: float) -> float:
        u = w_mm / h_mm
        # Effective permittivity
        a = 1.0 + (1.0 / 49.0) * math.log((u**4 + (u / 52.0) ** 2) / (u**4 + 0.432)) + (1.0 / 18.7) * math.log(
            1.0 + (u / 18.1) ** 3
        )
        b = 0.564 * ((er - 0.9) / (er + 3.0)) ** 0.053
        er_eff = (er + 1.0) / 2.0 + ((er - 1.0) / 2.0) * (1.0 + 10.0 / u) ** (-a * b)
        # Strip thickness correction
        dt = (t_mm / math.pi) * math.log(1.0 + (4.0 * math.e) / ((t_mm / h_mm) * (1.0 / math.tanh(math.sqrt(6.517 * u))) ** 2))
        w_eff = w_mm + dt * (1.0 + 1.0 / math.cosh(math.sqrt(er - 1.0))) / 2.0
        u_eff = w_eff / h_mm
        f_u = 6.0 + (2.0 * math.pi - 6.0) * math.exp(-((30.666 / u_eff) ** 0.7528))
        return (60.0 / math.sqrt(er_eff)) * math.log(f_u / u_eff + math.sqrt(1.0 + (2.0 / u_eff) ** 2))

    lo, hi = 0.05, 5.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if z0_calc(mid) > z_target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def sallen_key_butterworth_2nd(fc_hz: float = 22e3, c1_nf: float = 2.2):
    """Unity-gain 2nd-order Butterworth Sallen-Key LPF (Q = 0.7071): C1 = 2*C2, R1 = R2."""
    c1 = c1_nf * 1e-9
    c2 = c1 / 2.0
    r = 1.0 / (2.0 * math.pi * fc_hz * math.sqrt(c1 * c2))
    return r, c1 * 1e9, c2 * 1e9


def main():
    # Option 1: Local-stock MAR-6+ LNA + 6 dB interstage pad (protects SA605 IIP3!)
    chain_mar6 = [
        Stage("ESD + 5th-Order LC BPF (88-108 MHz)", -1.5, 1.5, 50.0),
        Stage("LNA: Mini-Circuits MAR-6+ (50 Ohm)", 20.0, 2.3, -5.5),
        Stage("Interstage 6 dB Pad + Matching (50->1.5k)", -6.8, 6.8, 50.0),
        Stage("Active Mixer: SA605D/SA615D (Gilbert)", 13.0, 5.0, -10.0),
        Stage("10.7 MHz Ceramic BPF (763-0107-A5)", -4.0, 4.0, 40.0),
    ]

    # Option 2: High-IP3 / Ultra-Low-NF SPF5189Z LNA + 6 dB interstage pad
    chain_spf = [
        Stage("ESD + 5th-Order LC BPF (88-108 MHz)", -1.5, 1.5, 50.0),
        Stage("LNA: Qorvo SPF5189Z (50 Ohm)", 19.0, 0.65, 20.0),
        Stage("Interstage 6 dB Pad + Matching (50->1.5k)", -6.8, 6.8, 50.0),
        Stage("Active Mixer: SA605D/SA615D (Gilbert)", 13.0, 5.0, -10.0),
        Stage("10.7 MHz Ceramic BPF (763-0107-A5)", -4.0, 4.0, 40.0),
    ]

    res_mar6 = cascade_rf(chain_mar6)
    res_spf = cascade_rf(chain_spf)

    f0, bw, fbw, bpf_elems = synthesize_chebyshev_5th_bpf()
    q_m, l_m, c_m = l_network_match()
    w_50 = microstrip_50ohm_width()
    r_aa, c1_aa, c2_aa = sallen_key_butterworth_2nd()

    print("=== PROJE 1B — FAZ 1 RF & ANALOG SISTEM BUTCESI ===\n")
    for label, res in [("Senaryo A (Yerel Stok MAR-6+ LNA)", res_mar6), ("Senaryo B (SPF5189Z LNA)", res_spf)]:
        print(f"--- {label} ---")
        print(f"  Toplam RF->IF Kazanc : {res['total_gain_db']:+.2f} dB")
        print(f"  Kaskad NF            : {res['total_nf_db']:.2f} dB")
        print(f"  Kaskad IIP3          : {res['total_iip3_dbm']:+.2f} dBm")
        print(f"  Gurultu Tabani (200k): {res['noise_floor_dbm']:.2f} dBm")
        print(f"  FM Hassasiyet (12dB) : {res['fm_sensitivity_dbm']:.2f} dBm")
        print(f"  SFDR (200 kHz BW)    : {res['sfdr_db']:.2f} dB\n")

    print(f"--- 88-108 MHz 5. Derece Chebyshev BPF (f0={f0/1e6:.2f} MHz, FBW={fbw*100:.1f}%) ---")
    for idx, topo, l_nh, c_pf in bpf_elems:
        print(f"  Kol {idx} ({topo:9s}): L = {l_nh:6.1f} nH,  C = {c_pf:6.2f} pF")

    print(f"\n--- 50 Ohm -> 1.5 kOhm L-Network Matching (98 MHz) ---")
    print(f"  Q = {q_m:.2f} | Seri L = {l_m:.1f} nH | Paralel C = {c_m:.2f} pF (SA605 giris tarafi)")

    print(f"\n--- JLCPCB 4L JLC04161H-7628 50 Ohm Mikroserit ---")
    print(f"  h = 0.2104 mm, er = 4.6, t = 0.035 mm => W_50ohm = {w_50:.3f} mm")

    print(f"\n--- 22 kHz 2. Derece Butterworth Sallen-Key Anti-Aliasing (OPA1656 -> PCM1808) ---")
    print(f"  R1 = R2 = {r_aa/1e3:.2f} kOhm (standart: 4.7 kOhm) | C1 = {c1_aa:.2f} nF | C2 = {c2_aa:.2f} nF")

    # Save concise markdown report
    md = [
        "# Proje 1B — Faz 1 Sistem Bütçesi & Ön Hesaplama Raporu",
        "",
        "## 1. Cascaded RF Link Bütçesi (88–108 MHz → 10.7 MHz IF, BW = 200 kHz)",
        "",
        "| Metrik | Senaryo A (`MAR-6+`, Yerel Stok) | Senaryo B (`SPF5189Z`, Harici Stok) | Hedef |",
        "|---|---|---|---|",
        f"| **Toplam Kazanç (RF→IF)** | `{res_mar6['total_gain_db']:+.2f} dB` | `{res_spf['total_gain_db']:+.2f} dB` | +15 – +25 dB |",
        f"| **Kaskad Gürültü Faktörü (NF)** | `{res_mar6['total_nf_db']:.2f} dB` | `{res_spf['total_nf_db']:.2f} dB` | < 4.5 dB |",
        f"| **Kaskad IIP3** | `{res_mar6['total_iip3_dbm']:+.2f} dBm` | `{res_spf['total_iip3_dbm']:+.2f} dBm` | > -25 dBm |",
        f"| **Gürültü Tabanı (200 kHz)** | `{res_mar6['noise_floor_dbm']:.2f} dBm` | `{res_spf['noise_floor_dbm']:.2f} dBm` | < -115 dBm |",
        f"| **FM Quieting Hassasiyeti (12 dB CNR)** | `{res_mar6['fm_sensitivity_dbm']:.2f} dBm` | `{res_spf['fm_sensitivity_dbm']:.2f} dBm` | < -100 dBm |",
        f"| **SFDR (200 kHz BW)** | `{res_mar6['sfdr_db']:.2f} dB` | `{res_spf['sfdr_db']:.2f} dB` | > 60 dB |",
        "",
        "> **Mühendislik Notu:** LNA ile aktif mikser (`SA605D/SA615D`, IIP3 ≈ −10 dBm) arasına **6 dB dirençli Pi-pad** eklenmiştir. Bu pad, kaskad NF'yi yalnızca ~0.3 dB artırırken mikser girişindeki güçlü yerel FM istasyonlarına karşı **IIP3'ü +6 dB iyileştirir** ve 50 Ω geri dönüş kaybını ($S_{11}$) garanti altına alır.",
        "",
        "## 2. 88–108 MHz 5. Derece Chebyshev LC BPF (AWR Başlangıç Değerleri)",
        "",
        f"- Merkez frekans: $f_0 = {f0/1e6:.2f}\\ \\text{{MHz}}$, Bant genişliği: $20\\ \\text{{MHz}}$ ($\\text{{FBW}} = {fbw*100:.1f}\\%$), $R_0 = 50\\ \\Omega$, 0.1 dB dalgalanma.",
        "",
        "| Kol | Topoloji | İdeal $L$ (nH) | İdeal $C$ (pF) |",
        "|---|---|---|---|",
    ]
    for idx, topo, l_nh, c_pf in bpf_elems:
        md.append(f"| {idx} | {topo} | `{l_nh:.1f} nH` | `{c_pf:.2f} pF` |")

    md += [
        "",
        "## 3. 50 Ω → 1.5 kΩ L-Network Empedans Uyumu (98 MHz)",
        "",
        f"- $Q = {q_m:.2f}$",
        f"- Seri endüktans: **`{l_m:.1f} nH`** (50 Ω LNA/pad tarafı)",
        f"- Paralel kapasitans: **`{c_m:.2f} pF`** (1.5 kΩ `SA605` mikser girişi tarafı; IC giriş parazitik ~3 pF düşülerek AWR'de optimize edilecek)",
        "",
        "## 4. JLCPCB 4-Katmanlı `JLC04161H-7628` 50 Ω Mikroşerit",
        "",
        f"- $h = 0.2104\\ \\text{{mm}}$, $\\varepsilon_r = 4.6$, $t = 35\\ \\mu\\text{{m}}$ (1 oz) → **$W_{{50\\Omega}} = {w_50:.3f}\\ \\text{{mm}}$** (0603 ped genişliği ~0.8 mm ile uyumlu, düşük kayıplı)",
        "",
        "## 5. 22 kHz 2. Derece Butterworth Sallen-Key Anti-Aliasing Filtre (`OPA1656` → `PCM1808`)",
        "",
        f"- $f_c = 22\\ \\text{{kHz}}$ ($Q = 0.7071$): $R_1 = R_2 = {r_aa/1e3:.2f}\\ \\text{{k}}\\Omega$ (standart E24: **`4.7 kΩ`**), $C_1 = {c1_aa:.2f}\\ \\text{{nF}}$ (C0G/NP0), $C_2 = {c2_aa:.2f}\\ \\text{{nF}}$ (C0G/NP0).",
        "",
    ]

    out_md = DOCS / "phase1_rf_budget_report.md"
    out_md.write_text("\n".join(md), encoding="utf-8")
    print(f"\nRapor kaydedildi: {out_md}")


if __name__ == "__main__":
    main()
