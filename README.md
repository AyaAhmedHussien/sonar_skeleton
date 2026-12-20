# Simple Sonar Ranging (Chirp) - DSP Course Project

## Team
| Member | Role | Files | Status |
|---|---|---|---|
| 1 | Recording, dataset, calibration | `src/record.py`, `src/calibration.py`, `data/` | Recordings added (`25` `.wav` files by Aya); `record.py` & `calibration.py` pending |
| **2 (Aya)** | **Config, chirp, filter, spectral plots, comparisons** | `src/config.py`, `src/chirp.py`, `src/filters.py`, `src/spectral.py`, `compare_bandpass_filters.py`, `compare_chirp_windows.py` | **Done** |
| 3 | From-scratch algorithms, detection | `src/dsp_scratch.py`, `src/detect.py`, `tests/verify_scratch.py` | Pending |
| 4 | Metrics, comparison runner, demo, report assembly | `src/metrics.py`, `src/ranging_methods.py`, `run_comparison.py`, `demo.py` | `src/ranging_methods.py` & method comparison report drafted by Aya; remaining pending |

## Setup
```bash
pip install -r requirements.txt
```

## Key Scripts (Completed)
```bash
python compare_bandpass_filters.py   # Compare Elliptic, Chebyshev I, Chebyshev II, Butterworth, FIR Kaiser
python compare_chirp_windows.py      # Compare Rectangular, Tukey (0.2/0.5), Hamming, Hann, Blackman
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

### Remaining (Team)
- [ ] Optional noise recordings (`data/noise/`) + `src/record.py`
- [ ] Calibration (`src/calibration.py`: `tau0`, `c_est`)
- [ ] From-scratch core algorithms (`src/dsp_scratch.py`: DFT/FFT, direct & FFT cross-correlation, Hilbert) verified vs library (`tests/verify_scratch.py`)
- [ ] Detection module (`src/detect.py`) wired to `src/dsp_scratch.py` (and replace SciPy calls in `src/ranging_methods.py`)
- [ ] Metrics & full comparison runner (`src/metrics.py`, `run_comparison.py`) using the selected Chebyshev II filter, saving final tables in `results/tables/`
- [ ] Live demo script (`demo.py`) tested in several rooms
- [ ] Optional two-reflector range-resolution experiment
- [ ] Final report (10–15 pages) + AI-use appendix
- [ ] 3–5 min video & 10 min presentation

## Documentation
- `docs/AYA_PROGRESS_LOG.md` — Step-by-step handoff log
- `docs/FIGURES_AND_CAPTIONS_GUIDE.md` — Captions & explanations for all 9 figures in `results/figures/filter_imgs/`
- `docs/bandpass_filter_comparison_report.md` — 5-filter comparison & Chebyshev II selection
- `docs/matched_filter_vs_energy_threshold_report.md` — Method A vs Method B comparison & theory

## References
(cite every book, paper, tutorial and code used)

## AI-use disclosure
(list tools used and what for)
