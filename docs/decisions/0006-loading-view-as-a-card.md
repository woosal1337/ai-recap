# 0006: The loading view is a card

Date: 2026-12-02

## Context

The first loading view was a centered icon tile, a title, a thin progress bar, and small grey text on black. The owner called it generic: it shared nothing with the cards, which he rated as the right level.
Index holds few splash screens, and its screenshots need a login, so only the records of three references were usable: a full-bleed color splash (MonoDesk), and two typographic pages on mesh gradients (Luma, Clay).

## Decision

1. The loading view uses the frame, the type, and the ring of the cover card. It has no separate layout, no icon tile, and no bar.
2. The ring of 365 days is the progress. Each lit day grows a ray, and a white tick leads.
3. One sentence in the voice of the cards gives the stage and a live count, with the same icon tile and bold value as a card.
4. During a long read, the card blends through the color worlds of the cards, at most one change in 2.6 seconds. Before the story starts, it blends to the colors of the cover card.
5. At the end, the cover card takes the place of the loading card, and its rays start at once from the same ring.
6. The error view is a card too. The controls are one translucent capsule. The all-cards view leads with large type.

## Consequences

- The page has one visual system. A person sees the first card form out of the loading view.
- Colors change on the loading card, next to `opacity` and `transform`. The card uses registered custom properties for this. Reduced motion turns the color travel off.
- The page script reads the ring geometry from the ticks that `year_ring` in `airecap/cards.py` writes, so the geometry has one source.
