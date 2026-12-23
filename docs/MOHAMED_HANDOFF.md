# Handoff — Amplitude Threshold Detection (μ + 5σ)

**Owner:** **Mohamed**

---

## What Was Implemented

A modular, independent **Amplitude Threshold Detection** baseline using the rule:

$$t_{\text{echo}} = \text{first } t \quad \text{with} \quad \text{envelope}(t) > \mu + 5\sigma$$

Implemented in `src/ranging_methods.py` (leaving `method_a()` and `method_b()` completely unchanged so it can be compared head-to-head against the Matched Filter in the final evaluation):

- `amplitude_threshold_detect(recording, fs=C.FS, params=None)` — computes the Hilbert envelope, estimates noise statistics ($\mu$, $\sigma$), sets threshold $\mu + 5\sigma$, locates the direct-path onset, detects the first sample exceeding the threshold after blanking the `10 ms` direct chirp, and calculates echo time and distance using `speed_of_sound()`.
- `plot_amplitude_threshold(...)` — 2-panel visualization showing the filtered signal, shaded noise region, direct-path marker, log-scale Hilbert envelope, $\mu + 5\sigma$ threshold line, and detected echo marker.
- Minimal CLI integration in `demo.py` (`--method {all,matched,amplitude}` and `--save <path>`).
- Unit tests in `tests/test_amplitude_threshold.py` (synthetic `2.00 m` echo, noise-only no-echo, and real sonar recording).
- Example visualization saved at `results/figures/amplitude_threshold_2m.png`.
- Short usage section added to `README.md`.

---

## How It Works

1. **Compute the envelope:** `env = np.abs(signal.hilbert(x))` traces the smooth positive outline of the oscillating `2–10 kHz` chirp wave.
2. **Skip brief startup transient (`10 ms`):** Avoids the small filter edge glitch at `t = 0 ms`.
3. **Select the background noise section:** Uses an echo-free quiet section (auto-selects pre-chirp silence before the `~223 ms` laptop audio latency on real recordings, or accepts a custom `noise_window=(start_s, end_s)`).
4. **Calculate noise stats and threshold:** Computes mean $\mu$, standard deviation $\sigma$, and threshold $\text{thr} = \mu + 5\sigma$.
5. **Find the direct-path onset:** Finds the main burst peak and walks backward while `env > thr` to mark the exact start of the transmitted chirp (or accepts a known `direct_idx`).
6. **Blank the direct chirp and detect the first crossing:** Skips `max(T_CHIRP, 2 * GUARD_RANGE / c)` (`10 ms`) so the direct pulse is not re-triggered, then takes the very first sample where `env > thr`.
7. **Compute echo time and distance:** `echo_time = (echo_idx - direct) / fs` and `range = c * echo_time / 2.0`.

---

## Files Created / Modified

- **Modified:** `src/ranging_methods.py` — added `amplitude_threshold_detect()` and `plot_amplitude_threshold()`.
- **Modified:** `demo.py` — integrated `amplitude_threshold_detect()` and added `--method` and `--save` CLI flags.
- **Created:** `tests/test_amplitude_threshold.py` — 3 unit tests for synthetic, noise-only, and real sonar signals.
- **Created:** `results/figures/amplitude_threshold_2m.png` — visualization on `data/recordings/d_2.00_01.wav`.
- **Created:** `docs/MOHAMED_HANDOFF.md` — this handoff summary.
- **Modified:** `README.md` — added short `Amplitude Threshold Detection` section and documentation link.

---

## Validation Results

- `pytest -v tests/test_amplitude_threshold.py tests/test_fft.py`: **8 passed** (3 amplitude threshold tests + 5 FFT tests).
- `python demo.py --file data/recordings/d_2.00_01.wav`:
  - `A (matched filter): 2.005 m (SNR 30.1 dB)`
  - `B (energy threshold): no echo`
  - `Amplitude threshold (mu+5sigma): 1.732 m (t=10.00 ms)`

---

## Bonus Note: Why Did the `2.00 m` Real Recording Give `1.732 m` (`t = 10.00 ms`)?

- Because `10 ms` of sound round-trip equals `c × 0.010 / 2 = 1.732 m`.
- In a real room, right after the `10 ms` direct chirp ends, room reverberation is still louder than the super-quiet pre-chirp noise threshold (`4.4e-5`), so the very first sample after the `10 ms` blanking window immediately exceeds `μ + 5σ`.
- That's actually an expected DSP result — it shows why simple amplitude thresholding struggles in reverberant rooms without pulse compression, and why your team will compare it against the Matched Filter (`2.005 m` on the exact same recording!).

---

## How to Use

```python
from src.ranging_methods import amplitude_threshold_detect, plot_amplitude_threshold

res = amplitude_threshold_detect(rxf, fs)
print(res["echo_time"], res["range"], res["thr"])
plot_amplitude_threshold(rxf, res, fs=fs, save_path="results/figures/amplitude_threshold_2m.png")
```

Run from CLI:

```bash
python demo.py --file data/recordings/d_2.00_01.wav --method amplitude --plot
python demo.py --file data/recordings/d_2.00_01.wav --method amplitude --save results/figures/amplitude_threshold_2m.png
pytest -v tests/test_amplitude_threshold.py
```
