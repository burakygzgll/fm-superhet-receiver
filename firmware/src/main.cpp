/**
 * Proje 1B — FM 88-108 MHz Superheterodyne Receiver & 24-Bit I2S Audio ADC
 * MCU: ESP32-S3-WROOM-1-N16 (Wi-Fi & BLE explicitly DISABLED for RF silence)
 *
 * Pinout matches kicad/04_MCU_UI_USB.kicad_sch (Rev 1.2):
 *   - I2C_SDA   : GPIO8  (Pin 12) -> Si5351A (0x60) + 0.96" SSD1306 OLED (0x3C)
 *   - I2C_SCL   : GPIO9  (Pin 17)
 *   - I2S_SCKI  : GPIO5  (Pin 5)  -> PCM1808 MCLK (256 * Fs = 12.288 MHz @ 48 kSPS)
 *   - I2S_BCK   : GPIO6  (Pin 6)  -> PCM1808 BCK
 *   - I2S_LRCK  : GPIO7  (Pin 7)  -> PCM1808 LRCK
 *   - I2S_DOUT  : GPIO15 (Pin 8)  -> PCM1808 DOUT (24-bit I2S Slave)
 *   - RSSI_ADC  : GPIO4  (Pin 4)  -> SA605D Pin 7 RSSI (via 10k/100nF LPF)
 *   - ENC_A/B/SW: GPIO10 / GPIO11 / GPIO12 -> EC11 Rotary Encoder (100 kHz step)
 *
 * Smart Hybrid LO Injection (AWR Phase 2 Verified):
 *   - f_RF <= 102.0 MHz: Low-Side  (f_LO = f_RF - 10.7 MHz) -> image <= 80.6 MHz
 *   - f_RF >  102.0 MHz: High-Side (f_LO = f_RF + 10.7 MHz) -> image >= 123.5 MHz (>39 dB BPF rej.)
 */

#include <Arduino.h>
#include <Wire.h>
#include <WiFi.h>
#include <si5351.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <driver/i2s.h>

// --- Hardware Pin Map (KiCad Rev 1.2) ---
static constexpr int PIN_I2C_SDA  = 8;
static constexpr int PIN_I2C_SCL  = 9;
static constexpr int PIN_I2S_MCLK = 5;
static constexpr int PIN_I2S_BCK  = 6;
static constexpr int PIN_I2S_LRCK = 7;
static constexpr int PIN_I2S_DIN  = 15;
static constexpr int PIN_RSSI_ADC = 4;
static constexpr int PIN_ENC_A    = 10;
static constexpr int PIN_ENC_B    = 11;
static constexpr int PIN_ENC_SW   = 12;

// --- RF & Audio Constants ---
static constexpr uint32_t IF_FREQ_KHZ       = 10700;   // 10.7 MHz ceramic IF
static constexpr uint32_t FM_MIN_KHZ        = 88000;
static constexpr uint32_t FM_MAX_KHZ        = 108000;
static constexpr uint32_t FM_STEP_KHZ       = 100;
static constexpr uint32_t HS_SWITCH_KHZ     = 102000;  // Switch to High-Side LO above 102 MHz
static constexpr uint32_t AUDIO_SAMPLE_RATE = 48000;   // 48 kSPS (96 kSPS also supported)
static constexpr size_t   FFT_BLOCK_SAMPLES = 1024;    // 1024 mono 24-bit samples per USB frame

// Framed binary packet header for scripts/live_fft_analyzer.py
static constexpr uint8_t FRAME_SYNC[4] = {0xAA, 0x55, 0x1B, 0x24};

Si5351 si5351;
Adafruit_SSD1306 display(128, 64, &Wire, -1);

volatile int32_t encDelta = 0;
uint32_t currentFreqKhz = 98000;   // Default: 98.0 MHz FM band center
uint32_t currentLoKhz   = 87300;
bool     highSideInj    = false;
bool     streamEnabled  = false;
bool     oledReady      = false;

static int32_t i2sRawStereo[FFT_BLOCK_SAMPLES * 2];
static int32_t monoOutBuf[FFT_BLOCK_SAMPLES];

void IRAM_ATTR onEncoderISR() {
  static uint8_t prevState = 0;
  uint8_t s = (digitalRead(PIN_ENC_A) << 1) | digitalRead(PIN_ENC_B);
  static constexpr int8_t lut[16] = {0, -1, 1, 0, 1, 0, 0, -1, -1, 0, 0, 1, 0, 1, -1, 0};
  encDelta += lut[(prevState << 2) | s];
  prevState = s;
}

void setFmFrequency(uint32_t freqKhz) {
  freqKhz = constrain(freqKhz, FM_MIN_KHZ, FM_MAX_KHZ);
  currentFreqKhz = freqKhz;

  // Smart Hybrid LO Injection for maximum image rejection across 88-108 MHz
  if (freqKhz > HS_SWITCH_KHZ) {
    highSideInj  = true;
    currentLoKhz = freqKhz + IF_FREQ_KHZ;
  } else {
    highSideInj  = false;
    currentLoKhz = freqKhz - IF_FREQ_KHZ;
  }

  // Si5351A expects frequency in 0.01 Hz units (kHz * 100000ULL)
  uint64_t loFreqCentHz = (uint64_t)currentLoKhz * 100000ULL;
  si5351.set_freq(loFreqCentHz, SI5351_CLK0);
}

int readRssiMv() {
  uint32_t sum = 0;
  for (int i = 0; i < 16; ++i) {
    sum += analogReadMilliVolts(PIN_RSSI_ADC);
  }
  return (int)(sum / 16);
}

float estimateRssiDbm(int mv) {
  // SA605D RSSI typical slope: ~16 mV/dB, ~0.4 V at -110 dBm to ~1.7 V at -30 dBm
  return -110.0f + ((float)(mv - 400) / 16.0f);
}

void updateOled(int rssiMv) {
  if (!oledReady) return;
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);

  display.setTextSize(1);
  display.setCursor(0, 0);
  display.printf("PROJE 1B FM %s", highSideInj ? "HS-LO" : "LS-LO");

  display.setTextSize(2);
  display.setCursor(0, 16);
  display.printf("%3u.%1u MHz", currentFreqKhz / 1000, (currentFreqKhz % 1000) / 100);

  display.setTextSize(1);
  display.setCursor(0, 38);
  display.printf("LO:%3u.%1u  %+.0f dBm", currentLoKhz / 1000, (currentLoKhz % 1000) / 100, estimateRssiDbm(rssiMv));

  // RSSI bar graph
  int barW = constrain(map(rssiMv, 350, 1800, 0, 124), 0, 124);
  display.drawRect(0, 52, 128, 10, SSD1306_WHITE);
  display.fillRect(2, 54, barW, 6, SSD1306_WHITE);
  display.display();
}

void initI2sPcm1808() {
  i2s_config_t cfg = {};
  cfg.mode                 = (i2s_mode_t)(I2S_MODE_MASTER | I2S_MODE_RX);
  cfg.sample_rate          = AUDIO_SAMPLE_RATE;
  cfg.bits_per_sample      = I2S_BITS_PER_SAMPLE_32BIT; // 24-bit left-aligned in 32-bit slot
  cfg.channel_format       = I2S_CHANNEL_FMT_RIGHT_LEFT;
  cfg.communication_format = I2S_COMM_FORMAT_STAND_I2S;
  cfg.intr_alloc_flags     = ESP_INTR_FLAG_LEVEL1;
  cfg.dma_buf_count        = 4;
  cfg.dma_buf_len          = 512;
  cfg.use_apll             = true;
  cfg.fixed_mclk           = AUDIO_SAMPLE_RATE * 256;   // 12.288 MHz SCKI for PCM1808

  i2s_pin_config_t pins = {};
  pins.mck_io_num   = PIN_I2S_MCLK;
  pins.bck_io_num   = PIN_I2S_BCK;
  pins.ws_io_num    = PIN_I2S_LRCK;
  pins.data_out_num = I2S_PIN_NO_CHANGE;
  pins.data_in_num  = PIN_I2S_DIN;

  i2s_driver_install(I2S_NUM_0, &cfg, 0, nullptr);
  i2s_set_pin(I2S_NUM_0, &pins);
  i2s_zero_dma_buffer(I2S_NUM_0);
}

void handleCli() {
  if (!Serial.available()) return;
  String cmd = Serial.readStringUntil('\n');
  cmd.trim();
  cmd.toUpperCase();

  if (cmd.startsWith("TUNE ")) {
    float mhz = cmd.substring(5).toFloat();
    uint32_t khz = (uint32_t)lroundf(mhz * 1000.0f);
    setFmFrequency(khz);
    Serial.printf("{\"ok\":true,\"freq_mhz\":%.2f,\"lo_mhz\":%.2f,\"inj\":\"%s\"}\n",
                  currentFreqKhz / 1000.0f, currentLoKhz / 1000.0f, highSideInj ? "HS" : "LS");
  } else if (cmd == "STREAM ON") {
    streamEnabled = true;
  } else if (cmd == "STREAM OFF") {
    streamEnabled = false;
    Serial.println("{\"ok\":true,\"stream\":false}");
  } else if (cmd == "STATUS") {
    int mv = readRssiMv();
    Serial.printf("{\"freq_mhz\":%.2f,\"lo_mhz\":%.2f,\"inj\":\"%s\",\"rssi_mv\":%d,\"rssi_dbm\":%.1f,\"fs\":%u}\n",
                  currentFreqKhz / 1000.0f, currentLoKhz / 1000.0f,
                  highSideInj ? "HS" : "LS", mv, estimateRssiDbm(mv), AUDIO_SAMPLE_RATE);
  }
}

void setup() {
  // Explicitly power down Wi-Fi & BLE radios to keep RF noise floor silent
  WiFi.mode(WIFI_OFF);
  btStop();

  Serial.begin(921600);
  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL, 100000);

  // Si5351A initialization (25 MHz crystal, 10 pF internal load capacitance)
  si5351.init(SI5351_CRYSTAL_LOAD_10PF, 25000000UL, 0);
  si5351.drive_strength(SI5351_CLK0, SI5351_DRIVE_4MA);
  si5351.output_enable(SI5351_CLK0, 1);
  si5351.output_enable(SI5351_CLK1, 0);
  si5351.output_enable(SI5351_CLK2, 0);
  setFmFrequency(currentFreqKhz);

  // OLED 0.96" SSD1306
  oledReady = display.begin(SSD1306_SWITCHCAPVCC, 0x3C);

  // EC11 Encoder + RSSI ADC
  pinMode(PIN_ENC_A, INPUT);
  pinMode(PIN_ENC_B, INPUT);
  pinMode(PIN_ENC_SW, INPUT);
  attachInterrupt(digitalPinToInterrupt(PIN_ENC_A), onEncoderISR, CHANGE);
  attachInterrupt(digitalPinToInterrupt(PIN_ENC_B), onEncoderISR, CHANGE);
  analogReadResolution(12);

  // PCM1808 24-bit I2S ADC
  initI2sPcm1808();
  updateOled(readRssiMv());
}

void loop() {
  handleCli();

  // Handle EC11 tuning steps (4 quadrature transitions per detent)
  if (abs(encDelta) >= 4) {
    int steps = encDelta / 4;
    encDelta %= 4;
    setFmFrequency((uint32_t)((int32_t)currentFreqKhz + steps * (int32_t)FM_STEP_KHZ));
    updateOled(readRssiMv());
  }

  static uint32_t lastUiMs = 0;
  if (millis() - lastUiMs > 250) {
    lastUiMs = millis();
    if (!streamEnabled) updateOled(readRssiMv());
  }

  // Stream 24-bit Left-channel (PCM1808 VINL) blocks over USB-C CDC when enabled
  if (streamEnabled) {
    size_t bytesRead = 0;
    i2s_read(I2S_NUM_0, i2sRawStereo, sizeof(i2sRawStereo), &bytesRead, portMAX_DELAY);
    size_t nFrames = bytesRead / (2 * sizeof(int32_t));
    for (size_t i = 0; i < nFrames; ++i) {
      // Shift 32-bit I2S slot down by 8 bits -> signed 24-bit integer
      monoOutBuf[i] = i2sRawStereo[i * 2] >> 8;
    }
    uint32_t fs = AUDIO_SAMPLE_RATE;
    uint16_t n  = (uint16_t)nFrames;
    Serial.write(FRAME_SYNC, 4);
    Serial.write((const uint8_t*)&fs, 4);
    Serial.write((const uint8_t*)&n, 2);
    Serial.write((const uint8_t*)monoOutBuf, nFrames * sizeof(int32_t));
  }
}
