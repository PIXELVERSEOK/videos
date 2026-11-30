# -*- coding: utf-8 -*-
"""Montaje sobre grilla musical: clips + tarjetas de capítulo, slate antes de la racha final, cierre."""
import json, subprocess, sys, os
TMP="/home/user/videos/_work/tmp"; G="/home/user/videos/_work/gfx2"; CL="/home/user/videos/_work/clips"
os.makedirs(TMP, exist_ok=True)
D=json.load(open("/home/user/videos/_work/edl_v2.json"))
TOTAL=D["total"]; BEAT=D["beat"]
cards={n["idx"]:n for n in D["nodes"] if n["kind"]=="card"}
def dur_of(p):
    r=subprocess.run(["ffmpeg","-hide_banner","-i",p],capture_output=True,text=True).stderr
    h,m,s=r.split("Duration: ")[1].split(",")[0].split(":")
    return int(h)*3600+int(m)*60+float(s)
seq=[]
for i in range(0,9):
    seq.append(["clip", dur_of(f"{CL}/c{i:02d}.mp4"), f"{CL}/c{i:02d}.mp4"])
    if i+1 in cards: seq.append(["card", cards[i+1]["dur"], f"{G}/card_{i+2:02d}.png"])
seq.append(["slate",1.15,f"{G}/slate_mid.png"])
for i in range(9,12):
    seq.append(["clip", dur_of(f"{CL}/c{i:02d}.mp4"), f"{CL}/c{i:02d}.mp4"])
    if i+1 in cards: seq.append(["card", cards[i+1]["dur"], f"{G}/card_{i+2:02d}.png"])
seq.append(["clip", dur_of(f"{CL}/c12.mp4"), f"{CL}/c12.mp4"])
seq.append(["outro",3.05,f"{G}/slate_outro.png"])
xfs=[]
for k in range(1,len(seq)):
    a,b=seq[k-1][0],seq[k][0]
    if a=="clip" and b=="card": xfs.append(("fade",0.12))
    elif a=="card" and b=="clip": xfs.append(("smoothup",0.20))
    elif a in ("clip",) and b=="slate": xfs.append(("fadeblack",0.24))
    elif a=="slate" and b=="clip": xfs.append(("fadeblack",0.24))
    elif a=="clip" and b=="outro": xfs.append(("fadeblack",0.40))
    else:
        cyc=[("fade",0.20),("hblur",0.20),("fade",0.20),("smoothleft",0.20),("fade",0.20),("smoothright",0.20)]
        xfs.append(cyc[(k//2)%len(cyc)])
args=["ffmpeg","-v","error","-y","-threads","2"]
for kind,dur,path in seq:
    if kind in ("card","slate","outro"): args+=["-loop","1","-t",f"{dur:.3f}","-i",path]
    else: args+=["-i",path]
fc=[]
for idx,(kind,dur,path) in enumerate(seq):
    fc.append(f"[{idx}:v]fps=60,scale=1920:1080:flags=lanczos,setsar=1,format=yuv420p,"
              f"trim=duration={dur:.3f},setpts=PTS-STARTPTS[v{idx}]")
prev="v0"; total=seq[0][1]
for k in range(1,len(seq)):
    trans,tx=xfs[k-1]; off=total-tx
    fc.append(f"[{prev}][v{k}]xfade=transition={trans}:duration={tx:.3f}:offset={off:.3f},format=yuv420p[x{k}]")
    prev=f"x{k}"; total=total+seq[k][1]-tx
fc.append(f"[{prev}]fade=t=out:st={total-0.55:.3f}:d=0.55,format=yuv420p[vout]")
args+=["-filter_complex",";".join(fc),"-map","[vout]","-c:v","libx264","-preset","veryfast","-crf","16",
       "-pix_fmt","yuv420p","-r","60",f"{TMP}/timeline.mp4"]
r=subprocess.run(args,capture_output=True,text=True)
if r.returncode!=0: print(r.stderr[-2500:]); sys.exit(1)
pos=0.0; place=[]
for k,(kind,dur,path) in enumerate(seq):
    start=0.0 if k==0 else pos-xfs[k-1][1]
    place.append((kind,path,dur,start)); pos=start+dur
json.dump({"total":round(total,3),"seq":[[k,p,round(d,3),round(s,3)] for k,p,d,s in place],"xfs":xfs},
          open(f"{TMP}/timeline.json","w"),indent=1)
print("timeline %.2f s · %d nodos" % (total,len(seq)))
