"""Live demo: chirp -> playrec -> Chebyshev II filter -> detect -> print distance (+ optional plot).

Usage:
    python demo.py                                    # Live speaker + mic (Enter = ping, q = quit)
    python demo.py --file data/recordings/d_2.00_01.wav  # Run on an existing recording
    python demo.py --plot                             # Also display the matched-filter envelope plot
"""
import argparse
import numpy as np
import matplotlib.pyplot as plt
from scipy.io import wavfile

from src import config as C
from src.chirp import make_chirp, speed_of_sound
from src.filters import design_filter, apply_filter
from src.ranging_methods import method_a, method_b


def plot_result(rxf, a_res, fs, c):
    t_ms = np.arange(len(rxf)) / fs * 1e3
    fig, ax = plt.subplots(2, 1, figsize=(9.5, 5.5), sharex=True)

    ax[0].plot(t_ms, rxf, lw=0.7)
    ax[0].set(title="Filtered Signal (Chebyshev II, order 7)", ylabel="Amplitude")
    ax[0].grid(alpha=0.3)

    ax[1].plot(t_ms, a_res["env"], lw=0.9)
    ax[1].axvline(a_res["direct"] / fs * 1e3, color="k", ls=":", label="Direct path")
    if a_res["range"] is not None:
        echo_ms = (a_res["direct"] + 2.0 * a_res["range"] / c * fs) / fs * 1e3
        ax[1].axvline(echo_ms, color="r", ls="--", label=f"Echo ({a_res['range']:.3f} m)")
    ax[1].set(title="Method A (Matched Filter) Envelope", xlabel="Time (ms)", ylabel="Envelope")
    ax[1].legend(fontsize=8)
    ax[1].grid(alpha=0.3)

    fig.tight_layout()
    plt.show()


def process_shot(rx, ch, sos, fs=C.FS, show_plot=False):
    c = speed_of_sound(C.TEMP_C)
    rxf = apply_filter(sos, rx)  # uses from-scratch biquad difference equations
    a_res = method_a(rxf, ch, fs)
    b_res = method_b(rxf, fs)

    fmt = lambda r: "no echo" if r is None else f"{r:.3f} m"
    print(f"  A (matched filter): {fmt(a_res['range'])} (SNR {a_res['snr_db']:.1f} dB) | "
          f"B (energy threshold): {fmt(b_res['range'])}")

    if show_plot:
        plot_result(rxf, a_res, fs, c)


def main():
    ap = argparse.ArgumentParser(description="Live sonar ranging demo.")
    ap.add_argument("--file", help="Path to a .wav file instead of live recording")
    ap.add_argument("--plot", action="store_true", help="Show signal and matched-filter plot")
    args = ap.parse_args()

    ch = make_chirp()
    sos, order = design_filter(C.FS, kind="cheby2")
    print(f"Loaded Chebyshev II band-pass filter (order {order}) | fs={C.FS} Hz | T={C.TEMP_C} C")

    if args.file:
        fs, x = wavfile.read(args.file)
        if fs != C.FS:
            raise ValueError(f"Expected fs={C.FS}, got {fs}")
        print(f"Analyzing file: {args.file}")
        process_shot(x.astype(float), ch, sos, fs=fs, show_plot=args.plot)
    else:
        from src.record import play_and_record
        while input("Press Enter to ping (or q to quit): ").strip().lower() != "q":
            rx = play_and_record(ch, fs=C.FS, rec_duration=C.REC_DURATION)
            process_shot(rx.astype(float), ch, sos, fs=C.FS, show_plot=args.plot)


if __name__ == "__main__":
    main()
