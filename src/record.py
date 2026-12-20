"""Hardware I/O (speaker + microphone recording).  Owner: Member 1
Implemented to match project config and existing recordings.
"""
import argparse
import os
import numpy as np
import sounddevice as sd
from scipy.io import wavfile

from . import config as C
from .chirp import make_chirp


def play_and_record(chirp, fs=C.FS, rec_duration=C.REC_DURATION, gain=0.8):
    """Play chirp and record simultaneously. Return 1-D float32 array."""
    tx = np.zeros(int(round(rec_duration * fs)), dtype="float32")
    tx[:len(chirp)] = gain * np.asarray(chirp, dtype="float32")
    rx = sd.playrec(tx, samplerate=fs, channels=1, dtype="float32")
    sd.wait()
    return rx[:, 0]


def record_noise(fs=C.FS, seconds=1.0):
    """Record room background noise without transmitting. Return 1-D float32 array."""
    n = int(round(seconds * fs))
    rx = sd.rec(n, samplerate=fs, channels=1, dtype="float32")
    sd.wait()
    return rx[:, 0]


def save_recording(signal_arr, distance_m, surface="wall", index=1, fs=C.FS, out_dir="data/recordings"):
    """Save a recording to data/recordings/ as d_<dist>_<surface>_<idx>.wav."""
    os.makedirs(out_dir, exist_ok=True)
    if surface:
        fname = f"d_{distance_m:.2f}_{surface}_{index:02d}.wav"
    else:
        fname = f"d_{distance_m:.2f}_{index:02d}.wav"
    path = os.path.join(out_dir, fname)
    wavfile.write(path, fs, np.asarray(signal_arr, dtype="float32"))
    return path


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Record sonar chirp shots or room noise.")
    ap.add_argument("--distance", type=float, help="Measured distance in metres")
    ap.add_argument("--surface", default="", help="Optional reflector surface label (e.g. wall)")
    ap.add_argument("--shots", type=int, default=5, help="Number of shots to record")
    ap.add_argument("--noise", type=float, help="Record room noise for N seconds instead of chirps")
    ap.add_argument("--out", default="data/recordings", help="Output folder")
    args = ap.parse_args()

    if args.noise:
        os.makedirs("data/noise", exist_ok=True)
        rx = record_noise(C.FS, args.noise)
        out_path = os.path.join("data/noise", "room_noise.wav")
        wavfile.write(out_path, C.FS, rx)
        print(f"Saved room noise ({args.noise:.1f} s) -> {out_path}")
    elif args.distance is not None:
        ch = make_chirp()
        for i in range(1, args.shots + 1):
            rx = play_and_record(ch)
            p = save_recording(rx, args.distance, surface=args.surface, index=i, fs=C.FS, out_dir=args.out)
            print(f"Saved shot {i}/{args.shots} -> {p}")
    else:
        ap.error("Provide --distance <metres> or --noise <seconds>")
