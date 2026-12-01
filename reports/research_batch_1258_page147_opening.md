# Batch 1258: Page 147 opening

This checkpoint adds **19** first source inspections, **9** cited
findings (**4 high**, **5 medium**), and **15** Army candidate decisions.
Page 147 now has **19 of 46** profiles with a documented first inspection.

- **John Fistere:** [December 1942 trade
  reporting](https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1942/1942-12-28-BC.pdf#page=50)
  identifies CBS as his earlier employer and WNEW as his new employer,
  where he directed sales promotion. [September 1943
  Broadcasting](https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1943/1943-09-27-BC.pdf#page=16)
  reports his replacement at WNEW and explicitly names the Office of
  Strategic Services in Washington. [Radio
  Daily](https://www.worldradiohistory.com/Archive-Radio-Daily/RD-1943/RA-1943-09.pdf#page=86)
  describes the same move as civilian Army work, not a military
  commission. WNEW is the immediate predecessor; the exact transition
  day is unknown. The [architectural
  masthead](https://www.usmodernist.org/AF/AF-1935-01.pdf#page=125)
  documents John Cushman Fistere’s editorial career, but the uninitialled
  trade notices do not resolve the link to the separate John C. filing.
  The two originals remain separate and the jobs were not duplicated.
- **Barbara Page Fiske:** Her [Chicago Tribune
  obituary](https://www.chicagotribune.com/2007/10/22/barbara-page-fiske-1917-2007/)
  reports an English degree at Radcliffe before her own OSS administrative
  work in Washington. The degree year remains unverified. Radcliffe
  is recorded as education; later civic work does not identify a pre-OSS
  employer.
- **Army comparisons:** Six coded occupations are reported with their
  timing limits. Nine common-name hits on exact fields are held for a
  second independent identifier. The 1946 Lawrence Fiskum comparison
  does not establish earlier work. Clark Fitts’s rubber-goods category
  names no firm and is not an oil-company link. Saved newspaper pointers
  were not counted as inspected. No original A1-224 dossier was examined.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a documented first inspection | 23,813 / 23,933 |
| First-inspection gaps overall / page 147 | 120 / 27 |
| Profiles with verified employment or self-employment | 780 |
| Profiles with verified affiliation or status | 1,945 |
| Profiles assessed for archival follow-up | 23,822 |
| Citation records / unique source documents | 13,115 / 8,131 |

All **862** Python tests passed. Import and decision replay, SQLite
integrity, foreign keys, claim-level citations, the Fistere separation,
and protected-field checks passed. Exact confidence and status counts
are in the [coverage report](research_coverage.md). A first inspection
does not complete the research protocol. The public site was not
rebuilt or deployed with this checkpoint.

Resume with the private Batch 1258 checkpoint:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 147 --limit 46
```
