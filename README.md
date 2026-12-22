# Simple Sonar Ranging (Chirp) - DSP Course Project

## Team
| Member | Role | Files | Status |
|---|---|---|---|
| 1 | Recording, dataset, calibration | `src/record.py`, `src/calibration.py`, `data/` | Recordings added (`25` `.wav` files by Aya); `record.py` & `calibration.py` pending |
| **2 (Aya)** | **Config, chirp, filter, spectral plots, comparisons** | `src/config.py`, `src/chirp.py`, `src/filters.py`, `src/spectral.py`, `compare_bandpass_filters.py`, `compare_chirp_windows.py` | **Done** |
| 3 | From-scratch algorithms, detection | `src/dsp_scratch.py`, `src/detect.py`, `tests/verify_scratch.py`, `tests/synthetic_test.py`, `tests/test_fft.py` | FFT/IFFT done (**Jana**); `xcorr_loops`, `src/detect.py`, `synthetic_test.py`, `verify_scratch.py` done (**Yehia**); remaining stubs pending |
| 4 | Metrics, comparison runner, demo, report assembly | `src/metrics.py`, `src/ranging_methods.py`, `run_comparison.py`, `demo.py`, `tests/test_amplitude_threshold.py` | `method_a`/`method_b` drafted (**Aya**); Amplitude Threshold (`μ + 5σ`) & `demo.py` integration done (**Mohamed**); `metrics.py` & `run_comparison.py` pending |

## Setup
```bash
pip install -r requirements.txt
```

## Key Scripts (Completed)
```bash
python compare_bandpass_filters.py                   # Compare Elliptic, Chebyshev I, Chebyshev II, Butterworth, FIR Kaiser
python compare_chirp_windows.py                      # Compare Rectangular, Tukey (0.2/0.5), Hamming, Hann, Blackman
python verify_fft_report.py                          # Verify from-scratch FFT vs NumPy on real sonar recording
python demo.py --file data/recordings/d_2.00_01.wav  # Run Matched Filter & Amplitude Threshold on a recording
pytest -v                                            # Run unit tests (FFT + Amplitude Threshold)
python tests/synthetic_test.py                       # Run synthetic matched-filter & detection sanity checks
python tests/verify_scratch.py                       # Verify from-scratch xcorr_loops against SciPy
```

## From-Scratch Radix-2 FFT (Jana)
Implemented in `src/dsp_scratch.py` without `numpy.fft` or `scipy.fft`:
- **Functions:** `fft()`, `ifft()`, `next_power_of_two()` (plus `next_pow2()` alias and `bit_reverse_reorder()`). Supports 1D real and complex arrays of power-of-two length.
- **How it works:**
  - Reorders the input using **bit-reversal** indices.
  - Runs **iterative butterfly stages** (`size = 2, 4, ..., N`) with twiddle factors `exp(-2j * pi * k / size)`.
  - Computes **`ifft(X)`** as `conj(fft(conj(X))) / N`.
- **Run tests & generate report figures:**
  ```bash
  pytest -v tests/test_fft.py
  # or
  python tests/test_fft.py
  python verify_fft_report.py   # real sonar check vs NumPy + 1 plot in results/figures/fft_imgs/
  ```
See `docs/JANA_HANDOFF.md` for handoff notes and `report/fft_verification_report.md` for the report, verification results, and figure.

## Amplitude Threshold Detection (Mohamed)
Modular, independent baseline detector in `src/ranging_methods.py` (`amplitude_threshold_detect()` and `plot_amplitude_threshold()`), ready to be compared against the Matched Filter (`method_a`) in the final performance comparison.

- **How it works:**
  1. Computes the analytic **Hilbert envelope** of the filtered signal.
  2. Estimates background noise from an echo-free section (auto-selects the pre-chirp quiet region on real recordings, or accepts a custom `noise_window=(start_s, end_s)`).
  3. Calculates noise mean $\mu$, standard deviation $\sigma$, and threshold $\text{thr} = \mu + 5\sigma$.
  4. Finds the direct-path onset and detects the **first sample exceeding the threshold** after blanking the direct chirp (`max(T_CHIRP, 2*GUARD_RANGE/c)`).
  5. Converts the arrival sample to echo time `t = (echo_idx - direct) / fs` and distance `d = c * t / 2` using `speed_of_sound()`.
- **Python usage:**
  ```python
  from src.ranging_methods import amplitude_threshold_detect, plot_amplitude_threshold

  res = amplitude_threshold_detect(rxf, fs)
  print(res["echo_time"], res["range"], res["thr"])
  plot_amplitude_threshold(rxf, res, fs=fs, save_path="results/figures/amplitude_threshold_2m.png")
  ```
- **Run from CLI & tests:**
  ```bash
  python demo.py --file data/recordings/d_2.00_01.wav --method amplitude --plot
  python demo.py --file data/recordings/d_2.00_01.wav --method amplitude --save results/figures/amplitude_threshold_2m.png
  pytest -v tests/test_amplitude_threshold.py
  ```
  See `docs/MOHAMED_HANDOFF.md` for handoff notes and real-data observations.

## From-Scratch Matched Filter & Detection (Yehia)
Implemented and wired into the main ranging pipeline:
- **`src/dsp_scratch.py`:** `xcorr_loops(y, x)` — from-scratch nested-loop cross-correlation (verified against `scipy.signal.correlate`).
- **`src/detect.py`:** `matched_filter()`, `noise_threshold()` (`median + k*1.4826*MAD`), `parabolic()` (sub-sample peak offset), `detect_echo()`, and `estimate_distance()`.
- **`src/ranging_methods.py`:** `method_a()` updated to use `matched_filter()`, `parabolic()`, and `estimate_distance()` from `src/detect.py`.
- **Run verification scripts:**
  ```bash
  python tests/synthetic_test.py
  python tests/verify_scratch.py
  ```

## Key Findings So Far (Real Data — 25 Shots)
- **Dataset:** 25 real `.wav` recordings in `data/recordings/` (`0.50, 1.00, 1.50, 2.00, 2.87 m`, 5 shots each, `fs = 48 kHz`, `T = 25 °C`).
- **Hardware tuning (`src/config.py`):** `REC_DURATION = 0.350 s` (covers `~225–230 ms` laptop sound-card latency) and `GUARD_RANGE = 0.46 m` (rejects near-field laptop body/screen echoes).
- **Selected filter:** **IIR Chebyshev Type II (order 7, 14 poles)** — achieved `MAE = 0.26 cm`, `RMSE = 0.34 cm` (see `docs/bandpass_filter_comparison_report.md`).
- **Selected window:** **Tukey (`alpha = 0.2`)** implemented from scratch — retains `87.3%` energy, `2.17 cm` resolution, `-50.2 dB` out-of-band leakage.
- **Method A vs Method B:** Matched filter achieved `100% (25/25)` detection vs `8% (2/25)` for energy threshold (see `docs/matched_filter_vs_energy_threshold_report.md`).

## Checklist
### Completed (by Aya)
- [x] Hardware test and choice of `f0 = 2 kHz`, `f1 = 10 kHz`, `T = 10 ms`, `fs = 48 kHz` (`src/config.py`)
- [x] Real recordings at 5 known distances (`25` files in `data/recordings/`)
- [x] From-scratch chirp & Tukey window (`src/chirp.py`) + 6-window comparison (`compare_chirp_windows.py`)
- [x] Filter specs, design, stability verification, pole-zero plot, response plot, and from-scratch biquad difference equation (`src/filters.py`)
- [x] 5-filter comparison (Elliptic, Chebyshev I, Chebyshev II, Butterworth, FIR Kaiser) (`compare_bandpass_filters.py`, `docs/bandpass_filter_comparison_report.md`)
- [x] Time-domain, FFT spectrum, and STFT spectrogram plots before and after filtering (`src/spectral.py`, `results/figures/filter_imgs/`)
- [x] Drafted Method A vs Method B (`src/ranging_methods.py`) and quantitative comparison report (`docs/matched_filter_vs_energy_threshold_report.md`)
- [x] Progress log & report figures guide (`docs/AYA_PROGRESS_LOG.md`, `docs/FIGURES_AND_CAPTIONS_GUIDE.md`)

### Completed (by Jana)
- [x] From-scratch Radix-2 DIT FFT, IFFT, `next_power_of_two()` (`next_pow2()`), and `bit_reverse_reorder()` in `src/dsp_scratch.py`
- [x] FFT unit tests (`tests/test_fft.py`) and real-sonar verification script + figure (`verify_fft_report.py`, `results/figures/fft_imgs/fft_vs_numpy_real_sonar.png`)
- [x] FFT implementation report and handoff notes (`report/fft_verification_report.md`, `docs/JANA_HANDOFF.md`)

### Completed (by Mohamed)
- [x] Modular Amplitude Threshold Detection (`μ + 5σ`) and plotting helper in `src/ranging_methods.py` (`amplitude_threshold_detect()`, `plot_amplitude_threshold()`)
- [x] Integrated into `demo.py` with `--method {all,matched,amplitude}` and `--save <path>` CLI flags
- [x] Unit tests (`tests/test_amplitude_threshold.py`), real-signal figure (`results/figures/amplitude_threshold_2m.png`), and handoff notes (`docs/MOHAMED_HANDOFF.md`)
- [x] Added draft main project report (`report/Main_Report.md`)

### Completed (by Yehia)
- [x] From-scratch nested-loop cross-correlation `xcorr_loops()` in `src/dsp_scratch.py`
- [x] Detection module in `src/detect.py` (`matched_filter`, `noise_threshold`, `parabolic`, `detect_echo`, `estimate_distance`)
- [x] Wired `src/detect.py` functions into `method_a()` in `src/ranging_methods.py`
- [x] Added synthetic sanity checks (`tests/synthetic_test.py`) and `xcorr_loops` verification (`tests/verify_scratch.py`)

### Remaining (Team)
- [ ] Optional noise recordings (`data/noise/`) + calibration (`src/calibration.py`: `tau0`, `c_est`)
- [ ] Remaining from-scratch algorithms (`src/dsp_scratch.py`: `dft`, `xcorr_fft`, `hilbert_envelope`) verified vs library
- [ ] Metrics & full comparison runner (`src/metrics.py`, `run_comparison.py`) using the selected Chebyshev II filter, saving final tables in `results/tables/`
- [ ] Live demo script (`demo.py`) tested in several rooms
- [ ] Optional two-reflector range-resolution experiment
- [ ] Final report (10–15 pages) + AI-use appendix
- [ ] 3–5 min video & 10 min presentation

## Documentation
- `report/Main_Report.md` — Main sonar ranging project report draft
- `docs/JANA_HANDOFF.md` — From-scratch Radix-2 DIT FFT handoff & validation (Jana)
- `docs/MOHAMED_HANDOFF.md` — Amplitude Threshold Detection (`μ + 5σ`) handoff & notes (Mohamed)
- `report/fft_verification_report.md` — Radix-2 FFT implementation report, verification results & figure notes (Jana)
- `docs/AYA_PROGRESS_LOG.md` — Step-by-step handoff log
- `docs/FIGURES_AND_CAPTIONS_GUIDE.md` — Captions & explanations for all 9 figures in `results/figures/filter_imgs/`
- `docs/bandpass_filter_comparison_report.md` — 5-filter comparison & Chebyshev II selection
- `docs/matched_filter_vs_energy_threshold_report.md` — Method A vs Method B comparison & theory

## References
(cite every book, paper, tutorial and code used)

## AI-use disclosure
(list tools used and what for)
