# Project Progress & Handoff Log

Maintained by: **Aya** (Member 2)

This file tracks each completed step and contribution in `sonar_skeleton` so the rest of the team stays up to date.

---

## Step 1 — Real Acoustic Recordings Added
- **Contributor:** Aya
- **Location:** `data/recordings/`
- **Contents:** **25 real `.wav` recordings** (`d_<distance>_<shot>.wav`), 5 shots per distance at:
  - `0.50 m` (`d_0.50_01.wav` – `d_0.50_05.wav`)
  - `1.00 m` (`d_1.00_01.wav` – `d_1.00_05.wav`)
  - `1.50 m` (`d_1.50_01.wav` – `d_1.50_05.wav`)
  - `2.00 m` (`d_2.00_01.wav` – `d_2.00_05.wav`)
  - `2.87 m` (`d_2.87_01.wav` – `d_2.87_05.wav`)
- **Recording parameters:**
  - Sample rate: `fs = 48,000 Hz` (mono, `float32`)
  - Chirp: `2–10 kHz` linear chirp, `T = 10 ms`, Tukey window (`alpha = 0.2`)
  - Record duration: `0.350 s` (`16,800` samples/shot) — increased from `0.150 s` to cover measured laptop sound-card latency (`~225–230 ms`)
  - Air temperature: `25.0 °C`
  - Hardware: Laptop built-in speaker + microphone array (`Realtek Audio`), Windows Audio Enhancements / AEC disabled
- **Notes for the team:**
  - Near-field laptop chassis/screen reflections appear up to `~0.42–0.44 m`, so a guard range of `0.46 m` is recommended after the direct-path peak.
  - All 25 files were verified with time-domain, FFT, and STFT spectrogram inspection (no clipping; clear `2–10 kHz` chirp and echo).

---

## Step 2 — Shared Configuration Added (`src/config.py`)
- **Contributor:** Aya
- **File:** `src/config.py`
- **Contents:** Centralized constants so all team modules share the same parameters:
  - `FS = 48_000` Hz (with written Nyquist / native-rate / transition-band justification)
  - `F0 = 2_000`, `F1 = 10_000` Hz (`B = 8 kHz`, theoretical resolution `≈ 2.14 cm`)
  - `T_CHIRP = 0.010` s (`B·T = 80`, processing gain `≈ 19 dB`)
  - `REC_DURATION = 0.350` s (covers measured `~225–230 ms` sound-card latency)
  - `MAX_RANGE = 5.0` m
  - `GUARD_RANGE = 0.46` m (rejects near-field laptop chassis/screen reflections)
  - `TEMP_C = 25.0` °C
- **Note:** `speed_of_sound()` is kept in `src/chirp.py` to match the existing skeleton stub.

---

## Step 3 — Chirp Generation Implemented (`src/chirp.py`)
- **Contributor:** Aya
- **Files updated/added:**
  - `src/chirp.py`: implemented `speed_of_sound()`, `make_chirp()` (Tukey-windowed linear chirp using `phase = 2*pi*(f0*t + 0.5*k*t^2)`), and `range_resolution()` (`c / (2*B)`).
  - `results/figures/chirp_waveform.png`: time-domain + spectrogram plot of the transmitted chirp.
  - `results/figures/FIGURES_GUIDE.md`: running catalog of report figures with captions and explanations.

---

## Step 4 — Spectral & Time-Domain Plots Implemented (`src/spectral.py`)
- **Contributor:** Aya
- **Files updated/added:**
  - `src/spectral.py`: implemented `plot_time()`, `plot_spectrum()`, `plot_spectrogram()`, and `plot_signal_overview()` with labelled units (`Time (s)`, `Frequency (kHz)`, `Power (dB)`).
  - `results/figures/raw_signal_overview.png`: 3-panel inspection plot of real recording `data/recordings/d_2.00_01.wav`.
  - Updated `results/figures/FIGURES_GUIDE.md` with Figure 2 caption and description.

---

## Step 5 — Method A vs Method B Added (`src/ranging_methods.py` & Report)
- **Contributor:** Aya
- **Files updated/added:**
  - `src/ranging_methods.py` *(renamed from `src/methods.py` for clarity)*: implemented `method_a()` (matched filter + Hilbert envelope + parabolic interpolation) and `method_b()` (smoothed Hilbert envelope + `4× median` rising-edge threshold).
  - `report/method_comparison_report.md`: full English comparison including theoretical pulse-compression math (`ΔR_A ≈ 2.14 cm`, `ΔR_B ≈ 1.72 m`, compression ratio `B·T = 80`), hypotheses, real-data quantitative results across all 25 shots (`Method A: 100%, MAE 2.15 cm` vs `Method B: 8%, MAE 126.41 cm`), and explanation of why Method A was chosen.
  - `results/figures/method_comparison_example.png`: visual comparison on `data/recordings/d_2.00_01.wav`.
  - Updated `results/figures/FIGURES_GUIDE.md` with Figure 3 caption and description.

---

## Step 6 — Filter Design, Verification & 5-Filter Comparison (`src/filters.py`)
- **Contributor:** Aya
- **Files updated/added:**
  - `src/filters.py`: implemented `SPEC`, `design_filter()` (supporting `cheby2`, `ellip`, `cheby1`, `butter`; default `cheby2`), `verify_filter()`, `apply_filter()`, `difference_equation_filter()` (from-scratch biquad Direct Form I, verified against `scipy.signal.sosfilt` with `max|err| = 1.56e-16`), `plot_response()`, and `plot_pole_zero()`.
  - `report/filter_comparison_report.md`: full comparison of `Elliptic`, `Chebyshev I`, `Chebyshev II`, `Butterworth`, and `FIR Kaiser` on the exact same `SPEC` and 25 real recordings, explaining why **Chebyshev II (order 7)** was selected (`MAE = 0.26 cm`, `RMSE = 0.34 cm`, flat passband, `0.27 ms` runtime).
  - Figures added to `results/figures/` and documented in `results/figures/FIGURES_GUIDE.md`:
    - `filter_comparison.png`
    - `filter_response_cheby2.png`
    - `filter_pole_zero_cheby2.png`
    - `spectra_before_after.png`
- **Member 2 status:** Complete (`src/config.py`, `src/chirp.py`, `src/spectral.py`, `src/filters.py`, real data, reports, and figures).

---

## Step 7 — From-Scratch Upgrades & Reproducible Filter Comparison Script
- **Contributor:** Aya
- **Files updated/added:**
  - `src/chirp.py`: added from-scratch `tukey_window()` so `make_chirp()` has **zero SciPy dependency**.
  - `src/filters.py`: updated `apply_filter(sos, x, use_scratch=True)` to call `difference_equation_filter()` by default (with `use_scratch=False` kept only for benchmarking/verification against SciPy).
  - `compare_filters.py`: standalone reproducible script comparing all 5 filters (`Elliptic`, `Chebyshev I`, `Chebyshev II`, `Butterworth`, `FIR Kaiser`) directly inside `sonar_skeleton` using `src/` modules and `data/recordings/`.

---

## Step 8 — Chirp Window Comparison (`compare_windows.py`)
- **Contributor:** Aya
- **Files added:**
  - `compare_windows.py`: compares `Rectangular`, `Tukey (0.2)`, `Tukey (0.5)`, `Hamming`, `Hann`, and `Blackman` on energy retained (%), `-3 dB` mainlobe width (cm), peak sidelobe level (PSL dB), and out-of-band leakage (dB).
  - `results/figures/window_comparison.png`: 3-panel plot documented in `results/figures/FIGURES_GUIDE.md` (Figure 8).
- **Finding:** `Tukey (0.2)` is the best all-around transmit window for laptop sonar (`87.3%` energy, `2.17 cm` resolution, `-50.2 dB` out-of-band leakage — `26.4 dB` cleaner than Rectangular).

---

## Step 9 — Filtered Signal Time-Domain Overview Figure
- **Contributor:** Aya
- **Files updated/added:**
  - `results/figures/filtered_signal_overview.png`: 3-panel plot showing the raw vs filtered time-domain overlay, filtered FFT spectrum, and filtered STFT spectrogram (filtered using the from-scratch `difference_equation_filter()`).
  - Updated `results/figures/FIGURES_GUIDE.md` with Figure 9 caption and description.

---

## Step 10 — Folder Reorganization (Images & Documentation)
- **Contributor:** Aya
- **Updated structure:**
  - All 9 generated figures moved to `results/figures/filter_imgs/` (and `compare_filters.py` / `compare_windows.py` updated to save there).
  - All Aya's markdown documentation moved to `docs/`:
    - `docs/HANDOFF.md` (this log)
    - `docs/FIGURES_GUIDE.md` (captions & explanations for all 9 plots)
    - `docs/filter_comparison_report.md` (5-filter comparison & Chebyshev II justification)
    - `docs/method_comparison_report.md` (Method A vs Method B comparison & justification)

---

## Step 11 — Clear Descriptive File Naming
- **Contributor:** Aya
- Renamed comparison scripts, docs, and all 9 figures in logical report order (`01_`–`09_`):
  - Scripts: `compare_bandpass_filters.py`, `compare_chirp_windows.py`
  - Docs (`docs/`): `AYA_PROGRESS_LOG.md`, `FIGURES_AND_CAPTIONS_GUIDE.md`, `bandpass_filter_comparison_report.md`, `matched_filter_vs_energy_threshold_report.md`
  - Figures (`results/figures/filter_imgs/`): `01_transmitted_chirp_waveform_and_spectrogram.png` through `09_matched_filter_vs_energy_threshold_2m.png`

---

## Step 12 — Git Push/Merge, README Update, `src/record.py`, and `demo.py`
- **Contributor:** Aya
- **GitHub Repository:** `https://github.com/AyaAhmedHussien/sonar_skeleton` (branch `main`)
- **Completed items:**
  - Pushed Member 2 work on branch `aya/member2-filter-chirp-spectral`, then fast-forward merged into `main` (`e293353`).
  - Updated `README.md` with team status, completed Member 2 summary, key real-data findings, and remaining team checklist (`fa8ed9a`).
  - Implemented `src/record.py` (`play_and_record()`, `record_noise()`, `save_recording()`, and CLI for `--distance` / `--noise`) (`51dccb9`).
  - Implemented `demo.py` using the selected **Chebyshev II (order 7)** filter and from-scratch `difference_equation_filter()` (`apply_filter()`), supporting live mode, `--file`, and `--plot` (`51dccb9`).
    - Verified on `data/recordings/d_2.00_01.wav`: `A (matched filter): 2.005 m (SNR 30.1 dB) | B (energy threshold): no echo`.
- **Remaining for the team:**
  - `src/calibration.py` (`tau0`, `c_est`)
  - `src/dsp_scratch.py` & `tests/verify_scratch.py` (DFT/FFT, direct & FFT cross-correlation, Hilbert)
  - `src/detect.py` wired to `src/dsp_scratch.py` (and replacing SciPy calls in `src/ranging_methods.py`)
  - `src/metrics.py` & `run_comparison.py` (final tables in `results/tables/`)
  - Optional: room noise recording (`data/noise/`), two-reflector resolution experiment, final report (10–15 pages), video & presentation.
