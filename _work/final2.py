# -*- coding: utf-8 -*-
"""Master: overlays animados con línea de tiempo propia, estinger de intro, grano fino y mux AAC."""
import json, subprocess, sys
TMP="/home/user/videos/_work/tmp"; G="/home/user/videos/_work/gfx2"
OUT="/home/user/videos/RESULTADO"
import os; os.makedirs(OUT, exist_ok=True)
TL=json.load(open(f"{TMP}/timeline.json")); D=json.load(open("/home/user/videos/_work/edl_v2.json"))
L3META=json.load(open(f"{G}/l3_meta.json")); CHIPMETA=json.load(open(f"{G}/chip_meta.json"))
seq=TL["seq"]; TOTAL=TL["total"]; BEAT=D["beat"]
cli={c["idx"]:c for c in D["clips"]}
POS={f"{G}/l3_{i:02d}.png":tuple(L3META[str(i)]) for i in cli}
CPOS={f"{G}/chip_{i:02d}.png":tuple(CHIPMETA[str(i)]) for i in cli}
args=["ffmpeg","-v","error","-y","-threads","2","-i",f"{TMP}/timeline.mp4","-i",f"{TMP}/master.wav"]
fc=[f"[0:v]fps=60,setsar=1,trim=duration={TOTAL:.3f},setpts=PTS-STARTPTS,format=rgba[base]"]
cur="base"; nidx=2; n=0
def push(src,t0,t1,xy=(0,0),slide=True):
    global cur,nidx,n
    d=max(0.10,t1-t0)
    args.extend(["-loop","1","-t",f"{d:.3f}","-i",src])
    fi=nidx; nidx+=1
    fc.append(f"[{fi}:v]format=rgba,trim=duration={d:.3f},setpts=PTS-STARTPTS,"
              f"fade=t=in:st=0:d=0.24:alpha=1,fade=t=out:st={max(0.0,d-0.26):.3f}:d=0.26:alpha=1[ov{n}]")
    if slide:
        fc.append(f"[{cur}][ov{n}]overlay=x={xy[0]}:y='{xy[1]}+if(lt(t,0.24), 44*(1-t/0.24), 0)':"
                  f"enable='between(t,{t0:.3f},{t1:.3f})'[o{n}]")
    else:
        fc.append(f"[{cur}][ov{n}]overlay=x={xy[0]}:y={xy[1]}:enable='between(t,{t0:.3f},{t1:.3f})'[o{n}]")
    cur=f"o{n}"; n+=1
for kind,path,dur,start in seq:
    if kind!="clip": continue
    i=int(path.rsplit("c",1)[1][:2])+1
    t0=start+0.26; t1=min(start+dur-0.16,t0+3*BEAT)
    push(f"{G}/l3_{i:02d}.png",t0,t1,POS[f"{G}/l3_{i:02d}.png"],True)
    if dur>=3.4:
        t0b=start+dur*0.55; t1b=min(start+dur-0.14,t0b+2*BEAT)
        push(f"{G}/chip_{i:02d}.png",t0b,t1b,CPOS[f"{G}/chip_{i:02d}.png"],False)
push(f"{G}/ov_intro.png",0.10,2.20,(0,0),False)
fc.append(f"[{cur}]noise=alls=3:allf=t+u,format=yuv420p,fade=t=out:st={TOTAL-0.55:.3f}:d=0.55[vout]")
args+=["-filter_complex",";".join(fc),"-map","[vout]","-map","1:a",
       "-c:v","libx264","-preset","medium","-profile:v","high","-level","4.2",
       "-b:v","19M","-maxrate","24M","-bufsize","48M","-pix_fmt","yuv420p","-r","60",
       "-x264-params","keyint=120:min-keyint=60:scenecut=0",
       "-c:a","aac","-b:a","320k","-ar","48000","-ac","2",
       "-movflags","+faststart","-shortest",f"{OUT}/recopilacionjugadas.mp4"]
r=subprocess.run(args,capture_output=True,text=True)
if r.returncode!=0: print("RC",r.returncode); print(r.stderr[-2500:]); sys.exit(1)
print("final ok · overlays:",n)
