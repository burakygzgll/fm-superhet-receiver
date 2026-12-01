# Proje 1B — Faz 1 Sistem Bütçesi & Ön Hesaplama Raporu

## 1. Cascaded RF Link Bütçesi (88–108 MHz → 10.7 MHz IF, BW = 200 kHz)

| Metrik | Senaryo A (`MAR-6+`, Yerel Stok) | Senaryo B (`SPF5189Z`, Harici Stok) | Hedef |
|---|---|---|---|
| **Toplam Kazanç (RF→IF)** | `+20.70 dB` | `+19.70 dB` | +15 – +25 dB |
| **Kaskad Gürültü Faktörü (NF)** | `4.16 dB` | `2.78 dB` | < 4.5 dB |
| **Kaskad IIP3** | `-21.77 dBm` | `-20.70 dBm` | > -25 dBm |
| **Gürültü Tabanı (200 kHz)** | `-116.83 dBm` | `-118.21 dBm` | < -115 dBm |
| **FM Quieting Hassasiyeti (12 dB CNR)** | `-104.83 dBm` | `-106.21 dBm` | < -100 dBm |
| **SFDR (200 kHz BW)** | `63.37 dB` | `65.00 dB` | > 60 dB |

> **Mühendislik Notu:** LNA ile aktif mikser (`SA605D/SA615D`, IIP3 ≈ −10 dBm) arasına **6 dB dirençli Pi-pad** eklenmiştir. Bu pad, kaskad NF'yi yalnızca ~0.3 dB artırırken mikser girişindeki güçlü yerel FM istasyonlarına karşı **IIP3'ü +6 dB iyileştirir** ve 50 Ω geri dönüş kaybını ($S_{11}$) garanti altına alır.

## 2. 88–108 MHz 5. Derece Chebyshev LC BPF (AWR Başlangıç Değerleri)

- Merkez frekans: $f_0 = 97.49\ \text{MHz}$, Bant genişliği: $20\ \text{MHz}$ ($\text{FBW} = 20.5\%$), $R_0 = 50\ \Omega$, 0.1 dB dalgalanma.

| Kol | Topoloji | İdeal $L$ (nH) | İdeal $C$ (pF) |
|---|---|---|---|
| 1 | Series LC | `456.3 nH` | `5.84 pF` |
| 2 | Shunt LC | `12.2 nH` | `218.23 pF` |
| 3 | Series LC | `785.8 nH` | `3.39 pF` |
| 4 | Shunt LC | `12.2 nH` | `218.23 pF` |
| 5 | Series LC | `456.3 nH` | `5.84 pF` |

## 3. 50 Ω → 1.5 kΩ L-Network Empedans Uyumu (98 MHz)

- $Q = 5.39$
- Seri endüktans: **`437.3 nH`** (50 Ω LNA/pad tarafı)
- Paralel kapasitans: **`5.83 pF`** (1.5 kΩ `SA605` mikser girişi tarafı; IC giriş parazitik ~3 pF düşülerek AWR'de optimize edilecek)

## 4. JLCPCB 4-Katmanlı `JLC04161H-7628` 50 Ω Mikroşerit

- $h = 0.2104\ \text{mm}$, $\varepsilon_r = 4.6$, $t = 35\ \mu\text{m}$ (1 oz) → **$W_{50\Omega} = 0.362\ \text{mm}$** (0603 ped genişliği ~0.8 mm ile uyumlu, düşük kayıplı)

## 5. 22 kHz 2. Derece Butterworth Sallen-Key Anti-Aliasing Filtre (`OPA1656` → `PCM1808`)

- $f_c = 22\ \text{kHz}$ ($Q = 0.7071$): $R_1 = R_2 = 4.65\ \text{k}\Omega$ (standart E24: **`4.7 kΩ`**), $C_1 = 2.20\ \text{nF}$ (C0G/NP0), $C_2 = 1.10\ \text{nF}$ (C0G/NP0).
