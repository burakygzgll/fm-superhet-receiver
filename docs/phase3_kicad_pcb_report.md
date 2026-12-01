# Proje 1B — Faz 3 KiCad 9 Hiyerarşik Şematik & 4-Katmanlı PCB Raporu

> **Araç:** KiCad 9.0.6 (`kicad-cli` + `pcbnew` Python API)  
> **PCB Stack-Up:** JLCPCB 4-Katmanlı `JLC04161H-7628` (`100.0 × 80.0 mm`, 1.6 mm, 1 oz, $W_{50\Omega} = 0.362\ \text{mm}$)  
> **Proje Dosyası:** `kicad/Proje1B_FM_Receiver_ADC.kicad_pro`

---

## 1. 5 Alt Sayfalı Hiyerarşik Şematik & ERC Sonucu

| Sayfa | Dosya | İçerik |
|---|---|---|
| **Root (1)** | `kicad/Proje1B_FM_Receiver_ADC.kicad_sch` | 5 alt bloğun üst seviye hiyerarşik bağlantıları |
| **Sheet 1 (2)** | `kicad/01_RF_FrontEnd.kicad_sch` | SMA Anten (`J1`), ESD (`D1`), AWR'de optimize edilen E12 5. derece LC BPF (`330/560/18 nH`, `8.2/4.7/150 pF`), `MAR-6+` (`U1`, `WW107`) + Bias-Tee + 6 dB Pi-pad (`150/39/150 Ω`), 0 Ω köprü + VNA SMA test portu (`J2`), `430 nH / 2.7 pF` 50 Ω → 1.5 kΩ matching, `SH1` RF kalkan |
| **Sheet 2 (3)** | `kicad/02_LO_Mixer_IF.kicad_sch` | `Si5351A` (`U2`) + 25 MHz kristal (`Y1`), `SA605D` (`U3`) aktif mikser/IF/FM demod + `763-0107-A5` 10.7 MHz seramik IF filtre (`FL1`) + IF SMA test portu (`J3`) + `CDA10.7MG40` quadrature diskriminatör (`Y2`) + RSSI RC filtresi |
| **Sheet 3 (4)** | `kicad/03_Analog_ADC_Audio.kicad_sch` | `OPA1656IDR` (`U4A`: LTspice onaylı 22 kHz Butterworth Sallen-Key `4.7 kΩ / 2.2 nF / 1.1 nF`, `U4B`: `VREF_2V5` tampon), `PCM1808QPWRQ1` (`U5`) 24-bit I2S ADC, `LM386M` (`U6`) lineer ses amfisi → 3.5 mm TRS (`J4`) & 8 Ω hoparlör header (`J5`) |
| **Sheet 4 (5)** | `kicad/04_MCU_UI_USB.kicad_sch` | `ESP32-S3-WROOM-1-N16` (`U7`, Wi-Fi/BLE yazılımda kapalı), 16-pin USB-C (`J6`, sadece veri/programlama), 0.96" I2C OLED header (`J7`), `EC11` döner enkoder (`SW3`), 4× M3 GND montaj deliği (`H1..H4`) |
| **Sheet 5 (6)** | `kicad/05_Power_PDN.kicad_sch` | 7–12V DC Jack (`J8`), `SS34` ters polarite diyotu (`D2`), 4 ayrık lineer LDO + ferrit boncuk (`+5V_RF`, `+5V_ANA`, `+3V3_LO`, `+3V3_DIG`) + `PWR_FLAG` tanımları |

- **KiCad 9 ERC Sonucu (`kicad/erc_report.json`):** **`0` ERC Hatası (`ERC_ERRORS = 0`)**, `0` elektriksel uyarı.
- **Özel RF Ayak İzleri (`kicad/Proje1B.pretty/`):** `Mini-Circuits_WW107.kicad_mod` (`MAR-6+`), `Filter_10M7_4SMD.kicad_mod` (`763-0107-A5` & `CDA10.7MG40`).

---

## 2. 4-Katmanlı PCB Yerleşimi (`kicad/Proje1B_FM_Receiver_ADC.kicad_pcb`)

- **Boyut & Bileşenler:** `100.0 × 80.0 mm`, **124 ayak izi**, **81 net**, **43 RF/LO GND via fence** (3.0 mm aralık, $\ll \lambda/20$), **153 güç/GND fanout via**.
- **Katman Görevleri:**
  - **L1 (`F.Cu`):** `0.362 mm` 50 Ω RF/LO/IF mikroşerit hatları + analog + I2S/I2C/USB.
  - **L2 (`In1.Cu`):** Kesintisiz tam kart **Solid GND** düzlemi.
  - **L3 (`In2.Cu`):** 1.0 mm izolasyon aralıklı 4 ayrık güç adası (`+5V_RF`, `+3V3_LO`, `+5V_ANA`, `+3V3_DIG`).
  - **L4 (`B.Cu`):** İkincil GND bakır dökümü + dikey sinyal yönlendirmesi.
- **Fiziksel Bölgeleme:** Soldan sağa `RF Ön Kat (Sol-Üst)` → `LO & 10.7 MHz IF (Orta)` → `Analog/ADC/Ses (Sağ-Alt)` → `ESP32-S3/OLED/USB-C (Sağ-Üst)` + `4 Raylı Lineer PDN (Sol-Alt)`.

---

## 3. Üretim & DFM Çıktı Paketi (`kicad/fab_jlcpcb/`)

- **Gerberler (`fab_jlcpcb/gerbers/`):** `F.Cu`, `In1.Cu`, `In2.Cu`, `B.Cu`, `F/B Paste`, `F/B SilkS`, `F/B Mask`, `Edge.Cuts`, `.gbrjob`, Excellon `.drl` + matkap haritası PDF.
- **Montaj & Dokümantasyon:** `Proje1B_BOM.csv`, `Proje1B_CPL.csv` (Pick & Place), `Proje1B_Schematics.pdf` (6 sayfa), `Proje1B_PCB_Top.svg`, `Proje1B_PCB_Bottom.svg`.

### Üretim Öncesi Son KiCad GUI İnce Ayar Listesi (`kicad/drc_report.json`)
Otomatik 0.5 mm ızgara A* yönlendirici sonrası **0 matkap kuralı hatası** (`drill_out_of_range = 0`) ve **yalnızca 4 yol kesişimi** kalmıştır. JLCPCB'ye sipariş vermeden önce KiCad 9 PCB Editor'de (~15–20 dk interaktif Push-and-Shove) kapatılması gereken son kalemler:
1. İnce aralıklı IC pin çıkışlarındaki (`U2` MSOP-10, `U5` TSSOP-14, `J6` USB-C) son `30` bağlanmamış net / `clearance` noktasının KiCad'in `0.15 mm` interaktif yönlendiricisiyle temizlenmesi.
2. `SH1` (RF Shield Can) duvar hizasındaki `courtyards_overlap` kalemlerinin kalkan duvarıyla çakışmayacak şekilde son hizalanması ve `B` tuşuyla bakır dolguların tazelenmesi (`0 DRC error`).
