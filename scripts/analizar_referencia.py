"""Analiza un vídeo de referencia: cortes, ritmo, gancho, música/voz/SFX.
Uso: analyze_ref.py VIDEO.mp4 OUTDIR [--audio-secs 180]
Salida: OUTDIR/<id>.json + <id>.hook.jpg (contact sheet 0-60s a 1 fps)
"""
import json, re, subprocess, sys, os, tempfile
import numpy as np, librosa

vid, outdir = sys.argv[1], sys.argv[2]
ASEC = int(sys.argv[sys.argv.index('--audio-secs') + 1]) if '--audio-secs' in sys.argv else 180
vid_id = os.path.splitext(os.path.basename(vid))[0]
os.makedirs(outdir, exist_ok=True)
run = lambda c: subprocess.run(c, capture_output=True, text=True)

dur = float(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', vid]).stdout)

# 1. cortes (scene) sobre todo el vídeo
r = run(['ffmpeg', '-hide_banner', '-i', vid, '-vf', "scale=160:-2,select='gt(scene,0.22)',showinfo", '-an', '-f', 'null', '-'])
cuts = [float(x) for x in re.findall(r'pts_time:([\d.]+)', r.stderr)]
cuts = [c for i, c in enumerate(cuts) if i == 0 or c - cuts[i - 1] > 0.25]
per_min = [sum(1 for c in cuts if m * 60 <= c < (m + 1) * 60) for m in range(int(dur // 60) + 1)]
shots = np.diff([0] + cuts + [dur])

# 2. hoja del gancho: 0-60 s a 1 fps
hook = os.path.join(outdir, f'{vid_id}.hook.jpg')
run(['ffmpeg', '-v', 'error', '-y', '-t', '60', '-i', vid, '-vf',
     'fps=1,scale=212:-2,pad=iw+2:ih+2:1:1:white,tile=6x10',  # fila=10 s, columna=+1 s
     '-frames:v', '1', hook])

# 3. audio: separar voz / acompañamiento en los primeros ASEC s
tmp = tempfile.mkdtemp()
wav = os.path.join(tmp, f'{vid_id}.wav')
run(['ffmpeg', '-v', 'error', '-y', '-t', str(ASEC), '-i', vid, '-ac', '2', '-ar', '44100', wav])
run([sys.executable, '-m', 'demucs', '--two-stems=vocals', '-d', 'mps', '-o', tmp, wav])
sep = os.path.join(tmp, 'htdemucs', vid_id)
v, sr = librosa.load(os.path.join(sep, 'vocals.wav'), sr=22050)
a, _ = librosa.load(os.path.join(sep, 'no_vocals.wav'), sr=22050)
hop = 2205  # 100 ms
db = lambda x: 20 * np.log10(librosa.feature.rms(y=x, frame_length=4410, hop_length=hop)[0] + 1e-6)
vdb, adb = db(v), db(a)
n = min(len(vdb), len(adb))
vdb, adb = vdb[:n], adb[:n]
speech = vdb > -40
music_on = adb > -45
# segmentos de música (suavizado 1 s)
k = np.convolve(music_on.astype(float), np.ones(10) / 10, 'same') > 0.5
changes = [round(i * 0.1, 1) for i in range(1, n) if k[i] != k[i - 1]]
duck = float(np.median(vdb[speech & music_on] - adb[speech & music_on])) if (speech & music_on).any() else None
# transitorios en acompañamiento (posibles SFX / golpes)
onset_env = librosa.onset.onset_strength(y=a, sr=sr)
ons = librosa.onset.onset_detect(onset_envelope=onset_env, sr=sr, units='time', backtrack=False)
strong = [t for t in ons if onset_env[librosa.time_to_frames(t, sr=sr)] > np.percentile(onset_env, 97)]
cuts_a = [c for c in cuts if c < ASEC]
sfx_on_cut = sum(1 for c in cuts_a if any(abs(c - t) < 0.12 for t in strong))
tempo = float(np.atleast_1d(librosa.beat.beat_track(y=a, sr=sr)[0])[0])

res = dict(id=vid_id, dur_min=round(dur / 60, 1), cuts=len(cuts),
           avg_shot_s=round(float(np.mean(shots)), 1), median_shot_s=round(float(np.median(shots)), 1),
           cuts_first30=sum(1 for c in cuts if c < 30), cuts_first60=sum(1 for c in cuts if c < 60),
           cuts_per_min_curve=per_min,
           audio_window_s=ASEC,
           music_pct=round(100 * float(k.mean()), 0),
           speech_pct=round(100 * float(speech.mean()), 0),
           voice_over_music_db=None if duck is None else round(duck, 1),
           music_switches_s=changes[:40],
           music_tempo_bpm=round(tempo),
           strong_transients=len(strong),
           cuts_in_window=len(cuts_a), cuts_with_transient=sfx_on_cut,
           first_cuts_s=[round(c, 2) for c in cuts[:30]])
json.dump(res, open(os.path.join(outdir, f'{vid_id}.json'), 'w'), indent=1)
print(json.dumps({k2: res[k2] for k2 in res if k2 not in ('first_cuts_s', 'cuts_per_min_curve', 'music_switches_s')}))
