# What's New: how the tracking works

The site shows a What's New block on the home page (the encyclopedia as a whole), on each One Place Study page (that study only), and the full list at `/whats-new/`.

| File | What it is |
|---|---|
| `src/data/whats-new.json` | The published list. The site renders this. |
| `data/whats-new/tracker.json` | Working state: the last commit looked at, and one candidate for each change that reached `master` since. |
| `scripts/whats_new.py` | The only thing that writes either file. |

## The loop

1. `python scripts/whats_new.py harvest` reads the git log of `master` since the last harvest and files one candidate per commit. Housekeeping commits are skipped automatically.
2. `python scripts/whats_new.py list` shows what is pending.
3. For each change worth a line: `publish <id> --scope site --kind new --title "..." --summary "..." --href /path/`. Use `--also <id> <id>` when one line covers several commits. For the rest: `skip <id> --note "why"`.
4. Monthly: `edition YYYY-MM --covers "7 December 2026 to 5 January 2027"` before publishing that month's lines.
5. Between months, to call something out: `add --scope castle-dale --kind new --title ... --summary ... --href ... --publish`, then `touch`.
6. After `npm run build`: `python scripts/whats_new.py check` fails if the list is more than 40 days old or a published link has no page.

Scopes are `site` and a study slug (`castle-dale`). An entry can carry both, separated by a comma.

## Rules for a line

- Only what is live. Harvest reads `master`, so a candidate exists only after a merge.
- One plain sentence or two, written for a reader, not copied from the commit message.
- No named living people. Corrections say what was fixed, not who erred.
- Small repairs (links, alt text, citation format) are gathered into one line or skipped.
