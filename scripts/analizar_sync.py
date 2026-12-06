#!/usr/bin/env python3
"""¿Cortan al ritmo? Mide la relación cortes ↔ beats de la música ↔ golpes (SFX) en una referencia.

Uso: PY analizar_sync.py VIDEO.mp4 [--segs 180] → JSON por stdout
- Separa voz/acompañamiento (Demucs) en los primeros N s y saca beats y downbeats aprox.
- Cortes: cambio de escena (umbral 0,22). Compara la proporción de cortes a ≤2 frames de un
  beat con la esperada por azar (misma densidad de beats) → «lift» > 1,5 = cortan al ritmo.
- Cambios de sección musical (novedad espectral) y si coinciden con un corte.
- Golpes fuertes del acompañamiento (SFX) y si caen en corte.
"""
import json, os, re, subprocess, sys, tempfile
import numpy as np, librosa

vid = sys.argv[1]
N = int(sys.argv[sys.argv.index('--segs') + 1]) if '--segs' in sys.argv else 180
r = subprocess.run(['ffmpeg', '-hide_banner', '-t', str(N), '-i', vid, '-vf', "scale=160:-2,select='gt(scene,0.22)',showinfo",
                    '-an', '-f', 'null', '-'], capture_output=True, text=True)
cuts = [float(x) for x in re.findall(r'pts_time:([\d.]+)', r.stderr)]
cuts = np.array([c for i, c in enumerate(cuts) if i == 0 or c - cuts[i - 1] > 0.25])
tmp = tempfile.mkdtemp(); wav = os.path.join(tmp, 'a.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-t', str(N), '-i', vid, '-ac', '2', '-ar', '44100', wav])
subprocess.run([sys.executable, '-m', 'demucs', '--two-stems=vocals', '-d', 'mps', '-o', tmp, wav], capture_output=True)
a, sr = librosa.load(os.path.join(tmp, 'htdemucs', 'a', 'no_vocals.wav'), sr=22050)
rms = librosa.feature.rms(y=a)[0]
musica = float((20 * np.log10(rms + 1e-6) > -45).mean())
tempo, beats = librosa.beat.beat_track(y=a, sr=sr, units='time')
tempo = float(np.atleast_1d(tempo)[0])
tol = 2 / 30
def frac_on(ev, grid):
    if len(ev) == 0 or len(grid) < 2:
        return 0.0
    return float(np.mean([np.min(np.abs(grid - e)) <= tol for e in ev]))
on_beat = frac_on(cuts, beats)
azar = min(1.0, 2 * tol * len(beats) / N)  # prob. de caer a ≤tol de un beat por azar
# secciones musicales
S = np.abs(librosa.stft(a, n_fft=2048, hop_length=512))
nov = librosa.onset.onset_strength(S=librosa.amplitude_to_db(S), sr=sr, lag=40, max_size=9)
peaks = librosa.util.peak_pick(nov, pre_max=60, post_max=60, pre_avg=120, post_avg=120, delta=np.percentile(nov, 99) * 0.5, wait=200)
secciones = librosa.frames_to_time(peaks, sr=sr, hop_length=512)
sec_en_corte = frac_on(secciones, cuts) if len(cuts) else 0.0
# golpes (SFX/impactos) en acompañamiento
env = librosa.onset.onset_strength(y=a, sr=sr)
ons = librosa.onset.onset_detect(onset_envelope=env, sr=sr, units='time')
fuertes = np.array([t for t in ons if env[librosa.time_to_frames(t, sr=sr)] > np.percentile(env, 98)])
golpe_en_corte = frac_on(fuertes, cuts) if len(cuts) else 0.0
cortes_con_golpe = frac_on(cuts, fuertes)
print(json.dumps(dict(id=os.path.basename(vid).split('.')[0], musica_pct=round(100 * musica), bpm=round(tempo),
                      cortes=int(len(cuts)), cortes_en_beat=round(on_beat, 2), azar=round(azar, 2),
                      lift=round(on_beat / azar, 2) if azar else None,
                      cambios_seccion=int(len(secciones)), secciones_en_corte=round(sec_en_corte, 2),
                      cortes_con_golpe=round(cortes_con_golpe, 2), golpes_en_corte=round(golpe_en_corte, 2))))
