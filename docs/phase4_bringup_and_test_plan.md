# Proje 1B — Faz 4 Donanım Bring-Up & Laboratuvar Doğrulama Planı

> **Amaç:** JLCPCB'den gelen 4-katmanlı `Proje1B_FM_Receiver_ADC` kartının ilk enerjiden canlı FM dinleme + VNA + osiloskop + 24-bit Python FFT ölçümüne kadar sıfır riskle ayağa kaldırılması.

---

## 1. Adım 1 — Görsel Kontrol & Soğuk Kısa Devre Testi (Enerjisiz)
1. Multimetre diyot/süreklilik modunda `TP9/TP10 (GND)` ile her güç rayı (`TP5: VIN_PROT`, `TP1: +5V_RF`, `TP2: +5V_ANA`, `TP3: +3V3_LO`, `TP4: +3V3_DIG`, `TP6: VREF_2V5`) arasında direnç ölç (`> 1 kΩ` olmalı; kısa devre varsa enerji verme!).
2. Polarize eleman yönlerini (`D2`, `D3`, `C21`, `C29`, `LED1`, `LED2`, `U1 MAR-6+` Pin-1 noktası, `U2–U7` Pin-1) mikroskop/büyüteçle teyit et.

---

## 2. Adım 2 — Akım Sınırlı İlk Enerji & PDN Ripple Doğrulaması
1. Laboratuvar güç kaynağını **`8.0 V DC`**, **`150 mA` akım limiti** ile `J8`'e bağla (`LED1` yeşil yanmalı; boşta akım `~60–90 mA`).
2. Test noktalarında DC gerilimleri ve **20 MHz BW limitli AC-coupled** osiloskop ripple'ını ölç:

| Test Noktası | Hedef DC | Hedef Ripple (20 MHz BW) |
|---|---:|---:|
| `TP5` (`VIN_PROT`) | `~7.6 V` *(SS34 düşümü)* | < 10 mVpp |
| `TP1` (`+5V_RF`) | `5.00 V ± 2%` | **`< 1.0 mVpp`** |
| `TP2` (`+5V_ANA`) | `5.00 V ± 2%` | **`< 1.0 mVpp`** |
| `TP3` (`+3V3_LO`) | `3.30 V ± 2%` | **`< 0.5 mVpp`** *(LP5907)* |
| `TP4` (`+3V3_DIG`) | `3.30 V ± 2%` | **`< 5.0 mVpp`** |
| `TP6` (`VREF_2V5`) | `2.50 V ± 1%` | **`< 0.5 mVpp`** |

---

## 3. Adım 3 — RF Ön Kat VNA Karakterizasyonu (`J1` → `J2`)
1. `R5` (`0 Ω` köprü) **sökülü**, `R6` (`0 Ω` VNA tap) **takılı** iken NanoVNA / VNA'yı 50–150 MHz arasında SOLT kalibre et.
2. Port 1 → `J1` (SMA Anten), Port 2 → `J2` (SMA VNA Test) bağla (**giriş gücü ≤ −20 dBm** — `MAR-6+` doyuma girmesin!).
3. **AWR Faz 2 Beklenen Hedefler:**
   - $S_{21}$ (88–108 MHz): **`+13.0` – `+14.0 dB`** (BPF −1.74 dB + LNA +15.66 dB)
   - $S_{11}$ (88–108 MHz): **`< -12 dB`** (98 MHz'de ~`−25 dB`)
   - $S_{22}$ (88–108 MHz): **`< -20 dB`** (6 dB Pi-pad tamponlu)
4. Doğrulama bitince `R6`'yı sök, `R5`'i (`0 Ω`) tak → RF ön kat `SA605D` mikserine bağlanır.

---

## 4. Adım 4 — `ESP32-S3` + `Si5351A` LO & `10.7 MHz` IF Doğrulaması
1. `J6` (USB-C) üzerinden PlatformIO ile `firmware/src/main.cpp` kodunu yükle (`Wi-Fi/BLE OFF` aktif).
2. OLED ekranda `98.0 MHz | LO: 87.3 MHz` ve RSSI çubuğunu gör; `EC11` enkoderi çevirerek 100 kHz adımları test et (`> 102.0 MHz` geçişinde `HS-LO` moduna geçtiğini doğrula).
3. `J3` (10.7 MHz IF SMA Test Portu) üzerinde spektrum analizör / osiloskop ile 10.7 MHz IF taşıyıcısını (~280 kHz bant genişliği) teyit et.
4. `J4` (3.5 mm kulaklık) veya `J5` (8 Ω hoparlör) üzerinden canlı yerel FM istasyonu dinle.

---

## 5. Adım 5 — 24-Bit `PCM1808` I2S → USB-C Canlı Python FFT Doğrulaması
1. `TP7` (`AUDIO_DEMOD`) veya `TP8` (`SK_OUT`) üzerine 1 kHz / 2.6 Vpp (−1 dBFS) düşük bozulmalı test tonu uygula (veya canlı FM istasyonunu dinle).
2. PC'de canlı FFT analiz aracını çalıştır:
   ```powershell
   python scripts/live_fft_analyzer.py --port COM5 --tune 98.4 --frames 16 --save docs/measured_fft.png
   ```
3. **Hedef Metrikler (LTspice + Demo Doğrulama Referansı `docs/phase4_fft_demo_verification.png`):**
   - `SNR > 90 dB` (teorik tavan `97.9 dB @ -1 dBFS`)
   - `THD < -85 dB`
   - `SFDR > 90 dBc`
   - `ENOB > 14.5 bits`
