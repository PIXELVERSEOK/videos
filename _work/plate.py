from PIL import Image, ImageDraw, ImageFilter
W,H=1920,1080
img=Image.new("RGB",(W,H),(5,7,11)); d=ImageDraw.Draw(img,"RGBA")
for x in range(0,W,120): d.line([(x,0),(x,H)],fill=(255,255,255,7))
for y in range(0,H,120): d.line([(0,y),(W,y)],fill=(255,255,255,5))
g=Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(g)
gd.ellipse([-600,300,900,1500],fill=(10,48,86,120)); gd.ellipse([1300,-500,2500,700],fill=(70,56,0,80))
img=Image.alpha_composite(img.convert("RGBA"),g.filter(ImageFilter.GaussianBlur(220)))
d=ImageDraw.Draw(img,"RGBA")
d.rectangle([238,0,240,H],fill=(255,204,0,90)); d.rectangle([1680,0,1682,H],fill=(255,204,0,90))
d.rectangle([240,0,1680,3],fill=(0,158,255,60)); d.rectangle([240,H-3,1680,H],fill=(0,158,255,60))
img.convert("RGB").save("/home/user/videos/_work/gfx2/plate.png")
print("plate ok")
