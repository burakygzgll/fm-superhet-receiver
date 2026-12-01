# LinkedIn Teknik Paylaşım Taslağı — Proje 1B

## Türkçe Versiyon

RF ön kat, analog sinyal işleme ve gömülü sistem tasarımını tek bir 4-katmanlı kartta birleştiren yeni donanım projemi tamamladım: **88–108 MHz FM Bandı LNA + Süperheterodin Alıcı & 24-Bit I2S ADC Kartı (100 × 80 mm, JLCPCB JLC04161H-7628)**.

Tasarım sırasında simülasyon ve donanım denetimlerinin beni nasıl kurtardığına dair 4 somut mühendislik notu:

1. **Sonlu-Q BPF Gerçeği (Cadence AWR 22.1):** Teorik 88–108 MHz 5. derece Chebyshev LC filtre, gerçekçi SMD bobin Q-faktörüyle (Q=45) 3.8–7.6 dB kayıp verdi. Filtreyi 84–112 MHz koruma bantlı standart E12 değerlere (330/560/18 nH, Q=70) çekerek orta bant kaybını **1.74 dB**'ye, geri dönüş kaybını **S11 < −13.8 dB**'ye indirdim.
2. **Bedelsiz Üst-Bant İmaj Bastırması:** 108 MHz'de Low-Side LO (97.3 MHz) imajı 86.6 MHz'e (geçiş bandına 1.4 MHz mesafeye) düşüyor. `ESP32-S3` yazılımında `Si5351A`'yı 102 MHz üzerinde otomatik **High-Side LO** (`f_RF + 10.7 MHz`) moduna geçirerek ek donanım olmadan **39.6 dB** imaj bastırması elde ettim.
3. **Resmi S2P LNA + 6 dB Pi-Pad:** Mini-Circuits `MAR-6+` resmi S-parametre modeli ve aktif mikser (`SA605D`) arasına koyduğum 6 dB Pi-pad ile 88–108 MHz bandında **+15.66 dB** kazanç (0.03 dB düzlük), **S22 = −50.3 dB** ve 10 MHz–3 GHz bandında **K_min = 2.79** koşulsuz kararlılık doğruladım.
4. **Analog + 24-Bit ADC + 4-Katmanlı PDN:** `OPA1656` 22 kHz Butterworth Sallen-Key filtresini LTspice'ta **1.97 µVrms** (114.6 dB SNR) olarak doğruladım. Kartta anahtarlamalı regülatör kullanmadan 4 ayrık lineer LDO (`+5V_RF`, `+5V_ANA`, `+3V3_LO`, `+3V3_DIG`), kesintisiz `In1.Cu` Solid GND, RF kalkan kafesi (`Laird BMI-S-105`), 39 GND via fence ve USB-C üzerinden 24-bit I2S → Python Blackman-Harris FFT akışı kurdum.

Şematik **0 ERC hata / 0 uyarı** (Schemalyzer 220+ PASS), 4-katmanlı PCB ise **0 bağlanmamış net / 0 şematik eşlik farkı** ile JLCPCB üretim paketine (Gerber, ayrı PTH/NPTH Drill, BOM, CPL) hazır.

*(Görsel önerisi: 1. slayt `Proje1B_3D_Top.png`, 2. slayt `Proje1B_3D_Bottom.png`, 3. slayt `phase4_fft_demo_verification.png`, 4. slayt AWR S21/S11 & Smith Chart ekran görüntüsü)*

#RFEngineering #PCBDesign #KiCad #CadenceAWR #LTspice #MixedSignal #HardwareEngineering #ESP32 #EmbeddedSystems

---

## English Version

Completed the full design, simulation, and pre-fab verification of a 4-layer **88–108 MHz FM RF Front-End, Superheterodyne Receiver & 24-Bit I2S Audio ADC board** (`100 × 80 mm`, JLCPCB `JLC04161H-7628`).

Four engineering trade-offs verified across Cadence AWR, LTspice, and KiCad 9:
- **Finite-Q BPF Optimization (AWR 22.1):** Realistic inductor Q turned an ideal 88–108 MHz 5th-order Chebyshev BPF into 3.8–7.6 dB loss. Guard-banding to 84–112 MHz with E12 wirewound values (`330/560/18 nH`, Q=70) achieved **1.74 dB midband IL** and **S11 < −13.8 dB**.
- **Hybrid LO Injection in Firmware:** Switching `Si5351A` from Low-Side to High-Side LO above 102 MHz pushes the 108 MHz image from 86.6 MHz to 129.4 MHz, recovering **39.6 dB** image rejection at zero BOM cost.
- **Unconditionally Stable MMIC Stage:** Official Mini-Circuits `MAR-6+` S2P + Bias-Tee + 6 dB Pi-pad + 50 Ω → 1.5 kΩ matching (absorbing `SA605D`'s 3 pF parasitic) yields **+13.54 dB** cascaded front-end gain and **K_min = 2.79** (10 MHz–3 GHz).
- **Quiet Mixed-Signal & 24-Bit Capture:** `OPA1656` 22 kHz Butterworth AAF (**1.97 µVrms** integrated noise in LTspice, 114.6 dB SNR) feeding `PCM1808` + `ESP32-S3` (Wi-Fi/BLE off) → USB-C Python 7-term Blackman-Harris FFT analyzer, powered by 4 isolated linear LDO rails over an unbroken `In1.Cu` solid ground plane (**0 ERC errors/warnings**, **0 unconnected nets**, **0 schematic parity**).

#RFDesign #PCBDesign #KiCad #MicrowaveOffice #LTspice #AnalogDesign #HardwareEngineering #EmbeddedSystems
