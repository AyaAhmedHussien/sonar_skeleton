# Band-Pass Filter Comparison & Selection Report

Contributor: **Aya** (Member 2)

## 1. Written Filter Specification (`SPEC`)
Based on spectral inspection of the raw real recordings (`results/figures/raw_signal_overview.png`):
- **Sampling rate:** `fs = 48,000 Hz`
- **Passband:** `2,000 – 10,000 Hz` (full linear chirp bandwidth)
- **Stopband:** `< 1,000 Hz` and `> 12,000 Hz` (reject room hum/fan noise and high-frequency noise)
- **Max passband ripple ($A_p$):** `≤ 1.0 dB`
- **Min stopband attenuation ($A_s$):** `≥ 40.0 dB`

## 2. Quantitative Comparison (All 5 Filters on the Same 25 Real Recordings)

Each filter was evaluated against the exact same `SPEC` and tested end-to-end with Method A (`matched_filter_range`) on all 25 real `.wav` recordings in `data/recordings/`:

| Filter | Order | Poles | Ripple (dB) | Atten (dB) | Stable | Lib Time (ms) | Scratch Time (ms) | **MAE (cm)** | **RMSE (cm)** | Mean SNR (dB) |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|
| **Elliptic** | **5** | **10** | 1.00 | 40.0 | Yes | **0.20** | **74.17** | 2.15 | 4.00 | 30.2 |
| **Chebyshev I** | 7 | 14 | 1.00 | 41.7 | Yes | 0.29 | 99.49 | 2.87 | 4.61 | 30.2 |
| **Chebyshev II** ⭐ | **7** | **14** | 1.00 | 40.0 | Yes | **0.27** | 126.63 | **0.26** | **0.34** | 30.3 |
| **Butterworth** | 16 | 32 | 0.99 | 42.3 | Yes | 0.67 | 260.41 | 2.77 | 3.55 | 29.9 |
| **FIR (Kaiser)** | 114 | 0 | **0.12** | 40.6 | Yes | 0.93 | N/A | 0.92 | 1.70 | **30.5** |

### Per-Distance Consistency Comparison (Elliptic vs Chebyshev II vs FIR Kaiser)
- **Elliptic (order 5):**
  - `0.50 m`: `[0.595, 0.596, 0.596, 0.596, 0.501]`
  - `1.00 m`: `[1.001, 1.001, 1.001, 1.001, 1.002]`
  - `1.50 m`: `[1.495, 1.495, 1.496, 1.497, 1.496]`
  - `2.00 m`: `[2.006, 2.006, 2.005, 2.005, 2.006]`
  - `2.87 m`: `[2.837, 2.837, 2.869, 2.837, 2.871]`
- **Chebyshev II (order 7) ⭐:**
  - `0.50 m`: `[0.502, 0.502, 0.502, 0.502, 0.502]` (error `2 mm` on every shot)
  - `1.00 m`: `[1.000, 1.000, 1.001, 1.000, 1.001]` (error `0–1 mm` on every shot)
  - `1.50 m`: `[1.495, 1.495, 1.495, 1.496, 1.495]` (error `4–5 mm` on every shot)
  - `2.00 m`: `[2.005, 2.005, 2.005, 2.005, 2.006]` (error `5–6 mm` on every shot)
  - `2.87 m`: `[2.870, 2.870, 2.869, 2.870, 2.870]` (error `0–1 mm` on every shot)
- **FIR Kaiser (order 114):**
  - `0.50 m`: `[0.503, 0.503, 0.503, 0.503, 0.503]`
  - `1.00 m`: `[1.000, 1.000, 1.000, 1.000, 1.001]`
  - `1.50 m`: `[1.494, 1.495, 1.495, 1.497, 1.495]`
  - `2.00 m`: `[2.038, 2.038, 2.037, 2.037, 2.038]`
  - `2.87 m`: `[2.870, 2.870, 2.869, 2.870, 2.870]`

## 3. Why We Chose **Chebyshev Type II (order 7)**
1. **Best real-data ranging accuracy by far:** Achieved **`MAE = 0.26 cm`** and **`RMSE = 0.34 cm`** across all 25 real shots — roughly **8× lower MAE** than Elliptic (`2.15 cm`), **10× lower** than Butterworth (`2.77 cm`), and **3.5× lower** than FIR Kaiser (`0.92 cm`).
2. **Flat (monotonic) passband:** Unlike Elliptic and Chebyshev I (which introduce equiripple inside `2–10 kHz`), Chebyshev II puts all ripple in the **stopband** and keeps the passband flat — better preserving the chirp waveform and avoiding sidelobe jumps at `0.50 m` and `2.87 m`.
3. **Much lower order and faster than Butterworth & FIR:** Only **order 7 (14 poles, 0.27 ms)** vs **Butterworth order 16 (32 poles, 0.67 ms)** and **FIR Kaiser order 114 (0.93 ms)**.
4. **Verified stability:** All 14 poles lie strictly inside the unit circle (`|p| < 1`), implemented as cascaded second-order sections (SOS).
