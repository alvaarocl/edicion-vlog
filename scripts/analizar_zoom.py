#!/usr/bin/env python3
"""Mide zooms en un vídeo de referencia: acercamientos continuos, golpes de zoom y cortes con zoom.

Uso: PY analizar_zoom.py VIDEO.mp4 [--desde S] [--hasta S] [--json OUT]
Método: ORB + estimateAffinePartial2D (similitud) entre fotogramas consecutivos a 640 px.
- Dentro de un plano acumula la escala → curva de zoom (cámara en mano añade ruido ±1 %).
- En cada corte compara el último frame con el primero: si casa con escala ≠ 1 es un corte con
  zoom (misma toma ampliada); escala ≈ 1, salto; sin casar, plano nuevo.
"""
import argparse, json
import cv2, numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('video'); ap.add_argument('--desde', type=float, default=0); ap.add_argument('--hasta', type=float)
ap.add_argument('--json')
a = ap.parse_args()
cap = cv2.VideoCapture(a.video)
fps = cap.get(cv2.CAP_PROP_FPS)
cap.set(cv2.CAP_PROP_POS_MSEC, a.desde * 1000)
orb = cv2.ORB_create(1500)
bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)


def feats(g):
    return orb.detectAndCompute(g, None)


def sim(f1, f2):
    k1, d1 = f1; k2, d2 = f2
    if d1 is None or d2 is None or len(k1) < 30 or len(k2) < 30:
        return None
    m = bf.match(d1, d2)
    if len(m) < 30:
        return None
    p1 = np.float32([k1[x.queryIdx].pt for x in m]); p2 = np.float32([k2[x.trainIdx].pt for x in m])
    M, inl = cv2.estimateAffinePartial2D(p1, p2, method=cv2.RANSAC, ransacReprojThreshold=3)
    if M is None or inl.sum() < 25:
        return None
    s = float(np.hypot(M[0, 0], M[1, 0]))
    return s, float(M[0, 2]), float(M[1, 2]), int(inl.sum())


prev = prevf = None
t0 = a.desde
planos, cortes = [], []
cur = dict(ini=t0, escala=[1.0])
i = 0
while True:
    ok, fr = cap.read()
    if not ok:
        break
    t = a.desde + i / fps
    if a.hasta and t > a.hasta:
        break
    g = cv2.cvtColor(cv2.resize(fr, (640, int(640 * fr.shape[0] / fr.shape[1]))), cv2.COLOR_BGR2GRAY)
    f = feats(g)
    if prev is not None:
        h = cv2.compareHist(cv2.calcHist([prev], [0], None, [64], [0, 256]), cv2.calcHist([g], [0], None, [64], [0, 256]),
                            cv2.HISTCMP_CORREL)
        r = sim(prevf, f)
        es_corte = h < 0.85 or r is None or abs(r[0] - 1) > 0.06 and h < 0.97 or (r and abs(r[0] - 1) > 0.04)
        if es_corte and r is not None and abs(r[0] - 1) < 0.035 and h > 0.9:
            es_corte = False  # movimiento normal
        if es_corte:
            tipo = 'nuevo'
            if r is not None and r[3] > 40:
                tipo = 'zoom' if abs(r[0] - 1) > 0.04 else 'salto'
            cortes.append(dict(t=round(t, 2), tipo=tipo, escala=round(r[0], 3) if r else None))
            cur['fin'] = t; planos.append(cur); cur = dict(ini=t, escala=[1.0])
        else:
            cur['escala'].append(cur['escala'][-1] * r[0])
    prev, prevf = g, f
    i += 1
cur['fin'] = a.desde + i / fps; planos.append(cur)

out = []
for p in planos:
    e = np.array(p['escala']); dur = p['fin'] - p['ini']
    if dur < 0.2:
        continue
    d = np.diff(e) if len(e) > 1 else np.array([0])
    rapido = [round(p['ini'] + j / fps, 2) for j in range(len(d) - 5) if abs(e[j + 5] / e[j] - 1) > 0.06]
    out.append(dict(ini=round(p['ini'], 2), dur=round(dur, 2), zoom_total=round(float(e[-1] / e[0]), 3),
                    zoom_max=round(float(e.max() / e[0]), 3), golpes_zoom_en=rapido[:5]))
res = dict(video=a.video, fps=round(fps, 3), planos=out, cortes=cortes)
print(f"{len(out)} planos, {len(cortes)} cortes: " + ', '.join(f"{c['t']}s {c['tipo']}{'(' + str(c['escala']) + ')' if c['tipo'] == 'zoom' else ''}" for c in cortes[:40]))
for p in out:
    flag = ' ⇢ ACERCAMIENTO' if p['zoom_total'] > 1.03 else (' ⇠ ALEJAMIENTO' if p['zoom_total'] < 0.97 else '')
    print(f"  plano {p['ini']:6.2f}s +{p['dur']:5.2f}s  zoom {p['zoom_total']:.3f} (max {p['zoom_max']:.3f}){flag}"
          + (f"  golpe en {p['golpes_zoom_en']}" if p['golpes_zoom_en'] else ''))
if a.json:
    json.dump(res, open(a.json, 'w'), indent=1)
