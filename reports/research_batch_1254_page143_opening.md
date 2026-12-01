# Batch 1254: Page 143 opening

This checkpoint records **20** new first source inspections on page 143,
**19** cited findings (**11 high**, **8 medium**) and **15** Army identity
review decisions. **22 of 46** active profiles on the page now have a
documented first inspection.

- **Charles Henry Fenn:** The [CIA Studies in Intelligence
  article](https://www.cia.gov/resources/csi/static/oss-ho-chi-minh.pdf#page=3)
  and the [Irish Times obituary](https://www.irishtimes.com/news/odyssey-which-ended-in-west-cork-1.1145645)
  support Associated Press as his last documented civilian employer before
  his wartime Marine commission. They do not establish the exact last day
  at AP or an immediate transfer. The earlier freelance assignment for
  *Friday* is not treated as payroll employment.
- **Bonner Frank Fellers:** An [April 1942 State Department
  telegram](https://history.state.gov/historicaldocuments/frus1942v04/d80)
  directly identifies him as the U.S. military attaché in Cairo.
  The [National Diet Library finding aid](https://ndlsearch.ndl.go.jp/rnavi/occupation/MMA_23)
  and [Hoover chronology](https://oac.cdlib.org/findaid/ark:/13030/tf3s200303)
  document earlier military education and assignments. The July 1942
  chronology groups Army intelligence and OSS; the exact posting sequence
  remains qualified. No civilian employer was established.
- **Other findings and holds:** Nine Army cards support civilian
  occupational categories or student status, not named employers or
  necessarily the last role before OSS. Two exact-field Army records for
  the Dennis A. Felio comparison disagree; the agreeing card is retained
  provisionally and neither card’s occupation or date is attributed.
  The Charles D. and James C. Ferguson candidates are held for independent
  corroboration. Neither William P. Fenn’s education-sector lead nor
  Harold Ditmars Ferguson’s geology lead is assigned to the index filing.
  Saved newspaper pointers were not counted as inspected. No original
  A1-224 dossier was examined and no new oil-company employer was verified.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a documented first inspection | 23,724 / 23,933 |
| First-inspection gaps overall / page 143 | 209 / 24 |
| Profiles with verified employment or self-employment | 777 |
| Profiles with verified affiliation or status | 1,939 |
| Profiles assessed for archival follow-up | 23,735 |
| Citation records / unique source documents | 13,063 / 8,092 |

All **861** Python tests passed. Replay, SQLite integrity, foreign-key,
claim-level citation and protected-field checks passed. Exact research
status and claim-confidence totals are in the [coverage
report](research_coverage.md). First inspection does not mean that the
full research protocol is complete. This checkpoint did not rebuild or
update GitHub Pages.

Resume with the private Batch 1254 checkpoint:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 143 --limit 46
```
