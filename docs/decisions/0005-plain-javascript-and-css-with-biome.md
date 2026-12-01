# 0005: Plain JavaScript and CSS, checked with Biome

Date: 2026-12-02

## Context

The story page needs about 500 lines of JavaScript and 800 lines of CSS. The project has no build step and no runtime dependency, and a person must be able to read all the code that touches their logs. The foundation rules ask for a formatter and a linter for each language.

## Decision

1. Write the page in plain JavaScript and CSS, in `airecap/web/`, with no library and no build step. `airecap/page.py` inlines the files into `index.html`.
2. Format and lint the JavaScript and the CSS with Biome 2.6.9, pinned and run through `npx`, as the `web` check. Warnings fail the check.
3. Turn off one Biome rule, `style/noDescendingSpecificity`. The page styles the cards and its own views with scoped selectors, and the rule flags unrelated selectors that end in the same element.

## Alternatives

- Prettier with ESLint and stylelint: three tools and three settings files for two small files.
- A framework such as React: a build step, dependencies in the package, and code that a person cannot read in one sitting.

## Consequences

- The page runs from a `file://` address in each current browser, with no download.
- A change to the page needs Node.js for the `web` check, the same as the `markdown` and `spec` checks.
- Motion uses only `opacity` and `transform`, written by hand. [The cards document](../cards.md#the-page) holds the rules.
