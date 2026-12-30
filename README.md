# Sanju Samson IPL career: contextual scoring and match-winning contributions

**Full interactive study:** https://www.cricketdream.in/research/sanju-samson-ipl-career

Original CricketDream Research, 30 December 2026. IPL 2013–26.
This is a reproducible descriptive study, not a causal or predictive model.

| Measure | Finding |
| --- | --- |
| Official IPL runs and balls | 5,181 / 3,671 exactly reconciled |
| 2020 scoring rate | 158.9 vs 119.9 matched (+39.0 pts) |
| 2026 scoring rate | 165.6 vs 171.9 matched (−6.3 pts) |
| 2026 conditional 95% gap interval | −33.3 to +12.4 |
| 2026 venue-matched subset | +0.9 pts, 252 of 288 balls |
| 2026 total from three not-outs | 303 of 477 |

Every season's batting totals reconcile with official IPL sources. We evaluate
season/phase/role fixed-reference gaps, alternative phase-only and venue
comparisons, conditional innings bootstrap, role splits, first-ten balls,
actual team outcomes, player-of-match awards, high-surplus wins and
sensitivity to removing the largest innings. The full study explains why
a high-score innings can be valuable even when the scoring rate is not
above its contextual baseline.

## Reproduce

Download the three corresponding JSON ZIP archives from
[Cricsheet](https://cricsheet.org/downloads/). The archived inputs were
retrieved 29 December 2026; hashes in INPUT-CHECKSUMS.txt identify the
exact snapshot, so later changes may cause different output.
Do not substitute unavailable records.

```sh
python3 code/analyze.py /path/to/archives ./reproduced
python3 code/validate.py /path/to/archives ./reproduced
python3 code/summarize.py ./reproduced
diff -u data/innings.csv reproduced/innings.csv
diff -u data/benchmark-cells.csv reproduced/benchmark-cells.csv
diff -u data/opening-peers-2026.csv reproduced/opening-peers-2026.csv
diff -u data/summary.json reproduced/summary.json
```

See METHODS.txt for methodology and official source ledger. The data
contain information from Cricsheet, licensed under ODC-BY 1.0. Raw upstream
archives are not redistributed. No images of players are included.

© 2026 CricketDream Research. Original editorial analysis, text and charts
reserved. Third-party data and its license remain unaffected. Code is
shared for reproducibility; no blanket brand license is asserted.
