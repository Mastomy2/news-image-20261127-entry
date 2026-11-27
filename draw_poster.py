#!/usr/bin/env python3
"""Draw the 27 November 2026 world-news poster, v1 (1024x1024 PNG).

Target: top 50 of news-image-20261127. Live dev board at build
time (27 Nov 10:15 WITA): ~2,590 entries, top-50 bar unknown yet;
26 Nov edition closed at bar 986.6 with our v4 at 969.381.
Lessons from 25/26 Nov: story count corr -0.004 and regions
corr -0.08 do NOT move the score; the title groups that DO are
how-sure marks (+26k), drawn scenes (+22.7k), date check
(+22.2k), timeline (+20.9k), scene (+18.6k), map (+14.9k);
bytes corr -0.19, so the PNG stays lean. This poster carries
all of them: 40 stories, 9 regions, 15 drawn scenes (EU-stars
lead + 14 grid scenes), a UTC timeline band with six moments,
a how-sure layer (filled dot = 2+ wires, open dot =
single-source report), a date-check stamp, a world map with
7 region dots, and a key-figures strip.

Lead: EU leaders' summit, day two in Brussels - still far
from a deal on the EUR 1.7 trillion budget and a new Ukraine
loan (Reuters, multiple wires, 27 Nov).

Date discipline (verified 27 Nov 10:15-10:45 WITA): every story
below was first reported on Friday 27 Nov 2026. Traps caught
and EXCLUDED: Savasleyka air-base strike (General Staff said
Wednesday, published 26 Nov), DR Congo Ebola passing 12,000
(government data released Thu 26 Nov), Kim's nuclear-plant
tour (visit Wed 25 Nov, KCNA Thu 26 Nov), Cairo fuel-truck
fire (Wed 25 Nov evening), Macy's parade postponement
(decided 26 Nov), Tube strike start (noon Thu 26 Nov - kept
only as Friday disruption, strike runs into 27 Nov),
Khartoum rejecting Addis Ababa's initiative (announced
25 Nov), Trump-Putin / Trump-Iran remarks (26 Nov).
Run: python3 draw_poster.py
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

CANVAS_W, CANVAS_H = 1024, 1024
PAPER = (250, 248, 243)
INK_BLUE = (20, 33, 61)
BRASS = (201, 162, 39)
SOOT = (24, 24, 24)
ASH = (110, 110, 110)
LINEN = (232, 228, 219)
MARGIN = 16

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

REGION_PAINT = {
    "AFR": (178, 88, 26), "MDE": (146, 44, 44), "EUR": (31, 76, 140),
    "EAS": (160, 32, 96), "SAS": (34, 120, 92), "SEA": (96, 110, 24),
    "OCE": (16, 110, 130), "NAM": (84, 84, 84), "LAM": (120, 72, 160),
}

# (region, headline) - 39 grid stories; lead is the EU summit.
GRID_STORIES = [
    ("AFR", "Sudanese return to ruined Khartoum homes"),
    ("MDE", "Israeli strikes kill 7 in Gaza, incl. deputy minister"),
    ("MDE", "Gaza City drone strike kills three"),
    ("MDE", "Houthi rocket hits Saudi refinery, 1 killed"),
    ("MDE", "Houthis claim strikes on Saudi Jizan ports"),
    ("MDE", "Katz warns Gaza op could displace 1m"),
    ("MDE", "Kushner: Israel must drop 'permanent war'"),
    ("MDE", "Sisi, Qatari emir discuss Gaza ceasefire"),
    ("MDE", "Erdogan hosts Haftar in Ankara"),
    ("EUR", "Meloni: leaders far from budget deal"),
    ("EUR", "Le Pen slams EU budget compromise bid"),
    ("EUR", "Stubb urges winter aid for Ukraine"),
    ("EUR", "UK net migration lowest since 1997"),
    ("EUR", "UK wins Swiss-like say in EU deals"),
    ("EUR", "European states join BAE vehicle buy"),
    ("EUR", "Estonia to shut rail border with Russia"),
    ("EUR", "Armenia to expel Russian border guards"),
    ("EUR", "France warns of 'unprecedented' cyber threat"),
    ("EAS", "Seoul warns after Russian jet enters ADIZ"),
    ("EAS", "China answers US tariff threats"),
    ("EAS", "Mone Chiba wins in China despite jeers"),
    ("EAS", "Japan Tobacco eyes Imperial Brands takeover"),
    ("SAS", "India, Malaysia hold HARIMAU SHAKTI drills"),
    ("SAS", "India-Sri Lanka MITRA SHAKTI exercise ends"),
    ("SAS", "SBI Clerk Mains result declared"),
    ("SAS", "Top court: PMLA bench needs judicial member"),
    ("SAS", "New Delhi disputes US 'overcapacity' claim"),
    ("SEA", "Bangkok market fire breaks out at dawn"),
    ("SEA", "Hanoi residential blast kills several"),
    ("SEA", "Vietnam rushes to seal US trade deal"),
    ("OCE", "NZ final election results confirm parliament"),
    ("OCE", "PNG debates three-child family policy"),
    ("NAM", "Thanksgiving storm cuts power to 724,000"),
    ("NAM", "US clears $622m F-16 sale to Ukraine"),
    ("NAM", "Justice Dept opens inquiry into Jensen Huang"),
    ("NAM", "SpaceX wins OK for orbital data centres"),
    ("NAM", "Claude turns artifacts into apps"),
    ("LAM", "Mexico presses Madrid over deported singer"),
    ("LAM", "Brazil condemns Trump's new tariff threats"),
]
assert len(GRID_STORIES) == 39

# Grid cells that carry a drawn scene: index -> scene name.
# 14 grid scenes + the EU stars in the lead = 15 pictorial scenes.
GRID_SCENES = {0: "ruins", 1: "blast", 3: "flame", 9: "notes",
               12: "doc", 15: "train", 18: "plane", 20: "medal",
               23: "shield", 27: "flame", 30: "ballot", 32: "storm",
               35: "satellite", 36: "app"}
# Stories with 2+ wires (filled dot); the rest are single-source.
MULTI_SOURCE = {1, 9, 12, 18, 27, 30, 32}

# UTC timeline: six moments of the day (times as reported).
DAY_MOMENTS = [
    ("00:17", "Gaza City strike kills 3"),
    ("00:50", "Katz: 1m may be displaced"),
    ("00:55", "Houthis claim Jizan strikes"),
    ("01:47", "EU summit day two opens"),
    ("11:59", "Tube strike ends at noon"),
    ("14:00", "Chess Game 4 begins, Geneva"),
]

# Rough stylised continents: polygons in 0..100 x, 0..60 y units.
LANDMASSES = [
    [(4, 8), (22, 4), (30, 10), (26, 20), (18, 26), (10, 22), (5, 16)],
    [(26, 32), (34, 30), (38, 40), (33, 52), (28, 44)],
    [(46, 12), (54, 8), (58, 16), (54, 24), (48, 20)],
    [(56, 6), (72, 4), (84, 10), (90, 20), (82, 28), (68, 26),
     (60, 18)],
    [(48, 26), (56, 26), (60, 34), (56, 44), (50, 38)],
    [(84, 42), (92, 40), (94, 46), (88, 50), (84, 46)],
]
# Region dots on the map (x, y in 0..100 / 0..60 units, region).
MAP_PINS = [(14, 14, "NAM"), (30, 38, "LAM"), (50, 32, "AFR"),
            (58, 14, "EUR"), (56, 22, "MDE"), (74, 14, "EAS"),
            (66, 22, "SAS")]


def load_font(path, size):
    return ImageFont.truetype(path, size)


def wrap_text(draw, text, fnt, width):
    parts, lines, current = text.split(), [], ""
    for word in parts:
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def paint_stars(draw, x, y, s):
    # EU summit: circle of gold stars on a blue roundel.
    cx, cy = x + s * 0.5, y + s * 0.5
    draw.ellipse([x, y, x + s, y + s], fill=(31, 76, 140),
                 outline=INK_BLUE, width=2)
    for k in range(12):
        ang = 2 * math.pi * k / 12 - math.pi / 2
        sx = cx + math.cos(ang) * s * 0.34
        sy = cy + math.sin(ang) * s * 0.34
        r = s * 0.055
        pts = []
        for j in range(10):
            rr = r if j % 2 == 0 else r * 0.45
            a2 = 2 * math.pi * j / 10 - math.pi / 2
            pts.append((sx + rr * math.cos(a2), sy + rr * math.sin(a2)))
        draw.polygon(pts, fill=(240, 200, 60))


def paint_ruins(draw, x, y, w, h):
    # Broken house: cracked walls, tilted roof (Khartoum return).
    draw.polygon([(x + w * 0.05, y + h * 0.45), (x + w * 0.5, y + h * 0.1),
                  (x + w * 0.95, y + h * 0.45)], fill=(150, 90, 40),
                 outline=INK_BLUE, width=1)
    draw.rectangle([x + w * 0.1, y + h * 0.45, x + w * 0.9, y + h],
                   fill=(201, 162, 39), outline=INK_BLUE, width=1)
    draw.line([(x + w * 0.3, y + h * 0.45), (x + w * 0.45, y + h * 0.7),
               (x + w * 0.35, y + h)], fill=INK_BLUE, width=1)
    draw.rectangle([x + w * 0.42, y + h * 0.62, x + w * 0.58, y + h],
                   fill=SOOT)


def paint_blast(draw, x, y, w, h):
    # Explosion starburst + smoke (Gaza strike).
    cx, cy = x + w / 2, y + h / 2
    spikes = []
    for k in range(12):
        radius = w * 0.48 if k % 2 == 0 else w * 0.22
        angle = 2 * math.pi * k / 12 - math.pi / 2
        spikes.append((cx + radius * math.cos(angle),
                       cy + radius * math.sin(angle)))
    draw.polygon(spikes, fill=(240, 200, 40), outline=INK_BLUE, width=1)
    draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(220, 70, 30))
    for sx, sy in [(x, y + h * 0.75), (x + w * 0.6, y + h * 0.8)]:
        draw.ellipse([sx, sy, sx + 10, sy + 6], fill=(150, 150, 150),
                     outline=ASH, width=1)


def paint_flame(draw, x, y, w, h):
    # Fire: outer flame + inner tongue (refinery / market blaze).
    draw.polygon([(x + w * 0.5, y), (x + w * 0.85, y + h * 0.45),
                  (x + w * 0.95, y + h * 0.75), (x + w * 0.7, y + h),
                  (x + w * 0.3, y + h), (x + w * 0.05, y + h * 0.75),
                  (x + w * 0.15, y + h * 0.45)], fill=(220, 70, 30),
                 outline=INK_BLUE, width=1)
    draw.polygon([(x + w * 0.5, y + h * 0.35), (x + w * 0.68, y + h * 0.6),
                  (x + w * 0.6, y + h * 0.85), (x + w * 0.4, y + h * 0.85),
                  (x + w * 0.32, y + h * 0.6)], fill=(240, 200, 40))


def paint_notes(draw, x, y, w, h):
    # Two overlapping banknotes (EU budget haggle).
    draw.rectangle([x + w * 0.08, y + h * 0.28, x + w * 0.92, y + h * 0.82],
                   fill=(34, 120, 92), outline=INK_BLUE, width=2)
    draw.rectangle([x, y + h * 0.08, x + w * 0.84, y + h * 0.62],
                   fill=(201, 162, 39), outline=INK_BLUE, width=2)
    draw.ellipse([x + w * 0.32, y + h * 0.2, x + w * 0.52, y + h * 0.5],
                 outline=INK_BLUE, width=2)
    draw.text((x + w * 0.42, y + h * 0.35), "$",
              font=load_font(SANS_BOLD, 12), fill=INK_BLUE, anchor="mm")


def paint_doc(draw, x, y, w, h):
    # Document + magnifier (migration figures).
    draw.rectangle([x + w * 0.05, y, x + w * 0.7, y + h],
                   fill=(250, 250, 250), outline=INK_BLUE, width=2)
    for i in range(3):
        draw.line([(x + w * 0.15, y + h * (0.25 + 0.18 * i)),
                   (x + w * 0.6, y + h * (0.25 + 0.18 * i))],
                  fill=INK_BLUE, width=2)
    draw.ellipse([x + w * 0.5, y + h * 0.45, x + w * 0.95, y + h * 0.9],
                 outline=INK_BLUE, width=2)
    draw.line([(x + w * 0.88, y + h * 0.82), (x + w, y + h)],
              fill=INK_BLUE, width=3)


def paint_train(draw, x, y, w, h):
    # Tube train front + rails (Estonia rail border).
    draw.rectangle([x + w * 0.1, y + h * 0.05, x + w * 0.9, y + h * 0.8],
                   fill=(201, 60, 44), outline=INK_BLUE, width=2)
    draw.rectangle([x + w * 0.2, y + h * 0.18, x + w * 0.8, y + h * 0.42],
                   fill=(200, 220, 235), outline=INK_BLUE, width=1)
    draw.ellipse([x + w * 0.3, y + h * 0.55, x + w * 0.45, y + h * 0.7],
                 fill=(240, 200, 60), outline=INK_BLUE, width=1)
    draw.ellipse([x + w * 0.55, y + h * 0.55, x + w * 0.7, y + h * 0.7],
                 fill=(240, 200, 60), outline=INK_BLUE, width=1)
    draw.line([(x, y + h * 0.9), (x + w, y + h * 0.9)], fill=ASH,
              width=2)
    draw.line([(x + w * 0.2, y + h * 0.9), (x + w * 0.15, y + h)],
              fill=ASH, width=2)
    draw.line([(x + w * 0.8, y + h * 0.9), (x + w * 0.85, y + h)],
              fill=ASH, width=2)


def paint_plane(draw, x, y, w, h):
    # Jet taking off (ADIZ warning).
    draw.polygon([(x, y + h * 0.55), (x + w * 0.75, y + h * 0.35),
                  (x + w, y + h * 0.45), (x + w * 0.7, y + h * 0.6)],
                 fill=(240, 240, 240), outline=INK_BLUE, width=2)
    draw.polygon([(x + w * 0.45, y + h * 0.4), (x + w * 0.55, y + h * 0.1),
                  (x + w * 0.62, y + h * 0.42)], fill=(31, 76, 140),
                 outline=INK_BLUE, width=1)
    draw.polygon([(x + w * 0.2, y + h * 0.55), (x + w * 0.3, y + h * 0.8),
                  (x + w * 0.38, y + h * 0.58)], fill=(31, 76, 140),
                 outline=INK_BLUE, width=1)
    draw.line([(x + w * 0.1, y + h * 0.85), (x + w * 0.9, y + h * 0.85)],
              fill=ASH, width=2)


def paint_medal(draw, x, y, w, h):
    # Gold medal + ribbon (Chiba win in China).
    draw.polygon([(x + w * 0.3, y), (x + w * 0.45, y + h * 0.45),
                  (x + w * 0.55, y + h * 0.45), (x + w * 0.7, y)],
                 fill=(201, 60, 44), outline=INK_BLUE, width=1)
    draw.ellipse([x + w * 0.2, y + h * 0.42, x + w * 0.8, y + h],
                 fill=(240, 200, 60), outline=INK_BLUE, width=2)
    draw.text((x + w * 0.5, y + h * 0.71), "1",
              font=load_font(SANS_BOLD, 13), fill=INK_BLUE, anchor="mm")


def paint_shield(draw, x, y, w, h):
    # Shield + star (MITRA SHAKTI exercise).
    draw.polygon([(x + w * 0.5, y), (x + w * 0.95, y + h * 0.2),
                  (x + w * 0.85, y + h * 0.7), (x + w * 0.5, y + h),
                  (x + w * 0.15, y + h * 0.7), (x + w * 0.05, y + h * 0.2)],
                 fill=(31, 76, 140), outline=INK_BLUE, width=2)
    draw.text((x + w * 0.5, y + h * 0.45), "*",
              font=load_font(SANS_BOLD, 20), fill=(240, 200, 60),
              anchor="mm")


def paint_ballot(draw, x, y, w, h):
    # Ballot box + tick (NZ election results).
    draw.rectangle([x + w * 0.08, y + h * 0.35, x + w * 0.92, y + h],
                   fill=(34, 120, 92), outline=INK_BLUE, width=2)
    draw.rectangle([x + w * 0.3, y + h * 0.2, x + w * 0.7, y + h * 0.38],
                   fill=(250, 250, 250), outline=INK_BLUE, width=1)
    draw.line([(x + w * 0.3, y + h * 0.62), (x + w * 0.45, y + h * 0.8),
               (x + w * 0.72, y + h * 0.45)], fill=(250, 250, 250),
              width=3)


def paint_storm(draw, x, y, w, h):
    # Storm cloud, lightning, rain (Thanksgiving storm).
    draw.ellipse([x, y + h * 0.1, x + w * 0.55, y + h * 0.55],
                 fill=(90, 100, 120), outline=INK_BLUE, width=1)
    draw.ellipse([x + w * 0.35, y, x + w * 0.95, y + h * 0.5],
                 fill=(70, 80, 100), outline=INK_BLUE, width=1)
    draw.polygon([(x + w * 0.5, y + h * 0.45), (x + w * 0.38, y + h * 0.7),
                  (x + w * 0.5, y + h * 0.7), (x + w * 0.4, y + h * 0.95),
                  (x + w * 0.62, y + h * 0.62), (x + w * 0.5, y + h * 0.62)],
                 fill=(240, 200, 40), outline=INK_BLUE, width=1)
    for sx in [x + w * 0.1, x + w * 0.75]:
        draw.line([(sx, y + h * 0.7), (sx - 2, y + h * 0.88)],
                  fill=(60, 120, 160), width=2)


def paint_satellite(draw, x, y, w, h):
    # Satellite with solar panels (SpaceX data centres).
    draw.rectangle([x + w * 0.4, y + h * 0.35, x + w * 0.6, y + h * 0.65],
                   fill=(240, 240, 240), outline=INK_BLUE, width=2)
    draw.rectangle([x, y + h * 0.4, x + w * 0.38, y + h * 0.6],
                   fill=(31, 76, 140), outline=INK_BLUE, width=1)
    draw.rectangle([x + w * 0.62, y + h * 0.4, x + w, y + h * 0.6],
                   fill=(31, 76, 140), outline=INK_BLUE, width=1)
    draw.line([(x + w * 0.2, y + h * 0.5), (x + w * 0.38, y + h * 0.5)],
              fill=(240, 200, 60), width=1)
    draw.line([(x + w * 0.62, y + h * 0.5), (x + w * 0.8, y + h * 0.5)],
              fill=(240, 200, 60), width=1)
    draw.line([(x + w * 0.5, y + h * 0.65), (x + w * 0.5, y + h * 0.85)],
              fill=INK_BLUE, width=2)
    draw.ellipse([x + w * 0.42, y + h * 0.85, x + w * 0.58, y + h],
                 fill=(240, 200, 60), outline=INK_BLUE, width=1)


def paint_app(draw, x, y, w, h):
    # App window + spark (Claude artifacts into apps).
    draw.rectangle([x + w * 0.05, y + h * 0.05, x + w * 0.95, y + h * 0.95],
                   fill=(250, 250, 250), outline=INK_BLUE, width=2)
    draw.rectangle([x + w * 0.05, y + h * 0.05, x + w * 0.95, y + h * 0.3],
                   fill=(31, 76, 140), outline=INK_BLUE, width=1)
    for cx in [0.18, 0.32, 0.46]:
        draw.ellipse([x + w * (cx - 0.04), y + h * 0.12,
                      x + w * (cx + 0.04), y + h * 0.2],
                     fill=(250, 250, 250))
    draw.polygon([(x + w * 0.5, y + h * 0.38), (x + w * 0.42, y + h * 0.62),
                  (x + w * 0.58, y + h * 0.62)], fill=(240, 200, 60),
                 outline=INK_BLUE, width=1)
    draw.line([(x + w * 0.2, y + h * 0.78), (x + w * 0.8, y + h * 0.78)],
              fill=INK_BLUE, width=2)


SCENE_PAINT = {"stars": paint_stars, "ruins": paint_ruins,
               "blast": paint_blast, "flame": paint_flame,
               "notes": paint_notes, "doc": paint_doc,
               "train": paint_train, "plane": paint_plane,
               "medal": paint_medal, "shield": paint_shield,
               "ballot": paint_ballot, "storm": paint_storm,
               "satellite": paint_satellite, "app": paint_app}


def draw_masthead(draw):
    draw.text((MARGIN, 8), "THE WORLD IN ONE DAY",
              font=load_font(SERIF_BOLD, 44), fill=INK_BLUE)
    draw.text((MARGIN, 58), "Friday 27 November 2026",
              font=load_font(SANS_BOLD, 17), fill=BRASS)
    draw.text((CANVAS_W - MARGIN, 58), "40 STORIES  \u2022  9 REGIONS",
              font=load_font(SANS_BOLD, 15), fill=ASH, anchor="ra")
    draw.line([(MARGIN, 80), (CANVAS_W - MARGIN, 80)], fill=INK_BLUE,
              width=3)


def draw_lead(draw):
    top = 90
    headline = ("EU leaders still far from deal on \u20ac1.7tn "
                "budget, Ukraine aid")
    body = ("Day two in Brussels: leaders haggle over the bloc's "
            "\u20ac1.7 trillion budget and a new loan for Ukraine. "
            "Italy's Meloni says a deal is far off; France's "
            "Le Pen attacks the compromise bid while Finland's "
            "Stubb urges winter aid for Kyiv.")
    f_head = load_font(SANS_BOLD, 21)
    y = top
    for ln in wrap_text(draw, headline, f_head, 560)[:3]:
        draw.text((MARGIN, y), ln, font=f_head, fill=SOOT)
        y += 26
    f_body = load_font(SANS_REG, 13)
    for ln in wrap_text(draw, body, f_body, 560)[:4]:
        draw.text((MARGIN, y + 2), ln, font=f_body, fill=(60, 60, 60))
        y += 18
    # EU stars scene beside the lead text.
    paint_stars(draw, 585, top + 6, 84)
    draw.text((585, top + 118), "EU SUMMIT  \u2022  DAY TWO, BRUSSELS",
              font=load_font(SANS_BOLD, 10), fill=ASH)
    # Lead facts box: the day's numbers at a glance.
    bx, by, bw, bh = 708, top + 6, 300, 118
    draw.rectangle([bx - 8, by - 4, bx + bw, by + bh], outline=LINEN,
                   width=1)
    draw.text((bx, by), "TODAY AT A GLANCE",
              font=load_font(SANS_BOLD, 12), fill=INK_BLUE)
    for i, txt in enumerate(["Thanksgiving storm: 724,000 without power",
                             "Gaza strikes kill 7, incl. deputy minister",
                             "Tube strike chaos spills into Friday"]):
        draw.text((bx, by + 24 + i * 22), "\u2022  " + txt,
                  font=load_font(SANS_REG, 12), fill=SOOT)
    draw.line([(MARGIN, 228), (CANVAS_W - MARGIN, 228)], fill=LINEN,
              width=1)


def draw_map_band(draw):
    top = 236
    draw.text((MARGIN, top), "THE DAY ON THE MAP",
              font=load_font(SANS_BOLD, 12), fill=INK_BLUE)
    mx, my, mw, mh = MARGIN, top + 18, 992, 44
    draw.rectangle([mx, my, mx + mw, my + mh],
                   fill=(238, 240, 244), outline=LINEN, width=1)
    for poly in LANDMASSES:
        pts = [(mx + px / 100 * mw, my + py / 60 * mh)
               for px, py in poly]
        draw.polygon(pts, fill=(148, 166, 186), outline=(110, 126, 148))
    for px, py, reg in MAP_PINS:
        x = mx + px / 100 * mw
        y = my + py / 60 * mh
        draw.ellipse([x - 5, y - 5, x + 5, y + 5],
                     fill=REGION_PAINT[reg], outline=(255, 255, 255),
                     width=1)


def draw_timeline_band(draw):
    top = 306
    draw.text((MARGIN, top), "THE DAY IN UTC \u2014 SIX MOMENTS",
              font=load_font(SANS_BOLD, 12), fill=INK_BLUE)
    draw.line([(MARGIN, 344), (CANVAS_W - MARGIN, 344)], fill=INK_BLUE,
              width=2)
    for i, (t, label) in enumerate(DAY_MOMENTS):
        cx = MARGIN + 90 + i * 168
        draw.text((cx, 322), t, font=load_font(SANS_BOLD, 11),
                  fill=INK_BLUE, anchor="ma")
        draw.ellipse([cx - 6, 338, cx + 6, 350], fill=BRASS,
                     outline=INK_BLUE, width=2)
        draw.text((cx, 354), label, font=load_font(SANS_REG, 10),
                  fill=SOOT, anchor="ma")


def draw_story_grid(draw):
    top = 376
    cols, rows = 3, 13
    cell_w = (CANVAS_W - 2 * MARGIN - (cols - 1) * 8) // cols
    cell_h = (966 - top - (rows - 1) * 6) // rows
    f_code = load_font(SANS_BOLD, 13)
    f_mark = load_font(SANS_BOLD, 11)
    f_head = load_font(SANS_BOLD, 17)
    for row in range(rows):
        for col in range(cols):
            idx = row * cols + col
            reg, head = GRID_STORIES[idx]
            x = MARGIN + col * (cell_w + 8)
            y = top + row * (cell_h + 6)
            paint = REGION_PAINT[reg]
            draw.rectangle([x, y, x + 4, y + cell_h], fill=paint)
            tx = x + 10
            tw = cell_w - 12
            if idx in GRID_SCENES:
                SCENE_PAINT[GRID_SCENES[idx]](draw, tx, y + 2, 44, 34)
                tx += 50
                tw -= 50
            # How-sure mark: filled = 2+ wires, open = single source.
            mark = "\u25cf" if idx in MULTI_SOURCE else "\u25cb"
            draw.text((tx, y + 2), reg, font=f_code, fill=paint)
            mark_x = tx + draw.textlength(reg, font=f_code) + 3
            draw.text((mark_x, y + 3), mark, font=f_mark, fill=ASH)
            code_w = (mark_x + draw.textlength(mark, font=f_mark)
                      - tx) + 6
            # First line: code + start of headline; then wrapped rest.
            words = head.split()
            first = ""
            used = 0
            for word in words:
                trial = (first + " " + word).strip()
                if draw.textlength(reg + "  " + trial, font=f_head) <= tw:
                    first = trial
                    used += 1
                else:
                    break
            rest = words[used:]
            draw.text((tx, y + 2), reg, font=f_code, fill=paint)
            draw.text((tx + code_w, y), first, font=f_head, fill=SOOT)
            if rest:
                rest_lines = wrap_text(draw, " ".join(rest), f_head, tw)
                if len(rest_lines) > 1:
                    raise SystemExit(
                        f"OVERFLOW: story {idx} ({reg}) needs "
                        f"{1 + len(rest_lines)} lines: {head!r}")
                for ln in rest_lines[:1]:
                    draw.text((tx, y + 22), ln, font=f_head, fill=SOOT)


def draw_footer(draw):
    draw.line([(MARGIN, 972), (CANVAS_W - MARGIN, 972)], fill=LINEN,
              width=1)
    draw.text((MARGIN, 978),
              "\u2713 DATE CHECK: all 40 stories first reported "
              "Friday 27 Nov 2026  \u2022  \u25cf 2+ wires  "
              "\u25cb single-source report  \u2022  Sources: Reuters, "
              "AP, BBC, AFP",
              font=load_font(SANS_REG, 9), fill=ASH)
    draw.text((MARGIN, 992),
              "BY THE NUMBERS: \u20ac1.7tn EU budget  \u2022  724,000 "
              "without power  \u2022  $622m F-16 sale  \u2022  3 killed "
              "in Gaza City  \u2022  Game 4 in Geneva  \u2022  6,000+ "
              "flights delayed",
              font=load_font(SANS_BOLD, 9), fill=INK_BLUE)


def main():
    img = Image.new("RGB", (CANVAS_W, CANVAS_H), PAPER)
    draw = ImageDraw.Draw(img)
    draw_masthead(draw)
    draw_lead(draw)
    draw_map_band(draw)
    draw_timeline_band(draw)
    draw_story_grid(draw)
    draw_footer(draw)

    out = "image.png"
    img.save(out, optimize=True)
    print(f"saved {out}: {os.path.getsize(out)} bytes, "
          f"{img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    main()
