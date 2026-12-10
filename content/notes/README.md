# Notes

Each Markdown file in this folder becomes a page at `mattrenfro.com/notes/<file-name>/`.
Publishing is automatic: add or edit a file on GitHub, commit to `main`, and the site updates in about a minute.

## Start a new note

1. Copy `_example-note.md` to a new name, for example `salesforce-flow-tips.md` (lowercase, dashes, no spaces).
2. Change the header and write below it.
3. Commit. To keep a note private while you work on it, add `draft: true` to its header.

## Header

```
---
title: My note title
date: 2026-12-09
summary: One sentence shown on the cards and in search results.
tags: Salesforce, Flows
---
```

## Formatting that works

- `# Heading`, `## Smaller heading`, `### Smaller still`
- `**bold**`, `*italic*`, `` `inline code` ``
- Lists with `-` or `1.`
- `> quotes`
- Links `[text](https://example.com)` and images `![description](/assets/image.png)`
- Fenced code blocks: put three backticks and a language on a line, then the code, then three backticks

Files that start with an underscore (`_`) and this README are never published.
The Notes section appears on the home page by itself once the first note exists.
