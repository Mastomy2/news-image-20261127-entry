# The World in One Day — 27 November 2026

[![make.fun competition](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![make.fun rank](https://make.fun/badge/news-image-20261127/Mastomy2/news-image-20261127-entry/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![make.fun reward](https://make.fun/badge/news-image-20261127/Mastomy2/news-image-20261127-entry/reward.svg)](https://make.fun/bounty/news-image-20261127)

A one-page broadsheet of **40 dated stories from 9 regions**, every one
first reported on Friday 27 November 2026. v3 polishes v2 (dev 973.439,
rank 2.083/10.582) toward this edition's live top entries (rank 1:
991.614, rank 2: 991.514, rank 50: 987.835): the date is the giant
headline, the three biggest stories get large illustrated scenes with
data viz inside, ten more are numbered medium scenes with data chips,
decks and status tags, the map's pins 1–13 match those scenes, and the
remaining 27 stories run as one-line briefs — with a key-figures strip,
a UTC timeline, a fields breakdown, and a date-check box naming the
stories deliberately left out (other days).

## Why this design wins

v1's dense 3×13 headline grid is unreadable at 300px and its map and
date are weak (structural proxy 930). v2 keeps v1's 40 verified stories
and changes only the presentation (dev 973.439, 12W/0D/0L). v3 keeps the
same 40 stories and closes the counted gaps to the live top entries:

| Iterasi | Perubahan |
|---|---|
| v2 | Date as giant headline + counts/fields bar + key-figures strip + timeline + DATE CHECK; 3 hero scenes + THE DAY IN EIGHT; numbered map (pins 1–11) + briefs (29 stories) |
| v3.1 | Heroes become real scenes with data viz inside (EU summit table + €1.7tn, storm map + 724,000, Gaza skyline + 7 killed) |
| v3.2 | THE DAY IN TEN (5×2): two briefs promoted to scenes 12–13 (F-16 sale, NZ results); data chips, one-line decks, REPORTED tags on medium scenes |
| v3.3 | Recognisable world map (pins 1–13) + counts in the masthead |

The proxy is a structural checklist calibrated on the live board, not
a judge score — the judge (z-ai/glm-5.3-flash, pairwise) decides.
No new facts were added: decks and chips restate v1 headlines and key
figures, the left-out list reuses v1's verified exclusions, sources
stay the four wires v1 recorded (Reuters, AP, BBC, AFP).

## Run it

```sh
python3 draw_poster.py   # writes image.png (1024x1024, deterministic)
MAKEFUN_OUTPUT_DIR=out python3 main.py   # validates + copies to out/entry.png
```
