## Context

The recap reads private logs and must run with one command on the person's machine. [Decision 0001](../../../docs/decisions/0001-local-python-and-headless-chrome.md) records the stack: Python with the standard library, and a local headless Chrome for the PNG cards.

## Decisions

1. **One reader per tool.** Each reader gives the same reply records: time, model, session, agent, folder, speed, token counts, and tool calls. The numbers and the cards never read a log file.
2. **JSON between the numbers and the cards.** `recap.json` holds everything the cards show. The cards can be rendered again from it without a second pass over the logs.
3. **One markup for the page and the PNG cards.** Each card is a 1080 by 1920 section. The page shows the same sections at 30 percent size. Chrome renders each section alone to a PNG.
4. **A fixed sequence.** Twelve cards in one order. A missing value shows a dash, so two recaps line up.
5. **A scored AI type.** Each type has one trait and one line, and the card shows the five traits. A reader sees why the type won.

## Design references

- The data-visualization method of the `dataviz` skill: form first, emphasis for one peak, one hue for magnitude, and the palette validator. The amber ramp passes the ordinal checks on the ink surface.
- Index search on 2026-12-01 for "dark terminal data readout year in review story cards" and for "calendar heatmap and stat tile". Both matches were weak. Hancore (a terminal-style portfolio) was the only taste reference. No component or font came from Index, because the cards use system fonts and load nothing.
- The music recaps, for the structure only: a big number first, top-5 lists, a type card, and a summary card. [The cards document](../../../docs/cards.md) gives the sources and the rules.

## Risks

- Claude Code removes old transcripts, so a recap can cover only part of the year. The cover card shows the months that hold logs.
- The spend can differ a lot from the real bill on a subscription. Each spend card says so.
- A large log folder takes 1 to 3 minutes to read. The command prints a line before it starts.
