#!/usr/bin/env python3
"""Beats de un tema musical para cortar montajes al ritmo.

Uso: PY ritmo.py MUSICA.mp3 [--desde S] [--hasta S] [--cada N]
Imprime tempo y los tiempos (s, relativos al inicio del tema) de cada N beats (N=2 por
defecto: medio compás, lo habitual en montajes). Para la EDL: tiempo en línea de tiempo =
`at` de la música + beat − `in` de la música.
"""
import argparse
import numpy as np, librosa

ap = argparse.ArgumentParser()
ap.add_argument('musica'); ap.add_argument('--desde', type=float, default=0); ap.add_argument('--hasta', type=float)
ap.add_argument('--cada', type=int, default=2)
a = ap.parse_args()
y, sr = librosa.load(a.musica, sr=22050, offset=a.desde, duration=(a.hasta - a.desde) if a.hasta else None)
tempo, beats = librosa.beat.beat_track(y=y, sr=sr, units='time')
env = librosa.onset.onset_strength(y=y, sr=sr)
fuerza = [float(env[librosa.time_to_frames(b, sr=sr)]) for b in beats]
# fase con más energía como «tiempo fuerte»
fase = int(np.argmax([np.mean(fuerza[k::a.cada]) for k in range(a.cada)])) if len(beats) > a.cada else 0
sel = beats[fase::a.cada] + a.desde
print(f'tempo {float(np.atleast_1d(tempo)[0]):.0f} bpm · {len(sel)} puntos de corte (cada {a.cada} beats)')
print(' '.join(f'{t:.2f}' for t in sel))
