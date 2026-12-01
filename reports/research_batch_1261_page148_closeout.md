# Batch 1261: Page 148 first-inspection closeout

This checkpoint records **26** first inspections. Every one of the
**45** active profiles represented by the **46** printed rows on page
148 now has a documented first inspection. No additional employer or
earlier assignment was verified in this closeout. Manly Fleischmann's
civilian and Navy findings remain in the [page 148 opening report](research_batch_1260_page148_opening.md).

- **Howard O. Flake:** The only literal Army Reserve card records an
  October 1942 entry and a student category. Neither end of the nine-digit
  index field can be trimmed to give an exact match. An exploratory
  deletion at either of two positions does give the card's field, but
  that is not an independently verified correction. The printed field,
  grade and both original records remain unchanged.
- **The Fleming and Flemming filings:** Four separate profiles remain
  for the two Brooks K. spellings and the two John E. spellings. Brooks
  K. Fleming's exploratory shorter-field lookup did not match the Army
  card. Eighteen literal John E. Fleming cards and two John E. Flemming
  cards require independent identification before any prior role can be
  assigned.
- **Richard Fleischer:** The [Disney career
  biography](https://d23.com/walt-disney-legend/richard-fleischer/) and
  [trade almanac](https://www.worldradiohistory.com/Archive-International-Television-Almanac/1989/International-Television-%26-Video-Almanac-Whos-Who1989.pdf#page=104)
  place the film director at RKO-Pathé in 1942. Neither links him to
  OSS. The uninitialled indexed person was not assigned the director's
  employer. The same standard holds for the [Rockdale High School
  yearbook](https://resources.finalsite.net/images/v1650356522/rockdaleisdnet/md3o7x5ngfuvidvxwmwl/TheLair1955.pdf#page=118)
  entry for Carroll Fleming and the later nursing-history co-author
  Eileen C. Flanagan.

Saved newspaper pointers were not counted as inspected. No original
A1-224 personnel dossier was examined.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a documented first inspection | 23,885 / 23,933 |
| First-inspection gaps overall / page 148 | 48 / 0 |
| Profiles with verified employment or self-employment | 781 |
| Profiles with verified affiliation or status | 1,946 |
| Profiles assessed for archival follow-up | 23,890 |
| Citation records / unique source documents | 13,140 / 8,148 |

The **48** remaining first-inspection gaps are on pages 149 (**45**)
and 303 (**3**). All **862** Python tests passed. Import replay
preserved exactly **26** distinct reviews; SQLite integrity, foreign
keys and protected-field checks passed.

A documented first inspection is not a completed research protocol.
The [coverage report](research_coverage.md) gives exact confidence and
status counts. This checkpoint was not deployed to the public site.

Resume with the private Batch 1261 SQLite checkpoint:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 149 --limit 46
```
