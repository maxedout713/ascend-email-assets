"""Makes one holiday card per first name: "<Name>, here's to a great 2027." on the base card.
Run by .github/workflows/cards.yml whenever names.txt changes. Output: holiday-2026/<slug>.png"""
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = Image.open(os.path.join(HERE, "base-1800.png")).convert("RGB")
FONT = os.path.join(HERE, "FreeSerifBold.ttf")
OUT = os.path.join(HERE, "..", "holiday-2026")
X, TOP, MAXW, SIZE, MIN = 793, 158, 905, 61, 40
NAVY = (11, 31, 58)


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def card(name):
    text = f"{name}, here's to a great 2027."
    im = BASE.copy()
    d = ImageDraw.Draw(im)
    size = SIZE
    while size > MIN and d.textlength(text, font=ImageFont.truetype(FONT, size)) > MAXW:
        size -= 1
    f = ImageFont.truetype(FONT, size)
    asc, _ = f.getmetrics()
    asc61, _ = ImageFont.truetype(FONT, SIZE).getmetrics()
    d.text((X, TOP + (asc61 - asc) + OFFSET), text, font=f, fill=NAVY)
    im = im.resize((1200, 860), Image.LANCZOS)
    return im.quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)


OFFSET = int(os.getenv("OFFSET", "3"))

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    names = [n.strip() for n in open(os.path.join(HERE, "names.txt"), encoding="utf-8") if n.strip()]
    only = sys.argv[1:]
    made = 0
    for n in names:
        if only and n not in only:
            continue
        p = os.path.join(OUT, slug(n) + ".png")
        if os.path.exists(p) and not only:
            continue
        card(n).save(p, optimize=True)
        made += 1
    print(f"{made} cards made, {len(names)} names in the list")
