# Figures Guide for Report

Maintained by: **Aya** (Member 2)

Every generated plot is saved in `results/figures/filter_imgs/` and documented here with a report-ready caption and explanation.

---

## 1. `01_transmitted_chirp_waveform_and_spectrogram.png` — Transmitted Linear Chirp
- **Step:** Step 3 (`src/chirp.py`)
- **Contributor:** Aya
- **Parameters:** `f0 = 2 kHz`, `f1 = 10 kHz`, `T = 10 ms`, `fs = 48 kHz`, Tukey window `alpha = 0.2`.
- **What it shows:**
  - **Top panel (Time Domain):** The `10 ms` (`480`-sample) linear chirp smoothly tapered at both ends by the Tukey window to suppress spectral splatter and range sidelobes.
  - **Bottom panel (Spectrogram):** The instantaneous frequency sweeping linearly from `2 kHz` to `10 kHz` over `10 ms` (bandwidth `B = 8 kHz`, theoretical range resolution `c/(2B) ≈ 2.16 cm` at `25 °C`).
- **Suggested report caption:**
  > *Figure: Transmitted Tukey-windowed linear chirp (2–10 kHz, 10 ms, fs = 48 kHz) in the time domain (top) and its STFT spectrogram (bottom).*

---

## 2. `02_raw_recording_2m_time_fft_spectrogram.png` — Raw Recording Inspection (Time, FFT, STFT)
- **Step:** Step 4 (`src/spectral.py`)
- **Contributor:** Aya
- **Input:** `data/recordings/d_2.00_01.wav` (`d = 2.00 m`, `fs = 48 kHz`, `0.350 s`).
- **What it shows:**
  - **Top panel (Time Domain):** Silent latency period until `~0.223 s`, followed by the direct-path burst (peak `~0.05`, no clipping) and low-frequency drift near the end.
  - **Middle panel (FFT Spectrum):** Chirp energy concentrated in `2–10 kHz` (green band), with low-frequency room noise below `1 kHz`. Periodic spectral notches inside `2–10 kHz` indicate interference between the direct path and the wall echo.
  - **Bottom panel (Spectrogram):** The bright diagonal `2–10 kHz` direct-path chirp around `0.223–0.233 s`, followed by the fainter diagonal echo around `0.235–0.245 s` (`Δt ≈ 11.7 ms`, corresponding to `2.00 m`).
- **Suggested report caption:**
  > *Figure: Raw acoustic recording at 2.00 m (data/recordings/d_2.00_01.wav) shown in the time domain (top), FFT power spectrum (middle), and STFT spectrogram (bottom).*

---

## 9. `09_matched_filter_vs_energy_threshold_2m.png` — Method A vs Method B on a Real Shot
- **Step:** Step 5 (`src/ranging_methods.py` & `report/method_comparison_report.md`)
- **Contributor:** Aya
- **Input:** `data/recordings/d_2.00_01.wav` (`true distance = 2.00 m`), filtered with the `2–10 kHz` IIR band-pass filter.
- **What it shows:**
  - **Top panel:** Filtered received signal (`2–10 kHz`).
  - **Middle panel (Method B — Energy Threshold):** Uncompressed envelope with the `4 × median` threshold line. No separate second rising edge passes the threshold (`range = None`).
  - **Bottom panel (Method A — Matched Filter):** Compressed pulse envelope showing a sharp direct-path peak and a distinct echo peak at `~2.005 m` (`ΔR ≈ 2.17 cm`, `80×` pulse compression compared to Method B).
- **Suggested report caption:**
  > *Figure: Comparison of Method B (energy threshold, middle) and Method A (matched filter, bottom) on a filtered real recording at 2.00 m (top).*

---

## 4. `04_bandpass_filter_comparison_5_types.png` — 5-Filter Comparison (IIR + FIR)
- **Step:** Step 6 (`src/filters.py` & `report/filter_comparison_report.md`)
- **Contributor:** Aya
- **What it shows:**
  - **Left:** Full magnitude response comparison of `Elliptic (n=5)`, `Chebyshev I (n=7)`, `Chebyshev II (n=7)`, `Butterworth (n=16)`, and `FIR Kaiser (n=114)` against the `-40 dB` stopband spec.
  - **Middle:** Zoomed passband (`1.5–10.5 kHz`) highlighting the `≤ 1 dB` ripple constraint.
  - **Right:** Pole locations of all 4 IIR filters strictly inside the unit circle.
- **Suggested report caption:**
  > *Figure: Comparison of five band-pass filter designs meeting the same specification (2–10 kHz passband, <1 kHz / >12 kHz stopband, Ap ≤ 1 dB, As ≥ 40 dB).*

---

## 5. `05_chebyshev2_frequency_and_phase_response.png` — Selected Chebyshev II Frequency Response
- **Step:** Step 6 (`src/filters.py`)
- **Contributor:** Aya
- **Parameters:** `order = 7` (`14 poles`), `ripple = 0.997 dB`, `stopband attenuation = 40.0 dB`, `stable = True`.
- **What it shows:** Magnitude response (dB) with passband shading and `-1 dB` / `-40 dB` spec lines (top) and unwrapped phase response (bottom).
- **Suggested report caption:**
  > *Figure: Magnitude and unwrapped phase response of the selected 7th-order IIR Chebyshev Type II band-pass filter (2–10 kHz, fs = 48 kHz).*

---

## 6. `06_chebyshev2_pole_zero_stability.png` — Selected Chebyshev II Pole-Zero Plot
- **Step:** Step 6 (`src/filters.py`)
- **Contributor:** Aya
- **What it shows:** All 14 poles lie strictly inside the unit circle (`|p| < 1`), confirming BIBO stability, with transmission zeros on the unit circle in the stopbands.
- **Suggested report caption:**
  > *Figure: Pole-zero plot of the 7th-order Chebyshev Type II band-pass filter confirming stability (all 14 poles inside the unit circle).*

---

## 7. `07_before_vs_after_chebyshev2_spectra.png` — Real Signal Before vs After Chebyshev II Filtering
- **Step:** Step 6 (`src/filters.py` + `src/spectral.py`)
- **Contributor:** Aya
- **Input:** `data/recordings/d_2.00_01.wav`.
- **What it shows:** Side-by-side STFT spectrograms (top) and FFT spectra (bottom) before (left) and after (right) filtering with `Chebyshev II (order 7)`. Out-of-band noise below `1 kHz` and above `12 kHz` is strongly attenuated while the `2–10 kHz` chirp and echo remain intact.
- **Suggested report caption:**
  > *Figure: STFT spectrogram (top) and FFT spectrum (bottom) of a real 2.00 m recording before (left) and after (right) Chebyshev Type II band-pass filtering.*

---

## 3. `03_chirp_window_comparison.png` — Chirp Window Function Comparison
- **Step:** Step 8 (`compare_windows.py`)
- **Contributor:** Aya
- **What it shows:**
  - **Left:** Shapes of `Rectangular`, `Tukey (0.2)`, `Tukey (0.5)`, `Hamming`, `Hann`, and `Blackman` over the `10 ms` chirp.
  - **Middle:** Ideal matched-filter envelope (`dB`) showing the trade-off between **mainlobe width** (range resolution) and **peak sidelobe level (PSL)**.
  - **Right:** Chirp power spectrum showing **out-of-band spectral splatter** (`< 1 kHz` or `> 12 kHz`).
- **Summary:** `Tukey (0.2)` retains **87.3%** of the signal energy, keeps the `-3 dB` mainlobe at **2.17 cm**, and cuts out-of-band splatter from `-23.8 dB` (Rectangular) to **`-50.2 dB`** (a `26.4 dB` improvement). If sidelobe suppression is prioritized over SNR/resolution, `Hamming`/`Hann` reduce PSL to `-46 to -50 dB` at the cost of `~60%` energy loss and a wider `3.61 cm` mainlobe.
- **Suggested report caption:**
  > *Figure: Comparison of six window functions applied to the 2–10 kHz, 10 ms linear chirp: window shapes (left), matched-filter mainlobe and sidelobes (middle), and spectral leakage (right).*

---

## 8. `08_filtered_recording_2m_time_fft_spectrogram.png` — Filtered Signal Overview (Time, FFT, STFT)
- **Step:** Step 9 (`src/filters.py` + `src/spectral.py`)
- **Contributor:** Aya
- **Input:** `data/recordings/d_2.00_01.wav` filtered with `apply_filter()` (using the from-scratch `difference_equation_filter()` and `Chebyshev II`, order 7).
- **What it shows:**
  - **Top panel (Time Domain):** Direct overlay of the raw signal vs the filtered signal — notice the low-frequency drift near `0.25–0.35 s` is completely removed while the `2–10 kHz` chirp burst and echo stay intact.
  - **Middle panel (FFT Spectrum):** Clean `2–10 kHz` passband with strong attenuation below `1 kHz` and above `12 kHz`.
  - **Bottom panel (Spectrogram):** The diagonal chirp and echo remain sharp while background low-frequency noise is eliminated.
- **Suggested report caption:**
  > *Figure: Real 2.00 m recording after 7th-order Chebyshev Type II band-pass filtering (from-scratch biquad difference equations): time-domain overlay before vs after (top), filtered FFT spectrum (middle), and filtered STFT spectrogram (bottom).*
