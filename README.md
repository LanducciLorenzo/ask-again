# Ask again: does waiting for an AI answer make people ask for more?

A browser-based behavioural experiment (English and Italian) on reward uncertainty and waiting time when people ask a simulated AI assistant for information.

**Status:** in development. Not yet run with participants and not reviewed by an ethics committee, so the data it produces must not be used for publication.

## Research question
When an AI assistant "thinks" before answering, does the wait, combined with not knowing whether the answer will be good, make people keep asking, as uncertain rewards do in gambling?

## Hypotheses
- **H1:** people ask more often when answers are unpredictable than when they are predictable.
- **H2:** this difference is larger when the wait is long.

## Design
- **No real AI is used.** All answers were written in advance and scored.
- **Between subjects:** answers are either *predictable* (always worth 5 points) or *unpredictable* (half worth 0, half worth 10). Both pay 5 points on average.
- **Within subjects:** a short wait (2 s) and a long wait (20 s) before each answer, in counterbalanced order, with topics also counterbalanced.
- **Part 1 (learning):** 6 free answers on memory, each rated for usefulness and surprise, followed by ratings of eagerness and boredom while waiting.
- **Parts 2–3:** each request costs 5 points; participants ask as many times as they like (up to 18) or stop. The main measure is the number of voluntary requests.
- **Part 4 (extinction):** every answer is worth 0 points without warning, to see how quickly people stop.
- **Final questions:** general risk-taking and how often the participant uses AI chatbots.
- **Pilot mode** (`index.html#pilot`): participants rate a random set of answers, to check the "useful / surprising / flat" labels before the real study.

## Data
Nothing is sent to a server. At the end the participant sees a debrief and can copy or download a CSV with one row per answer (block, wait, answer type, points, decision time, ratings, condition).

## Analysis
`analysis.py` holds the analysis plan, written before any data. It needs numpy, pandas, scipy and statsmodels.

```
python analysis.py --simulate      # try it on invented data
python analysis.py data/*.csv      # analyse the downloaded files
python analysis.py --sample-size   # 426 people for an effect of d = 0.30
```

It leaves out people whose version was chosen by hand, because they were not assigned at random.

## Limits
The task records choices. It does not measure dopamine and says nothing about addiction.

## Run it
Open `index.html` in any modern browser. It is a single file with no installation needed.

## Credits
Research question and design choices: Lorenzo Landucci. Built with the help of AI coding tools.
