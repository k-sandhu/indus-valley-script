from pathlib import Path
from PIL import Image, ImageDraw, ImageOps
raw = Path("data/raw")
dest = raw / "2026-11-30-catalogue-identity-conflicts"
for line in (dest / "crop-locators-v1.txt").read_text().splitlines():
    page, *labels = line.split()
    im = Image.open(raw / f"2026-10-13-cisi-basic-data-full/pages/cisi2-pdf{page}.png")
    sheet = Image.new("RGB", (1580, len(labels)*95), "white")
    for index, label in enumerate(labels):
        number, coord = label.split(":")
        y = round(int(coord) / .7)
        crop = im.crop((1870, y-33, 2600, y+33))
        crop = ImageOps.autocontrast(crop.convert("L"), cutoff=1)
        sheet.paste(crop.resize((1460,88)), (110,index*95))
        ImageDraw.Draw(sheet).text((8,index*95+37), number, fill="black")
    sheet.save(dest / f"detail-{page}.png")
