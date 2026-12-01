# Proje 1B — Faz 2 Cadence AWR 22.1 RF Ön Kat Simülasyon Raporu

> **AWR Proje Dosyası:** `awr/Proje1B_FM_FrontEnd.emp`  
> **Aktif LNA Modeli:** Resmi Mini-Circuits Touchstone S2P (`awr/models/MAR-6+/MAR-6+_16mA_Plus25.s2p`, $I_d = 16\ \text{mA}$, $+25^\circ\text{C}$)  
> **PCB Substrat Modeli (`MSUB`):** JLCPCB 4-Katmanlı `JLC04161H-7628` ($\varepsilon_r = 4.6$, $H = 0.2104\ \text{mm}$, $T = 35\ \mu\text{m}$, $\tan\delta = 0.02$, $W_{50\Omega} = 0.362\ \text{mm}$)

---

## 1. AWR Şematik ve Grafik Yapısı

| Şematik | Grafik | Amaç |
|---|---|---|
| `01_BPF_88_108MHz_Ideal` | `G1_BPF_Ideal_vs_RealQ` | Faz 1 teorik 5. derece 0.1 dB Chebyshev LC BPF referansı |
| `02_BPF_88_108MHz_RealQ` | `G1_BPF_Ideal_vs_RealQ` | E12 standart SMD + gerçekçi $Q$ ($Q_L = 70$, $Q_C = 500$ @ 100 MHz) + 50 Ω mikroşerit BPF |
| `03_LNA_MAR6_Stage` | `G2_LNA_MAR6_SParams` | `MAR-6+` S2P + DC-block (1 nF) + Bias-Tee (2.2 µH / 91 Ω / 100 nF) + 6 dB Pi-pad |
| `03b_LNA_Stability_3GHz` | `G3_LNA_Stability_3GHz` | 10 MHz – 3 GHz geniş bant koşulsuz kararlılık ($K$, $\mu_1$) doğrulaması |
| `04_Match_50_to_1k5` | `G4_Match_50_to_1k5_Rect`, `G5_Match_50_to_1k5_Smith` | 50 Ω → 1.5 kΩ L-network uyumu (`SA605D` 3.0 pF giriş parazitiği dahil) |
| `05_Full_RF_FrontEnd_Chain` | `G6_Full_RF_FrontEnd_Chain` | Anten (50 Ω) → BPF → LNA+Pi-Pad → Matching → `SA605D` (1.5 kΩ) uçtan uca hiyerarşik zincir |

---

## 2. 88–108 MHz 5. Derece LC BPF (İdeal vs. Gerçekçi $Q$ Optimizasyonu)

### Mühendislik Bulgusu (Sonlu-$Q$ Kaybı & Koruma Bandı)
- Faz 1'deki dar bant (88–108 MHz, $\text{FBW}=20.5\%$) ideal değerler $Q_L = 45$ ile simüle edildiğinde Cohn kayıp formülü gereği geçiş bandı kaybı **3.80 dB** (98 MHz) ve **7.65 dB** (88 MHz) seviyesine çıkmıştır.
- Çözüm olarak filtre **84–112 MHz** koruma bantlı ($\text{FBW}=28.9\%$) standart **E12** değerlere çekilmiş ve 0805CS/1008CS tel sarımlı yüksek-$Q$ bobinler ($Q_L = 70$ @ 100 MHz) ile C0G/NP0 kapasitörler ($Q_C = 500$) kullanılmıştır.

### Kilitlenen E12 BPF Bileşen Değerleri (`02_BPF_88_108MHz_RealQ`)

| Kol | Topoloji | Standart E12 $L$ ($Q=70$) | Standart E12 $C$ (C0G/NP0) |
|---|---|---|---|
| 1 & 5 | Seri LC | `330 nH` | `8.2 pF` |
| 2 & 4 | Paralel LC | `18 nH` | `150 pF` |
| 3 | Seri LC | `560 nH` | `4.7 pF` |

### BPF Performans Özeti

| Metrik | İdeal BPF | Gerçekçi-$Q$ (E12, $Q=70$) | Hedef | Durum |
|---|---:|---:|---:|:---:|
| **$S_{21}$ @ 98 MHz (Orta Bant)** | `-0.01 dB` | **`-1.74 dB`** | > -2.0 dB | PASS |
| **$S_{21}$ @ 88 / 108 MHz** | `-0.13 / -0.08 dB` | **`-2.32 / -2.10 dB`** | Düz geçiş | PASS |
| **$S_{11}$ (88–108 MHz en kötü)** | `-15.45 dB` | **`-13.84 dB`** (`-27.98 dB` @ 98 MHz) | < -12 dB | PASS |
| **İmaj Bastırma @ 66.6 MHz** *(88 MHz imajı)* | `-65.26 dB` | **`-48.69 dB`** | > 25 dB | PASS |
| **İmaj Bastırma @ 76.6 MHz** *(98 MHz imajı)* | `-43.57 dB` | **`-25.44 dB`** | > 25 dB | PASS |

> **LO Enjeksiyon Notu (Üst Bant İmaj Bastırması):** 108 MHz'de Low-Side Injection ($f_{\text{LO}} = 97.3\ \text{MHz}$) kullanıldığında imaj frekansı `86.6 MHz`'e (geçiş bandından yalnızca 1.4 MHz aşağı) düşer ve sabit bir LC BPF burada `-2.59 dB` bastırma verebilir. `ESP32-S3` yazılımında `Si5351A` için üst bantta (>102 MHz) **High-Side Injection** ($f_{\text{LO}} = f_{\text{RF}} + 10.7\ \text{MHz}$) seçildiğinde imaj frekansı `129.4 MHz`'e taşınır ve tam zincirde **`39.6 dB`** imaj bastırması bedelsiz olarak sağlanır.

---

## 3. `MAR-6+` LNA + Bias-Tee + 6 dB Pi-Pad & Kararlılık

- **Bias-Tee:** `5V_RF` → `R_bias = 91 Ω` ($I_d = (5.0 - 3.5)/91 \approx 16.5\ \text{mA}$) + `C_byp = 100 nF` + `L_rfc = 2.2 µH` ($Q = 30$)
- **DC-Blok:** Giriş ve çıkışta `1 nF` C0G/NP0 (`CAPQ`, $Q = 500$)
- **6 dB Pi-Pad:** `150 Ω` (paralel) – `39 Ω` (seri) – `150 Ω` (paralel)

| Metrik (88–108 MHz) | AWR Simülasyon Sonucu | Hedef | Durum |
|---|---:|---:|:---:|
| **Kazanç ($S_{21}$)** | **`+15.66 dB`** (`+15.68` – `+15.65 dB`, 0.03 dB düzlük) | +15 – +17 dB (pad dahil) | PASS |
| **Giriş Geri Dönüş Kaybı ($S_{11}$)** | **`-33.49 dB`** (`<-33.2 dB`) | < -15 dB | PASS |
| **Çıkış Geri Dönüş Kaybı ($S_{22}$)** | **`-50.26 dB`** (`<-49.3 dB`) | < -15 dB | PASS |
| **Ters İzolasyon ($S_{12}$)** | **`-30.35 dB`** | < -25 dB | PASS |
| **Rollett Kararlılık ($K$, 10 MHz–3 GHz)** | **`K_min = 2.791`** (100 MHz: `2.80`, 3 GHz: `4.26`) | $K > 1$ | PASS |
| **Edwards-Sinsky ($\mu_1$, 10 MHz–3 GHz)** | **`Mu1_min = 5.116`** (100 MHz: `5.31`, 3 GHz: `6.46`) | $\mu_1 > 1$ | PASS |

---

## 4. 50 Ω → 1.5 kΩ Empedans Uyumu (`SA605D` Parazitiği Dahil)

`SA605D` mikser RF girişi **`1.5 kΩ || 3.0 pF`** olarak modellenmiş, `3.0 pF` iç parazitik kapasite eşleştirme ağına absorbe edilmiştir:

- **Seri Bobin:** `L_m = 430 nH` (E24, $Q = 70$ @ 100 MHz)
- **Harici Paralel Kapasitör:** `C_ext = 2.7 pF` (E12, C0G/NP0, $Q = 500$) → Toplam paralel kapasite `5.7 pF`

| Frekans | $S_{21}$ (İletim Kaybı) | $S_{11}$ (50 Ω Tarafı) | $S_{22}$ (1.5 kΩ Tarafı) |
|---:|---:|---:|---:|
| **88 MHz** | `-1.55 dB` | `-5.95 dB` | `-6.14 dB` |
| **98 MHz** | **`-0.39 dB`** | **`-19.05 dB`** | **`-20.19 dB`** |
| **108 MHz** | `-1.10 dB` | `-8.24 dB` | `-7.99 dB` |

> **Not:** $Q = 5.39$ yüksek empedans oranı nedeniyle bant kenarlarındaki $S_{11}$ düşüşü beklenen fiziksel sınırdır; ancak önünde bulunan **6 dB dirençli Pi-pad**, `MAR-6+` LNA çıkışını bu yük değişiminden tamamen izole eder.

---

## 5. Uçtan Uca Kaskad RF Ön Kat Doğrulaması (`05_Full_RF_FrontEnd_Chain`)

`Port 1 (50 Ω Anten)` → `BPF (RealQ)` → `MAR-6+ LNA + Bias-Tee + 6 dB Pi-Pad` → `50 Ω→1.5 kΩ Matching` → `Port 2 (1.5 kΩ SA605D)`:

| Frekans / Metrik | $S_{21}$ (Kazanç) | $S_{11}$ (Anten) | $S_{22}$ (Mikser) | $S_{12}$ (Ters İzolasyon) |
|---|---:|---:|---:|---:|
| **66.6 MHz** *(88 MHz LS İmajı)* | `-38.77 dB` *(52.3 dB bastırma)* | `-0.19 dB` | `-1.46 dB` | `-84.81 dB` |
| **76.6 MHz** *(98 MHz LS İmajı)* | `-13.17 dB` *(26.7 dB bastırma)* | `-0.71 dB` | `-2.96 dB` | `-59.20 dB` |
| **88.0 MHz** *(Band Altı)* | **`+11.79 dB`** | **`-21.59 dB`** | `-6.13 dB` | `-34.22 dB` |
| **98.0 MHz** *(Band Merkezi)* | **`+13.54 dB`** | **`-27.03 dB`** | **`-20.80 dB`** | `-32.47 dB` |
| **108.0 MHz** *(Band Üstü)* | **`+12.56 dB`** | **`-16.97 dB`** | `-8.54 dB` | `-33.41 dB` |
| **129.4 MHz** *(108 MHz HS İmajı)* | `-26.03 dB` *(39.6 dB bastırma)* | `-0.28 dB` | `-1.13 dB` | `-72.01 dB` |

- **Anten $S_{11}$ (88–108 MHz en kötü):** **`-13.59 dB`** (hedef `< -12 dB` sağlandı).
- **Faz 1 Bütçesi ile Uyum:** `SA605D` mikser dönüşüm kazancı (+13 dB) ve 10.7 MHz seramik IF filtre kaybı (−5 dB) eklendiğinde toplam RF→IF kazancı **`+21.54 dB`** olarak Faz 1 sistem bütçesindeki `+20.70 dB` öngörüsüyle **< 0.9 dB** farkla örtüşmektedir.
- **AWR Topoloji Denetimi:** 6 şematiğin tamamında `0` boşta (floating) pin, `0` devre dışı eleman, `0` `MSUB` uyuşmazlığı ve 6 grafikteki 18 ölçümün tamamında tam veri doğrulandı.

---

## 6. LTspice Analog Anti-Aliasing Filtre Doğrulaması (`OPA1656` → `PCM1808`)

- **Simülasyon Dosyaları:** `ltspice/aaf_sallen_key_ac.cir`, `ltspice/aaf_sallen_key_noise.cir`, `ltspice/aaf_sallen_key_tran.cir` (LTspice 26.0.2)
- **Topoloji:** Tek besleme `+5V_ANA` (`VREF = 2.5 V`), 2. derece Butterworth Sallen-Key (`R1 = R2 = 4.7 kΩ`, `C1 = 2.2 nF`, `C2 = 1.1 nF`, `C_ac = 10 µF / 100 kΩ`) + `PCM1808` charge-bucket (`100 Ω / 1 nF`, `60 kΩ` yük).
- **Op-Amp Modeli:** `OPA1656` datasheet parametreleriyle `UniversalOpAmp2` (`GBW = 53 MHz`, `SR = 24 V/µs`, $e_n = 2.9\ \text{nV}/\sqrt{\text{Hz}}$, $i_n = 6\ \text{fA}/\sqrt{\text{Hz}}$).

| Analiz | Metrik | LTspice 26.0.2 Sonucu | Hedef | Durum |
|---|---|---:|---:|:---:|
| **AC Sweep** | Geçiş Bandı Kazancı (20 Hz / 1 kHz) | **`-0.016 dB` / `-0.015 dB`** (`0.9982 V/V`) | ~0 dB | PASS |
| **AC Sweep** | −3 dB Kesim Frekansı ($f_c$) | **`21.77 kHz`** *(20 kHz: `-2.35 dB`)* | ~22 kHz | PASS |
| **AC Sweep** | Durdurma Bandı Bastırması (48 / 96 / 200 kHz) | **`-13.94 dB` / `-25.82 dB` / `-38.62 dB`** | −40 dB/dec | PASS |
| **Noise (20 Hz–20 kHz)** | Nokta Gürültüsü (1 kHz / 10 kHz) | **`12.88` / `14.15 nV/√Hz`** | Düşük gürültü | PASS |
| **Noise (20 Hz–20 kHz)** | Toplam Entegre RMS Gürültü | **`1.97 µVrms`** → **`114.6 dB` SNR** *(3.0 Vpp FS)* | > 99 dB (`PCM1808`) | PASS |
| **Transient (1 kHz, 2.8 Vpp)** | DC Bias / Çıkış Salınımı | **`2.500 V` DC**, `1.102 V – 3.898 V` (`2.795 Vpp`) | Kırpmasız | PASS |

