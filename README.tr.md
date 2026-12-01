<div align="center">

# FM Bandı (88–108 MHz) Süperheterodin Alıcı ve 24-Bit I2S ADC Kartı

**Tek kart üzerinde 4 katmanlı RF + Analog Karma Sinyal + Gömülü Sistem PCB: 88–108 MHz Chebyshev BPF, `MAR-6+` MMIC LNA, `Si5351A` hibrit LO, `SA605D` 10.7 MHz süperheterodin demodülatör, `OPA1656` AAF, `PCM1808` 24-bit ADC ve `ESP32-S3` USB-C canlı FFT akışı.**

[English](README.md) · [Türkçe](README.tr.md)

![Cadence AWR](https://img.shields.io/badge/Cadence-AWR%2022.1-E60000?style=flat-square)
![LTspice](https://img.shields.io/badge/LTspice-26.0.2-0067B9?style=flat-square)
![KiCad](https://img.shields.io/badge/KiCad-9.0.6-314CB0?style=flat-square&logo=kicad&logoColor=white)
![ESP32-S3](https://img.shields.io/badge/MCU-ESP32--S3-E7352C?style=flat-square)
![Durum](https://img.shields.io/badge/Durum-%C3%9Cretime%20Haz%C4%B1r%20%2F%20Test%20%C3%96ncesi-brightgreen?style=flat-square)
[![Lisans](https://img.shields.io/badge/Lisans-MIT%20%2F%20CERN--OHL--P%20v2-blue?style=flat-square)](LICENSE)

<br />

<img src="kicad/fab_jlcpcb/Proje1B_3D_Top.png" alt="FM Süperheterodin Alıcı 4 Katmanlı PCB 3B Üst Görünüm" width="760" />

</div>

---

<details>
<summary><b>İçindekiler</b></summary>

- [Genel Bakış](#genel-bakış)
- [Temel Teknik Özellikler](#temel-teknik-özellikler)
- [Sistem Mimarisi](#sistem-mimarisi)
- [Öne Çıkan Tasarım Kararları ve Ödünleşimler](#öne-çıkan-tasarım-kararları-ve-ödünleşimler)
- [Simülasyon ve Analiz (Cadence AWR & LTspice)](#simülasyon-ve-analiz-cadence-awr--ltspice)
- [Donanım Tasarımı (Şematikler ve 4 Katmanlı PCB)](#donanım-tasarımı-şematikler-ve-4-katmanlı-pcb)
- [Sayısal Sinyal İşleme (24-Bit I2S FFT)](#sayısal-sinyal-i̇şleme-24-bit-i2s-fft)
- [Depo Yapısı](#depo-yapısı)
- [Kurulum ve Yeniden Üretim](#kurulum-ve-yeniden-üretim)
- [Donanım Durumu ve Laboratuvar Test Planı](#donanım-durumu-ve-laboratuvar-test-planı)
- [Yapay Zekâ Destekli İş Akışı Şeffaflığı](#yapay-zekâ-destekli-iş-akışı-şeffaflığı)
- [Lisans](#lisans)
- [İletişim](#i̇letişim)

</details>

## Genel Bakış

Bu depo, **24-bit sayısal ses yakalamalı, tek kart 88–108 MHz FM süperheterodin alıcının** tüm RF simülasyonlarını, analog filtre doğrulamasını, 4 katmanlı KiCad 9 PCB üretim paketini, `ESP32-S3` gömülü yazılımını ve Python canlı FFT analizörünü içerir.

Sinyal zinciri; sonlu $Q$ değerine sahip 5. derece Chebyshev LC bant geçiren filtre, 50 Ω MMIC LNA (`MAR-6+`), yazılımla kontrol edilen hibrit Alt/Üst-Taraf (Low/High-Side) enjeksiyonlu I2C yerel osilatör (`Si5351A`), 10.7 MHz IF/FM demodülatör (`SA605D`), 22 kHz Butterworth Sallen-Key anti-aliasing filtre (`OPA1656`), 24-bit I2S ses ADC'si (`PCM1808`) ve RF gürültü tabanını korumak için Wi-Fi/BLE kapalı çalışan `ESP32-S3-WROOM-1` üzerinden USB-C gerçek zamanlı 24-bit ses akışını birleştirir.

## Temel Teknik Özellikler

| Alan | Mimari ve Doğrulanmış Performans | Araç / Doğrulama |
| :--- | :--- | :--- |
| **88–108 MHz 5. Derece LC BPF** | Standart E12 SMD (`330/560/18 nH`, `8.2/4.7/150 pF`, $Q_L = 70$ @ 100 MHz): **IL = 1.74 dB** @ 98 MHz, **$S_{11} < -13.8\ \text{dB}$**, `66.6 MHz`'de **48.7 dB** imaj bastırma | Cadence AWR 22.1 |
| **MMIC LNA + 6 dB Pi-Zayıflatıcı** | Resmi Mini-Circuits `MAR-6+_16mA_Plus25.s2p` + Bias-Tee (`2.2 µH / 91 Ω`) + 6 dB Pi-pad (`150/39/150 Ω`): **+15.66 dB** kazanç (`0.03 dB` düzlük), $S_{11} = -33.5\ \text{dB}$, $S_{22} = -50.3\ \text{dB}$, **$K_{\min} = 2.79$**, **$\mu_{1,\min} = 5.12$** (`10 MHz–3 GHz`) | Cadence AWR 22.1 |
| **50 Ω → 1.5 kΩ Empedans Uyumu** | `SA605D` `3.0 pF` giriş parazitiğini soğurur (`430 nH` + `2.7 pF`): **IL = 0.39 dB**, **$S_{11} = -19.1\ \text{dB}$** @ 98 MHz | Cadence AWR 22.1 |
| **Kaskad RF Ön Katı** | Uçtan uca `50 Ω` Anten → `1.5 kΩ` Mikser: **+13.54 dB** @ 98 MHz, Anten **$S_{11} < -13.59\ \text{dB}$**, Ters İzolasyon **$S_{12} < -32.4\ \text{dB}$**; Hibrit LO (`>102 MHz` HS) ile **39.6 dB** üst bant imaj bastırma | Cadence AWR 22.1 |
| **22 kHz Anti-Aliasing Filtre** | Tek `+5V_ANA` (`VREF = 2.5 V`), 2. derece Butterworth Sallen-Key (`OPA1656`, `4.7 kΩ / 2.2 nF / 1.1 nF`): **$f_c = 21.77\ \text{kHz}$**, entegre gürültü **$1.97\ \mu\text{V}_{\text{rms}}$** (`3.0 Vpp` `PCM1808` FS'e göre **114.6 dB SNR**) | LTspice 26.0.2 |
| **4 Katmanlı PCB (`100 × 80 mm`)** | JLCPCB `JLC04161H-7628` (`0.362 mm` 50 Ω mikroşerit), kesintisiz `In1.Cu` tam GND, `In2.Cu`'da 4 ayrık güç adası (`+5V_RF`, `+5V_ANA`, `+3V3_LO`, `+3V3_DIG`), `39` GND çit viası, `Laird BMI-S-105` RF ekranlama kafesi, **0 ERC hatası/uyarısı**, **0 bağlanmamış hat** | KiCad 9.0.6 + Schemalyzer 220+ + Zonenberg 15-Cat |
| **Gömülü Sistem ve Canlı DSP** | `ESP32-S3` (Wi-Fi/BLE KAPALI) + `Si5351A` + `PCM1808` 24-bit I2S → USB-C CDC → Python 7-terimli Blackman-Harris FFT (sentetik doğrulamada **SNR = 97.85 dB**, **THD = −91.78 dB**, **SFDR = 93.75 dBc**, **ENOB = 14.79 bit**) | PlatformIO + Python |

## Sistem Mimarisi

```mermaid
flowchart LR
    ANT["SMA 50 Ω Anten (J1)"] --> BPF["5. Derece LC BPF (88–108 MHz)"]
    BPF --> LNA["MAR-6+ MMIC LNA + 6 dB Pi-Pad"]
    LNA --> MATCH["50 Ω → 1.5 kΩ Uyum + VNA Portu (J2)"]
    MATCH --> MIX["SA605D Mikser ve 10.7 MHz IF Demod"]
    LO["Si5351A Hibrit LO (I2C)"] --> MIX
    MIX --> AAF["OPA1656 22 kHz Sallen-Key AAF"]
    AAF --> ADC["PCM1808 24-Bit I2S ADC"]
    ADC --> MCU["ESP32-S3-WROOM-1 (Wi-Fi/BLE KAPALI)"]
    MCU --> USB["USB-C CDC → Python Canlı FFT"]
```

## Öne Çıkan Tasarım Kararları ve Ödünleşimler

1. **Sonlu-$Q$ BPF Koruma Bandı (AWR):** İdeal 88–108 MHz Chebyshev değerleri $Q_L = 45$ indüktörlerle `3.8–7.6 dB` araya girme kaybına yol açtı. Tasarımın `84–112 MHz` koruma bandına genişletilmesi ve E12 tel sarımlı indüktörler ($Q_L = 70$) kullanılmasıyla orta bant kaybı **1.74 dB**'ye ve geçiş bandı düşüşü `< 0.6 dB` seviyesine indirildi.
2. **Akıllı Hibrit LO Enjeksiyonu:** 108 MHz'de Alt-Taraf (Low-Side) LO kullanıldığında imaj frekansı 86.6 MHz'de (geçiş bandının yalnızca `1.4 MHz` altında) kalır. Gömülü yazılımda 102 MHz üzerinde `Si5351A`'nın Üst-Taraf LO'ya ($f_{\text{RF}} + 10.7\ \text{MHz}$) geçirilmesiyle imaj 129.4 MHz'e taşınmış ve sıfır donanım maliyetiyle **39.6 dB** imaj bastırma kazanılmıştır.
3. **Anahtarlamasız 4 Raylı Doğrusal PDN:** 4 LDO'nun tamamında (`MIC5219-5.0` ×2, `LP5907-3.3`, dijital termal marj için `NCP1117-3.3` SOT-223) ferrit öncesi `2.2 µF` kararlılık kondansatörleri, `FB1–FB4` Pi-filtreler ve `1A PTC + SS34 + SMBJ15A` giriş koruması kullanılmıştır.
4. **Modüler VNA ve IF Test Edilebilirliği:** RF ön katını bağımsız karakterize etmek için `0 Ω` köprülü (`R5`/`R6`) SMA VNA test portu (`J2`), `10.7 MHz` IF SMA çıkışı (`J3`) ve 10 adet altın kaplama test noktası (`TP1–TP10`) eklenmiştir.

## Simülasyon ve Analiz (Cadence AWR & LTspice)

### Cadence AWR 22.1 — RF Ön Kat S-Parametreleri ve Kararlılık

| 88–108 MHz 5. Derece BPF (`İdeal` vs. `Gerçek Q=70` E12) | Tam Kaskad RF Zinciri (`S21`, `S11`, `S22`, `S12`) |
| :---: | :---: |
| <img src="docs/awr_graphs/G1_BPF_Ideal_vs_RealQ.png" alt="BPF S11/S21" width="420" /> | <img src="docs/awr_graphs/G6_Full_RF_FrontEnd_Chain.png" alt="Tam RF Zinciri" width="420" /> |

| `MAR-6+` MMIC LNA + 6 dB Pi-Pad S-Parametreleri | Geniş Bant Kararlılık ($K > 2.79$, $\mu_1 > 5.12$, `10 MHz–3 GHz`) |
| :---: | :---: |
| <img src="docs/awr_graphs/G2_LNA_MAR6_SParams.png" alt="LNA S-Parametreleri" width="420" /> | <img src="docs/awr_graphs/G3_LNA_Stability_3GHz.png" alt="LNA Kararlılık" width="420" /> |

## Donanım Tasarımı (Şematikler ve 4 Katmanlı PCB)

### KiCad 9 Hiyerarşik Şematikler (Kök + 5 Alt Sayfa)

> Tam yazdırılabilir vektör şematik seti: **[`kicad/fab_jlcpcb/Proje1B_Schematics.pdf`](kicad/fab_jlcpcb/Proje1B_Schematics.pdf)**

#### Sayfa 1 — RF Ön Kat (88–108 MHz BPF, `MAR-6+` LNA, 50 Ω → 1.5 kΩ Uyum ve VNA Portu)

<p align="center">
  <img src="kicad/fab_jlcpcb/sch_svg/Proje1B_FM_Receiver_ADC-01_RF_FrontEnd.svg" alt="Sayfa 1 RF Ön Kat Şematiği" width="850" />
</p>

<details>
<summary><b>Diğer Şematik Sayfalarını Genişlet (Kök Hiyerarşi + Sayfa 2–5)</b></summary>

#### Kök — Sistem Blok Hiyerarşisi
<img src="kicad/fab_jlcpcb/sch_svg/Proje1B_FM_Receiver_ADC.svg" alt="Kök Şematik Sayfası" width="850" />

#### Sayfa 2 — `Si5351A` Yerel Osilatör, `SA605D` Mikser ve 10.7 MHz IF Demodülatör
<img src="kicad/fab_jlcpcb/sch_svg/Proje1B_FM_Receiver_ADC-02_LO_Mixer_IF.svg" alt="Sayfa 2 LO Mikser IF" width="850" />

#### Sayfa 3 — `OPA1656` 22 kHz Butterworth AAF, `PCM1808` 24-Bit I2S ADC ve Ses Çıkışı
<img src="kicad/fab_jlcpcb/sch_svg/Proje1B_FM_Receiver_ADC-03_Analog_ADC_Audio.svg" alt="Sayfa 3 Analog ADC Ses" width="850" />

#### Sayfa 4 — `ESP32-S3-WROOM-1`, USB-C, OLED ve Döner Enkoder Arayüzü
<img src="kicad/fab_jlcpcb/sch_svg/Proje1B_FM_Receiver_ADC-04_MCU_UI_USB.svg" alt="Sayfa 4 MCU UI USB" width="850" />

#### Sayfa 5 — 4 Raylı Doğrusal PDN (`+5V_RF`, `+5V_ANA`, `+3V3_LO`, `+3V3_DIG`) ve Giriş Koruması
<img src="kicad/fab_jlcpcb/sch_svg/Proje1B_FM_Receiver_ADC-05_Power_PDN.svg" alt="Sayfa 5 Güç PDN" width="850" />

</details>

### PCB Yerleşimi ve 3B Görseller

| 3B Üst Görünüm (RF Ekranlama Kafesi ve Yerleşim) | 3B Alt Görünüm (Kesintisiz Referans Mimarisi) |
| :---: | :---: |
| <img src="kicad/fab_jlcpcb/Proje1B_3D_Top.png" alt="PCB 3B Üst" width="420" /> | <img src="kicad/fab_jlcpcb/Proje1B_3D_Bottom.png" alt="PCB 3B Alt" width="420" /> |

| 2B Üst Bakır ve Serigrafi (`F.Cu`) | 2B Alt Bakır ve Serigrafi (`B.Cu`) |
| :---: | :---: |
| <img src="kicad/fab_jlcpcb/Proje1B_PCB_Top.svg" alt="PCB 2B Üst" width="420" /> | <img src="kicad/fab_jlcpcb/Proje1B_PCB_Bottom.svg" alt="PCB 2B Alt" width="420" /> |

### Katman Yapısı ve Üretim Özellikleri

| Özellik | Değer |
| :--- | :--- |
| EDA Aracı | KiCad 9.0.6 |
| Kart Boyutları ve Katman Yapısı | `100 × 80 mm`, 4 Katman JLCPCB `JLC04161H-7628` (`Sinyal / Tam GND / 4 Ayrık Güç Adası / Sinyal`) |
| Kontrollü Empedans | `In1.Cu` GND üzerinde `0.362 mm` `50 Ω` mikroşerit (`F.Cu`) |
| RF İzolasyon | `Laird BMI-S-105` RF ekranlama kafesi + `39` GND çit viası |
| Malzeme Listesi (BOM) ve CPL | [`bom/BOM_phase1.md`](bom/BOM_phase1.md) (~$47 BOM) · [`kicad/fab_jlcpcb/Proje1B_BOM.csv`](kicad/fab_jlcpcb/Proje1B_BOM.csv) · [`kicad/fab_jlcpcb/Proje1B_CPL.csv`](kicad/fab_jlcpcb/Proje1B_CPL.csv) |
| Gerber ve Delik Dosyaları | [`kicad/fab_jlcpcb/gerbers/`](kicad/fab_jlcpcb/gerbers/) |

## Sayısal Sinyal İşleme (24-Bit I2S FFT)

<p align="center">
  <img src="docs/phase4_fft_demo_verification.png" alt="24-Bit I2S FFT SNR THD SFDR Doğrulaması" width="760" />
</p>

## Depo Yapısı

```text
fm-superhet-receiver/
├── DESIGN_SPEC.md                          # Kilitlenmiş sistem mimarisi ve katman yapısı
├── README.md                               # İngilizce dokümantasyon
├── README.tr.md                            # Türkçe dokümantasyon
├── awr/
│   ├── Proje1B_FM_FrontEnd.emp             # Cadence AWR 22.1 projesi (6 şematik, 6 grafik)
│   └── models/MAR-6+/                      # Resmi Mini-Circuits MAR-6+ S2P Touchstone dosyaları
├── ltspice/                                # 22 kHz Butterworth Sallen-Key AC, Gürültü, Geçici analiz dosyaları
├── kicad/
│   ├── Proje1B_FM_Receiver_ADC.kicad_pro   # KiCad 9.0.6 4 katmanlı proje (Kök + 5 alt sayfa)
│   ├── Proje1B.kicad_sym / Proje1B.pretty/ # Yerel şematik sembolleri ve özel RF ayak izleri
│   └── fab_jlcpcb/                         # Üretim Gerber'ları, delik, BOM, CPL, PDF, 2B SVG, 3B PNG
├── firmware/                               # PlatformIO ESP32-S3 yazılımı (Si5351A + PCM1808 + OLED + EC11)
├── scripts/
│   ├── rf_link_budget.py                   # Kaskad NF/IIP3/SFDR link bütçesi ve mikroşerit hesaplayıcı
│   └── live_fft_analyzer.py                # USB-C 24-bit I2S FFT / SNR / THD / SFDR / ENOB analizörü
├── bom/BOM_phase1.md                       # Yerel/global stok doğrulanmış BOM ve maliyet dökümü (~$47)
└── docs/                                   # Faz 1–4 raporları, AWR grafikleri, Schemalyzer ve Zonenberg incelemeleri
```

## Kurulum ve Yeniden Üretim

```bash
# Çevrimdışı 24-bit sentetik doğrulama (PCM1808 + OPA1656 AAF modellemesi)
python scripts/live_fft_analyzer.py --demo --save docs/phase4_fft_demo_verification.png

# ESP32-S3 USB-C CDC üzerinden canlı donanım yakalama
python scripts/live_fft_analyzer.py --port COM5 --tune 98.4 --frames 16 --save docs/measured_fft.png
```

- **Gömülü Yazılım (`ESP32-S3`):** `firmware/` klasörünü PlatformIO ile açıp `pio run -t upload` komutuyla yükleyebilirsiniz.
- **RF ve Analog Simülasyonlar:** `awr/Proje1B_FM_FrontEnd.emp` dosyasını Cadence AWR 22.1'de açabilir veya `ltspice/` altındaki `.cir` dosyalarını LTspice 26.x ile çalıştırabilirsiniz.

## Donanım Durumu ve Laboratuvar Test Planı

> **Durum: Tasarım Tamamlandı — PCB Üretimi ve Fiziksel Laboratuvar Testi Planlanıyor**
>
> Planlanan donanım devreye alma ve karakterizasyon adımları (ayrıntılar: [`docs/phase4_bringup_and_test_plan.md`](docs/phase4_bringup_and_test_plan.md)):
> - [ ] Kademeli 4 raylı LDO güç açılışı, termal ve dalgalanma (ripple) doğrulaması (`TP1–TP10`).
> - [ ] `J1` → `J2` (`0 Ω` köprü) üzerinden bağımsız RF ön kat VNA S-parametre taraması (`S11`/`S21`, `88–108 MHz`).
> - [ ] `J3` üzerinde `10.7 MHz` IF ve `Si5351A` hibrit Alt/Üst-Taraf LO spektrum doğrulaması.
> - [ ] Canlı FM yayını alımı ve 24-bit I2S USB-C FFT (`SNR`/`THD`/`SFDR`/`ENOB`) ölçümü.

## Yapay Zekâ Destekli İş Akışı Şeffaflığı

Bu proje, çekirdek RF/analog mühendislik kararları tamamen insan kontrolünde tutularak **Google Antigravity** ile **minimal ve hedef odaklı yapay zekâ desteği** kullanımını test etmektedir:

- **Manuel Çekirdek Mühendislik:** Tüm **Cadence AWR 22.1** RF simülasyonları (BPF sonlu-$Q$ taramaları, `MAR-6+` S2P kararlılık/kazanç analizi, Smith Chart uyumu) ve **KiCad 9.0.6** şematik çizimi, yerleşim ve RF mikroşerit yönlendirmesi (yalnızca RF dışı dijital/kontrol hatlarında **Freerouting** kullanılmıştır).
- **Minimal Yapay Zekâ Kapsamı:** Python yardımcı betikleri (`rf_link_budget.py`, `live_fft_analyzer.py`), `ESP32-S3` yazılım iskeleti, `OPA1656` AAF için `ltspice` MCP netlist doğrulaması, **Schemalyzer 220+** / **Zonenberg 15-kategori** üretim öncesi denetimleri ve `e-komponent` / `ozdisan` MCP'leri ile canlı BOM stok/fiyat kontrolü.

## Lisans

- **Donanım / Şematik / PCB / RF ve Devre Modelleri (`kicad/`, `awr/`, `ltspice/`, `bom/`):** **CERN Open Hardware Licence Version 2 — Permissive (CERN-OHL-P v2)** ile lisanslanmıştır. Bkz. [LICENSE-HARDWARE](LICENSE-HARDWARE).
- **Gömülü Yazılım, Betikler ve Dokümantasyon (`firmware/`, `scripts/`):** **MIT Lisansı** ile lisanslanmıştır. Bkz. [LICENSE](LICENSE).

## İletişim

**Burak Yağız Güllü** — [LinkedIn](https://www.linkedin.com/in/gulluburakyagiz/) · [GitHub](https://github.com/burakygzgll) · `gulluburakyagiz@gmail.com`
