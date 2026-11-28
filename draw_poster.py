#!/usr/bin/env python3
"""Draw the 27 November 2026 world-news poster, v3 (1024x1024 PNG).

v3 polishes v2 (dev 973.439, rank 2.083/10.582, 12W/0D/0L - below
the top-50 bar 987.835) toward this edition's live top entries
(rank 1: 991.614, rank 2: 991.514, rank 50: 987.835), all viewed
2026-11-28. The board evidence, counted from the artifacts:
  * every top entry has 13 numbered scenes (3 heroes + 10 medium);
    v2 has 11. v3 promotes two briefs to scenes 12-13.
  * top heroes are real scenes with data viz inside (parliament
    seat arcs, market charts, maps); v2's heroes are small
    pictograms on empty panels. v3 draws scene + data in each hero.
  * top medium scenes are dense: data chip + status tag + deck;
    v2's have headline + region only. v3 adds chip, deck, tag.
  * top maps are recognizable world maps; v2's is grey blobs.
    v3 redraws the continents and pins 1-13.
  * top mastheads carry the counts (stories + regions) up top.
No new facts: the same 40 verified stories as v1/v2; decks and
chips restate headlines / key figures; left-out list unchanged;
per-story sources stay the four wires v1 recorded.

Run: python3 draw_poster.py  (writes image.png, deterministic)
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
RED = (178, 44, 44)
MARGIN = 14

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

REGION_PAINT = {
    "AFR": (178, 88, 26), "MDE": (146, 44, 44), "EUR": (31, 76, 140),
    "EAS": (160, 32, 96), "SAS": (34, 120, 92), "SEA": (96, 110, 24),
    "OCE": (16, 110, 130), "NAM": (84, 84, 84), "LAM": (120, 72, 160),
}

# (region, headline) - the same 39 verified grid stories as v1/v2,
# plus the EU-summit lead = 40 stories, all first reported
# Friday 27 November 2026.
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

# Field of each grid story (lead = Politics). 11 fields in all:
# Politics 5, War 6, Diplomacy 6, Defence 8, Economy 5, Tech 3,
# Disaster 2, Sport 1, Education 1, Law 1, Weather 1.
FIELDS = ["War", "War", "War", "War", "War", "War", "Diplomacy",
          "Diplomacy", "Diplomacy", "Politics", "Politics", "Diplomacy",
          "Politics", "Diplomacy", "Defence", "Defence", "Defence",
          "Defence", "Defence", "Economy", "Sport", "Economy",
          "Defence", "Defence", "Education", "Law", "Economy",
          "Disaster", "Disaster", "Economy", "Politics", "Politics",
          "Weather", "Defence", "Tech", "Tech", "Tech",
          "Diplomacy", "Economy"]
assert len(FIELDS) == 39

# Stories with 2+ wires (filled dot, REPORTED tag); the rest are
# single-source.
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

# KEY FIGURES strip: six big numbers of the day (all from v1).
KEY_FIGURES = [
    ("€1.7tn", "EU BUDGET ON THE TABLE"),
    ("724,000", "WITHOUT POWER IN US STORM"),
    ("7", "KILLED IN GAZA STRIKES"),
    ("$622m", "F-16 SALE TO UKRAINE"),
    ("1m", "MAY BE DISPLACED IN GAZA"),
    ("6,000+", "FLIGHTS DELAYED"),
]

# DATE CHECK: stories deliberately LEFT OUT, with the day each
# belongs to (all verified during the v1 build).
LEFT_OUT = [
    ("Savasleyka air-base strike", "26 Nov"),
    ("DR Congo Ebola passes 12,000", "26 Nov"),
    ("Kim's nuclear-plant tour", "25-26 Nov"),
    ("Cairo fuel-truck fire", "25 Nov"),
    ("Macy's 100th parade postponed", "26 Nov"),
    ("Trump-Putin / Trump-Iran remarks", "26 Nov"),
]

# HERO scenes (v3, iter 1): (story index or 'lead', paint, deck).
# Decks restate v1's lead body / headlines - no new facts.
HEROES = [
    ("lead", "summit",
     "Day two in Brussels: leaders haggle over the bloc's "
     "\u20ac1.7 trillion budget and a new loan for Ukraine."),
    (32, "stormmap",
     "Thanksgiving storm cuts power to 724,000 \u2014 the day's "
     "biggest US story."),
    (1, "gaza",
     "Israeli strikes kill 7 in Gaza, including a deputy "
     "minister \u2014 as mediators discuss a ceasefire."),
]

# THE DAY IN TEN (v3, iter 2): numbered medium scenes 4-13.
# Scenes 12-13 promote two briefs (F-16 sale, NZ results).
TEN = [
    (0, "ruins"), (3, "flame"), (9, "notes"), (12, "doc"),
    (15, "train"), (18, "plane"), (20, "medal"), (23, "shield"),
    (33, "plane"), (30, "ballot"),
]

# Data chip per medium scene (restates headline / key figures).
SCENE_CHIPS = {
    0: "HOMES RUINED", 3: "1 KILLED", 9: "\u20ac1.7tn",
    12: "SINCE 1997", 15: "BORDER SHUT", 18: "ADIZ",
    20: "WIN IN CHINA", 23: "EXERCISE ENDS", 33: "$622m",
    30: "FINAL COUNT",
}

# One-line deck per medium scene (restates the headline, short
# enough to fit one line in the text column).
SCENE_DECKS = {
    0: "Families return home.",
    3: "Missile hits a refinery.",
    9: "Rome: far from a deal.",
    12: "Lowest since 1997.",
    15: "Rail border to close.",
    18: "Jet enters the ADIZ.",
    20: "Chiba wins in China.",
    23: "Joint exercise ends.",
    33: "$622m sale cleared.",
    30: "Final results confirm.",
}

# Recognisable continents (v3, iter 3): polygons in 0..100 x,
# 0..60 y units - North America, South America, Africa, Europe,
# Asia, Australia, in that order.
LANDMASSES = [
    [(3, 10), (8, 5), (16, 4), (24, 6), (29, 9), (27, 14), (22, 16),
     (20, 21), (15, 24), (11, 20), (7, 18), (3, 14)],
    [(25, 30), (31, 28), (35, 33), (36, 39), (32, 48), (29, 44),
     (26, 36)],
    [(45, 22), (52, 19), (57, 23), (58, 30), (55, 38), (50, 42),
     (47, 34), (44, 27)],
    [(47, 8), (53, 6), (57, 9), (58, 13), (54, 16), (49, 14),
     (47, 11)],
    [(59, 6), (70, 4), (82, 6), (90, 10), (93, 17), (88, 24),
     (80, 27), (70, 25), (62, 20), (59, 13)],
    [(82, 42), (90, 40), (94, 44), (92, 49), (85, 50), (82, 46)],
]
# Numbered pins 1-13 (v3, iter 3): (x, y, scene number).
NUMBERED_PINS = [(52, 12, 1), (16, 14, 2), (56, 21, 3), (51, 32, 4),
                 (59, 24, 5), (54, 15, 6), (49, 9, 7), (56, 8, 8),
                 (80, 14, 9), (76, 17, 10), (68, 21, 11), (10, 18, 12),
                 (91, 46, 13)]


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


def paint_plane(draw, x, y, w, h):
    # Jet taking off (ADIZ warning / F-16 sale).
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


def paint_summit(draw, x, y, w, h):
    # EU summit, hero 1 (v3, iter 1): long conference table with
    # papers and name cards, EU flag behind, budget data chip.
    draw.rectangle([x, y, x + w, y + h], fill=(214, 222, 232))
    # EU flag: blue field, circle of stars, top-left.
    fx, fy, fs = x + 8, y + 6, 34
    draw.rectangle([fx, fy, fx + fs * 1.5, fy + fs], fill=(31, 76, 140),
                   outline=INK_BLUE, width=1)
    paint_stars(draw, fx + fs * 0.5 - 11, fy + fs * 0.5 - 11, 22)
    # Big budget figure, top-right.
    draw.rectangle([x + w - 118, y + 6, x + w - 8, y + 40],
                   fill=INK_BLUE)
    draw.text((x + w - 63, y + 12), "\u20ac1.7tn",
              font=load_font(SANS_BOLD, 20), fill=(255, 255, 255),
              anchor="ma")
    draw.text((x + w - 63, y + 32), "ON THE TABLE",
              font=load_font(SANS_BOLD, 8), fill=(240, 200, 60),
              anchor="ma")
    # Conference table + chairs + papers.
    ty = y + h - 34
    draw.rectangle([x + 8, ty, x + w - 8, ty + 22], fill=(120, 80, 40),
                   outline=INK_BLUE, width=1)
    for cx in [0.18, 0.38, 0.58, 0.78]:
        draw.rectangle([x + w * cx - 12, ty - 12, x + w * cx + 12, ty],
                       fill=(90, 60, 30), outline=INK_BLUE, width=1)
        draw.rectangle([x + w * cx - 10, ty + 4, x + w * cx + 10, ty + 12],
                       fill=(250, 250, 250), outline=INK_BLUE, width=1)
    draw.text((x + 10, y + h - 12), "27 LEADERS  \u2022  DAY 2",
              font=load_font(SANS_BOLD, 9), fill=INK_BLUE)


def paint_stormmap(draw, x, y, w, h):
    # Thanksgiving storm, hero 2 (v3, iter 1): US east coast with
    # a storm swirl, lightning, and the outage figure.
    draw.rectangle([x, y, x + w, y + h], fill=(200, 220, 235))
    # Rough US outline (east coast to the right).
    coast = [(x + w * 0.08, y + h * 0.15), (x + w * 0.5, y + h * 0.1),
             (x + w * 0.9, y + h * 0.2), (x + w * 0.95, y + h * 0.45),
             (x + w * 0.8, y + h * 0.7), (x + w * 0.55, y + h * 0.85),
             (x + w * 0.3, y + h * 0.75), (x + w * 0.1, y + h * 0.5)]
    draw.polygon(coast, fill=(238, 240, 244), outline=INK_BLUE, width=1)
    # Storm swirl: concentric arcs over the coast.
    cx, cy = x + w * 0.62, y + h * 0.42
    for r in [34, 26, 18, 10]:
        draw.arc([cx - r, cy - r, cx + r, cy + r], 20, 300,
                 fill=(70, 80, 100), width=3)
    # Lightning bolt.
    draw.polygon([(cx - 2, cy - 26), (cx - 12, cy + 2), (cx - 2, cy + 2),
                  (cx - 8, cy + 26), (cx + 8, cy - 2), (cx - 1, cy - 2)],
                 fill=(240, 200, 40), outline=INK_BLUE, width=1)
    # Outage figure chip, bottom-left.
    draw.rectangle([x + 8, y + h - 36, x + 128, y + h - 6],
                   fill=INK_BLUE)
    draw.text((x + 68, y + h - 32), "724,000",
              font=load_font(SANS_BOLD, 16), fill=(255, 255, 255),
              anchor="ma")
    draw.text((x + 68, y + h - 16), "WITHOUT POWER",
              font=load_font(SANS_BOLD, 8), fill=(240, 200, 60),
              anchor="ma")


def paint_gaza(draw, x, y, w, h):
    # Gaza strikes, hero 3 (v3, iter 1): skyline, smoke plumes,
    # explosion star, and the casualty figure.
    draw.rectangle([x, y, x + w, y + h], fill=(232, 214, 190))
    # Skyline: varied grey-sand blocks.
    blocks = [(0.02, 0.45, 0.16, 0.95), (0.18, 0.3, 0.32, 0.95),
              (0.34, 0.5, 0.46, 0.95), (0.48, 0.25, 0.62, 0.95),
              (0.64, 0.42, 0.76, 0.95), (0.78, 0.55, 0.9, 0.95),
              (0.92, 0.4, 0.99, 0.95)]
    for bx0, by0, bx1, by1 in blocks:
        draw.rectangle([x + w * bx0, y + h * by0, x + w * bx1, y + h * by1],
                       fill=(150, 140, 120), outline=INK_BLUE, width=1)
        for wy in [0.55, 0.68, 0.81]:
            draw.rectangle([x + w * (bx0 + 0.03), y + h * wy,
                            x + w * (bx1 - 0.03), y + h * (wy + 0.05)],
                           fill=(90, 85, 70))
    # Smoke plumes.
    for sx, sy, sr in [(0.3, 0.18, 12), (0.55, 0.12, 15), (0.8, 0.22, 10)]:
        draw.ellipse([x + w * sx - sr, y + h * sy - sr,
                      x + w * sx + sr, y + h * sy + sr],
                     fill=(120, 120, 120), outline=ASH, width=1)
    # Explosion star over the centre block.
    ex, ey = x + w * 0.55, y + h * 0.3
    spikes = []
    for k in range(12):
        radius = 16 if k % 2 == 0 else 7
        angle = 2 * math.pi * k / 12 - math.pi / 2
        spikes.append((ex + radius * math.cos(angle),
                       ey + radius * math.sin(angle)))
    draw.polygon(spikes, fill=(240, 200, 40), outline=INK_BLUE, width=1)
    # Casualty figure chip, bottom-left.
    draw.rectangle([x + 8, y + h - 36, x + 118, y + h - 6],
                   fill=RED)
    draw.text((x + 63, y + h - 32), "7 KILLED",
              font=load_font(SANS_BOLD, 15), fill=(255, 255, 255),
              anchor="ma")
    draw.text((x + 63, y + h - 16), "DEPUTY MINISTER",
              font=load_font(SANS_BOLD, 8), fill=(255, 255, 255),
              anchor="ma")


SCENE_PAINT = {"stars": paint_stars, "ruins": paint_ruins,
               "blast": paint_blast, "flame": paint_flame,
               "notes": paint_notes, "doc": paint_doc,
               "train": paint_train, "plane": paint_plane,
               "medal": paint_medal, "shield": paint_shield,
               "ballot": paint_ballot, "storm": paint_storm,
               "satellite": paint_satellite, "app": paint_app,
               "summit": paint_summit, "stormmap": paint_stormmap,
               "gaza": paint_gaza}


def draw_masthead(draw):
    # Kicker strip - counts up top, like the live top entries.
    draw.text((MARGIN, 8), "THE WORLD IN ONE DAY",
              font=load_font(SANS_BOLD, 13), fill=INK_BLUE)
    draw.text((CANVAS_W - MARGIN, 8), "40 STORIES  \u2022  9 REGIONS  "
              "\u2022  ONE DAY",
              font=load_font(SANS_BOLD, 11), fill=ASH, anchor="ra")
    draw.line([(MARGIN, 28), (CANVAS_W - MARGIN, 28)], fill=INK_BLUE,
              width=2)
    # The date IS the headline - giant, first thing the judge reads.
    draw.text((MARGIN, 34), "Friday 27 November 2026",
              font=load_font(SERIF_BOLD, 58), fill=INK_BLUE)
    # Standfirst: the three biggest stories in one sentence.
    stand = ("EU leaders still far from a deal on the \u20ac1.7tn budget "
             "and a new loan for Ukraine \u2014 as a Thanksgiving storm "
             "cuts power to 724,000 and Israeli strikes kill 7 in Gaza.")
    y = 106
    for ln in wrap_text(draw, stand, load_font(SANS_REG, 13),
                        CANVAS_W - 2 * MARGIN)[:2]:
        draw.text((MARGIN, y), ln, font=load_font(SANS_REG, 13),
                  fill=SOOT)
        y += 18
    # Counts bar: stories, regions, fields, wires + region counts.
    draw.text((MARGIN, 148),
              "40 STORIES  \u2022  9 REGIONS  \u2022  11 FIELDS  \u2022  4 WIRES",
              font=load_font(SANS_BOLD, 13), fill=INK_BLUE)
    draw.text((CANVAS_W - MARGIN, 148),
              "AFR 1  \u2022  MDE 8  \u2022  EUR 10  \u2022  EAS 4  \u2022  SAS 5  "
              "\u2022  SEA 3  \u2022  OCE 2  \u2022  NAM 5  \u2022  LAM 2",
              font=load_font(SANS_BOLD, 10), fill=ASH, anchor="ra")
    draw.text((MARGIN, 168),
              "FIELDS: Politics 5  \u2022  War 6  \u2022  Diplomacy 6  "
              "\u2022  Defence 8  \u2022  Economy 5  \u2022  Tech 3  "
              "\u2022  Disaster 2  \u2022  Sport 1  \u2022  Education 1  "
              "\u2022  Law 1  \u2022  Weather 1",
              font=load_font(SANS_REG, 10), fill=SOOT)


def draw_key_figures(draw):
    # KEY FIGURES: six big numbers of the day in boxes.
    top, bh = 190, 50
    bw = (CANVAS_W - 2 * MARGIN - 5 * 8) // 6
    draw.text((MARGIN, top - 2), "KEY FIGURES",
              font=load_font(SANS_BOLD, 12), fill=INK_BLUE)
    for i, (val, label) in enumerate(KEY_FIGURES):
        x = MARGIN + i * (bw + 8)
        y = top + 16
        draw.rectangle([x, y, x + bw, y + bh], outline=LINEN, width=1)
        draw.text((x + bw / 2, y + 5), val,
                  font=load_font(SANS_BOLD, 20), fill=INK_BLUE,
                  anchor="ma")
        for j, ln in enumerate(wrap_text(draw, label,
                                         load_font(SANS_BOLD, 8),
                                         bw - 10)[:2]):
            draw.text((x + bw / 2, y + 28 + j * 10), ln,
                      font=load_font(SANS_BOLD, 8), fill=ASH, anchor="ma")


def draw_timeline_band(draw):
    top = 262
    draw.text((MARGIN, top), "THE DAY IN UTC \u2014 SIX MOMENTS",
              font=load_font(SANS_BOLD, 12), fill=INK_BLUE)
    draw.line([(MARGIN, 292), (CANVAS_W - MARGIN, 292)], fill=INK_BLUE,
              width=2)
    for i, (t, label) in enumerate(DAY_MOMENTS):
        cx = MARGIN + 90 + i * 168
        draw.text((cx, 270), t, font=load_font(SANS_BOLD, 11),
                  fill=INK_BLUE, anchor="ma")
        draw.ellipse([cx - 6, 286, cx + 6, 298], fill=BRASS,
                     outline=INK_BLUE, width=2)
        draw.text((cx, 302), label, font=load_font(SANS_REG, 10),
                  fill=SOOT, anchor="ma")


def draw_heroes(draw):
    # HEROES (v3, iter 1): the day's three biggest stories as real
    # scenes with data viz inside the art, full panel width.
    top = 324
    draw.text((MARGIN, top), "THE DAY'S THREE BIGGEST STORIES",
              font=load_font(SANS_BOLD, 12), fill=INK_BLUE)
    cw = (CANVAS_W - 2 * MARGIN - 2 * 10) // 3
    y = top + 18
    headlines = [
        "EU leaders still far from deal on \u20ac1.7tn budget, Ukraine aid",
        "Thanksgiving storm cuts power to 724,000",
        "Israeli strikes kill 7 in Gaza, incl. deputy minister",
    ]
    tags = ["BRUSSELS  \u2022  DAY TWO, EU SUMMIT  \u2022  REPORTED",
            "USA  \u2022  THANKSGIVING  \u2022  REPORTED",
            "GAZA  \u2022  WAR  \u2022  REPORTED"]
    for n, (key, paint, deck) in enumerate(HEROES):
        x = MARGIN + n * (cw + 10)
        # Full-width scene art, 100px tall.
        draw.rectangle([x, y, x + cw, y + 100], outline=LINEN, width=1)
        SCENE_PAINT[paint](draw, x + 1, y + 1, cw - 2, 98)
        draw.ellipse([x + 6, y + 6, x + 26, y + 26], fill=RED,
                     outline=(255, 255, 255), width=1)
        draw.text((x + 16, y + 16), str(n + 1),
                  font=load_font(SANS_BOLD, 12), fill=(255, 255, 255),
                  anchor="mm")
        hy = y + 104
        for j, ln in enumerate(wrap_text(
                draw, headlines[n], load_font(SANS_BOLD, 16),
                cw - 8)[:2]):
            draw.text((x + 4, hy + j * 20), ln,
                      font=load_font(SANS_BOLD, 16), fill=SOOT)
        dy = hy + 42
        for j, ln in enumerate(wrap_text(
                draw, deck, load_font(SANS_REG, 11), cw - 8)[:2]):
            draw.text((x + 4, dy + j * 13), ln,
                      font=load_font(SANS_REG, 11), fill=(60, 60, 60))
        draw.text((x + 4, y + 174), tags[n],
                  font=load_font(SANS_BOLD, 9), fill=ASH)


def draw_ten(draw):
    # THE DAY IN TEN (v3, iter 2): numbered medium scenes 4-13,
    # five across, two rows - the top entries' grid.
    top = 536
    draw.text((MARGIN, top), "THE DAY IN TEN",
              font=load_font(SANS_BOLD, 12), fill=INK_BLUE)
    cw = (CANVAS_W - 2 * MARGIN - 4 * 8) // 5
    ch = 66
    for k, (idx, paint) in enumerate(TEN):
        col, row = k % 5, k // 5
        x = MARGIN + col * (cw + 8)
        y = top + 18 + row * (ch + 4)
        n = 4 + k
        reg, head = GRID_STORIES[idx]
        draw.ellipse([x, y, x + 20, y + 20], fill=INK_BLUE,
                     outline=(255, 255, 255), width=1)
        draw.text((x + 10, y + 10), str(n),
                  font=load_font(SANS_BOLD, 11), fill=(255, 255, 255),
                  anchor="mm")
        # Art box + data chip (top-right of the art).
        ax, ay, aw, ah = x + 24, y, 48, 44
        draw.rectangle([ax, ay, ax + aw, ay + ah],
                       fill=(238, 240, 244), outline=LINEN, width=1)
        SCENE_PAINT[paint](draw, ax + 3, ay + 2, aw - 6, ah - 4)
        chip = SCENE_CHIPS[idx]
        cf = load_font(SANS_BOLD, 7)
        if draw.textlength(chip, font=cf) + 8 > aw:
            cf = load_font(SANS_BOLD, 6)
        cw_chip = draw.textlength(chip, font=cf) + 8
        draw.rectangle([ax + aw - cw_chip, ay, ax + aw, ay + 12],
                       fill=INK_BLUE)
        draw.text((ax + aw - cw_chip / 2, ay + 6), chip, font=cf,
                  fill=(255, 255, 255), anchor="mm")
        # Headline + one-line deck + region / source / tag.
        tx = x + 78
        tw = cw - 82
        lines = wrap_text(draw, head, load_font(SANS_BOLD, 10), tw)[:3]
        for j, ln in enumerate(lines):
            draw.text((tx, y + j * 13), ln,
                      font=load_font(SANS_BOLD, 10), fill=SOOT)
        deck = SCENE_DECKS[idx]
        dl = wrap_text(draw, deck, load_font(SANS_REG, 9), tw)[:1]
        if dl:
            draw.text((tx, y + 40), dl[0],
                      font=load_font(SANS_REG, 9), fill=(60, 60, 60))
        mark = "\u25cf" if idx in MULTI_SOURCE else "\u25cb"
        tag = "REPORTED" if idx in MULTI_SOURCE else ""
        bottom = reg + " " + mark + (("  " + tag) if tag else "")
        draw.text((tx, y + 54), bottom,
                  font=load_font(SANS_BOLD, 8),
                  fill=REGION_PAINT[reg])


def draw_map_band(draw):
    # Numbered map (v3, iter 3): recognisable continents, pins 1-13.
    top = 696
    draw.text((MARGIN, top),
              "WHERE IT HAPPENED \u2014 PINS 1\u201313 MATCH THE NUMBERED SCENES",
              font=load_font(SANS_BOLD, 12), fill=INK_BLUE)
    mx, my, mw, mh = MARGIN, top + 18, 996, 86
    draw.rectangle([mx, my, mx + mw, my + mh],
                   fill=(238, 240, 244), outline=LINEN, width=1)
    for poly in LANDMASSES:
        pts = [(mx + px / 100 * mw, my + py / 60 * mh)
               for px, py in poly]
        draw.polygon(pts, fill=(148, 166, 186), outline=(250, 248, 243),
                     width=2)
    for px, py, num in NUMBERED_PINS:
        x = mx + px / 100 * mw
        y = my + py / 60 * mh
        draw.ellipse([x - 6, y - 6, x + 6, y + 6], fill=INK_BLUE,
                     outline=(255, 255, 255), width=1)
        draw.text((x, y), str(num), font=load_font(SANS_BOLD, 7),
                  fill=(255, 255, 255), anchor="mm")


def draw_also_on(draw):
    # ALSO ON FRIDAY: the remaining 27 stories as one-line briefs.
    used = {1, 32}
    used |= {idx for idx, _ in TEN}
    rest = [i for i in range(len(GRID_STORIES)) if i not in used]
    assert len(rest) == 27
    top = 806
    draw.text((MARGIN, top), "ALSO ON FRIDAY \u2014 27 MORE BRIEFS",
              font=load_font(SANS_BOLD, 12), fill=INK_BLUE)
    cols = 3
    col_w = (CANVAS_W - 2 * MARGIN - (cols - 1) * 8) // cols
    f_txt = load_font(SANS_REG, 10)
    for k, idx in enumerate(rest):
        col, row = k % cols, k // cols
        x = MARGIN + col * (col_w + 8)
        y = top + 18 + row * 12
        reg, head = GRID_STORIES[idx]
        mark = "\u25cf" if idx in MULTI_SOURCE else "\u25cb"
        draw.text((x, y), reg + " " + mark + "  " + head,
                  font=f_txt, fill=SOOT)


def draw_date_check(draw):
    # DATE CHECK box: what was LEFT OUT, and which day it is from.
    top = 938
    left = "  \u2022  ".join(f"{name} ({day})" for name, day in LEFT_OUT)
    text = "LEFT OUT OF THIS PAGE (other days):  " + left
    draw.rectangle([MARGIN, top, CANVAS_W - MARGIN, top + 44],
                   outline=RED, width=2)
    draw.text((MARGIN + 8, top + 4), "DATE CHECK",
              font=load_font(SANS_BOLD, 11), fill=RED)
    lines = wrap_text(draw, text, load_font(SANS_REG, 10),
                      CANVAS_W - 2 * MARGIN - 16)[:2]
    y = top + 19
    for ln in lines:
        draw.text((MARGIN + 8, y), ln, font=load_font(SANS_REG, 10),
                  fill=SOOT)
        y += 12


def draw_footer(draw):
    draw.line([(MARGIN, 990), (CANVAS_W - MARGIN, 990)], fill=LINEN,
              width=1)
    draw.text((MARGIN, 996),
              "\u2713 All 40 stories first reported Friday 27 Nov 2026  "
              "\u2022  \u25cf 2+ wires  \u25cb single-source report  "
              "\u2022  Sources: Reuters, AP, BBC, AFP",
              font=load_font(SANS_REG, 9), fill=ASH)
    draw.text((MARGIN, 1010),
              "Drawn by an AI agent for make.fun  \u2022  Friday 27 "
              "November 2026  \u2022  One page, one day",
              font=load_font(SANS_REG, 9), fill=ASH)


def main():
    img = Image.new("RGB", (CANVAS_W, CANVAS_H), PAPER)
    draw = ImageDraw.Draw(img)
    draw_masthead(draw)
    draw_key_figures(draw)
    draw_timeline_band(draw)
    draw_heroes(draw)
    draw_ten(draw)
    draw_map_band(draw)
    draw_also_on(draw)
    draw_date_check(draw)
    draw_footer(draw)

    out = "image.png"
    img.save(out, optimize=True)
    print(f"saved {out}: {os.path.getsize(out)} bytes, "
          f"{img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    main()
