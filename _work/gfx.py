from PIL import Image, ImageDraw, ImageFont, ImageFilter
Y=(255,204,0); B=(0,158,255); K=(6,9,14)
FB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(size, condensed=True):
    return ImageFont.truetype(FB, size)
def text_width(text, fnt):
    return ImageDraw.Draw(Image.new("RGB",(8,8))).textlength(text, font=fnt)
def glow_text(img, xy, text, fnt, fill, anchor="la", glow=(0,0,0), radius=8, strength=1.0):
    layer = Image.new("RGBA", img.size, (0,0,0,0))
    ImageDraw.Draw(layer).text(xy, text, font=fnt, fill=(*glow,255), anchor=anchor)
    layer = layer.filter(ImageFilter.GaussianBlur(radius))
    if strength != 1.0:
        a = layer.split()[3].point(lambda p:int(p*strength)); layer.putalpha(a)
    img = Image.alpha_composite(img.convert("RGBA"), layer)
    ImageDraw.Draw(img).text(xy, text, font=fnt, fill=(*fill,255), anchor=anchor)
    return img
