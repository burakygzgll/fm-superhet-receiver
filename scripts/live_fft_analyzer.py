"""
Proje 1B — Live 24-Bit I2S Audio ADC FFT / SNR / THD / SINAD / SFDR / ENOB Analyzer
Pairs with firmware/src/main.cpp over USB-C CDC (921600 baud).

Usage:
  Live hardware capture:
      python scripts/live_fft_analyzer.py --port COM5 --tune 98.4 --frames 16
  Offline synthetic verification (models PCM1808 99 dB SNR + OPA1656 1.97 uVrms AAF):
      python scripts/live_fft_analyzer.py --demo --save docs/phase4_fft_demo_verification.png
"""
import argparse
import struct
import sys
from pathlib import Path
import numpy as np

FRAME_SYNC = b"\xAA\x55\x1B\x24"
FULL_SCALE_24BIT = float(2**23 - 1)


def blackman_harris_7(n: int) -> np.ndarray:
    """7-term Blackman-Harris window (< -140 dB sidelobes, ideal for 24-bit non-coherent ADC FFT)."""
    a = [0.27105140069342, -0.43329793923448, 0.21812299954311, -0.06592544638803,
         0.01081174209837, -0.00077658482522, 0.00001388721735]
    k = np.arange(n, dtype=np.float64)
    w = np.zeros(n, dtype=np.float64)
    for m, coeff in enumerate(a):
        w += coeff * np.cos(2.0 * np.pi * m * k / n)
    return w


def compute_adc_metrics(samples_norm: np.ndarray, fs: float) -> dict:
    """Compute IEEE-1241 dynamic ADC metrics (SNR, THD, SINAD, SFDR, ENOB) with 7-term Blackman-Harris."""
    n = len(samples_norm)
    x = samples_norm - np.mean(samples_norm)
    win = blackman_harris_7(n)
    # Power-normalized FFT (Parseval exact for windowed tone & noise power)
    enbw_norm = np.sum(win**2)
    spec = np.fft.rfft(x * win)
    freqs = np.fft.rfftfreq(n, d=1.0 / fs)
    # One-sided power spectrum normalized to full-scale sine power (A=1 -> P=0.5)
    power = (2.0 * (np.abs(spec) ** 2)) / (n * enbw_norm)
    power[0] /= 2.0
    if n % 2 == 0:
        power[-1] /= 2.0
    # Amplitude spectrum (for plotting dBFS relative to full-scale peak A=1)
    cg = np.sum(win)
    mag = (2.0 * np.abs(spec)) / cg
    mag[0] /= 2.0

    # Find fundamental (ignore DC bins 0..6)
    f_bin = int(np.argmax(power[7:]) + 7)
    f0 = freqs[f_bin]
    # Sum fundamental energy across 7-term BH main lobe (+/- 6 bins)
    lo, hi = max(1, f_bin - 6), min(len(power), f_bin + 7)
    sig_mask = np.zeros(len(power), dtype=bool)
    sig_mask[lo:hi] = True
    p_sig = float(np.sum(power[sig_mask]))

    # Harmonics 2..5
    harm_mask = np.zeros(len(power), dtype=bool)
    for h in range(2, 6):
        hf = h * f0
        if hf >= fs / 2.0:
            break
        hb = int(np.argmin(np.abs(freqs - hf)))
        harm_mask[max(1, hb - 5) : min(len(power), hb + 6)] = True
    harm_mask &= ~sig_mask
    p_harm = float(np.sum(power[harm_mask]))

    # Noise bins (exclude DC 0..6, fundamental, and harmonics 2..5)
    dc_mask = np.zeros(len(power), dtype=bool)
    dc_mask[:7] = True
    noise_mask = ~(dc_mask | sig_mask | harm_mask)
    p_noise = float(np.sum(power[noise_mask]))

    eps = 1e-30
    fund_dbfs = 10.0 * np.log10((p_sig / 0.5) + eps)  # 0 dBFS = full-scale sine (P=0.5)
    snr_db = 10.0 * np.log10((p_sig + eps) / (p_noise + eps))
    thd_db = 10.0 * np.log10((p_harm + eps) / (p_sig + eps))
    sinad_db = 10.0 * np.log10((p_sig + eps) / (p_noise + p_harm + eps))
    enob = (sinad_db - 1.76) / 6.02

    # SFDR: ratio of fundamental peak to highest non-fundamental spur (DC excluded)
    spur_mag = mag.copy()
    spur_mag[dc_mask | sig_mask] = 0.0
    max_spur_bin = int(np.argmax(spur_mag))
    sfdr_dbc = 20.0 * np.log10((np.max(mag[sig_mask]) + eps) / (spur_mag[max_spur_bin] + eps))

    mag_db = 20.0 * np.log10(np.maximum(mag, 1e-12))
    return {
        "fs": fs,
        "n_samples": n,
        "f0_hz": float(f0),
        "fund_dbfs": float(fund_dbfs),
        "snr_db": float(snr_db),
        "thd_db": float(thd_db),
        "sinad_db": float(sinad_db),
        "sfdr_dbc": float(sfdr_dbc),
        "enob_bits": float(enob),
        "freqs": freqs,
        "mag_db": mag_db,
    }


def generate_demo_capture(fs: float = 48000.0, n: int = 16384) -> np.ndarray:
    """Synthetic 24-bit capture matching PCM1808 (99 dB SNR, -93 dB THD) + OPA1656 AAF (1.97 uVrms)."""
    rng = np.random.default_rng(42)
    t = np.arange(n) / fs
    f0 = 1000.0
    amp = 10 ** (-1.0 / 20.0)  # -1.0 dBFS test tone (~2.67 Vpp on PCM1808 3.0 Vpp FS)
    # Combined RMS noise: PCM1808 99 dB FS + OPA1656 AAF 114.6 dB FS -> ~98.88 dB FS
    v_rms_fs = 1.0 / np.sqrt(2.0)
    noise_rms = v_rms_fs * (10 ** (-98.88 / 20.0))
    sig = (
        amp * np.sin(2.0 * np.pi * f0 * t)
        + amp * (10 ** (-96.0 / 20.0)) * np.sin(2.0 * np.pi * 2 * f0 * t)
        + amp * (10 ** (-94.0 / 20.0)) * np.sin(2.0 * np.pi * 3 * f0 * t)
        + rng.normal(0.0, noise_rms, size=n)
    )
    # 24-bit quantization
    q = np.clip(np.round(sig * FULL_SCALE_24BIT), -FULL_SCALE_24BIT, FULL_SCALE_24BIT)
    return q / FULL_SCALE_24BIT


def capture_from_serial(port: str, baud: int, tune_mhz: float | None, frames: int) -> tuple[np.ndarray, float]:
    import serial

    ser = serial.Serial(port, baud, timeout=2.0)
    try:
        if tune_mhz is not None:
            ser.write(f"TUNE {tune_mhz:.2f}\n".encode("ascii"))
            print("ESP32:", ser.readline().decode("utf-8", errors="ignore").strip())
        ser.write(b"STREAM ON\n")
        buf = bytearray()
        chunks = []
        fs_val = 48000.0
        while len(chunks) < frames:
            data = ser.read(4096)
            if not data:
                break
            buf.extend(data)
            while True:
                idx = buf.find(FRAME_SYNC)
                if idx < 0:
                    del buf[:-3]
                    break
                if idx > 0:
                    del buf[:idx]
                if len(buf) < 10:
                    break
                fs_val, n_samp = struct.unpack_from("<IH", buf, 4)
                frame_bytes = 10 + n_samp * 4
                if len(buf) < frame_bytes:
                    break
                raw = np.frombuffer(buf[10:frame_bytes], dtype="<i4")
                chunks.append(raw.astype(np.float64) / FULL_SCALE_24BIT)
                del buf[:frame_bytes]
        ser.write(b"STREAM OFF\n")
    finally:
        ser.close()

    if not chunks:
        raise RuntimeError(f"No I2S frames received from {port}.")
    return np.concatenate(chunks), float(fs_val)


def save_plot(samples: np.ndarray, m: dict, out_path: Path, title_suffix: str):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 7.2), dpi=150)
    fig.patch.set_facecolor("#0f172a")
    for ax in (ax1, ax2):
        ax.set_facecolor("#1e293b")
        ax.tick_params(colors="#e2e8f0")
        ax.xaxis.label.set_color("#e2e8f0")
        ax.yaxis.label.set_color("#e2e8f0")
        ax.title.set_color("#f8fafc")
        ax.grid(True, color="#334155", alpha=0.6, linestyle="--")

    # Panel 1: Time Domain (first 5 ms)
    n_show = min(len(samples), int(m["fs"] * 0.005))
    t_ms = np.arange(n_show) / m["fs"] * 1000.0
    ax1.plot(t_ms, samples[:n_show], color="#38bdf8", linewidth=1.2)
    ax1.set_title(f"Proje 1B — 24-Bit PCM1808 I2S Capture ({title_suffix})")
    ax1.set_xlabel("Time (ms)")
    ax1.set_ylabel("Amplitude (FS)")
    ax1.set_ylim(-1.05, 1.05)

    # Panel 2: FFT Spectrum (20 Hz - 24 kHz)
    ax2.plot(m["freqs"] / 1000.0, m["mag_db"], color="#4ade80", linewidth=1.0)
    ax2.set_xlim(0, m["fs"] / 2000.0)
    ax2.set_ylim(-145, 5)
    ax2.set_xlabel("Frequency (kHz)")
    ax2.set_ylabel("Magnitude (dBFS)")
    ax2.set_title(
        f"FFT Spectrum (N={m['n_samples']}, Fs={m['fs']/1000:.1f} kSPS) | "
        f"f0={m['f0_hz']:.1f} Hz ({m['fund_dbfs']:.2f} dBFS)"
    )

    metrics_txt = (
        f"SNR   : {m['snr_db']:.2f} dB\n"
        f"THD   : {m['thd_db']:.2f} dB\n"
        f"SINAD : {m['sinad_db']:.2f} dB\n"
        f"SFDR  : {m['sfdr_dbc']:.2f} dBc\n"
        f"ENOB  : {m['enob_bits']:.2f} bits"
    )
    ax2.text(
        0.985, 0.94, metrics_txt, transform=ax2.transAxes,
        ha="right", va="top", fontsize=9.5, family="monospace", color="#f8fafc",
        bbox=dict(boxstyle="round,pad=0.5", facecolor="#0f172a", edgecolor="#38bdf8", alpha=0.92),
    )

    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=150)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description="Proje 1B 24-bit I2S FFT/SNR/THD/SFDR Analyzer")
    ap.add_argument("--port", help="ESP32-S3 USB-C CDC serial port (e.g. COM5)")
    ap.add_argument("--baud", type=int, default=921600)
    ap.add_argument("--tune", type=float, default=None, help="Optional FM frequency in MHz (88.0-108.0)")
    ap.add_argument("--frames", type=int, default=16, help="Number of 1024-sample frames to capture")
    ap.add_argument("--demo", action="store_true", help="Run offline synthetic PCM1808+OPA1656 verification")
    ap.add_argument("--save", default="docs/phase4_fft_demo_verification.png", help="Output PNG path")
    args = ap.parse_args()

    if args.demo or not args.port:
        samples = generate_demo_capture(48000.0, 16384)
        fs = 48000.0
        suffix = "Synthetic Demo: PCM1808 99 dB + OPA1656 1.97 uVrms AAF"
    else:
        samples, fs = capture_from_serial(args.port, args.baud, args.tune, args.frames)
        suffix = f"Live ESP32-S3 USB-C ({args.port})"

    m = compute_adc_metrics(samples, fs)
    print(
        f"FFT_METRICS | f0={m['f0_hz']:.2f} Hz ({m['fund_dbfs']:.2f} dBFS) | "
        f"SNR={m['snr_db']:.2f} dB | THD={m['thd_db']:.2f} dB | "
        f"SINAD={m['sinad_db']:.2f} dB | SFDR={m['sfdr_dbc']:.2f} dBc | ENOB={m['enob_bits']:.2f} bits"
    )
    out = Path(args.save)
    save_plot(samples, m, out, suffix)
    print(f"Saved FFT verification chart to {out.resolve()}")


if __name__ == "__main__":
    main()
