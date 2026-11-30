# Batch 1132 — page 222 opening checkpoint

The printed name columns were visually checked. With Jacob Coleman
Hurewitz's first review and the already researched Frank V. Huston,
**2/46** entries on page 222 have an attempt and **44** remain.

[Columbia's memorial](https://www.columbia.edu/cu/mei/hurewitz.shtml)
places Hurewitz in graduate history study in 1936 and in wartime OSS
service. [Osamah Feisal Khalil's dissertation](https://escholarship.org/content/qt0t00c8pw/qt0t00c8pw_noSplash_21b5adc559a8085febfafe359eac169e.pdf)
cites Hurewitz's own recollection: a spring 1942 qualifying examination,
draft into the Army Signal Corps, and later OSS recruitment.
[Muzaffer Şenel's reference entry](https://islamansiklopedisi.org.tr/hurewitz-jacob-coleman)
also distinguishes the academic and Army pathways. The official Army
record independently matches the printed name and protected comparison
field and dates Army entry to **December 26, 1942**. The graduate
affiliation and earlier military service are recorded separately; the
exact OSS transfer, a last civilian employer and a prewar Columbia job
are not asserted. Columbia dates his teaching to 1950.

Working coverage: **23,978/23,978** index rows linked;
**21,068/23,933 (88.0291%)** active profiles with a saved attempt;
**664 (2.7744%)** with a verified named employer; **1,511** with
a verified affiliation; **19,799 (82.7268%)** assessed for archival
follow-up, including **11,364** specifically requiring it.
**2,865** profiles await a first attempt. This checkpoint is local.

Resume from `batch1132-page222-opening-verified.sqlite` or replay into a copy
of the page 221 closing database:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page222-opening_batch-1132_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1132_page222_opening.csv
```
