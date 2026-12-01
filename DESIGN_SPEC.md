# Proje 1B — FM Bandı (88–108 MHz) RF Ön Kat + Süperheterodin Alıcı & 24-Bit I2S ADC Kartı

> **Durum:** Mimari Kilitlendi (Faz 1 — Sistem Bütçesi & Stoklu BOM Aşamasında)  
> **Hedef:** Hem **RF Donanım** (88–108 MHz 5. derece LC BPF + MMIC LNA + `Si5351A` LO + Aktif Mikser/10.7 MHz IF + FM Demodülatör) hem **Analog/Mixed-Signal & Embedded PCB** (düşük gürültülü op-amp ön kat, aktif anti-aliasing filtre, 24-bit I2S ADC, 4-katmanlı KiCad layout, 4 raylı sıfır-switching lineer PDN, kart üstü `ESP32-S3-WROOM-1`) yetkinliklerini tek kartta birleştirmek.

---

## 1. Kilitlenen Mimari Kararlar

| Karar Alanı | Kilitlenen Seçim | Gerekçe |
|---|---|---|
| **Ana Mimari** | **Hibrit Seçenek A:** 88–108 MHz RF Ön Kat → 10.7 MHz IF *(+ SMA/U.FL IF test portu)* → Donanımsal FM Demodülatör → Düşük Gürültülü Analog Ön Kat + 24-bit I2S ADC + Lineer Ses Çıkışı | Hem canlı FM dinleme riski düşük, hem de IF test portu + 24-bit ADC ile tam VNA/osiloskop/Python FFT doğrulaması sağlar. |
| **Üretim & Kılıf Kuralı** | Önce simülasyon + 4L PCB + gerçek stoklu/maliyetli BOM tamamlanır; üretime maliyete göre karar verilir. **Tüm parçalar el/sıcak hava lehimlenebilir** (`0603/0805`, `SOT-23/SOT-89/SOIC/MSOP/TSSOP`). | QFN/0402 lehimleme riskini önler, yerel tedarik esnekliği verir. |
| **Araç Zinciri** | **KiCad** (4L şematik & PCB) + **Cadence AWR Design Environment** (BPF, LNA, 50 Ω → yüksek-Z matching, IF simülasyonu) + **Python** (link bütçesi, S-parametre, FFT/SNR/THD/SFDR) | RF simülasyon gücü (AWR) + açık ve temiz 4L PCB üretimi (KiCad). |
| **RF Ön Kat** | SMA → ESD → 5. derece 88–108 MHz LC Chebyshev BPF → 50 Ω MMIC LNA → **0 Ω köprü + SMA/U.FL VNA test portu** | RF ön katı tek başına VNA'da ($S_{11}, S_{21}$) karakterize edebilmek için modüler test arayüzü. |
| **LO + Mikser + IF** | `Si5351A` (77.3–97.3 MHz, 100 kHz adım, I2C) + 50 Ω → yüksek-Z LC matching + Aktif Mikser/IF/Demodülatör (`SA605`/`SA615` veya `SA612A + MC3361`) + 10.7 MHz seramik filtre + **RSSI** | Ekonomik, kompakt, AWR Smith Chart empedans uyumu egzersizi + canlı RSSI okuma. |
| **Analog Ön Kat & ADC** | Düşük gürültülü op-amp ön kat & 2. derece aktif anti-aliasing filtre (20 Hz–20 kHz) → **`PCM1808` (24-bit I2S ADC, TSSOP-14)** + 3.5 mm kulaklık & lineer mini hoparlör amfisi | 99 dB SNR, TSSOP-14 kolay lehim, gerçek zamanlı I2S → USB → Python FFT akışı. |
| **Gömülü MCU & UI** | Kart üstü **`ESP32-S3-WROOM-1`** *(Wi-Fi/BLE yazılımda kapalı, yerleşik USB-C JTAG/CDC, donanımsal I2S/I2C/ADC)* + **Döner Enkoder** + **0.96" I2C OLED header** | Tek parça endüstriyel demo; harici ST-Link/UART köprüsü gerekmez, modül kendi RF kalkanına sahiptir. |
| **Güç Ağacı (PDN)** | Harici **7–12V DC** (ters polarite korumalı) + USB-C *(yalnızca veri/programlama)* → **4 ayrı lineer LDO rayı:** `5V_RF`, `5V_ANA`, `3V3_LO`, `3V3_DIG` | Sıfır anahtarlama (switching) gürültüsü; analog/RF/LO/dijital tam ray izolasyonu. |
| **PCB & Mekanik** | JLCPCB 4-katman **`JLC04161H-7628`** (1.6 mm, ~0.36 mm 50 Ω mikroşerit), **`≤ 100 × 80 mm`**, L2 kesintisiz Solid GND, L3 ayrık güç adaları, RF & LO etrafında via fencing + opsiyonel SMD **RF Shield Can** ayak izi | JLCPCB ekonomik 4L sınırında, 0603 ped genişliğine uyumlu 50 Ω mikroşerit ve profesyonel EMI/RF izolasyonu. |

---

## 2. Sistem Blok Diyagramı

```
[SMA Anten]
   │
   ▼
[ESD Koruma + 88–108 MHz 5. Derece LC Chebyshev BPF]  ◄── Cadence AWR (gerçek Q-faktörü)
   │
   ▼
[50 Ω MMIC LNA (~18–20 dB, NF < 1.2 dB)]              ◄── 50 Ω Microstrip + Bias-Tee + Shield Can
   │  ├──► [0 Ω Köprü + SMA/U.FL VNA Test Portu]      ◄── RF Ön Kat Tek Başına VNA S11/S21
   ▼
[50 Ω → Yüksek-Z LC Empedans Uyumu]                   ◄── AWR Smith Chart Matching
   │
   ▼
[Aktif Mikser + 10.7 MHz Seramik IF Filtre] ◄───────── [Si5351A LO: 77.3–97.3 MHz, I2C]
   │  ├──► [10.7 MHz IF SMA/U.FL Test Portu]
   ▼
[FM Demodülatör (SA605/SA615 veya MC3361)] ──► [RSSI Analog → ESP32-S3 ADC]
   │
   ├──► [Lineer Ses Amfisi → 3.5 mm Kulaklık + 2-Pin 8 Ω Mini Hoparlör]
   ▼
[Düşük Gürültülü Op-Amp Ön Kat + 2. Derece Aktif Anti-Aliasing (fc ≈ 22 kHz)]
   │
   ▼
[PCM1808 24-Bit I2S Audio ADC (48/96 kSPS)] ──(I2S)──► [ESP32-S3-WROOM-1 (Wi-Fi/BLE OFF)]
                                                             │  ├──► [0.96" I2C OLED + Döner Enkoder]
                                                             │  └──► [USB-C CDC → Python Canlı FFT]
```

---

## 3. Hedef Teknik Metrikler

| Alt Blok | Hedef Metrik | Doğrulama Yöntemi |
|---|---|---|
| **88–108 MHz LC BPF** | Geçiş bandı kaybı < 2.0 dB, $S_{11} < -12\ \text{dB}$, imaj bastırma (66.6–86.6 MHz) > 25 dB | Cadence AWR + VNA |
| **RF LNA** | Kazanç 16–21 dB, NF < 1.2 dB, kararlılık $K > 1$ (DC–3 GHz) | Cadence AWR + VNA |
| **LO (`Si5351A`)** | 77.3 – 97.3 MHz (Low-Side Injection: $f_{\text{LO}} = f_{\text{RF}} - 10.7\ \text{MHz}$), 100 kHz adım | Osiloskop / Spektrum Analizör |
| **IF Katı** | $f_{\text{IF}} = 10.7\ \text{MHz}$, kanal bant genişliği ~180–230 kHz | IF Test Portu + Osiloskop/VNA |
| **Analog Ön Kat + ADC** | 20 Hz – 20 kHz, 2. derece Butterworth/Bessel anti-aliasing ($f_c \approx 22\ \text{kHz}$), 24-bit I2S (`PCM1808`) | AWR/LTspice AC+Noise + Python FFT (SNR, THD, SFDR, ENOB) |
| **Güç Ağacı (PDN)** | 7–12V DC giriş → `5V_RF`, `5V_ANA`, `3V3_LO`, `3V3_DIG` ayrı lineer LDO (ripple < 1 mVpp) | Osiloskop (AC-coupled, 20 MHz BW limit) |

---

## 4. 4-Katmanlı KiCad Stack-Up (`JLC04161H-7628`, 1.6 mm)

| Katman | Görev | Tasarım Kuralı |
|---|---|---|
| **L1 (F.Cu — Top)** | 50 Ω RF mikroşerit (~0.36 mm) + Analog sinyal yolu + Kısa I2S/I2C | Soldan sağa doğrusal akış: `RF (Sol)` → `IF/LO (Orta)` → `Analog/ADC/Ses (Sağ-Alt)` → `ESP32-S3/OLED/USB-C (Sağ-Üst)` |
| **L2 (In1.Cu)** | **Kesintisiz Referans Toprak (Solid GND)** | Toprak düzlemi bölünmez; RF/IF/Analog/Dijital izolasyonu fiziksel bölgeleme ve dönüş yolu kontrolüyle sağlanır |
| **L3 (In2.Cu)** | **Ayrık Güç Düzlemi (PWR)** | `5V_RF`, `5V_ANA`, `3V3_LO`, `3V3_DIG` ayrı bakır adaları + ferrit boncuk + çoklu decoupling |
| **L4 (B.Cu — Bottom)** | Düşük hızlı kontrol hatları + İkincil GND dökümü | RF ve LO etrafında via fencing ($\le \lambda/20$ aralık), opsiyonel SMD RF Shield Can ayak izi |

---

## 5. Proje Klasör Yapısı

```text
01b-fm-band-lna-adc-pcb/
├── DESIGN_SPEC.md          # Kilitlenen teknik şartname (bu dosya)
├── scripts/                # Python RF link bütçesi, mikroşerit ve FFT araçları
├── bom/                    # Gerçek stoklu BOM ve maliyet analizleri
├── awr/                    # Cadence AWR Design Environment projeleri ve S-parametreleri
├── kicad/                  # KiCad 4-katmanlı şematik, PCB ve Gerber/DFM çıktıları
└── docs/                   # Case study, simülasyon grafikleri ve ölçüm raporları
```

---

## 6. Uygulama Fazları

- [x] **Faz 0:** Mimari kilitleme ve klasör kurulumu
- [x] **Faz 1:** Python RF Link Bütçesi + 50 Ω mikroşerit hesabı + Özdısan/E-Komponent gerçek stoklu BOM & maliyet tablosu
- [x] **Faz 2:** Cadence AWR 22.1 simülasyonları (88–108 MHz BPF, `MAR-6+` S2P LNA + kararlılık, 50 Ω → 1.5 kΩ matching, tam kaskad zincir) + LTspice 26.0.2 22 kHz Butterworth Sallen-Key AC/Noise/Transient doğrulaması
- [x] **Faz 3:** KiCad 9.0.6 5 alt sayfalı hiyerarşik şematik (`0/0` ERC, Schemalyzer 220+ PASS) + 4-katmanlı `JLC04161H-7628` PCB (`UNCONNECTED = 0`, `SCHEMATIC_PARITY = 0`, 15 kategorili PCB Review **GO**) + JLCPCB Gerber/Drill/BOM/CPL/3D paketi
- [x] **Faz 4 (Yazılım & Doğrulama Hazırlığı):** `ESP32-S3` + `Si5351A` (Hybrid LS/HS LO) + `PCM1808` I2S firmware + canlı Python 24-bit FFT/SNR/THD/SFDR/ENOB analiz aracı + laboratuvar bring-up test planı *(fiziksel kart üretimi & ölçüm için hazır)*
