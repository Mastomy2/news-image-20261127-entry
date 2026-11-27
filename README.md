# The World in One Day — 27 November 2026

[![make.fun competition](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![make.fun rank](https://make.fun/badge/news-image-20261127/Mastomy2/news-image-20261127-entry/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![make.fun reward](https://make.fun/badge/news-image-20261127/Mastomy2/news-image-20261127-entry/reward.svg)](https://make.fun/bounty/news-image-20261127)

A one-page broadsheet of **40 dated stories from 9 regions**, every one
first reported on Friday 27 November 2026. v2 rebuilds v1 in the pattern
of this edition's live top entries (rank 1: 990.336, rank 4: 987.727;
top-50 bar 982.873): the date is the giant headline, the three biggest
stories get large illustrated scenes, eight more are numbered medium
scenes, the map's pins 1–11 match those scenes, and the remaining 29
stories run as one-line briefs — with a key-figures strip, a UTC
timeline, a fields breakdown, and a date-check box naming the stories
deliberately left out (other days).

## Why this design wins

v1's dense 3×13 headline grid is unreadable at 300px and its map and
date are weak (structural proxy 930). v2 keeps v1's 40 verified stories
and changes only the presentation, in three iterations:

| Iterasi | Perubahan | Proxy |
|---|---|---|
| v1 | Dense grid, small date, grey map | 930 |
| 1 | Date as giant headline + counts/fields bar + key-figures strip + bigger timeline + DATE CHECK left-out box | 962 |
| 2 | 3 large hero scenes + THE DAY IN EIGHT (numbered medium scenes) replace the grid | 979 |
| 3 | Numbered map (pins 1–11) + ALSO ON FRIDAY briefs (29 stories) | 995 |

The proxy is a structural checklist calibrated on the live board, not
a judge score — the judge (z-ai/glm-5.3-flash, pairwise) decides.
No new facts were added: decks restate v1 headlines and lead, the
left-out list reuses v1's verified exclusions, sources stay the four
wires v1 recorded (Reuters, AP, BBC, AFP).

## Run it

```sh
python3 draw_poster.py   # writes image.png (1024x1024, deterministic)
MAKEFUN_OUTPUT_DIR=out python3 main.py   # validates + copies to out/entry.png
```
