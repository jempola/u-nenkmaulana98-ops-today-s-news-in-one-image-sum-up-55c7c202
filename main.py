#!/usr/bin/env python3
"""Today's News in One Image: Monday 7 December 2026.

Builds a newspaper-style front page (1024x1024 PNG, < 1 MiB) summing up
the world news of Monday 7 December 2026, written to /output/entry.png
(or ./entry.png when /output is not writable).

Stories were researched from live reporting on 7 December 2026:
  * Israel / Eisenkot government formation -- Al Jazeera, SAGIRE, i24NEWS
  * The Gambia presidential election -- Dakaractu, SeneNews
  * Strait of Hormuz / US F-16 -- Wall Street Journal, Fox News
  * US government funding deadline -- Reuters
  * Senator Schumer retirement -- Fox News
  * Russian strikes on Zaporizhzhia -- Ukrainian authorities via wires
  * Fujian tunnel fire -- South China Morning Post
  * Warren Buffett burial (labelled background) -- press reports

Pure PIL rendering, no network at runtime. Fonts are found by searching
the system font directories; a bitmap fallback is used if none are found.
"""

import glob
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (248, 243, 230)
INK = (20, 20, 20)
GREY = (90, 86, 76)
RED = (163, 22, 33)
BLUE = (31, 78, 121)
SKY = (183, 214, 232)
SEA = (46, 110, 158)
GOLD = (198, 148, 42)
RULE = (60, 58, 50)


# ---------------------------------------------------------------- fonts
def _find_font(names):
    """Search common font dirs for the first matching family file."""
    roots = [
        "/usr/share/fonts",
        "/usr/local/share/fonts",
        os.path.expanduser("~/.fonts"),
        "/opt/fonts",
    ]
    for root in roots:
        for name in names:
            hits = sorted(glob.glob(os.path.join(root, "**", name), recursive=True))
            if hits:
                return hits[0]
    return None


_SERIF_BOLD = _find_font(["DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf",
                          "NotoSerif-Bold.ttf", "FreeSerifBold.ttf"])
_SERIF = _find_font(["DejaVuSerif.ttf", "LiberationSerif-Regular.ttf",
                     "NotoSerif-Regular.ttf", "FreeSerif.ttf"])
_SANS_BOLD = _find_font(["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf",
                         "NotoSans-Bold.ttf", "FreeSansBold.ttf"])
_SANS = _find_font(["DejaVuSans.ttf", "LiberationSans-Regular.ttf",
                    "NotoSans-Regular.ttf", "FreeSans.ttf"])


def font(path, size):
    if path:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            pass
    return ImageFont.load_default()


def serif_b(size):
    return font(_SERIF_BOLD, size)


def serif(size):
    return font(_SERIF, size)


def sans_b(size):
    return font(_SANS_BOLD, size)


def sans(size):
    return font(_SANS, size)


# ---------------------------------------------------------------- helpers
def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, xy, text, fnt, max_w, leading, fill=INK):
    """Draw a wrapped paragraph; return y just below the last line."""
    x, y = xy
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def rule(draw, x0, y, x1, width=2, fill=RULE):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def kicker(draw, x, y, text, fill=RED):
    draw.text((x, y), text, font=sans_b(15), fill=fill)
    return y + 22


def source_line(draw, x, y, text):
    draw.text((x, y), text, font=sans(12), fill=GREY)
    return y + 16


# ---------------------------------------------------------------- scenes
def draw_knesset(d, box):
    """Parliament building with dome and Israeli flag."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=SKY)
    d.rectangle([x0, y1 - 26, x1, y1], fill=(112, 128, 96))  # lawn
    # flag pole + flag
    d.line([(x0 + 26, y0 + 14), (x0 + 26, y0 + 78)], fill=INK, width=3)
    d.rectangle([x0 + 26, y0 + 14, x0 + 78, y0 + 46], fill=(255, 255, 255),
                outline=BLUE, width=2)
    d.line([(x0 + 28, y0 + 21), (x0 + 76, y0 + 21)], fill=BLUE, width=3)
    d.line([(x0 + 28, y0 + 39), (x0 + 76, y0 + 39)], fill=BLUE, width=3)
    cx, cy = x0 + 52, y0 + 30
    d.polygon([(cx, cy - 7), (cx + 6, cy + 5), (cx - 6, cy + 5)], outline=BLUE)
    d.polygon([(cx, cy + 7), (cx + 6, cy - 5), (cx - 6, cy - 5)], outline=BLUE)
    # building
    bx0, bx1 = x0 + 96, x1 - 18
    by1 = y1 - 26
    d.rectangle([bx0, y0 + 92, bx1, by1], fill=(232, 222, 196),
                outline=(120, 110, 88))
    # dome
    d.pieslice([bx0 + 52, y0 + 26, bx1 - 52, y0 + 108], 180, 360,
               fill=(176, 152, 96), outline=(120, 110, 88))
    d.rectangle([bx0 + 96, y0 + 18, bx1 - 96, y0 + 34], fill=(176, 152, 96))
    # columns
    for i in range(5):
        cx0 = bx0 + 18 + i * 34
        d.rectangle([cx0, y0 + 112, cx0 + 14, by1 - 8], fill=(250, 244, 224),
                    outline=(120, 110, 88))
    d.rectangle([bx0, y0 + 92, bx1, y0 + 104], fill=(200, 186, 150))
    d.rectangle([bx0 + 40, by1 - 34, bx0 + 92, by1 - 8], fill=(120, 60, 50))


def draw_marbles(d, box):
    """Gambian marble ballot: metal drum and coloured marbles."""
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    d.rectangle(box, fill=(238, 226, 200))
    # drum
    dx0, dx1 = x0 + 16, x0 + 96
    top = y0 + bh - 36
    d.ellipse([dx0, top, dx1, top + 14], fill=(140, 140, 145),
              outline=(70, 70, 75))
    d.rectangle([dx0, top + 7, dx1, y1 - 6], fill=(168, 170, 175),
                outline=(70, 70, 75))
    d.ellipse([dx0, y1 - 13, dx1, y1 - 3], fill=(120, 120, 125),
              outline=(70, 70, 75))
    d.rectangle([dx0 + 34, top - 5, dx0 + 46, top + 7], fill=(90, 90, 95))
    if bh >= 80:
        # falling marble (only room for it in a tall box)
        d.ellipse([dx0 + 28, top - 30, dx0 + 52, top - 6], fill=RED,
                  outline=(120, 10, 20))
        d.ellipse([dx0 + 33, top - 26, dx0 + 41, top - 18],
                  fill=(255, 180, 180))
    else:
        d.ellipse([dx0 + 28, top - 14, dx0 + 52, top + 10], fill=RED,
                  outline=(120, 10, 20))
    # marbles on the table in one row
    cols = [BLUE, GOLD, (34, 139, 80), (150, 60, 140), (220, 110, 30),
            (40, 40, 48)]
    for i, c in enumerate(cols):
        mx = x0 + 116 + i * 46
        my = y0 + bh - 38
        d.ellipse([mx, my, mx + 30, my + 30], fill=c, outline=(40, 40, 40))
        d.ellipse([mx + 7, my + 6, mx + 14, my + 13], fill=(255, 255, 255))
    d.text((x1 - 168, y0 + 4), "1 VOTER = 1 MARBLE",
           font=sans_b(12), fill=INK)


def draw_hormuz(d, box):
    """Jet over the Strait of Hormuz at dusk."""
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    d.rectangle(box, fill=(250, 190, 110))  # dusk sky
    d.ellipse([x1 - 52, y0 + 6, x1 - 14, y0 + 44], fill=(255, 220, 120))
    # sea
    sea = y0 + int(bh * 0.58)
    d.rectangle([x0, sea, x1, y1], fill=SEA)
    for wy in (sea + 8, sea + 22):
        for wx in range(x0 + 6, x1 - 26, 40):
            d.arc([wx, wy, wx + 30, wy + 12], 180, 360, fill=(200, 225, 240),
                  width=3)
    # jet silhouette
    jx, jy = x0 + 24, y0 + 14
    d.polygon([(jx, jy), (jx + 88, jy + 8), (jx + 106, jy + 14),
               (jx + 88, jy + 20), (jx, jy + 24), (jx + 12, jy + 12)],
              fill=(40, 40, 48))
    d.polygon([(jx + 36, jy), (jx + 52, jy + 10), (jx + 36, jy + 10)],
              fill=(40, 40, 48))
    d.polygon([(jx + 40, jy + 22), (jx + 56, jy + 12), (jx + 40, jy + 12)],
              fill=(40, 40, 48))
    # tanker on the horizon
    d.rectangle([x1 - 110, sea - 12, x1 - 24, sea], fill=(60, 60, 66))
    d.rectangle([x1 - 88, sea - 22, x1 - 70, sea - 12], fill=(60, 60, 66))


def draw_capitol(d, box):
    """US Capitol dome, scaled to the box."""
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    d.rectangle(box, fill=(214, 226, 238))
    cx = (x0 + x1) // 2
    base = y1 - 6
    dome_h = max(int(bh * 0.52), 18)
    dome_w = min(int(bw * 0.16), 44)
    d.rectangle([x0 + 30, base - 12, x1 - 30, base], fill=(232, 222, 196),
                outline=(120, 110, 88))
    plat = base - 12
    d.rectangle([x0 + 48, plat - 12, x1 - 48, plat],
                fill=(240, 232, 210), outline=(120, 110, 88))
    d.pieslice([cx - dome_w, y0 + 4, cx + dome_w, y0 + 4 + dome_h], 180, 360,
               fill=(250, 244, 224), outline=(120, 110, 88))
    d.rectangle([cx - 4, y0, cx + 4, y0 + 8], fill=(176, 152, 96))
    d.ellipse([cx - 3, y0 - 2, cx + 3, y0 + 4], fill=GOLD)
    col_top = y0 + 4 + dome_h - 2
    for i in range(6):
        px = x0 + 60 + i * 56
        if px + 12 > x1 - 56:
            break
        d.rectangle([px, col_top, px + 12, plat], fill=(250, 244, 224),
                    outline=(120, 110, 88))


def draw_senate(d, box):
    """Senate chamber: rows of desks and a podium, scaled to the box."""
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    d.rectangle(box, fill=(226, 214, 190))
    rows = 2 if bh >= 80 else 1
    for r in range(rows):
        ry = y0 + 8 + r * 26
        for c in range(8):
            rx = x0 + 12 + c * 54
            if rx + 40 > x1 - 12:
                break
            d.rectangle([rx, ry + 8, rx + 40, ry + 22], fill=(150, 110, 70),
                        outline=(90, 60, 30))
            d.ellipse([rx + 11, ry - 2, rx + 29, ry + 10], fill=(60, 50, 44))
    # podium with microphone
    px0, px1 = x0 + bw // 2 - 70, x0 + bw // 2 + 70
    d.rectangle([px0, y1 - 22, px1, y1 - 6], fill=(120, 80, 50),
                outline=(70, 45, 25))
    mx = (px0 + px1) // 2
    d.line([(mx, y1 - 22), (mx, y1 - 36)], fill=INK, width=3)
    d.ellipse([mx - 6, y1 - 42, mx + 6, y1 - 32], fill=INK)


def draw_blast(d, box):
    """Starburst for a strike story."""
    x0, y0, x1, y1 = box
    import math
    d.rectangle(box, fill=(40, 40, 48))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    r_out = min((x1 - x0), (y1 - y0)) // 2 - 4
    r_in = max(r_out // 2, 6)
    pts = []
    for i in range(16):
        ang = i * math.pi / 8
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts, fill=(255, 176, 32), outline=(255, 120, 20))
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(255, 240, 200))


def draw_tunnel(d, box):
    """Tunnel mouth with fire glow."""
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    d.rectangle(box, fill=(90, 96, 104))
    cx = (x0 + x1) // 2
    r = min(bw // 2 - 6, bh - 8)
    d.pieslice([cx - r, y0 + 4, cx + r, y0 + 4 + 2 * r], 180, 360,
               fill=(30, 30, 34))
    d.rectangle([cx - r, y0 + 4 + r, cx + r, y1 - 6], fill=(30, 30, 34))
    fr = max(r // 2, 6)
    d.ellipse([cx - fr, y1 - 6 - 2 * fr, cx + fr, y1 - 6], fill=(255, 140, 20))
    d.ellipse([cx - fr // 2, y1 - 6 - fr, cx + fr // 2, y1 - 6],
              fill=(255, 220, 80))


def draw_portrait(d, box):
    """Simple portrait silhouette for the Buffett background brief."""
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    d.rectangle(box, fill=(214, 206, 188))
    cx = (x0 + x1) // 2
    hr = min(bw // 4, bh // 3)
    d.ellipse([cx - hr, y0 + 4, cx + hr, y0 + 4 + 2 * hr], fill=(120, 110, 96))
    d.pieslice([cx - 2 * hr, y0 + 2 * hr, cx + 2 * hr, y1 + 2 * hr], 180, 360,
               fill=(60, 60, 66))


# ---------------------------------------------------------------- page
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 28  # margin
    CW = W - 2 * M

    # ---- masthead
    y = 12
    d.text((M, y), "THE WORLD IN ONE PAGE", font=serif_b(54), fill=INK)
    y = 78
    rule(d, M, y, W - M, 3)
    rule(d, M, y + 6, W - M, 1)
    d.text((M, y + 12), "MONDAY 7 DECEMBER 2026",
           font=sans_b(20), fill=RED)
    d.text((W - M - 330, y + 12), "ONE PAGE  •  THE WHOLE WORLD",
           font=sans_b(16), fill=INK)
    y = y + 38
    rule(d, M, y, W - M, 2)

    # ---- lead story
    y += 8
    lead_top = y
    lead_h = 246
    d.rectangle([M, lead_top, W - M, lead_top + lead_h], outline=RULE, width=2)
    lx = M + 16
    ly = lead_top + 12
    ly = kicker(d, lx, ly, "LEAD STORY  •  ISRAEL")
    d.text((lx, ly), "Eisenkot to declare a new", font=serif_b(40), fill=INK)
    ly += 44
    d.text((lx, ly), "Israeli government today", font=serif_b(40), fill=INK)
    ly += 48
    ly = para(d, (lx, ly),
              "Gadi Eisenkot's mandate to form a government expires at "
              "midnight. His Yashar party says he will tell President "
              "Herzog today that he has formed Israel's 38th government. "
              "Netanyahu's last-minute unity offer was rejected.",
              serif(17), 560, 22)
    source_line(d, lx, lead_top + lead_h - 26,
                "Sources: Al Jazeera; SAGIRE; i24NEWS  •  7 Dec 2026")
    draw_knesset(d, (M + 600, lead_top + 12, W - M - 12, lead_top + lead_h - 12))

    # ---- row 2: Gambia + Hormuz
    y = lead_top + lead_h + 8
    row2_h = 224
    col_w = (CW - 14) // 2
    for i, (kick, head, body, src, scene) in enumerate([
        ("THE GAMBIA  •  ELECTION",
         "Barrow leads as Gambia votes with marbles",
         "Partial results put Barrow on 49.8% after 34 of 53 "
         "constituencies, ahead of Darboe on 27.9%.",
         "Sources: Dakaractu; SeneNews  •  7 Dec 2026",
         draw_marbles),
        ("STRAIT OF HORMUZ  •  TENSIONS",
         "F-16 down near Hormuz; pilot rescued",
         "A US F-16 went down on Friday over the Strait and its pilot "
         "was rescued in good condition.",
         "Sources: Wall Street Journal; Fox News  •  6-7 Dec 2026",
         draw_hormuz),
    ]):
        x0 = M + i * (col_w + 14)
        d.rectangle([x0, y, x0 + col_w, y + row2_h], outline=RULE, width=2)
        tx = x0 + 12
        ty = y + 10
        ty = kicker(d, tx, ty, kick)
        scene(d, (x0 + 12, ty + 2, x0 + col_w - 12, ty + 58))
        ty += 64
        for ln in wrap(d, head, serif_b(24), col_w - 24):
            d.text((tx, ty), ln, font=serif_b(24), fill=INK)
            ty += 30
        ty += 2
        para(d, (tx, ty), body, serif(15), col_w - 24, 20)
        source_line(d, tx, y + row2_h - 24, src)

    # ---- row 3: US shutdown + Schumer
    y += row2_h + 8
    row3_h = 224
    for i, (kick, head, body, src, scene) in enumerate([
        ("WASHINGTON  •  COUNTDOWN",
         "Shutdown clock ticks: funding ends Friday",
         "Congress is working on a deal with federal funding due to "
         "run out on Friday 11 December.",
         "Source: Reuters  •  6 Dec 2026",
         draw_capitol),
        ("WASHINGTON  •  SENATE",
         "Schumer to retire in 2028; AOC backed as successor",
         "Schumer announced he will retire in 2028; Van Hollen hopes "
         "Ocasio-Cortez runs for the seat.",
         "Source: Fox News  •  6 Dec 2026",
         draw_senate),
    ]):
        x0 = M + i * (col_w + 14)
        d.rectangle([x0, y, x0 + col_w, y + row3_h], outline=RULE, width=2)
        tx = x0 + 12
        ty = y + 10
        ty = kicker(d, tx, ty, kick)
        scene(d, (x0 + 12, ty + 2, x0 + col_w - 12, ty + 58))
        ty += 64
        for ln in wrap(d, head, serif_b(24), col_w - 24):
            d.text((tx, ty), ln, font=serif_b(24), fill=INK)
            ty += 30
        ty += 2
        para(d, (tx, ty), body, serif(15), col_w - 24, 20)
        source_line(d, tx, y + row3_h - 24, src)

    # ---- bottom strip: three briefs
    y += row3_h + 8
    strip_h = 132
    bw = (CW - 28) // 3
    briefs = [
        ("UKRAINE", "Strikes wound 24 in\nZaporizhzhia",
         "Russian strikes hit Zaporizhzhia on 6 Dec, wounding at least "
         "24 people.",
         "Ukrainian authorities  •  6 Dec 2026", draw_blast),
        ("CHINA", "Tunnel truck fire\nkills 22 in Fujian",
         "A truck fire in the Jikeng tunnel killed 22 people, "
         "state media reported.",
         "South China Morning Post  •  6 Dec 2026", draw_tunnel),
        ("BACKGROUND", "Buffett, 96, buried\nin Omaha",
         "Buffett, who died on 1 Dec, was buried in Omaha after six "
         "decades leading Berkshire.",
         "Press reports  •  1-6 Dec 2026", draw_portrait),
    ]
    for i, (kick, head, body, src, scene) in enumerate(briefs):
        x0 = M + i * (bw + 14)
        d.rectangle([x0, y, x0 + bw, y + strip_h], outline=RULE, width=2)
        tx = x0 + 10
        ty = y + 8
        ty = kicker(d, tx, ty, kick)
        for ln in head.split("\n"):
            d.text((tx, ty), ln, font=serif_b(19), fill=INK)
            ty += 24
        ty += 2
        para(d, (tx, ty), body, serif(13), bw - 20, 17)
        d.text((tx, y + strip_h - 18), src, font=sans(11), fill=GREY)
        scene(d, (x0 + bw - 82, y + 6, x0 + bw - 10, y + 50))

    # ---- footer
    y += strip_h + 8
    rule(d, M, y, W - M, 2)
    d.text((M, y + 8),
           "All stories as reported on Monday 7 December 2026. Older items are labelled BACKGROUND.",
           font=sans(13), fill=GREY)
    return img


def main():
    out_dir = "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
        out = os.path.join(out_dir, "entry.png")
    except OSError:
        out = os.path.join(os.getcwd(), "entry.png")
    img = build()
    img.save(out, "PNG", optimize=True)
    size = os.path.getsize(out)
    print(f"wrote {out}: {img.size[0]}x{img.size[1]}, {size} bytes")
    assert img.size[0] <= 1024 and img.size[1] <= 1024, "too large"
    assert size <= 1048576, "over 1 MiB"
    print("OK: valid PNG within the 1024x1024 and 1 MiB limits")


if __name__ == "__main__":
    main()
