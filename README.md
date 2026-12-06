# Data center electricians, explained

What it takes to become an electrician who builds or runs data centers, what the work is really like, which certificates matter, who employs these electricians, how employers recruit and train them, and how fast they leave.

**Read it here:** https://wilsonwu-ai.github.io/data-center-electricians-explained/

By Wilson Wu, an operator who studies AI engineering and screens small businesses to buy.

## The story in three parts

- **Situation.** AI data centers are pulling hard on electricians. I had saved 26 TikTok videos of people talking about this work and wanted to know which of their claims are true. I am not an electrician.
- **Task and action.** Six questions: what it takes, what the work is like, where else the skills go, who employs these electricians, how employers recruit and train them, and how fast they churn. I transcribed the videos and counted their themes, then ran six research tracks and checked every figure against its source.
- **Result.** Most data center electricians build rather than run sites: they work for electrical contractors on projects that end, while a smaller group of salaried technicians keeps finished sites running. The way in is a paid apprenticeship of four to five years, about 8,000 hours on the job, then a state license; there is no "data center electrician certification". The pay is real and the weeks are long. Electrical contractors, testing firms, owners and facility managers all hire, and the biggest owners have announced money for training. No source measures churn for data center electricians, so the page shows eight measures that each cover part of the picture, and says which TikTok claims hold up.

The page is written for two readers at once. Every section opens with its answer and a box called "The simple version"; most also have a "Go deeper" box for readers who want the detail.

## How the numbers were checked

- **The videos.** 26 videos from one saved TikTok collection. 17 were transcribed with Whisper, an open-source speech-to-text model, and 9 from TikTok's own captions, because their Whisper text failed a check against those captions. Themes were counted by code; the transcripts stay private because they are the creators' own words, and no creator is named on the page.
- **The research.** Six research tracks collected 252 claims, each with a number, a quote and a source page. Code saved 124 of the 126 source pages and looked for every number and quote on the saved copy: 200 matched.
- **The second check.** A separate reviewer re-read the 46 claims that did not match exactly, the one claim whose page could not be saved and a random 6 that did match, working only from the saved page: 49 confirmed, 3 corrected, 1 flagged as out of date. Five specific claims from the videos were traced to an original source.
- **The ledger.** 245 facts collected for this page plus 45 checked in earlier research. Every number on the page carries an id that links to its source at the bottom of the page. `data/facts_public.json` lists every fact with its source and check status; `data/method.json` holds the counts above.

## What is in this repository

| Path | What it holds |
|---|---|
| `content/` | The copy, one markdown file per section |
| `templates/` | The page template, the figure partials and the stylesheets |
| `data/site_spec.json` | The numbers behind every figure, each with its fact id |
| `data/sources.json` | The source list the page prints, generated from the fact ledger |
| `data/facts_public.json` | Every fact: claim, figure, date, source, link and check status |
| `figures.py` | Renders the figures from `data/site_spec.json` (static HTML and CSS) |
| `build.py` | Copy, figures and sources into `docs/index.html` |
| `docs/` | The built site that GitHub Pages serves |

## Rebuild the page

Python 3 and the `markdown` package are all the build needs.

```bash
pip install markdown
python3 figures.py   # data/site_spec.json -> templates/figures/*.html
python3 build.py     # content, figures and sources -> docs/index.html
python3 -m http.server --directory docs 8000
```

The build stops if a citation has no source row, if a figure or copy slot is left empty, or if a banned dash character appears.

Educational only. Not career, legal or investment advice. Licensing rules differ by state and change over time, so check with your state licensing board. Figures come from the public sources listed, as of 6 December 2026.

I'm a certified Anthropic partner.
