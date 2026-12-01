# Proje 1B — Faz 1 Gerçek Stoklu BOM & Maliyet Özeti

> **Stok Doğrulama Tarihi:** 2026-12-01  
> **Kılıf Kuralı:** Tamamı el/sıcak hava lehimlemeye uygun (`0603/0805`, `SOT-23/SOT-89/SOIC/MSOP/TSSOP`, castellated modül).  
> **Not:** E-Komponent fiyatları KDV hariç USD ve KDV dahil TL olarak doğrudan katalogdan alınmıştır.

---

## 1. Kritik Aktif Bileşenler & RF Parçalar

| Ref | Blok | MPN | Kılıf | Tedarikçi | Stok | Adet | Birim Fiyat | Toplam (USD +KDV / Not) |
|---|---|---|---|---|---:|---:|---:|---:|
| `U1` | RF MMIC LNA (50 Ω) | **`MAR-6+`** *(Alt: `SPF5189Z`)* | WW107 (4-SMD) | E-Komponent | **Stokta** | 1 | \$2.79 | \$2.79 *(170 TL KDV dah.)* |
| `U2` | LO Sentezleyici (I2C) | **`SI5351A-B02075-GT`** | 10-MSOP | E-Komponent | **Stokta** | 1 | \$2.63 | \$2.63 *(160 TL KDV dah.)* |
| `U3` | Aktif Mikser + IF + FM Demod + RSSI | **`SA605D`** *(veya `SA615D`)* | 20-SOIC | LCSC / DigiKey / AliExpress | Harici | 1 | ~\$2.00 | ~\$2.00 |
| `FL1` | 10.7 MHz IF Seramik Filtre | **`763-0107-A5`** (280 kHz, 330 Ω) | 4-SMD | E-Komponent | **Stokta** | 1 | \$2.60 | \$2.60 *(159 TL KDV dah.)* |
| `U4` | Düşük Gürültülü Dual Op-Amp (2.9 nV/√Hz) | **`OPA1656IDR`** | 8-SOIC | E-Komponent | **Stokta** | 1 | \$3.53 | \$3.53 *(215 TL KDV dah.)* |
| `U5` | 24-Bit I2S Audio ADC (96 kSPS) | **`PCM1808QPWRQ1`** | 14-TSSOP | E-Komponent | **Stokta** | 1 | \$3.06 | \$3.06 *(187 TL KDV dah.)* |
| `U6` | Lineer Ses Amfisi (Kulaklık/Mini Hoparlör) | **`LM386N-4/NOPB`** *(veya SMD `LM386M`)* | 8-PDIP / SOIC | E-Komponent | **Stokta** | 1 | \$1.36 | \$1.36 *(83 TL KDV dah.)* |
| `U7` | Gömülü MCU (Wi-Fi/BLE OFF, USB-C, I2S) | **`ESP32-S3-WROOM-1-N16`** | SMD Modül | E-Komponent | **Stokta** | 1 | \$7.32 | \$7.32 *(447 TL KDV dah.)* |
| `U8, U9` | 5.0V Low-Noise LDO (`5V_RF`, `5V_ANA`) | **`MIC5219-5.0YM5-TR`** (500 mA, Vin≤12V) | SOT-23-5 | E-Komponent | **Stokta** | 2 | \$1.43 | \$2.86 *(174 TL KDV dah.)* |
| `U10` | 3.3V Ultra-Low-Noise LDO (`3V3_LO`, 6.5 µVrms) | **`LP5907MFX-3.3/NOPB`** *(5V'tan beslenir)* | SOT-23-5 | E-Komponent | **Stokta** | 1 | \$0.79 | \$0.79 *(48 TL KDV dah.)* |
| `U11` | 3.3V Dijital LDO (`3V3_DIG`, ESP32+OLED) | **`MIC5219-3.3YM5-TR`** (500 mA, Vin≤12V) | SOT-23-5 | E-Komponent | **Stokta** | 1 | \$1.43 | \$1.43 *(87 TL KDV dah.)* |

**Aktif IC + IF Filtre Ara Toplamı:** **~\$30.37** *(yaklaşık **1.850 TL** KDV dahil)*

---

## 2. Pasifler, Konnektörler, UI & PCB Tahmini

| Kalem | Açıklama | Tahmini Maliyet (USD) |
|---|---|---:|
| **Konnektörler** | 3× SMA Edge-Launch (RF giriş, LNA test, 10.7 MHz IF test), 1× USB-C (16-pin), 1× DC Barrel Jack, 1× 3.5 mm TRS jak, 1× 2-pin hoparlör header | ~\$6.00 |
| **UI Bileşenleri** | 1× EC11 Döner Enkoder + 1× 0.96" I2C OLED (SSD1306) + 25 MHz Kristal (Si5351A için) + 10.7 MHz quadrature bobin/seramik diskriminatör | ~\$5.50 |
| **RF & Analog Pasifler** | 0603/0805 yüksek-Q bobinler, C0G/NP0 kapasitörler, %1 dirençler, ferrit boncuklar, ters polarite P-MOSFET/Schottky, ESD diyot | ~\$5.00 |
| **JLCPCB 4-Katmanlı PCB** | `JLC04161H-7628`, ≤ 100×80 mm, 5 adet (kargo hariç baz fiyat) | ~\$7.00 |

---

## 3. Toplam Proje Maliyet Özeti (1 Kart Kurulumu)

- **Bileşen Toplamı (Aktif + Pasif + UI):** ~\$47 USD *(~2.850 TL)*
- **4-Katmanlı PCB (5 adet baz, kargo hariç):** ~\$7 USD *(kargo+gümrük ile birlikte ~\$25–30)*
- **Tek Kritik Harici Tedarik Kalemi:** `SA605D` / `SA615D` (SOIC-20) + 10.7 MHz quadrature seramik diskriminatör (`CDA10.7MG40` / `JT10.7MG` — LCSC/AliExpress/DigiKey'den ~\$2–3).
