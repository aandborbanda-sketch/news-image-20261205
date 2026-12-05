#!/usr/bin/env python3
"""Draw the 5 December 2026 edition of "The World Today" as a 1024x1024
newspaper front page and save it as entry.png (8-bit palette PNG).

Layout: serif masthead, red date band, one lead story with a drawn scene
panel, and six smaller story cards in a 3x2 grid. The page is drawn in RGB
and quantised to a <=256-colour palette before saving.
"""

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

W = H = 1024
MARGIN = 28

PAPER = (246, 240, 219)      # cream
INK = (18, 18, 18)           # black ink
RED = (178, 32, 38)          # the one red accent
GREY = (92, 92, 88)
LIGHT_LINE = (120, 116, 104)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF = "DejaVuSerif.ttf"
SERIF_B = "DejaVuSerif-Bold.ttf"
SANS = "DejaVuSans.ttf"
SANS_B = "DejaVuSans-Bold.ttf"


def wrap(draw, text, fnt, max_width):
    """Word-wrap text so every line fits max_width pixels."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def centered(draw, text, y, fnt, fill):
    w = draw.textlength(text, font=fnt)
    draw.text(((W - w) / 2, y), text, font=fnt, fill=fill)


# --------------------------------------------------------------------------
# Illustrations (flat PIL shapes, drawn inside the given box)
# --------------------------------------------------------------------------

def illo_tunnel(d, x0, y0, x1, y1):
    # tunnel mouth: dark arch in a grey rock face
    d.rectangle([x0, y0, x1, y1], fill=(105, 100, 92))
    cx = (x0 + x1) // 2
    tw = (x1 - x0) * 0.62
    th = (y1 - y0) * 0.86
    d.pieslice([cx - tw / 2, y1 - th, cx + tw / 2, y1 + th], 180, 360,
               fill=(25, 22, 20))
    d.rectangle([cx - tw / 2, y1 - th / 2 - 1, cx + tw / 2, y1], fill=(25, 22, 20))
    # flames at the tunnel mouth
    base = y1 - 2
    for fx, fh, col in [(0.34, 0.52, (214, 84, 30)), (0.46, 0.72, (232, 116, 32)),
                        (0.55, 0.58, (240, 160, 40)), (0.63, 0.40, (214, 84, 30))]:
        px = x0 + (x1 - x0) * fx
        hh = (y1 - y0) * fh
        d.polygon([(px - 9, base), (px + 9, base), (px, base - hh)], fill=col)
    d.rectangle([x0, y1 - 3, x1, y1], fill=(60, 56, 50))


def illo_mine(d, x0, y0, x1, y1):
    # desert hills
    d.polygon([(x0, y1), (x0, y0 + (y1 - y0) * 0.55),
               (x0 + (x1 - x0) * 0.45, y0 + (y1 - y0) * 0.30),
               (x1, y0 + (y1 - y0) * 0.62), (x1, y1)], fill=(216, 178, 110))
    d.polygon([(x0, y1), (x0 + (x1 - x0) * 0.6, y0 + (y1 - y0) * 0.52),
               (x1, y0 + (y1 - y0) * 0.78), (x1, y1)], fill=(196, 152, 84))
    d.ellipse([x1 - 34, y0 + 4, x1 - 12, y0 + 26], fill=(244, 200, 84))
    # headframe
    cx = x0 + (x1 - x0) * 0.42
    top = y0 + (y1 - y0) * 0.16
    bot = y1 - 4
    d.line([cx - 26, bot, cx - 4, top], fill=INK, width=4)
    d.line([cx + 26, bot, cx + 4, top], fill=INK, width=4)
    d.line([cx - 20, bot - (bot - top) * 0.45, cx + 20, bot - (bot - top) * 0.45],
           fill=INK, width=3)
    d.line([cx - 13, bot - (bot - top) * 0.72, cx + 13, bot - (bot - top) * 0.72],
           fill=INK, width=3)
    d.ellipse([cx - 9, top - 4, cx + 9, top + 14], outline=INK, width=3)
    d.line([cx, top + 14, cx, bot - 16], fill=INK, width=2)
    # small shed
    d.rectangle([cx + 40, bot - 18, cx + 78, bot], fill=(120, 84, 52))
    d.polygon([(cx + 36, bot - 18), (cx + 82, bot - 18), (cx + 59, bot - 30)],
              fill=(88, 60, 38))


def illo_chart(d, x0, y0, x1, y1):
    ax = x0 + 16
    ay = y1 - 12
    d.line([ax, y0 + 6, ax, ay], fill=INK, width=3)
    d.line([ax, ay, x1 - 8, ay], fill=INK, width=3)
    heights = [0.78, 0.60, 0.44, 0.24]
    bw = (x1 - ax - 26) / 4
    for i, hf in enumerate(heights):
        bx = ax + 10 + i * bw
        bh = (ay - y0 - 14) * hf
        d.rectangle([bx, ay - bh, bx + bw - 10, ay], fill=(70, 96, 140))
    # red down arrow across the bars
    d.line([ax + 8, y0 + 14, x1 - 22, ay - 26], fill=RED, width=4)
    d.polygon([(x1 - 22, ay - 26), (x1 - 40, ay - 24), (x1 - 26, ay - 8)], fill=RED)


def illo_stocks(d, x0, y0, x1, y1):
    # circuit traces
    trace = (96, 128, 108)
    for yy in (0.22, 0.52, 0.82):
        y = y0 + (y1 - y0) * yy
        d.line([x0 + 6, y, x0 + (x1 - x0) * 0.45, y], fill=trace, width=2)
        d.line([x0 + (x1 - x0) * 0.45, y, x0 + (x1 - x0) * 0.45, y + 12],
               fill=trace, width=2)
        d.line([x0 + (x1 - x0) * 0.45, y + 12, x1 - 20, y + 12], fill=trace, width=2)
        d.ellipse([x1 - 24, y + 8, x1 - 16, y + 16], outline=trace, width=2)
        d.ellipse([x0 + 4, y - 3, x0 + 10, y + 3], fill=trace)
    # falling red stock line
    pts = [(x0 + 10, y0 + 12), (x0 + (x1 - x0) * 0.30, y0 + (y1 - y0) * 0.34),
           (x0 + (x1 - x0) * 0.52, y0 + (y1 - y0) * 0.30),
           (x0 + (x1 - x0) * 0.74, y0 + (y1 - y0) * 0.62),
           (x1 - 14, y1 - 10)]
    d.line(pts, fill=RED, width=4, joint="curve")
    ex, ey = x1 - 14, y1 - 10
    d.polygon([(ex, ey), (ex - 21, ey - 3), (ex - 5, ey - 19)], fill=RED)


def illo_return(d, x0, y0, x1, y1):
    # plane silhouette, top right
    px, py = x0 + (x1 - x0) * 0.60, y0 + (y1 - y0) * 0.14
    d.polygon([(px, py), (px + 74, py + 10), (px + 88, py + 20), (px + 60, py + 22),
               (px + 30, py + 34), (px + 22, py + 22), (px - 8, py + 24),
               (px - 16, py + 12)], fill=INK)
    d.polygon([(px + 2, py + 2), (px - 12, py - 10), (px - 2, py - 10),
               (px + 14, py + 2)], fill=INK)
    # flags
    for fx, col in [(0.10, (206, 48, 52)), (0.24, (240, 190, 60))]:
        gx = x0 + (x1 - x0) * fx
        gy = y0 + (y1 - y0) * 0.34
        d.line([gx, gy, gx, gy + 34], fill=INK, width=2)
        d.rectangle([gx, gy, gx + 20, gy + 12], fill=col)
    # crowd: heads and shoulders along the bottom
    import math
    base = y1 - 4
    n = 9
    for i in range(n):
        hx = x0 + 14 + i * ((x1 - x0 - 28) / (n - 1))
        hy = base - 22 - (6 if i % 2 else 0)
        d.ellipse([hx - 6, hy - 12, hx + 6, hy], fill=(52, 52, 56))
        d.pieslice([hx - 10, hy - 2, hx + 10, hy + 18], 180, 360, fill=(52, 52, 56))


def illo_waves(d, x0, y0, x1, y1):
    blue = (44, 92, 140)
    deep = (30, 66, 104)
    # wave rows
    for r, col in enumerate((blue, deep, blue)):
        wy = y0 + (y1 - y0) * (0.52 + 0.17 * r)
        step = 34
        x = x0 + 4
        while x + step <= x1 - 4:
            d.arc([x, wy - 8, x + step, wy + 10], 180, 360, fill=col, width=3)
            x += step
    # small boat silhouette, tilted, above the waves
    cx = x0 + (x1 - x0) * 0.46
    cy = y0 + (y1 - y0) * 0.40
    d.polygon([(cx - 44, cy), (cx + 40, cy - 6), (cx + 26, cy + 12),
               (cx - 30, cy + 14)], fill=INK)
    d.line([cx - 2, cy - 2, cx - 2, cy - 30], fill=INK, width=3)
    d.polygon([(cx - 2, cy - 30), (cx - 2, cy - 6), (cx + 18, cy - 8)], fill=RED)


ILLUSTRATIONS = [illo_tunnel, illo_mine, illo_chart, illo_stocks,
                 illo_return, illo_waves]


# --------------------------------------------------------------------------
# Lead scene panel: jet over a strait, parachute, drone boat
# --------------------------------------------------------------------------

def lead_scene(d, x0, y0, x1, y1):
    sea_y = y0 + (y1 - y0) * 0.66
    # sky bands
    d.rectangle([x0, y0, x1, sea_y], fill=(198, 214, 224))
    d.rectangle([x0, y0, x1, y0 + (sea_y - y0) * 0.45], fill=(214, 226, 233))
    # sun
    d.ellipse([x1 - 74, y0 + 16, x1 - 30, y0 + 60], fill=(246, 214, 110))
    # headlands of the strait
    d.polygon([(x0, sea_y), (x0, sea_y - 34), (x0 + (x1 - x0) * 0.30, sea_y - 8),
               (x0 + (x1 - x0) * 0.42, sea_y)], fill=(96, 104, 92))
    d.polygon([(x1, sea_y), (x1, sea_y - 40), (x1 - (x1 - x0) * 0.28, sea_y - 10),
               (x1 - (x1 - x0) * 0.40, sea_y)], fill=(96, 104, 92))
    # sea
    d.rectangle([x0, sea_y, x1, y1], fill=(38, 84, 118))
    for i in range(9):
        wx = x0 + 18 + i * ((x1 - x0 - 40) // 8)
        wy = sea_y + 14 + (i % 3) * 22
        d.line([wx, wy, wx + 22, wy], fill=(170, 205, 225), width=2)
    # jet silhouette, nose down, with smoke trail
    jx, jy = x0 + (x1 - x0) * 0.30, y0 + (y1 - y0) * 0.26
    d.polygon([(jx, jy + 26), (jx + 26, jy + 2), (jx + 96, jy + 30),
               (jx + 118, jy + 44), (jx + 84, jy + 46), (jx + 52, jy + 62),
               (jx + 40, jy + 46), (jx + 8, jy + 44)], fill=INK)
    d.polygon([(jx + 16, jy + 8), (jx - 8, jy - 12), (jx + 4, jy - 14),
               (jx + 30, jy + 4)], fill=INK)
    for i, a in enumerate((150, 110, 74)):
        sx = jx - 14 - i * 22
        sy = jy - 8 - i * 12
        d.ellipse([sx, sy, sx + 26, sy + 14], fill=(150, 150, 148))
    # parachute with pilot
    px, py = x0 + (x1 - x0) * 0.62, y0 + (y1 - y0) * 0.20
    d.pieslice([px - 44, py - 20, px + 44, py + 30], 180, 360, fill=RED)
    d.line([px - 42, py + 6, px, py + 52], fill=INK, width=2)
    d.line([px + 42, py + 6, px, py + 52], fill=INK, width=2)
    d.line([px, py + 4, px, py + 52], fill=INK, width=2)
    d.ellipse([px - 5, py + 50, px + 5, py + 60], fill=INK)
    d.line([px, py + 60, px, py + 74], fill=INK, width=3)
    # drone boat on the sea
    bx, by = x0 + (x1 - x0) * 0.60, sea_y + (y1 - sea_y) * 0.52
    d.polygon([(bx - 52, by), (bx + 56, by), (bx + 40, by + 16), (bx - 36, by + 16)],
              fill=(228, 228, 224))
    d.rectangle([bx - 14, by - 14, bx + 18, by], fill=(228, 228, 224))
    d.line([bx + 2, by - 14, bx + 2, by - 30], fill=INK, width=2)
    d.line([bx - 78, by + 10, bx - 56, by + 10], fill=(170, 205, 225), width=2)
    d.line([bx - 92, by + 16, bx - 60, by + 16], fill=(170, 205, 225), width=2)
    # panel border
    d.rectangle([x0, y0, x1, y1], outline=INK, width=3)


# --------------------------------------------------------------------------
# Page assembly
# --------------------------------------------------------------------------

def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Masthead
    centered(d, "The World Today", 14, font(SERIF_B, 68), INK)
    d.line([MARGIN, 100, W - MARGIN, 100], fill=INK, width=5)
    d.line([MARGIN, 108, W - MARGIN, 108], fill=INK, width=2)

    # Date band (red accent)
    d.rectangle([MARGIN, 118, W - MARGIN, 160], fill=RED)
    band_f = font(SANS_B, 30)
    txt = "SATURDAY 5 DECEMBER 2026"
    tw = d.textlength(txt, font=band_f)
    d.text(((W - tw) / 2, 124), txt, font=band_f, fill=(255, 252, 244))
    d.text((MARGIN + 10, 130), "No. 339", font=font(SANS, 17), fill=(255, 252, 244))
    right = "ONE IMAGE, ONE DAY"
    rw = d.textlength(right, font=font(SANS, 17))
    d.text((W - MARGIN - 10 - rw, 130), right, font=font(SANS, 17),
           fill=(255, 252, 244))

    # Lead story
    y = 176
    d.text((MARGIN, y), "F-16 DOWN IN THE GULF", font=font(SERIF_B, 47), fill=INK)
    y += 58
    d.text((MARGIN, y), "Pilot saved by a drone boat", font=font(SERIF_B, 33),
           fill=RED)
    y += 48
    d.line([MARGIN, y, W - MARGIN, y], fill=INK, width=2)
    panel = (MARGIN, y + 12, 632, y + 232)
    lead_scene(d, *panel)
    lead_body = ("A US F-16 fighter jet crashed near the Strait of Hormuz on "
                 "Friday. The pilot ejected safely and was rescued by a US "
                 "drone boat off the coast of Oman. The cause of the crash "
                 "is disputed, and an investigation is under way.")
    bx = 652
    lines = wrap(d, lead_body, font(SANS, 19), W - MARGIN - bx)
    draw_lines(d, lines, bx, panel[1] + 6, font(SANS, 19), INK, 28)

    # Story cards, 3 x 2 grid
    cards = [
        ("TUNNEL FIRE KILLS 26 IN FUJIAN",
         "A truck caught fire inside a highway tunnel in Fujian, China, "
         "killing at least 26 people."),
        ("HOSTAGES SEIZED AT PAKISTAN MINE",
         "Militants stormed the Reko Diq copper-gold mine in Balochistan "
         "and took about 30 workers hostage. Five were killed."),
        ("U.S. SHEDS JOBS IN NOVEMBER",
         "Employers cut 6,000 jobs in November, far below forecasts of a "
         "90,000 gain. Unemployment dipped to 4.0%."),
        ("AI STOCKS SLIDE AS NVIDIA FALLS 7.8%",
         "Chip and AI shares led a Friday sell-off. Nvidia fell 7.8%; the "
         "Nasdaq dropped 2.37%, the S&P 500 1.47%."),
        ("GONZÁLEZ RETURNS TO VENEZUELA",
         "Edmundo González returned from exile in Spain after more than "
         "two years, landing to cheering crowds."),
        ("23 MIGRANTS DIE OFF TUNISIA",
         "At least 23 migrants, among them four children, died when their "
         "boat sank off the Tunisian coast."),
    ]
    grid_top = panel[3] + 30
    d.line([MARGIN, grid_top - 12, W - MARGIN, grid_top - 12], fill=INK, width=3)
    gap = 14
    card_w = (W - 2 * MARGIN - 2 * gap) // 3
    card_h = (H - grid_top - 44 - gap) // 2
    head_f = font(SERIF_B, 18)
    body_f = font(SANS, 14)
    for i, (headline, body) in enumerate(cards):
        cx = MARGIN + (i % 3) * (card_w + gap)
        cy = grid_top + (i // 3) * (card_h + gap)
        cx1, cy1 = cx + card_w, cy + card_h
        d.rectangle([cx, cy, cx1, cy1], outline=INK, width=2)
        d.rectangle([cx, cy, cx1, cy + 5], fill=RED)
        # illustration strip
        ILLUSTRATIONS[i](d, cx + 12, cy + 12, cx1 - 12, cy + 64)
        d.line([cx + 10, cy + 70, cx1 - 10, cy + 70], fill=LIGHT_LINE, width=1)
        # headline (max 2 lines) and body (max 4 lines)
        hy = draw_lines(d, wrap(d, headline, head_f, card_w - 20),
                        cx + 10, cy + 76, head_f, INK, 22)
        draw_lines(d, wrap(d, body, body_f, card_w - 20),
                   cx + 10, hy + 4, body_f, (40, 40, 40), 19)

    # Footer
    centered(d, "The World Today - compiled from the day's wire reports - "
                "Saturday 5 December 2026", H - 30, font(SERIF, 15), GREY)

    out = img.quantize(colors=256, method=Image.MEDIANCUT)
    out.save(os.path.join(HERE, "entry.png"), optimize=True)
    print("saved entry.png", out.size, out.mode)


if __name__ == "__main__":
    main()
