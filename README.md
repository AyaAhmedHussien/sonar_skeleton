# Simple Sonar Ranging (Chirp) - DSP Course Project

## Team
| Member | Role | Files |
|---|---|---|
| 1 | Recording, dataset, calibration | record.py, calibration.py, data/ |
| 2 | Chirp, filter, spectral plots | chirp.py, filters.py, spectral.py |
| 3 | From-scratch algorithms, detection | dsp_scratch.py, detect.py, tests/verify_scratch.py |
| 4 | Metrics, comparison, demo, report assembly | metrics.py, methods.py, run_comparison.py, demo.py |

## Setup
    pip install -r requirements.txt

## Checklist
- [ ] Hardware test and choice of f0, f1, T, fs
- [ ] Real recordings at known distances + noise recordings
- [ ] Calibration (tau0, c_est)
- [ ] Filter specs, frequency response, pole-zero, attenuation table
- [ ] Spectrum/spectrogram before and after filtering
- [ ] From-scratch: correlation, DFT, FFT, (filter, Hilbert) verified vs library
- [ ] Method A vs Method B comparison (bias, MAE, RMSE, success rate, SNR, run time)
- [ ] Live demo script tested in several rooms
- [ ] Report (10-15 pages) + AI-use appendix
- [ ] 3-5 min video, 10 min presentation

## References
(cite every book, paper, tutorial and code used)

## AI-use disclosure
(list tools used and what for)
