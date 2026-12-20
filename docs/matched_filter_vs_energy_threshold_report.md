# Method Comparison: Matched Filter (Method A) vs. Energy Threshold (Method B)

## 1. Theoretical Basis & Pulse Compression

### Method A — Matched Filter (`matched_filter_range`)
Before computing the signal envelope, we perform **cross-correlation** 
between the filtered recording and the transmitted `2–10 kHz` linear chirp template, followed by the Hilbert envelope and parabolic peak interpolation.

- **Compressed pulse width:** $\Delta t \approx \frac{1}{B}$, where $B = F_1 - F_0 = 8\text{ kHz}$.
- **Theoretical range resolution:**
  $$\Delta R_A = \frac{c}{2B} = \frac{343}{2 \times 8000} \approx 2.14\text{ cm}$$
- **Result:** The `10 ms` echo is compressed into a sharp, narrow peak, allowing clean separation from the direct path and between closely spaced reflectors, while boosting SNR by the processing gain $10 \log_{10}(B \cdot T) \approx 19\text{ dB}$.

### Method B — Energy Threshold (`energy_range`)
As a baseline without pulse compression, Method B computes the smoothed Hilbert envelope directly and measures the time between the first two rising edges crossing $4 \times \text{median}(\text{env})$.

- **Uncompressed pulse width:** $T = 10\text{ ms}$.
- **Theoretical range resolution:**
  $$\Delta R_B = \frac{c \cdot T}{2} = \frac{343 \times 0.010}{2} \approx 1.72\text{ m}$$

### Compression Ratio Between the Two Methods
The ratio of the uncompressed range width (Method B) to the compressed range width (Method A) equals the **time-bandwidth product**:
$$\frac{\Delta R_B}{\Delta R_A} = \frac{c \cdot T / 2}{c / (2B)} = B \cdot T = 8000 \times 0.010 = 80$$
Thus, the matched filter compresses the pulse by a factor of **80×**.

---

## 2. Hypotheses / Predictions
Based on the theory, we predicted that:
1. **Method A will be significantly more accurate** than Method B in localizing the echo peak.
2. **Method B will fail or degrade severely at short ranges** ($< 1.72\text{ m}$) because the echo overlaps with the direct-path pulse, and at longer ranges if the raw echo falls below the $4 \times \text{median}$ noise threshold.
3. **Increasing bandwidth $B$** improves range resolution in Method A, whereas **increasing pulse duration $T$ without increasing $B$** improves SNR/energy but does **not** improve range resolution.

---

## 3. Experimental Setup & Real-Data Evaluation
Both methods were evaluated on the **exact same 25 real acoustic recordings** (`data/d_*.wav`, 5 shots per distance at `0.50, 1.00, 1.50, 2.00, 2.87 m`, `FS = 48 kHz`, `TEMP_C = 25.0 °C`) after passing through the **same 5th-order IIR Elliptic band-pass filter** (`2–10 kHz`).

### Practical Hardware Calibration Performed
During real-data acquisition on a Windows laptop (Realtek built-in speaker + microphone array):
- **Sound-card latency:** Measured direct-path arrival at `~225–230 ms`, exceeding the initial `0.150 s` window. We updated `REC_DURATION = 0.350 s` in `sonar/config.py` so the full echo is captured.
- **Near-field chassis/screen reflections:** Early echoes from the laptop body/lid appeared up to `~0.42–0.44 m`. We updated `GUARD_RANGE = 0.46 m` to blank out internal laptop reflections while keeping all target distances (`≥ 0.50 m`) detectable.
- **OS audio processing:** Windows Audio Enhancements / Acoustic Echo Cancellation (AEC) were disabled so the chirp and its echo were not suppressed.

---

## 4. Quantitative Results (Real Dataset, 25 Shots)

### Overall Comparison
| Method | Detection Rate | Bias (cm) | MAE (cm) | RMSE (cm) | Mean SNR (dB) |
|---|---|---|---|---|---|
| **A – Matched Filter** | **100.0 % (25/25)** | **+1.19 cm** | **2.15 cm** | **4.00 cm** | **30.2 dB** |
| **B – Energy Threshold** | 8.0 % (2/25) | +37.24 cm | 126.41 cm | 131.78 cm | — |

### Per-Distance Breakdown for Method A
| True Distance (m) | Detection | Mean Measured (m) | Bias (cm) | MAE (cm) | Mean SNR (dB) |
|---|---|---|---|---|---|
| `0.50 m` | 100 % (5/5) | `0.577 m` | `+7.67 cm` | `7.67 cm` | `33.6 dB` |
| `1.00 m` | 100 % (5/5) | `1.001 m` | `+0.11 cm` | `0.11 cm` | `28.6 dB` |
| `1.50 m` | 100 % (5/5) | `1.496 m` | `-0.43 cm` | `0.43 cm` | `27.5 dB` |
| `2.00 m` | 100 % (5/5) | `2.005 m` | `+0.55 cm` | `0.55 cm` | `29.9 dB` |
| `2.87 m` | 100 % (5/5) | `2.850 m` | `-1.97 cm` | `1.99 cm` | `31.4 dB` |

---

## 5. Discussion: Did the Results Match the Predictions?
- **Yes — the experimental results strongly confirmed our theoretical predictions:**
  - **Method A** achieved **100% detection** across all 25 real shots with sub-centimeter error at `1.00 m` (`MAE = 0.11 cm`), `1.50 m` (`MAE = 0.43 cm`), and `2.00 m` (`MAE = 0.55 cm`), and `1.99 cm` MAE at `2.87 m`.
  - **Method B** failed (`no echo`) on **23 out of 25 shots (92% failure)** and produced spurious false detections on the remaining 2 shots (`2.136 m` at `0.50 m` and `0.108 m` at `1.00 m`, resulting in `MAE = 126.41 cm`). Without pulse compression, short-range echoes merge with the direct path and weaker long-range echoes fall below the threshold.
- **Explaining the `+7.67 cm` bias at `0.50 m`:**
  On a laptop, the speakers are located at the front-bottom edge while the microphone is at the top bezel of the screen (`~10–15 cm` further back). At very close range (`0.50 m`), this physical speaker-to-microphone path difference introduces a positive offset (`~0.595 m` on 4 of 5 shots), which becomes negligible at `1.00–2.00 m`.

### Two-Reflector Resolution Verification (Optional Experiment)
*(Note: To empirically demonstrate two-target range resolution $\Delta R \approx 2.1\text{ cm}$—beyond single-target accuracy—place two flat reflectors separated by e.g. `10–15 cm` in front of the sonar and record a shot:)*
- **Observation template:** With two reflectors separated by `___ cm` (greater than `2.1 cm` and smaller than `1.72 m`), Method A's matched-filter envelope resolves **two distinct peaks** at `___ m` and `___ m`, whereas Method B merges them into a single broad pulse (or fails to detect them).
