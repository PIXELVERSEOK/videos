import subprocess, numpy as np
from PIL import Image
subprocess.run(["ffmpeg","-v","error","-y","-ss","5","-i","/home/user/videos/01_parte_000.mp4","-frames:v","1","/tmp/wall.png"],check=True)
im=Image.open("/tmp/wall.png").convert("RGB")
a=np.asarray(im.crop((690,415,1200,600))).astype(np.int16)
alpha=np.clip((a.max(axis=2)-28)*7,0,255)
alpha=(alpha>=80)*alpha
# mediana 3x3 rápida
p=np.pad(alpha,1,mode="edge")
st=np.stack([p[i:i+alpha.shape[0],j:j+alpha.shape[1]] for i in range(3) for j in range(3)])
alpha=np.median(st,axis=0)
out=np.dstack([a.astype(np.uint8),alpha.astype(np.uint8)])
Image.fromarray(out,"RGBA").save("/home/user/videos/_work/gfx/logo_full.png")
print("logo", out.shape)
