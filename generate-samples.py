#!/usr/bin/env python3
"""
Generate 8 CC0 starter meme images for the chaos pool.

These are simple original geometric/icon designs so the chaos mode
works out of the box without bundling any copyrighted material.
Users are expected to expand the pool with their own images.
"""
from PIL import Image, ImageDraw
from pathlib import Path
import math

OUT = Path(__file__).parent / "memes-pool-samples"
OUT.mkdir(exist_ok=True)

SIZE = 512  # base canvas size for samples; chaos installer will rescale to fit each sprite slot


def fresh():
    return Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0)), None


def smiley():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([20, 20, SIZE-20, SIZE-20], fill=(255, 220, 100, 255), outline=(80, 60, 30), width=10)
    d.ellipse([180, 180, 220, 220], fill=(40, 30, 20))
    d.ellipse([SIZE-220, 180, SIZE-180, 220], fill=(40, 30, 20))
    d.arc([160, 250, SIZE-160, 400], 20, 160, fill=(40, 30, 20), width=12)
    return img


def heart():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = SIZE // 2, SIZE // 2 + 40
    r = SIZE // 4
    d.ellipse([cx - r*2 + 20, cy - r - 60, cx - 20, cy + r - 60], fill=(220, 70, 110), outline=(120, 30, 60), width=8)
    d.ellipse([cx + 20, cy - r - 60, cx + r*2 - 20, cy + r - 60], fill=(220, 70, 110), outline=(120, 30, 60), width=8)
    d.polygon([(cx - r*2 + 30, cy - 50), (cx + r*2 - 30, cy - 50), (cx, SIZE - 60)], fill=(220, 70, 110), outline=(120, 30, 60), width=8)
    return img


def star():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = SIZE // 2, SIZE // 2
    r_out, r_in = SIZE // 2 - 30, SIZE // 4
    pts = []
    for i in range(10):
        angle = -math.pi / 2 + i * math.pi / 5
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
    d.polygon(pts, fill=(255, 200, 60), outline=(150, 100, 20), width=8)
    return img


def cloud():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cy = SIZE // 2
    parts = [
        (60, cy - 40, 220, cy + 100),
        (160, cy - 80, 340, cy + 100),
        (280, cy - 60, 450, cy + 100),
        (130, cy + 10, 380, cy + 140),
    ]
    for box in parts:
        d.ellipse(box, fill=(240, 240, 255), outline=(120, 130, 170), width=6)
    return img


def leaf():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([100, 60, SIZE - 60, SIZE - 100], fill=(100, 180, 80), outline=(40, 100, 30), width=8)
    # vein
    d.line([(SIZE - 80, 80), (140, SIZE - 120)], fill=(40, 100, 30), width=8)
    return img


def lightning():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pts = [(SIZE//2 + 60, 40), (SIZE//4 + 40, SIZE//2 + 20),
           (SIZE//2 + 20, SIZE//2 + 20), (SIZE//4, SIZE - 40),
           (SIZE//2 + 100, SIZE//2 - 40), (SIZE//2 + 40, SIZE//2 - 40)]
    d.polygon(pts, fill=(255, 230, 80), outline=(180, 130, 0), width=6)
    return img


def question():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([60, 60, SIZE-60, SIZE-60], fill=(100, 140, 220), outline=(40, 70, 140), width=8)
    # crude question mark
    d.arc([180, 130, SIZE - 180, 330], 180, 360, fill=(255, 255, 255), width=30)
    d.line([(SIZE//2, 290), (SIZE//2, 380)], fill=(255, 255, 255), width=30)
    d.ellipse([SIZE//2 - 22, 410, SIZE//2 + 22, 450], fill=(255, 255, 255))
    return img


def diamond():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = SIZE // 2, SIZE // 2
    pts = [(cx, 40), (SIZE - 40, cy), (cx, SIZE - 40), (40, cy)]
    d.polygon(pts, fill=(140, 230, 230), outline=(40, 100, 130), width=8)
    # facet lines
    d.line([(cx, 40), (cx, SIZE-40)], fill=(40, 100, 130), width=4)
    d.line([(40, cy), (SIZE-40, cy)], fill=(40, 100, 130), width=4)
    return img


SAMPLES = [
    ("smiley", smiley),
    ("heart", heart),
    ("star", star),
    ("cloud", cloud),
    ("leaf", leaf),
    ("lightning", lightning),
    ("question", question),
    ("diamond", diamond),
]


def main():
    for name, fn in SAMPLES:
        img = fn()
        path = OUT / f"{name}.png"
        img.save(path, "PNG", optimize=True)
        print(f"  generated: {path.name} ({path.stat().st_size} bytes)")
    print(f"\nDone. {len(SAMPLES)} CC0 starter images in {OUT}")


if __name__ == "__main__":
    main()
