#!/usr/bin/env python3
"""Generate the PRIME LEAGUE geometric monogram, wordmark, and social image.

The mark is a chamfered P (Prime) with a detached brass diamond — a prime-mark
set just off the bowl. Drawn for dark grounds. Favicon and apple-touch tiles
carry their own obsidian plate so the ivory mark stays visible on light UI.
"""

from __future__ import annotations

import math
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
IVORY = (244, 239, 230, 255)
BRASS = (224, 178, 106, 255)
OBSIDIAN = (16, 14, 12, 255)
MUTED = (168, 158, 146, 255)

INTER_SB = "/usr/share/fonts/truetype/macos/Inter-SemiBold.ttf"
INTER_MD = "/usr/share/fonts/truetype/macos/Inter-Medium.ttf"


def text_path(font_path: str, text: str, size: float, tracking: float, x: float, baseline: float) -> tuple[str, float]:
    font = TTFont(font_path)
    glyphset = font.getGlyphSet()
    cmap = font.getBestCmap()
    upem = font["head"].unitsPerEm
    scale = size / upem
    commands: list[str] = []
    cursor = x
    for ch in text:
        name = cmap[ord(ch)]
        if isinstance(name, int):
            name = font.getGlyphName(name)
        glyph = glyphset[name]
        spen = SVGPathPen(glyphset)
        glyph.draw(TransformPen(spen, (scale, 0, 0, -scale, cursor, baseline)))
        command = spen.getCommands()
        if command:
            commands.append(command)
        cursor += glyph.width * scale + tracking
    font.close()
    return " ".join(commands), cursor


def mark_paths() -> tuple[str, str]:
    """Return (ivory even-odd P, brass diamond) in a 64-unit box."""
    ivory = (
        "M9 7H22V57H9Z "
        "M20 7H39L53 16V30L39 41H20Z "
        "M31 16H37.5L44 21.2V27.2L37.5 33H31Z"
    )
    brass = "M55.2 3.2L61 9L55.2 14.8L49.4 9Z"
    return ivory, brass


def write_svgs() -> None:
    ivory, brass = mark_paths()
    mark = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" fill="none" role="img" aria-label="PRIME LEAGUE">
  <path fill="#F4EFE6" fill-rule="evenodd" d="{ivory}"/>
  <path fill="#E0B26A" d="{brass}"/>
</svg>
'''
    (ROOT / "logo-mark.svg").write_text(mark, encoding="utf-8")

    word, end = text_path(INTER_SB, "PRIME LEAGUE", 22, 1.35, 78, 34)
    llc, _ = text_path(INTER_MD, "LLC", 9, 1.7, 80, 52)
    logo = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {math.ceil(end + 8)} 64" fill="none" role="img" aria-label="PRIME LEAGUE LLC">
  <path fill="#F4EFE6" fill-rule="evenodd" d="{ivory}"/>
  <path fill="#E0B26A" d="{brass}"/>
  <path fill="#F4EFE6" d="{word}"/>
  <path fill="#E0B26A" d="{llc}"/>
</svg>
'''
    (ROOT / "logo.svg").write_text(logo, encoding="utf-8")

    favicon = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="PRIME LEAGUE">
  <rect width="64" height="64" rx="14" fill="#100E0C"/>
  <g transform="translate(6 6) scale(0.82)">
    <path fill="#F4EFE6" fill-rule="evenodd" d="{ivory}"/>
    <path fill="#E0B26A" d="{brass}"/>
  </g>
</svg>
'''
    (ROOT / "favicon.svg").write_text(favicon, encoding="utf-8")


def raster_mark(size: int, plate: bool) -> Image.Image:
    """Rasterize the mark by supersampling the SVG-equivalent polygons."""
    scale = 8
    canvas = size * scale
    img = Image.new("RGBA", (canvas, canvas), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    if plate:
        radius = int(canvas * 0.22)
        draw.rounded_rectangle((0, 0, canvas - 1, canvas - 1), radius=radius, fill=OBSIDIAN)
        ox, oy, s = canvas * 0.09, canvas * 0.09, (canvas * 0.82) / 64
    else:
        ox, oy, s = 0, 0, canvas / 64

    def xy(points):
        return [(ox + x * s, oy + y * s) for x, y in points]

    mask = Image.new("L", (canvas, canvas), 0)
    md = ImageDraw.Draw(mask)
    md.polygon(xy([(9, 7), (22, 7), (22, 57), (9, 57)]), fill=255)
    md.polygon(xy([(20, 7), (39, 7), (53, 16), (53, 30), (39, 41), (20, 41)]), fill=255)
    md.polygon(xy([(31, 16), (37.5, 16), (44, 21.2), (44, 27.2), (37.5, 33), (31, 33)]), fill=0)
    ivory_layer = Image.new("RGBA", (canvas, canvas), IVORY)
    img = Image.composite(ivory_layer, img, mask)
    draw = ImageDraw.Draw(img)
    draw.polygon(xy([(55.2, 3.2), (61, 9), (55.2, 14.8), (49.4, 9)]), fill=BRASS)
    return img.resize((size, size), Image.Resampling.LANCZOS)


def write_rasters() -> None:
    raster_mark(32, plate=True).save(ROOT / "favicon-32.png", optimize=True)
    raster_mark(180, plate=True).save(ROOT / "apple-touch-icon.png", optimize=True)
    ico = raster_mark(64, plate=True)
    ico.save(
        ROOT / "favicon.ico",
        sizes=[(16, 16), (32, 32), (48, 48)],
    )
    # A transparent mark for any future light-on-dark use at bitmap size.
    raster_mark(512, plate=False).save(ROOT / "assets" / "brand-mark-512.png", optimize=True)


def cover_crop(src: Path, box: tuple[int, int, int, int], dest_size: tuple[int, int]) -> Image.Image:
    im = Image.open(src).convert("RGBA")
    crop = im.crop(box)
    return crop.resize(dest_size, Image.Resampling.LANCZOS)


def write_og() -> None:
    w, h = 1200, 630
    img = Image.new("RGBA", (w, h), OBSIDIAN)
    draw = ImageDraw.Draw(img, "RGBA")
    # Atmospheric washes.
    wash = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wash)
    wd.ellipse((-200, -260, 620, 420), fill=(224, 178, 106, 42))
    wd.ellipse((680, -180, 1400, 380), fill=(126, 168, 176, 36))
    wash = wash.filter(ImageFilter.GaussianBlur(70))
    img = Image.alpha_composite(img, wash)

    art = cover_crop(
        ROOT / "assets/games/moonlamp-atelier/keyart.webp",
        (80, 180, 1120, 1680),
        (560, 630),
    )
    # Fade the artwork into the obsidian field.
    fade = Image.new("L", art.size, 0)
    fd = ImageDraw.Draw(fade)
    for i in range(220):
        fd.line([(i, 0), (i, art.size[1])], fill=int(255 * (i / 220) ** 1.15))
    for i in range(220, art.size[0]):
        fd.line([(i, 0), (i, art.size[1])], fill=255)
    img.paste(art, (640, 0), fade)

    mark = raster_mark(86, plate=False)
    img.paste(mark, (68, 148), mark)

    draw = ImageDraw.Draw(img)
    word = ImageFont.truetype(INTER_SB, 42)
    sub = ImageFont.truetype(INTER_MD, 18)
    body = ImageFont.truetype(INTER_MD, 26)
    small = ImageFont.truetype(INTER_MD, 16)
    draw.text((172, 158), "PRIME LEAGUE", font=word, fill=IVORY)
    # Tracked LLC under the word, brass.
    llc_font = ImageFont.truetype(INTER_MD, 15)
    draw.text((174, 214), "L L C", font=llc_font, fill=BRASS)

    draw.text((72, 318), "Independent games for", font=body, fill=IVORY)
    draw.text((72, 354), "mobile and PC.", font=body, fill=IVORY)
    draw.text((72, 430), "Arcadia, California", font=sub, fill=MUTED)
    draw.rectangle((72, 478, 132, 480), fill=BRASS)
    draw.text((72, 548), "primeleague.net", font=small, fill=(214, 206, 194, 255))

    # Six official icons as a quiet strip along the lower artwork edge.
    slugs = [
        "moonlamp-atelier",
        "tide-pawn",
        "funny-farm-heist",
        "squad-z",
        "calendula-sweets",
        "royalmade-megastar",
    ]
    x = 668
    for slug in slugs:
        icon = Image.open(ROOT / f"assets/games/{slug}/icon-512.webp").convert("RGBA")
        icon = icon.resize((68, 68), Image.Resampling.LANCZOS)
        tile = Image.new("RGBA", (68, 68), (0, 0, 0, 0))
        mask = Image.new("L", (68, 68), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, 67, 67), radius=14, fill=255)
        tile.paste(icon, (0, 0))
        img.paste(tile, (x, 524), mask)
        x += 82

    rgb = img.convert("RGB")
    rgb.save(ROOT / "og-image.png", "PNG", optimize=True)


def write_grain() -> None:
    import random

    rnd = random.Random(7)
    g = Image.new("L", (128, 128), 128)
    px = g.load()
    for y in range(128):
        for x in range(128):
            px[x, y] = rnd.randint(0, 255)
    g.save(ROOT / "assets" / "grain.png", optimize=True)


if __name__ == "__main__":
    (ROOT / "assets").mkdir(exist_ok=True)
    write_svgs()
    write_rasters()
    write_og()
    print("brand assets written")
