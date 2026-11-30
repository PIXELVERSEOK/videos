"""Genera las dos mitades del video como MP4 independientes (corte exacto en un límite de GOP)."""
import subprocess, json
SRC="RESULTADO/recopilacionjugadas.mp4"
OUT="RESULTADO/descarga"
# límite de GOP: keyint=120 a 60 fps => keyframe cada 2 s; cortamos en 30,0 s (múltiplo exacto)
CUT=30.0
def run(args):
    r=subprocess.run(args,capture_output=True,text=True)
    if r.returncode!=0: raise SystemExit(r.stderr[-800:])
run(["ffmpeg","-v","error","-y","-i",SRC,"-c","copy","-movflags","+faststart",
     "-t",f"{CUT}","-avoid_negative_ts","make_zero",f"{OUT}/recopilacionjugadas_parte1.mp4"])
run(["ffmpeg","-v","error","-y","-ss",f"{CUT}","-i",SRC,"-c","copy","-movflags","+faststart",
     "-avoid_negative_ts","make_zero",f"{OUT}/recopilacionjugadas_parte2.mp4"])
for i in (1,2):
    p=f"{OUT}/recopilacionjugadas_parte{i}.mp4"
    h=subprocess.run(["ffmpeg","-hide_banner","-i",p],capture_output=True,text=True).stderr
    dur=h.split("Duration: ")[1].split(",")[0]
    v=subprocess.run(["ffmpeg","-v","error","-i",p,"-f","null","-"],capture_output=True,text=True)
    print(f"parte{i}: {dur} · {v.returncode==0 and 'decode OK' or 'ERROR'} · {p}")
