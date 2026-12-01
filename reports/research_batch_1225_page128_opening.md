# Batch 1225: Page 128 opening

The first **16** of the **42** remaining inspection gaps on page 128
now have documented source reviews. The batch compared all **14**
pinned Army protected-field hits for the page, reviewed independent
career records, and added **12** cited findings: **9** high confidence
and **3** qualified. The team did not open any physical personnel
folder or use the authenticated Catalog API.

- **Dana B. Durand:** [Walter E. Houghton’s acknowledgment](https://api.pageplace.de/preview/DT0400.9780300194289_A23633844/preview-9780300194289_A23633844.pdf#page=11)
  identifies Durand as a colleague on Harvard College’s Board of Tutors
  in History and Literature, and a January 1940 letter corroborates his
  Harvard affiliation. The sources do not give his exact tenure or
  establish that Harvard was his last employer. His earlier student
  records are separate findings, not evidence of employment.
- **Alfred V. du Pont:** the [Historic American Buildings Survey](https://tile.loc.gov/storage-services/master/pnp/habshaer/de/de0300/de0387/data/de0387data.pdf#page=11)
  documents the **Massena and du Pont** architectural partnership from
  1929 and a commission that opened in 1940. Contemporary reporting
  places Alfred du Pont of Wilmington in OSS. His firm is neither its
  clients nor an earlier company referred to only in shorthand in the
  survey. The final civilian employer remains open.
- **Kenneth V. Dunlevy:** the [wartime OSS board proceedings](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=66)
  report that he entered active duty from the **Signal Corps Enlisted
  Reserve Corps** and was assigned to OSS the same day, July 28, 1943.
  The [National Park Service](https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm)
  independently identifies Kenneth V. Dunlevy as an OSS radio operator.
  The board’s published OCR differs by one digit from the protected
  field shared by the original index and the Army reserve card.
  The discrepancy is unresolved, and the claim remains high confidence,
  not confirmed. His earlier machine-shop category names no employer.
- **Unresolved comparisons:** the Richard Dunlop memoirist’s reported
  chronology does not agree with the matched Army card. Harold V. Dunn
  and Leonard A. Dunn still need independent identifying evidence;
  Vernon G. Dunn’s protected-field hit records a different name;
  Maurice Durand’s earlier probable assessment is retained. No
  employment or training was assigned from these uncertain comparisons.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Profiles with a documented source inspection | 23,069 |
| Profiles still lacking a first documented inspection | 864 |
| Uninspected profiles on page 128 | 26 |
| Profiles with verified named employers | 761 |
| Profiles with verified affiliations or status | 1,867 |
| Profiles assessed for archival follow-up | 23,118 |

The [coverage report](research_coverage.md) records the research-status
and claim-confidence breakdown. No original rows were changed, no
identities were merged, and the two newly established named workplaces
do not add to the oil-company directory. All **854** Python tests
passed with non-failing SQLite resource warnings. SQLite integrity and
foreign-key checks passed. The public site still serves Batch 1220; the
current research checkpoint was not built or deployed.

Resume with the private Batch 1225 checkpoint as `CHECKPOINT`:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 128 --limit 26
```
