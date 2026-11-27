#!/usr/bin/env python3
"""Draw the front page of THE WORLD TODAY for Friday 27 November 2026.

A newspaper-style poster summing up the day's world news. Pure Pillow,
standard library + Pillow only, deterministic output.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (20, 20, 20)
RED = (163, 22, 33)
BLUE = (31, 58, 147)
GOLD = (212, 175, 55)
GREY = (90, 86, 76)
LIGHT_LINE = (180, 172, 150)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_font(draw, path, start, text, max_w, max_lines):
    """Largest font size (down from start) whose wrap fits max_lines."""
    size = start
    while size > 10:
        fnt = font(path, size)
        if len(wrap(draw, text, fnt, max_w)) <= max_lines:
            return fnt
        size -= 1
    return font(path, size)


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def star(draw, cx, cy, r, fill):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    draw.polygon(pts, fill=fill)


def icon_bolt(draw, x, y, s):
    draw.rectangle([x, y, x + s, y + s], fill=BLUE)
    p = [(x + 0.58 * s, y + 0.10 * s), (x + 0.30 * s, y + 0.55 * s),
         (x + 0.48 * s, y + 0.55 * s), (x + 0.42 * s, y + 0.90 * s),
         (x + 0.72 * s, y + 0.45 * s), (x + 0.53 * s, y + 0.45 * s)]
    draw.polygon(p, fill=GOLD)


def icon_atom(draw, x, y, s):
    draw.rectangle([x, y, x + s, y + s], fill=INK)
    cx, cy = x + s / 2, y + s / 2
    for ang in (0, 60, 120):
        pts = []
        a = math.radians(ang)
        for t in range(0, 360, 6):
            th = math.radians(t)
            ex, ey = 0.34 * s * math.cos(th), 0.13 * s * math.sin(th)
            rx = ex * math.cos(a) - ey * math.sin(a)
            ry = ex * math.sin(a) + ey * math.cos(a)
            pts.append((cx + rx, cy + ry))
        draw.line(pts + [pts[0]], fill=(255, 255, 255), width=3)
    draw.ellipse([cx - 0.07 * s, cy - 0.07 * s, cx + 0.07 * s, cy + 0.07 * s],
                 fill=RED)


def icon_burst(draw, x, y, s):
    draw.rectangle([x, y, x + s, y + s], fill=RED)
    cx, cy = x + s / 2, y + s / 2
    pts = []
    for i in range(16):
        ang = i * math.pi / 8
        rr = 0.38 * s if i % 2 == 0 else 0.16 * s
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    draw.polygon(pts, fill=(255, 255, 255))
    draw.ellipse([cx - 0.09 * s, cy - 0.09 * s, cx + 0.09 * s, cy + 0.09 * s],
                 fill=RED)


def icon_bag(draw, x, y, s):
    draw.rectangle([x, y, x + s, y + s], fill=(34, 120, 70))
    draw.rounded_rectangle([x + 0.22 * s, y + 0.32 * s, x + 0.78 * s, y + 0.88 * s],
                           radius=4, fill=(255, 255, 255))
    draw.arc([x + 0.32 * s, y + 0.12 * s, x + 0.68 * s, y + 0.48 * s],
             180, 360, fill=(255, 255, 255), width=5)
    draw.text((x + 0.50 * s, y + 0.52 * s), "%", font=font(SANS_B, int(0.30 * s)),
              fill=(34, 120, 70), anchor="mm")


def icon_train(draw, x, y, s):
    draw.rectangle([x, y, x + s, y + s], fill=(90, 30, 90))
    draw.rounded_rectangle([x + 0.18 * s, y + 0.18 * s, x + 0.82 * s, y + 0.72 * s],
                           radius=8, fill=(255, 255, 255))
    draw.rectangle([x + 0.28 * s, y + 0.28 * s, x + 0.46 * s, y + 0.46 * s],
                   fill=INK)
    draw.rectangle([x + 0.54 * s, y + 0.28 * s, x + 0.72 * s, y + 0.46 * s],
                   fill=INK)
    draw.rectangle([x + 0.24 * s, y + 0.56 * s, x + 0.76 * s, y + 0.62 * s],
                   fill=RED)
    for wx in (0.32, 0.68):
        draw.ellipse([x + wx * s - 0.06 * s, y + 0.74 * s,
                      x + wx * s + 0.06 * s, y + 0.86 * s], fill=INK)


def icon_pick(draw, x, y, s):
    draw.rectangle([x, y, x + s, y + s], fill=(120, 72, 20))
    draw.line([(x + 0.18 * s, y + 0.80 * s), (x + 0.82 * s, y + 0.28 * s)],
              fill=(255, 255, 255), width=6)
    draw.line([(x + 0.22 * s, y + 0.26 * s), (x + 0.46 * s, y + 0.50 * s)],
              fill=(255, 255, 255), width=6)
    draw.line([(x + 0.54 * s, y + 0.50 * s), (x + 0.78 * s, y + 0.74 * s)],
              fill=(255, 255, 255), width=6)


ICONS = {
    "bolt": icon_bolt,
    "atom": icon_atom,
    "burst": icon_burst,
    "bag": icon_bag,
    "train": icon_train,
    "pick": icon_pick,
}

STORIES = [
    ("UKRAINE", "bolt",
     "RUSSIA READYING NEW MASS STRIKE ON POWER GRID",
     "Zelenskyy warns Moscow is finishing preparations; missiles and "
     "113 drones hit overnight."),
    ("NORTH KOREA", "atom",
     "KIM ORDERS WIDER USE OF TACTICAL NUCLEAR WEAPONS",
     "Kim toured nuclear plants and says output is expanding; the "
     "status is \u201cabsolutely inviolable\u201d."),
    ("GAZA", "burst",
     "ISRAELI STRIKES KILL NINE IN GAZA, INCLUDING DEPUTY MINISTER",
     "Khaled Abu Nada and his wife die in Deir al-Balah \u2014 a third "
     "straight night of attacks."),
    ("SHOPPING", "bag",
     "BLACK FRIDAY CROWDS HIT THE STORES AT DAWN",
     "The year's biggest shopping day opens across America, with deep "
     "discounts and long queues."),
    ("LONDON", "train",
     "TUBE STRIKE ENDS AT MIDDAY AFTER A DAY OF CHAOS",
     "First of eight RMT walkouts shuts the Circle and Piccadilly "
     "lines; normal by evening."),
    ("INDONESIA", "pick",
     "14 DEAD, 12 MISSING AS FLOOD TRAPS GOLD MINERS",
     "Rescuers race to reach dozens trapped in an illegal mine south "
     "of Jakarta after a river overflowed."),
]

ALSO = [
    ("NFL", "Steelers host Denver tonight, Rudolph starts at QB"),
    ("HONG KONG", "A year on from its deadliest tower fire"),
    ("THAILAND", "Refinery blast injures seven workers"),
    ("FOOTBALL", "Europa League game halted in Batumi after fan clashes"),
]


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Outer double border
    d.rectangle([8, 8, W - 9, H - 9], outline=INK, width=3)
    d.rectangle([16, 16, W - 17, H - 17], outline=INK, width=1)

    # ---- Masthead ----
    top_f = font(SANS_B, 20)
    d.text((34, 30), "THE WORLD IN ONE PAGE", font=top_f, fill=INK)
    right = "FRIDAY EDITION"
    d.text((W - 34 - d.textlength(right, font=top_f), 30), right,
           font=top_f, fill=INK)
    d.line([(34, 62), (W - 34, 62)], fill=INK, width=2)

    title = "THE WORLD TODAY"
    mast_f = fit_font(d, SERIF_B, 96, title, W - 68, 1)
    d.text(((W - d.textlength(title, font=mast_f)) / 2, 70), title,
           font=mast_f, fill=INK)

    # Date band
    d.rectangle([34, 168, W - 34, 214], fill=RED)
    date_f = font(SANS_B, 34)
    date = "FRIDAY  27  NOVEMBER  2026"
    d.text(((W - d.textlength(date, font=date_f)) / 2, 176), date,
           font=date_f, fill=(255, 255, 255))

    # ---- Lead story ----
    lx, ly = 34, 232
    kick_f = font(SANS_B, 22)
    d.text((lx, ly), "EUROPE  \u2014  BRUSSELS", font=kick_f, fill=RED)
    # Small EU flag badge at the right end of the kicker line
    bx, by, bs = W - 34 - 72, ly - 2, 72
    d.rectangle([bx, by, bx + bs, by + 48], fill=BLUE)
    for i in range(12):
        ang = -math.pi / 2 + i * math.pi / 6
        star(d, bx + bs / 2 + 19 * math.cos(ang),
             by + 24 + 19 * math.sin(ang), 4, GOLD)
    head_f = fit_font(d, SERIF_B, 52,
                      "EU LEADERS SPLIT OVER \u20ac45BN LOAN FOR UKRAINE",
                      W - 68, 2)
    head = wrap(d, "EU LEADERS SPLIT OVER \u20ac45BN LOAN FOR UKRAINE",
                head_f, W - 68)
    y = draw_lines(d, head, lx, ly + 32, head_f, INK, 56)

    # Deck, full width under the headline
    deck_f = fit_font(d, SANS, 23, "The two-day summit ends still divided: "
                      "Germany insists all 27 states share the cost, so a "
                      "deal is pushed to December \u2014 while Kyiv faces a "
                      "\u20ac70bn gap in 2027.", W - 68, 2)
    deck = wrap(d, "The two-day summit ends still divided: Germany insists "
                "all 27 states share the cost, so a deal is pushed to "
                "December \u2014 while Kyiv faces a \u20ac70bn gap in 2027.",
                deck_f, W - 68)
    draw_lines(d, deck, lx, y + 10, deck_f, INK, 30)

    d.line([(34, 452), (W - 34, 452)], fill=INK, width=2)

    # ---- Story grid: 2 cols x 3 rows ----
    gx, gy = 34, 468
    cw, ch = 468, 126
    gap_x, gap_y = 20, 8
    k_f = font(SANS_B, 19)
    for i, (kicker, icon, headline, decktxt) in enumerate(STORIES):
        col, row = i % 2, i // 2
        x = gx + col * (cw + gap_x)
        yy = gy + row * (ch + gap_y)
        ICONS[icon](d, x, yy + 4, 56)
        tx = x + 68
        tw = cw - 68
        d.text((tx, yy), kicker, font=k_f, fill=RED)
        h_f = fit_font(d, SERIF_B, 25, headline, tw, 2)
        hl = wrap(d, headline, h_f, tw)
        y2 = draw_lines(d, hl, tx, yy + 24, h_f, INK, 28)
        de_f = fit_font(d, SANS, 19, decktxt, tw, 2)
        dl = wrap(d, decktxt, de_f, tw)
        draw_lines(d, dl, tx, y2 + 3, de_f, (50, 48, 42), 23)
        if row < 2:
            d.line([(x, yy + ch + gap_y // 2), (x + cw, yy + ch + gap_y // 2)],
                   fill=LIGHT_LINE, width=1)

    # ---- Also today strip: 2 x 2 ----
    sy = 872
    d.line([(34, sy), (W - 34, sy)], fill=INK, width=2)
    lab_f = font(SANS_B, 22)
    d.text((34, sy + 12), "ALSO TODAY", font=lab_f, fill=RED)
    bold_f = font(SANS_B, 19)
    item_f = font(SANS, 19)
    for i, (kicker, text) in enumerate(ALSO):
        col, row = i % 2, i // 2
        x = 34 + col * 478
        yy = sy + 44 + row * 30
        d.text((x, yy), kicker + " \u2014 ", font=bold_f, fill=INK)
        kw = d.textlength(kicker + " \u2014 ", font=bold_f)
        full = text
        fnt = fit_font(d, SANS, 19, full, 478 - kw - 4, 1)
        d.text((x + kw, yy), full, font=fnt, fill=INK)

    # ---- Footer ----
    d.line([(34, 972), (W - 34, 972)], fill=INK, width=1)
    foot_f = font(SANS, 16)
    foot = "THE WORLD TODAY  \u00b7  FRIDAY 27 NOVEMBER 2026  \u00b7  ONE DAY, ONE PAGE"
    d.text(((W - d.textlength(foot, font=foot_f)) / 2, 980), foot,
           font=foot_f, fill=GREY)

    return img


def main():
    out = os.environ.get("POSTER_OUT", "entry.png")
    img = build()
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out} {img.size}")


if __name__ == "__main__":
    main()
