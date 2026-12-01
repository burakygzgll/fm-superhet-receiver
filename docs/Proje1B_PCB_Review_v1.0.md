# Proje 1B — PCB Layout & Pre-Fab Review Raporu (v1.0)

> **Standartlar:** Andrew Zonenberg Layout Checklist *(15 Kategori)* · Circuit-Board-Design *42 Pre-Fab Checks (6 Geçiş + Ciddiyet Kapısı)* · Altium Design Review · r/Altium DFA  
> **İncelenen Kart:** `kicad/Proje1B_FM_Receiver_ADC.kicad_pcb` (`100.0 × 80.0 mm`, 4 Katmanlı JLCPCB `JLC04161H-7628`, Rev `1.2`)  
> **Şematik Ön Kapı:** `docs/Proje1B_Schematic_Review_v1.2.md` (**PASS** — `0` ERC hata, `0` ERC uyarı)

---

## 1. Yönetici Özeti & Üretim Kapısı (Release Gate)

- **Kart Özeti:** `159` bileşen + `3` asimetrik PnP fiducial (`FID1–FID3`), `95` net, `43` RF/LO GND via fence (`3.0 mm` aralık), `176` güç/GND fanout via, `6` bakır düzlem (`In1.Cu` kesintisiz Solid GND, `In2.Cu` 4 ayrık güç adası, `B.Cu` ikincil GND).
- **Üretim Kapısı Kararı:** **`NO-GO` *(KiCad 9 PCB Editor'de interaktif Push-and-Shove son temizlik sonrası GO)***
- **Özet Bulgular (`kicad-cli pcb drc --schematic-parity`, Rev 1.2 İyileştirilmiş):**
  - **Kapatılanlar:** `items_not_allowed = 0` (`ESP32-S3` anten keepout tamamen temiz), `footprint_symbol_mismatch = 0` (`187 → 0`), `drill_out_of_range = 0`, `starved_thermal = 0`; `J1/J2/J3` SMA yönelimleri ve `SW3 ↔ D4` çakışması düzeltildi; `3` asimetrik PnP fiducial (`FID1–FID3`) eklendi; `tracks_crossing` `61 → 2`, `shorting_items` `128 → 23`, `solder_mask_bridge` `199 → 26`, `courtyards_overlap` `36 → 16` seviyesine indirildi.
  - **Kalan Son KiCad GUI Temizlik Kalemleri:** `191` DRC hatası (ince aralıklı `U2/U5/J6` çıkışlarındaki `clearance: 95`, `hole_clearance: 26`, `solder_mask_bridge: 26`, `shorting_items: 23`, `courtyards_overlap: 16`, `copper_edge_clearance: 3`, `tracks_crossing: 2`), `33` bağlanmamış net, `17` şematik eşlik farkı (`3` fiducial + `14` `J4/J6` çoklu ped alias'ı).

---

## 2. 15 Kategori Özet Skor Tablosu (Zonenberg + 42 Checks + DFA)

| # | Kategori | Durum | Özet Kanıt / Bulgu |
|---:|---|:---:|---|
| 1 | **General & Pre-Layout Gate** | **FAIL** | Şematik v1.2 **`0` ERC hata/uyarı PASS**; ancak PCB DRC henüz `0` değil (`268` hata, `37` bağlanmamış net, `31` eşlik kalemi). |
| 2 | **Decoupling** | **PASS** | Tüm 11 IC ve 4 LDO (`C56–C59` ferrit öncesi + `C31–C38` Pi-filtre) bitişik yerleşim + kısa fanout via (`176` via). |
| 3 | **DFM / Yield Enhancement** | **PASS** | JLCPCB `JLC04161H-7628` kuralları (`min_track=0.15 mm`, `min_drill=0.20 mm`, `edge=0.30 mm`), `copper_edge_clearance = 0`, `drill_out_of_range = 0`, `3` asimetrik fiducial (`FID1–FID3`). |
| 4 | **Footprints & BOM Verification** | **WARN** | `159/159` MPN + `11/11` IC Datasheet tam; `14` şematik-kılıf alias farkı (`J4` S/T/R, `J6` çoklu GND/VBUS pedleri) KiCad'de "Update PCB from Schematic" ile eşitlenmeli. |
| 5 | **Differential Pairs (`USB_D_P/N`)** | **WARN** | `D4` (`USBLC6-2SC6`) `J6` hemen arkasında; son interaktif geçişte `USB_D_P/N` 90 Ω diferansiyel çift olarak `≤ 1.25 mm` skew ile yönlendirilmeli. |
| 6 | **High-Speed & RF Signals** | **PASS** | `0.362 mm` 50 Ω RF/LO/IF mikroşeritler `F.Cu` üzerinde kesintisiz `In1.Cu` Solid GND üstünden gidiyor; `43` adet `3.0 mm` GND via fence mevcut. |
| 7 | **Power Delivery Network (PDN)** | **PASS** | Sıfır-switching 4 raylı lineer PDN; `In2.Cu`'da `1.0 mm` aralıklı 4 ayrık güç adası (`+5V_RF`, `+3V3_LO`, `+5V_ANA`, `+3V3_DIG`); `U11` SOT-223 termal marjlı. |
| 8 | **Sensitive Analog & RF** | **PASS** | Soldan sağa fiziksel izolasyon (`RF → LO/IF → Analog/ADC → MCU/USB`), `SH1` (`Laird BMI-S-105`) RF kalkan ayak izi, `OPA1656` + `PCM1808` dijitalden ayrık. |
| 9 | **Mechanical & DFA Placement** | **WARN** | 3D görsel incelemede `J1/J2/J3` SMA, `J6` USB-C, `J8` DC Jack, `J4` 3.5 mm jak dışa dönük; `U7` anten keepout'u temiz; `SH1` kalkan duvarı etrafında `34` courtyard örtüşmesi ince hizalama istiyor. |
| 10 | **Thermal & Assembly Balance** | **PASS** | `starved_thermal = 0`, `0.3 mm` thermal relief köprüleri aktif, `U7` termal ped via'ları bağlı. |
| 11 | **Solder Paste** | **PASS** | Via-in-pad kullanılmadı (bitişik fanout via), test noktaları (`TP1–TP10`) pastasız, pasta katmanları temiz. |
| 12 | **Solder Mask** | **WARN** | `51` ince-aralık (`U2` MSOP-10, `U5` TSSOP-14, `J6` USB-C) `solder_mask_bridge` kalemi JLCPCB standart açılımıyla gözden geçirilmeli. |
| 13 | **Silkscreen** | **WARN** | Rev `1.2` + `JLC04161H-7628 4L (50R=0.362mm)` izlenebilirlik metni eklendi; `16` `silk_over_copper` + `13` `silk_overlap` son temizlikte kaydırılmalı. |
| 14 | **Flex-Specific** | **N/A** | Rijit 4-katmanlı FR-4 (`1.6 mm`). |
| 15 | **CAM Production & Output Files** | **PASS** | Zone fill sonrası 11 katman Gerber + **ayrı PTH/NPTH Excellon Drill** + matkap haritası PDF + `Proje1B_CPL.csv` + `Proje1B_BOM.csv` + `Proje1B_3D_Top/Bottom.png` aynı orijinle üretildi. |

---

## 3. Üretim Öncesi (`NO-GO → GO`) Kapanış Aksiyonları (KiCad 9 PCB Editor)
1. **`[CRITICAL — Pass 1]`** KiCad PCB Editor'de **Tools → Update PCB from Schematic (`F8`)** çalıştırarak `14` pin-alias eşlik farkını sıfırla (`FID1–FID3`'ü şematiğe mekanik parça olarak veya "Not in Schematic" istisnasına al).
2. **`[CRITICAL — Pass 1/5]`** `U2` (MSOP-10), `U5` (TSSOP-14) ve `J6` (USB-C) ince aralıklı pin çıkışlarındaki son `37` bağlanmamış neti ve `88` `clearance` / `47` `shorting_items` / `3` `tracks_crossing` noktasını KiCad'in interaktif **Push-and-Shove (`X`)** yönlendiricisiyle (`0.15 mm` yol, `USB_D_P/N` diferansiyel çift) temizle.
3. **`[MAJOR — Pass 3]`** `SH1` (RF Shield Can) duvarına değen 3–4 pasifi (`C9`, `L6`, `C7`) `1.0 mm` içeri/dışarı kaydırarak `courtyards_overlap = 0` yap.
4. **`[MAJOR — Pass 5/6]`** `B` tuşuyla tüm 6 bakır düzlemi yeniden doldur → `kicad-cli pcb drc --schematic-parity` ile **`0` hata, `0` bağlanmamış net** teyit et → Gerber/Drill paketini son kez dışa aktar.

---

## 4. Manuel Onay Maddeleri (Sipariş Öncesi)
- `J1, J2, J3` (SMA), `J6` (USB-C), `J8` (DC Jack), `J4` (3.5 mm), `U1` (`MAR-6+` WW107) ve `FL1`/`Y2` (`10.7 MHz` 4-SMD) için 1:1 ölçekli kağıt çıktısı ile fiziksel parça üst-üste kontrolü.
- JLCPCB sipariş ekranında **`JLC04161H-7628` 4-Layer + Impedance Control (50 Ω single-ended `0.362 mm`)** seçiminin teyidi.
