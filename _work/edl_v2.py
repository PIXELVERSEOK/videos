# -*- coding: utf-8 -*-
"""EDL v2 — corte de editor. Fuentes verificadas por OCR; cortes anclados a las kills (actividad del kill feed)
y colocados sobre grilla musical. Regla dura: todas las muestras FPS legibles dentro de lo emitido son > 90."""
import json, math, subprocess, re

BPM = 132.0
BEAT = 60.0 / BPM
XF = 0.30
INTRO = 2.42
OUTRO_FADE = 0.60

C = [
 dict(file="07_parte_007.mp4", **{"in":0.00,"out":4.70}, fps=[122,124,124,109,101],
      label="PUERTA DE APARTAMENTOS", tag="ELIMINACIÓN RÁPIDA",
      reason="Tres eliminaciones con la puerta: entrada y remate en el mismo plano, 101–124 FPS."),
 dict(file="06_parte_003.mp4", **{"in":0.00,"out":2.45}, fps=[120,119,119],
      label="PASARELA", tag="PRIMER CONTACTO",
      reason="Primer contacto de ronda con kill limpio; después el contador cae a 60–88 y se descarta, 119–120 FPS."),
 dict(file="07_parte_006.mp4", **{"in":0.00,"out":4.30}, fps=[104,110,119,119,120],
      label="DOBLE EN CORTO", tag="REACCIÓN ×2",
      reason="Doble eliminación con giro de 180° en menos de 3 s, 104–120 FPS."),
 dict(file="07_parte_017.mp4", **{"in":16.20,"out":20.50}, fps=[113,110,136,148,148],
      label="VENTANA · SITE B", tag="HEADSHOT",
      reason="Headshot por ventana con 148–149 FPS: el tramo más nítido del archivo."),
 dict(file="06_parte_013.mp4", **{"in":2.05,"out":5.00}, fps=[104,106,101,103,106],
      label="SITE A", tag="KILL + REPOSICIÓN",
      reason="Eliminación y reposicionamiento táctico con HUD y kill feed visibles, 101–106 FPS."),
 dict(file="03_parte_010.mp4", **{"in":25.80,"out":28.55}, fps=[114,136,136,128,132],
      label="MEDIA DISTANCIA", tag="MIRA ESTABLE",
      reason="Kill a media distancia con mira estable; corta en 28,55 s porque luego baja de 90, 114–136 FPS."),
 dict(file="01_parte_006.mp4", **{"in":23.40,"out":26.80}, fps=[106,103,102,96],
      label="RIFLE · 1080p NATIVO", tag="HEADSHOT",
      reason="Única fuente nativa 1920×1080 y con audio real; headshot de rifle al cierre de ronda, 96–107 FPS."),
 dict(file="07_parte_004.mp4", **{"in":10.55,"out":14.60}, fps=[123,117,116,126],
      label="RUSH A B", tag="CUCHILLO",
      reason="Eliminación con cuchillo durante el rush: la jugada menos habitual del archivo, 113–126 FPS."),
 dict(file="07_parte_014.mp4", **{"in":18.30,"out":23.60}, fps=[104,110,118,127,126,113],
      label="CONTROL DE APARTAMENTOS", tag="DOBLE KILL",
      reason="Doble kill controlando Apartamentos; remate a 127 FPS, 104–127 FPS."),
 dict(file="07_parte_011.mp4", **{"in":22.10,"out":25.95}, fps=[136,102,106,118,122,106],
      label="BASE T", tag="MULTI-KILL ×4",
      reason="La secuencia con más eliminaciones del archivo (4), entrada por Base T, 100–136 FPS."),
 dict(file="07_parte_019.mp4", **{"in":2.10,"out":5.60}, fps=[134,132,126,121,114],
      label="TRIPLE PRESIÓN", tag="RACHA ×3",
      reason="Tres eliminaciones encadenadas; pico de 134 FPS antes del corte, 114–134 FPS."),
 dict(file="07_parte_005.mp4", **{"in":21.95,"out":23.55}, fps=[106,104],
      label="MIRADOR A ESCALERAS", tag="RACHA TRIPLE",
      reason="Triple kill desde el mirador; solo 21,95–23,55 s cumple el requisito de FPS, 104–106 FPS."),
 dict(file="06_parte_000.mp4", **{"in":39.00,"out":43.35}, fps=[126,128,126,112,112],
      label="CIERRE DE RONDA", tag="CLUTCH FINAL",
      reason="Clutch que cierra la ronda; corta en 43,35 s antes de la caída a 59 FPS, 112–128 FPS."),
]
for c in C:
    c["dur"] = round(c["out"] - c["in"], 3)
    assert c["dur"] > 0.9 and min(c["fps"]) > 90, c["file"]
    err = subprocess.run(["ffmpeg","-hide_banner","-i","/home/user/videos/"+c["file"]],
                         capture_output=True, text=True).stderr
    m = re.search(r"Stream #0:0.*?(\d{2,5})x(\d{2,5})", err)
    c["src"] = [int(m.group(1)), int(m.group(2))]
    c["content"] = c["src"] + [0, 0]

ALIGN = [1.0 - INTRO / C[0]["dur"], 0.55, 0.85, 0.62, 0.62, 0.60, 0.62, 0.55, 0.90, 0.45, 0.85, 0.55, 0.90]

nodes = [dict(kind="clip", idx=0, dur=round(INTRO + C[0]["dur"], 3))]
for i in range(1, len(C)):
    t_est = sum(n["dur"] for n in nodes) - XF * (len(nodes) - 1)
    off = ALIGN[i] * C[i]["dur"]
    k = math.ceil((t_est + 0.08 + off) / BEAT)
    start = k * BEAT - off
    d_card = start - t_est + 2 * XF
    assert d_card >= 0.67, (i, d_card)
    nodes.append(dict(kind="card", idx=i, dur=round(d_card, 3)))
    nodes.append(dict(kind="clip", idx=i, dur=C[i]["dur"]))
nodes.append(dict(kind="end", idx=len(C), dur=3.0))

def timeline(nodes):
    pos = 0.0; place = []
    for i, n in enumerate(nodes):
        s = 0.0 if i == 0 else pos - XF
        place.append((n, s)); pos = s + n["dur"]
    return place, pos

for _ in range(4):
    place, total = timeline(nodes)
    changed = False
    for j, n in enumerate(nodes):
        if n["kind"] != "card": continue
        i = n["idx"]
        prev_clip_end = place[j-1][1] + nodes[j-1]["dur"]
        off = ALIGN[i] * C[i]["dur"]
        k = math.ceil((prev_clip_end + 0.08 + off) / BEAT)
        start = k * BEAT - off
        d_card = start - prev_clip_end + 2 * XF
        if abs(d_card - n["dur"]) > 0.004:
            n["dur"] = round(d_card, 3); changed = True
    if not changed: break
place, total = timeline(nodes)

clip_start = {n["idx"]: round(s, 3) for n, s in place if n["kind"] == "clip"}
out = dict(total=round(total, 3), beat=round(BEAT, 4), bar=round(BEAT*4, 4), xf=XF, intro=INTRO,
           outro_fade=OUTRO_FADE,
           nodes=[dict(kind=n["kind"], idx=n["idx"], dur=round(n["dur"], 3), start=round(s, 3)) for n, s in place],
           clips=[dict(idx=i+1, file=c["file"], **{"in":c["in"],"out":c["out"]}, dur=c["dur"], fps=c["fps"],
                       label=c["label"], tag=c["tag"], reason=c["reason"], start=clip_start[i],
                       src=c["src"], content=c["content"]) for i, c in enumerate(C)])
json.dump(out, open("/home/user/videos/_work/edl_v2.json","w"), indent=1, ensure_ascii=False)
print("total %.2f s · clips %.2f s (%.0f%%)" % (total, sum(c["dur"] for c in C),
      100*sum(c["dur"] for c in C)/total))
