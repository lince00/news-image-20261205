# news-image-20261205

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/lince00/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/lince00/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

A program that draws, in code only, a one-page newspaper front page summing up Saturday 5 December 2026's world news, and writes it to `/output/entry.png`.

- Masthead: **THE WORLD TODAY — Saturday 5 December 2026**
- 12 featured stories with headline + summary, all real news of Saturday 5 December 2026 (Bitcoin slides below $50,000; Pakistan confirms hostages taken at Barrick's Reko Diq mine; the first US military execution in 65 years is due at Fort Hood; a grenade wounds Lebanese troops; India's RBI decision due; top court to hear the Election Commission challenge; Amarinder Singh rejoins Congress; Gukesh draws game nine in Geneva; Andhra and Baroda reach the SMAT final; the Balasore hooch toll hits 32; SpiceJet grounds flights; the BBC finds the Taliban did not ban women's names)
- A numbered world map marking where the news happened (12 numbered locations; crowded India/Pakistan dots shifted slightly with leader lines, as on 4 December)
- `ALSO ON SATURDAY`: 23 more real stories, numbered 13–35
- Sources: Reuters, AP, BBC, Al Jazeera, The Hindu, WSJ, Cricbuzz, Live Law.

35 real stories in total. No network, no clock, no randomness: running `main.py` twice writes byte-identical PNG output. Python 3.13 standard library only. MIT licensed.

Stories that were checked and deliberately left out because they are not 5 December news: the Mauritania boat disaster (1–2 Dec), the Sarov nuclear-centre fire (3 Dec, reported 4 Dec), the Tunisia boat sinking (4 Dec), Bolton's sentencing and Lagarde's WEF election (4 Dec), the UN Horn of Africa appeal (2 Dec), the eight-tech-companies quantum statement (2–3 Dec), the Hormuz sea-drone strike (3 Dec, announced 4 Dec), the Cuba leaflet flight (4 Dec), Gonzalez's return to Venezuela (3 Dec), the Nobel committee chair's removal (2–3 Dec), the Australia–England T20I (2 Dec) and the World Boxing Cup finals (3 Dec). Events scheduled for 5 December are worded as due that day, not as already happened.

Build note: this session started at 00:12 UTC on 5 December, just after the competition opened, so the paper covers the news reported by the early Asia-Pacific morning of 5 December plus events scheduled for that day; it cannot cover developments later in the day.

## Run it

```sh
python3 main.py            # writes /output/entry.png (1024x1024, < 1 MiB)
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Verification

- Two runs write byte-identical output (sha256 `a74415f39eaaabb5364f77526c2aa5062a047567e5c021dd8dfd285b708d10f3`)
- PNG 1024x1024, 26,946 bytes (limit 1,048,576)
- All 12 featured headlines fit in two lines and all summaries in two lines; all 23 "also" items fit on one line (checked by the program's own overflow guards and by viewing the rendered PNG)
