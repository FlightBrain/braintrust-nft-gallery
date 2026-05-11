#!/usr/bin/env python3
"""Pixelate Slack photos into 32x32 CryptoPunks-style avatars."""
from PIL import Image
import pathlib

PHOTOS_DIR = pathlib.Path("public/photos")
OUT_DIR = pathlib.Path("public/pixels")
OUT_DIR.mkdir(parents=True, exist_ok=True)

PIXEL_SIZE = 32  # downsample target
OUT_SIZE = 512   # final upscaled size
COLORS = 16      # palette size after quantization

SOURCES = [
    ("alec", "alec.png"),
    ("ava", "ava.jpg"),
    ("catherine", "catherine.jpg"),
    ("chris", "chris.jpg"),
    ("evan", "evan.jpg"),
    ("garrett", "garrett.png"),
    ("joe", "joe.png"),
    ("kensington", "kensington.jpg"),
    ("keslar", "keslar.jpg"),
    ("nick", "nick.png"),
    ("owen", "owen.png"),
    ("ryan", "ryan.png"),
    ("sacha", "sacha.png"),
    ("shaune", "shaune.jpg"),
]

def crop_square(img):
    """Crop image to center square."""
    w, h = img.size
    side = min(w, h)
    left = (w - side) // 2
    top = (h - side) // 2
    return img.crop((left, top, left + side, top + side))

def pixelate(input_path, output_path):
    img = Image.open(input_path).convert("RGB")
    img = crop_square(img)
    # Slight contrast boost before quantization helps preserve features
    small = img.resize((PIXEL_SIZE, PIXEL_SIZE), Image.LANCZOS)
    # Quantize palette
    quantized = small.quantize(colors=COLORS, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    # Upscale with NEAREST for crisp pixels
    big = quantized.resize((OUT_SIZE, OUT_SIZE), Image.NEAREST)
    big.save(output_path, "PNG", optimize=True)
    return output_path

# Generate procedural pixel for Duncan (no photo)
def generate_duncan():
    """8-bit silhouette placeholder for Duncan."""
    from PIL import ImageDraw
    img = Image.new("RGB", (PIXEL_SIZE, PIXEL_SIZE), (15, 19, 32))
    draw = ImageDraw.Draw(img)
    # Simple silhouette: head + shoulders in trait color
    purple = (157, 122, 255)
    purple_dim = (90, 70, 150)
    # Head (oval-ish)
    for x in range(11, 21):
        for y in range(7, 16):
            if (x - 15.5)**2 / 25 + (y - 11)**2 / 20 < 1:
                draw.point((x, y), fill=purple_dim)
    # Shoulders
    for x in range(7, 25):
        for y in range(20, 32):
            if abs(x - 16) < (8 + (y - 20) * 0.3):
                draw.point((x, y), fill=purple)
    # Question mark eye
    draw.point((14, 11), fill=(255, 255, 255))
    draw.point((17, 11), fill=(255, 255, 255))
    big = img.resize((OUT_SIZE, OUT_SIZE), Image.NEAREST)
    big.save(OUT_DIR / "duncan.png", "PNG", optimize=True)
    return OUT_DIR / "duncan.png"

def main():
    for slug, filename in SOURCES:
        src = PHOTOS_DIR / filename
        out = OUT_DIR / f"{slug}.png"
        pixelate(src, out)
        print(f"✓ {out}")
    duncan = generate_duncan()
    print(f"✓ {duncan} (procedural)")
    print(f"\nGenerated {len(SOURCES) + 1} pixel avatars in {OUT_DIR}")

if __name__ == "__main__":
    main()
