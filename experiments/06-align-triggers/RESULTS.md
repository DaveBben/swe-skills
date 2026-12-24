# Results: does align load when it should?

Run on 2026-12-24. **The new description handled 74 of 75 phrases correctly (98.7%), above the 95% bar.** The old one handled 66 (88.0%).

| | Old (2.2.0) | New (2.2.1) |
|---|---|---|
| Should load | 31/40 | 39/40 |
| Should not load | 35/35 | 35/35 |
| **Total** | **66/75** | **74/75** |
| Tuning phrases, not counted | 20/24 | 24/24 |

* **The old description missed short requests that sound ready to build,** such as "add search" and "let staff clock in and out from the app". The session went straight to code.
* **The one miss left** is "make it work well on phones". Both descriptions miss it.

`per-phrase.csv` has every phrase.

## Decision

New description shipped in 2.2.1.
