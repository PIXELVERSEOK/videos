# -*- coding: utf-8 -*-
"""Conform: recorte de acción, look de cámara, rampa de velocidad corta que vuelve a 1.0 en el remate,
y escalado a 1920x1080/60 sin deformar."""
import json, subprocess, os, sys
from concurrent.futures import ThreadPoolExecutor
D = json.load(open("/home/user/videos/_work/edl_v2.json"))
OUT = "/home/user/videos/_work/clips"; os.makedirs(OUT, exist_ok=True)
FPS = 60
def look():
    return ("eq=contrast=1.035:saturation=1.055:brightness=0.004:gamma=0.998,"
            "colorbalance=bs=0.012:gm=0.005:bh=-0.007,"
            "hqdn3d=1.6:1.9:5:6,"
            "chromashift=cbh=1:cbv=0:crh=-1:crv=0,"
            "vignette=angle=PI/4.6,"
            "noise=alls=7:allf=t+u")
def build(i, c):
    src = "/home/user/videos/" + c["file"]
    W, H = c["src"]; cw, ch, cx, cy = c["content"]
    ramp_end = min(2.4, 0.55 * c["dur"])
    speed = round(max(1.35, c["dur"] / max(0.2, c["dur"] - 0.5*ramp_end)), 3)
    out = f"{OUT}/c{i:02d}.mp4"
    if W / H > 1.70:
        geo = f"[0:v]crop={cw}:{ch}:{cx}:{cy},scale=1920:1080:flags=lanczos,setsar=1[g];"
    else:
        geo = (f"[0:v]crop={cw}:{ch}:{cx}:{cy},split=2[bg][fg];"
               f"[bg]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
               f"gblur=sigma=30,eq=brightness=-0.22:contrast=1.02:saturation=0.55[bg2];"
               f"[fg]scale=-2:1080:flags=lanczos,setsar=1[s1];"
               f"[bg2][s1]overlay=(W-w)/2:0,format=yuv420p,setsar=1[g];")
    ramp = (f"split[ra][rb];"
            f"[ra]trim=0:{ramp_end:.3f},setpts=(PTS-STARTPTS)/{speed}[r1];"
            f"[rb]trim=start={ramp_end:.3f},setpts=PTS-STARTPTS[r2];"
            f"[r1][r2]concat=n=2:v=1:a=0,setpts=PTS-STARTPTS")
    graph = geo + "[g]" + look() + "[gl];[gl]" + ramp + "[v]"
    cmd = ["ffmpeg","-v","error","-y","-threads","2","-ss",f'{c["in"]:.3f}',"-i",src,
           "-t",f'{c["dur"]:.3f}',"-filter_complex",graph,"-map","[v]","-an",
           "-c:v","libx264","-preset","medium","-crf","15","-pix_fmt","yuv420p","-r",str(FPS),out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return i, r.returncode, (r.stderr[-300:] if r.returncode else "")
if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=2) as ex:
        for i, rc, err in ex.map(lambda i: build(i, D["clips"][i]), range(len(D["clips"]))):
            print(("ok   " if rc == 0 else "FAIL ") + "c%02d %-26s %s" % (i, D["clips"][i]["label"], err), flush=True)
