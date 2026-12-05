import glob, io, os
import cairosvg
from PIL import Image, ImageDraw, ImageFont

files = sorted(glob.glob("assets/fig*.svg"))
FONT = "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc"
if not os.path.exists(FONT):
    import subprocess
    FONT = subprocess.run(["fc-match","-f","%{file}","Noto Sans CJK KR"],capture_output=True,text=True).stdout

COLW = 760
imgs = []
for f in files:
    png = cairosvg.svg2png(url=f, output_width=COLW, background_color="white")
    im = Image.open(io.BytesIO(png)).convert("RGB")
    imgs.append((os.path.basename(f), im))

pad, label_h = 16, 34
rows = (len(imgs)+1)//2
colh = [0]*rows
grid = [[None,None] for _ in range(rows)]
for i,(name,im) in enumerate(imgs):
    r,c = i//2, i%2
    grid[r][c] = (name, im)
    colh[r] = max(colh[r], im.height)
W = pad*3 + COLW*2
H = pad + sum(h+label_h+pad for h in colh)
sheet = Image.new("RGB",(W,H),"white")
d = ImageDraw.Draw(sheet)
font = ImageFont.truetype(FONT, 20) if FONT and os.path.exists(FONT) else ImageFont.load_default()
y = pad
for r in range(rows):
    x = pad
    for c in range(2):
        cell = grid[r][c]
        if cell:
            name, im = cell
            d.rectangle([x-2,y-2,x+im.width+1,y+im.height+1], outline="#d6dbe3")
            sheet.paste(im,(x,y))
            d.text((x, y+im.height+8), name, font=font, fill="#2b3440")
        x += COLW + pad
    y += colh[r] + label_h + pad
sheet.save("assets/_contact_sheet.png")
print(sheet.size)
