# 0002: Story cards at the level of the music recaps, with our own brand

Date: 2026-12-01

## Context

Version 1 of the cards used one dark style for all twelve cards: a big number, a small chart, and monospace labels. The owner compared it with the Apple Music Replay cards of 2026 and asked for the same level of design.
The first brief also says: give the product its own look, and do not copy the brand, colors, or layout of Spotify, Apple, or YouTube.

## Decision

1. Each card tells its value in one sentence, with the key values in white and bold, and a small icon tile next to the key value.
2. Each card has its own color world: a deep background, a light tint, and one accent.
3. The lower half of each card holds one large visual made from the person's own data. It fades into the background.
4. The summary card shows ten values in a fixed grid, each with an icon tile in the color of its card.
5. We keep our own name, header, colors, icons, and visuals. We use no music brand mark, no emoji set, and no photos.

[The cards document](../cards.md#look) gives the colors and the chart rules.

## Consequences

- The cards need more code for the visuals, in `airecap/cards.py`.
- A shared card is easy to read on a phone, because the sentence carries the value.
- The fixed order of twelve cards stays, so two recaps are still easy to compare.
