#!/usr/bin/env python3
"""Draw "The World on Saturday — 5 December 2026" (make.fun news-image-20261205).

One 1024x1024 poster summing up the world news of Saturday 5 December 2026:
six story cards across regions and fields, plus an "Also today" strip.
Everything is drawn from scratch with PIL shapes and text — no photos,
no downloaded artwork. Run once to write entry.png beside this file:

    python3 draw_entry.py
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (247, 243, 233)      # warm cream
INK = (26, 26, 26)
FAINT = (110, 104, 92)
CARD_BG = (255, 253, 247)
RED = (178, 34, 34)
BLUE = (31, 78, 140)
TEAL = (0, 110, 110)
ORANGE = (205, 110, 20)
GREEN = (46, 112, 54)
PURPLE = (96, 60, 140)

FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]
FONT_DIRS_REG = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]


def font(size, bold=True):
    for path in (FONT_DIRS if bold else FONT_DIRS_REG):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def wrap(draw, text, fnt, max_width):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- icons
def icon_building_hit(d, x, y, s, color):
    """A building block with an explosion star at its corner."""
    d.rectangle([x, y + s * 0.25, x + s * 0.62, y + s], fill=color)
    for r in range(3):
        for c in range(3):
            wx = x + s * (0.08 + c * 0.18)
            wy = y + s * (0.36 + r * 0.2)
            d.rectangle([wx, wy, wx + s * 0.1, wy + s * 0.11], fill=PAPER)
    cx, cy = x + s * 0.78, y + s * 0.22
    for dx, dy in [(0, -1), (1, 0), (0, 1), (-1, 0), (0.7, -0.7), (-0.7, 0.7), (0.7, 0.7), (-0.7, -0.7)]:
        d.line([cx, cy, cx + dx * s * 0.22, cy + dy * s * 0.22], fill=RED, width=max(3, int(s * 0.05)))
    d.ellipse([cx - s * 0.09, cy - s * 0.09, cx + s * 0.09, cy + s * 0.09], fill=RED)


def icon_atom(d, x, y, s, color):
    """Atom: nucleus with three elliptical orbits."""
    cx, cy = x + s / 2, y + s / 2
    d.ellipse([x + s * 0.05, cy - s * 0.18, x + s * 0.95, cy + s * 0.18], outline=color, width=max(3, int(s * 0.04)))
    d.line([x + s * 0.18, y + s * 0.12, x + s * 0.82, y + s * 0.88], fill=color, width=max(3, int(s * 0.04)))
    d.line([x + s * 0.82, y + s * 0.12, x + s * 0.18, y + s * 0.88], fill=color, width=max(3, int(s * 0.04)))
    d.ellipse([cx - s * 0.11, cy - s * 0.11, cx + s * 0.11, cy + s * 0.11], fill=RED)


def icon_jet_waves(d, x, y, s, color):
    """A jet silhouette above sea waves."""
    d.polygon([(x + s * 0.1, y + s * 0.42), (x + s * 0.62, y + s * 0.3), (x + s * 0.95, y + s * 0.34),
               (x + s * 0.66, y + s * 0.44), (x + s * 0.5, y + s * 0.62), (x + s * 0.4, y + s * 0.48),
               (x + s * 0.16, y + s * 0.5)], fill=color)
    for r, wy in enumerate((0.74, 0.88)):
        pts = []
        for i in range(9):
            px = x + s * (0.05 + i * 0.11)
            py = y + s * wy + (s * 0.04 if i % 2 else -s * 0.04)
            pts.append((px, py))
        d.line(pts, fill=BLUE, width=max(3, int(s * 0.045)))


def icon_tunnel_fire(d, x, y, s, color):
    """A tunnel arch with a flame inside."""
    d.pieslice([x + s * 0.08, y + s * 0.12, x + s * 0.92, y + s * 0.96], 180, 360, fill=color)
    d.rectangle([x + s * 0.08, y + s * 0.54, x + s * 0.92, y + s * 0.96], fill=color)
    d.pieslice([x + s * 0.26, y + s * 0.3, x + s * 0.74, y + s * 0.96], 180, 360, fill=PAPER)
    d.rectangle([x + s * 0.26, y + s * 0.63, x + s * 0.74, y + s * 0.96], fill=PAPER)
    fx, fy = x + s * 0.5, y + s * 0.92
    d.polygon([(fx, fy - s * 0.42), (fx + s * 0.13, fy - s * 0.14), (fx + s * 0.08, fy),
               (fx - s * 0.08, fy), (fx - s * 0.13, fy - s * 0.14)], fill=RED)
    d.polygon([(fx, fy - s * 0.24), (fx + s * 0.06, fy - s * 0.08), (fx - s * 0.06, fy - s * 0.08)], fill=ORANGE)


def icon_houses_smoke(d, x, y, s, color):
    """Two rooftops with smoke curls rising."""
    for hx in (0.06, 0.52):
        d.polygon([(x + s * hx, y + s * 0.62), (x + s * (hx + 0.2), y + s * 0.44), (x + s * (hx + 0.4), y + s * 0.62)], fill=color)
        d.rectangle([x + s * (hx + 0.05), y + s * 0.62, x + s * (hx + 0.35), y + s * 0.94], fill=color)
    for sx in (0.24, 0.68):
        d.arc([x + s * (sx - 0.09), y + s * 0.08, x + s * (sx + 0.09), y + s * 0.3], 300, 160, fill=FAINT, width=max(3, int(s * 0.04)))
        d.arc([x + s * (sx - 0.07), y + s * 0.22, x + s * (sx + 0.07), y + s * 0.4], 200, 40, fill=FAINT, width=max(3, int(s * 0.04)))


def icon_chart_down(d, x, y, s, color):
    """A falling market chart with a red arrow."""
    d.line([x + s * 0.08, y + s * 0.1, x + s * 0.08, y + s * 0.9, x + s * 0.95, y + s * 0.9], fill=INK, width=max(3, int(s * 0.04)))
    pts = [(x + s * 0.14, y + s * 0.3), (x + s * 0.38, y + s * 0.42), (x + s * 0.56, y + s * 0.36),
           (x + s * 0.74, y + s * 0.58), (x + s * 0.9, y + s * 0.78)]
    d.line(pts, fill=RED, width=max(4, int(s * 0.055)))
    d.polygon([(x + s * 0.9, y + s * 0.78), (x + s * 0.78, y + s * 0.74), (x + s * 0.86, y + s * 0.64)], fill=RED)


# ---------------------------------------------------------------- stories
STORIES = [
    ("EUROPE", RED, icon_building_hit,
     "KYIV MALL HIT: 4 KILLED",
     "Russian missile and drone assault; 12 wounded at the Oasis centre"),
    ("EUROPE", PURPLE, icon_atom,
     "BLAST AT RUSSIAN NUCLEAR LAB",
     "5 dead at the Sarov weapons centre; officials say no radiation leak"),
    ("MIDDLE EAST", TEAL, icon_jet_waves,
     "F-16 DOWN; DRONE BOAT SAVES PILOT",
     "US jet lost near the Strait of Hormuz; pilot pulled from the sea off Oman"),
    ("ASIA", ORANGE, icon_tunnel_fire,
     "CHINA TUNNEL FIRE KILLS 26",
     "Truck blaze in a Fujian highway tunnel"),
    ("ASIA", GREEN, icon_houses_smoke,
     "PAPUA RIOTS: 64 DEAD",
     "Unrest in Indonesia's Papua region; more than 11,000 flee their homes"),
    ("ECONOMY", BLUE, icon_chart_down,
     "US JOBS SLIP, MARKETS TUMBLE",
     "Payrolls fall 6,000; Nasdaq drops 2.4% in an Nvidia-led sell-off"),
]

ALSO_TODAY = (
    "Miners seized at Pakistan's Reko Diq mine  ·  Trump names Mike Waltz press secretary  ·  "
    "Lagarde to chair the World Economic Forum  ·  Ireland qualify for the 2027 Women's World Cup"
)


def draw_card(d, x, y, w, h, region, color, icon, headline, subline):
    d.rounded_rectangle([x, y, x + w, y + h], radius=14, fill=CARD_BG, outline=INK, width=2)
    # region band
    d.rounded_rectangle([x, y, x + w, y + 34], radius=14, fill=color)
    d.rectangle([x, y + 20, x + w, y + 34], fill=color)
    d.text((x + 16, y + 6), region, font=font(19), fill=(255, 255, 255))
    # icon top-right
    icon(d, x + w - 108, y + 46, 88, color)
    # headline
    hy = y + 48
    for line in wrap(d, headline, font(30), w - 128):
        d.text((x + 16, hy), line, font=font(30), fill=INK)
        hy += 36
    # subline
    sy = hy + 6
    for line in wrap(d, subline, font(20, bold=False), w - 32):
        d.text((x + 16, sy), line, font=font(20, bold=False), fill=FAINT)
        sy += 26


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # masthead
    d.text((40, 30), "THE WORLD ON SATURDAY", font=font(24), fill=FAINT)
    d.text((38, 58), "5 DECEMBER 2026", font=font(72), fill=INK)
    d.line([40, 150, W - 40, 150], fill=INK, width=4)
    d.line([40, 158, W - 40, 158], fill=INK, width=1)

    # story grid: 2 columns x 3 rows
    margin, gap = 40, 16
    cw = (W - 2 * margin - gap) // 2
    ch = 230
    top = 172
    for i, story in enumerate(STORIES):
        cx = margin + (i % 2) * (cw + gap)
        cy = top + (i // 2) * (ch + gap)
        draw_card(d, cx, cy, cw, ch, *story)

    # also-today strip
    fy = top + 3 * ch + 2 * gap + 12
    d.line([40, fy, W - 40, fy], fill=INK, width=2)
    d.text((40, fy + 10), "ALSO TODAY", font=font(20), fill=RED)
    ty = fy + 40
    for line in wrap(d, ALSO_TODAY, font(19, bold=False), W - 80):
        d.text((40, ty), line, font=font(19, bold=False), fill=INK)
        ty += 25

    out = Path(__file__).with_name("entry.png")
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out} ({out.stat().st_size} bytes, {img.width}x{img.height})")


if __name__ == "__main__":
    main()
