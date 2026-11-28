# The World in One Day — 27 November 2026

[![make.fun competition](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![make.fun rank](https://make.fun/badge/news-image-20261127/Mastomy2/news-image-20261127-entry/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![make.fun reward](https://make.fun/badge/news-image-20261127/Mastomy2/news-image-20261127-entry/reward.svg)](https://make.fun/bounty/news-image-20261127)

A one-page broadsheet of **40 dated stories from 9 regions**, every one
first reported on Friday 27 November 2026. v4 rebuilds v3 (dev 972.784,
rank 3.321/12.889 — below the top-50 bar 988.363) to close the 8 counted
gaps to the live top entries (rank 1: 992.116, rank 50: 988.363): the
date is the giant headline, the three biggest stories get large
illustrated scenes with data viz inside, ten more are numbered medium
scenes with data chips, decks and status tags, the map's pins 1–13
match those scenes, and the remaining 27 stories run as one-line
briefs — with a key-figures strip, a UTC timeline, a fields breakdown,
and a date-check box naming the stories deliberately left out (other
days).

## Why this design wins

v1's dense 3×13 headline grid is unreadable at 300px and its map and
date are weak (structural proxy 930). v2 keeps v1's 40 verified stories
and changes only the presentation (dev 973.439, 12W/0D/0L). v3 keeps the
same 40 stories and polishes the presentation (dev 972.784 — no gain
over v2, rank 3.321/12.889).
v4 goes further: it reselects the stories to the day's consensus set.

| Iterasi | Perubahan |
|---|---|
| v2 | Date as giant headline + counts/fields bar + key-figures strip + timeline + DATE CHECK; 3 hero scenes + THE DAY IN EIGHT; numbered map (pins 1–11) + briefs (29 stories) |
| v3.1 | Heroes become real scenes with data viz inside (EU summit table + €1.7tn, storm map + 724,000, Gaza skyline + 7 killed) |
| v3.2 | THE DAY IN TEN (5×2): two briefs promoted to scenes 12–13 (F-16 sale, NZ results); data chips, one-line decks, REPORTED tags on medium scenes |
| v3.3 | Recognisable world map (pins 1–13) + counts in the masthead |
| v4.1 | Medium scenes rebuilt art-above-text (full-width art, headline + 2-line deck + source line); map moves into the also-on row, bottom-right |
| v4.2 | Per-story sources + status tags (OFFICIAL / CONFIRMED / REPORTED / CLAIM / ON RECORD) on all 13 pictured stories + HOW SURE legend in the footer; every source verified by web search (see SOURCES.md). Two factual corrections: Estonia rail→road border, EU summit "Day two" removed |
| v4.3 | Hero set reselected to the consensus heroes (NZ final count 65/130 seat arc, China CSI 300 +4.2% chart, Pacific Archer disabled off Hormuz); EU summit demoted to a medium; 6 consensus stories added as mediums (155 drones, Kenya cult verdict, Bill 21, Malinin 114.81, DWP cyber incident, Mexico DEA tip line); 6 weakest briefs + ADIZ (a 24 Nov story) + MITRA SHAKTI dropped — total stays 40; counted region pills under the subhead; key figures swap in the three new hero numbers |

The proxy is a structural checklist calibrated on the live board, not
a judge score — the judge (z-ai/glm-5.3-flash, pairwise) decides.
Decks and chips restate headlines and key figures; every source is
named in SOURCES.md with its search evidence; the left-out list reuses
v1's verified exclusions plus the ADIZ story (24 Nov).

## Run it

```sh
python3 draw_poster.py   # writes image.png (1024x1024, deterministic)
MAKEFUN_OUTPUT_DIR=out python3 main.py   # validates + copies to out/entry.png
```
