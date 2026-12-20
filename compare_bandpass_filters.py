"""Compare 5 popular band-pass filters on the exact same SPEC and 25 real recordings.
Contributor: Aya (Member 2)

Usage:
    python compare_bandpass_filters.py
"""
import glob, os, re, time
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import signal
from scipy.io import wavfile

from src import config as C
from src.chirp import make_chirp
from src.filters import SPEC, design_filter, verify_filter, difference_equation_filter
from src.ranging_methods import method_a


def design_fir_kaiser(spec=SPEC):
    """Linear-phase FIR band-pass using Kaiser window meeting the same attenuation."""
    fs = spec["fs"]
    width = 1_000 / (fs / 2)
    numtaps, beta = signal.kaiserord(spec["min_stopband_atten_db"] + 2, width)
    if numtaps % 2 == 0:
        numtaps += 1
    b = signal.firwin(numtaps, [1_500, 11_000], pass_zero=False,
                      window=("kaiser", beta), fs=fs)
    return b, numtaps - 1


def load_data(folder="data/recordings"):
    items = []
    for f in sorted(glob.glob(f"{folder}/d_*.wav")):
        d = float(re.search(r"d_([\d.]+)_", os.path.basename(f)).group(1))
        fs, x = wavfile.read(f)
        assert fs == C.FS, f"{f}: expected fs={C.FS}, got {fs}"
        items.append((d, x.astype(float)))
    return items


def timeit_ms(fn, *args, repeats=5):
    best = np.inf
    for _ in range(repeats):
        t0 = time.perf_counter()
        fn(*args)
        best = min(best, (time.perf_counter() - t0) * 1e3)
    return best


def eval_on_data(filter_fn, data, ch):
    errs, snrs = [], []
    for d, rx in data:
        rxf = filter_fn(rx)
        res = method_a(rxf, ch, C.FS)
        if res["range"] is not None:
            errs.append(res["range"] - d)
            snrs.append(res["snr_db"])
    errs = np.array(errs)
    return dict(
        det_pct=100.0 * len(errs) / len(data),
        mae_cm=np.mean(np.abs(errs)) * 100,
        rmse_cm=np.sqrt(np.mean(errs ** 2)) * 100,
        snr_db=np.mean(snrs),
    )


def main():
    os.makedirs("results/figures/filter_imgs", exist_ok=True)
    data = load_data()
    ch = make_chirp()
    rx0 = data[len(data) // 2][1]

    iir_filters = [
        ("Elliptic", *design_filter(C.FS, kind="ellip")),
        ("Chebyshev I", *design_filter(C.FS, kind="cheby1")),
        ("Chebyshev II", *design_filter(C.FS, kind="cheby2")),
        ("Butterworth", *design_filter(C.FS, kind="butter")),
    ]
    fir_b, fir_order = design_fir_kaiser()

    print("== Filter Spec & Performance Comparison (Popular IIR + FIR) ==")
    print(f"SPEC: passband={SPEC['passband']} Hz, stopband={SPEC['stopband']} Hz, "
          f"ripple<={SPEC['max_passband_ripple_db']} dB, atten>={SPEC['min_stopband_atten_db']} dB\n")

    header = (f"{'Filter':14s}{'Order':>6s}{'Poles':>7s}{'Ripple':>9s}{'Atten':>9s}"
              f"{'Stable':>8s}{'lib':>9s}{'scratch':>10s}"
              f"{'MAE(cm)':>9s}{'RMSE(cm)':>10s}{'SNR(dB)':>9s}")
    print(header)
    print("-" * len(header))

    for name, sos, n in iir_filters:
        v = verify_filter(sos, C.FS)
        t_lib = timeit_ms(signal.sosfilt, sos, rx0, repeats=10)
        t_scr = timeit_ms(difference_equation_filter, sos, rx0, repeats=3)
        m = eval_on_data(lambda x, s=sos: signal.sosfilt(s, x), data, ch)
        print(f"{name:14s}{n:6d}{2*n:7d}{v['passband_ripple_db']:8.2f}d{v['stopband_atten_db']:8.1f}d"
              f"{str(v['stable']):>8s}{t_lib:7.2f}ms{t_scr:8.2f}ms"
              f"{m['mae_cm']:9.2f}{m['rmse_cm']:10.2f}{m['snr_db']:9.1f}")

    w_fir, h_fir = signal.freqz(fir_b, worN=16384, fs=SPEC["fs"])
    mag_fir = 20 * np.log10(np.abs(h_fir) + 1e-12)
    pb = (w_fir >= SPEC["passband"][0]) & (w_fir <= SPEC["passband"][1])
    sb = (w_fir <= SPEC["stopband"][0]) | (w_fir >= SPEC["stopband"][1])
    fir_rip = mag_fir[pb].max() - mag_fir[pb].min()
    fir_att = -mag_fir[sb].max()
    t_fir = timeit_ms(signal.lfilter, fir_b, 1.0, rx0, repeats=10)
    m_fir = eval_on_data(lambda x: signal.lfilter(fir_b, 1.0, x), data, ch)
    print(f"{'FIR (Kaiser)':14s}{fir_order:6d}{0:7d}{fir_rip:8.2f}d{fir_att:8.1f}d"
          f"{'True':>8s}{t_fir:7.2f}ms{'   N/A':>10s}"
          f"{m_fir['mae_cm']:9.2f}{m_fir['rmse_cm']:10.2f}{m_fir['snr_db']:9.1f}")

    # Plot comparison
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.3))
    for name, sos, n in iir_filters:
        w, h = signal.sosfreqz(sos, worN=16384, fs=SPEC["fs"])
        ax[0].plot(w / 1e3, 20 * np.log10(np.abs(h) + 1e-12), label=f"{name} (n={n})")
    ax[0].plot(w_fir / 1e3, mag_fir, "--", label=f"FIR Kaiser (n={fir_order})")
    ax[0].axvspan(2, 10, color="g", alpha=0.08, label="passband")
    ax[0].axhline(-SPEC["min_stopband_atten_db"], color="r", ls="--", lw=1, label="-40 dB spec")
    ax[0].set(xlim=(0, 20), ylim=(-90, 5), xlabel="Frequency (kHz)",
              ylabel="Magnitude (dB)", title="Magnitude Response")
    ax[0].legend(fontsize=7); ax[0].grid(alpha=0.3)

    for name, sos, n in iir_filters:
        w, h = signal.sosfreqz(sos, worN=16384, fs=SPEC["fs"])
        ax[1].plot(w / 1e3, 20 * np.log10(np.abs(h) + 1e-12), label=f"{name} (n={n})")
    ax[1].plot(w_fir / 1e3, mag_fir, "--", label=f"FIR Kaiser (n={fir_order})")
    ax[1].axhline(-SPEC["max_passband_ripple_db"], color="r", ls="--", lw=1, label="-1 dB spec")
    ax[1].set(xlim=(1.5, 10.5), ylim=(-2.5, 0.5), xlabel="Frequency (kHz)",
              ylabel="Magnitude (dB)", title="Passband Zoom (Ripple)")
    ax[1].legend(fontsize=7); ax[1].grid(alpha=0.3)

    th = np.linspace(0, 2 * np.pi, 400)
    ax[2].plot(np.cos(th), np.sin(th), "k:", lw=0.8)
    for (name, sos, n), marker in zip(iir_filters, ("x", "+", "1", ".")):
        _, p, _ = signal.sos2zpk(sos)
        ax[2].plot(p.real, p.imag, marker, label=f"{name} ({len(p)} poles)")
    ax[2].set(aspect="equal", xlabel="Real", ylabel="Imag", title="IIR Poles Inside Unit Circle")
    ax[2].legend(fontsize=7); ax[2].grid(alpha=0.3)

    fig.tight_layout()
    out = "results/figures/filter_imgs/04_bandpass_filter_comparison_5_types.png"
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"\nSaved {out}")


if __name__ == "__main__":
    main()
