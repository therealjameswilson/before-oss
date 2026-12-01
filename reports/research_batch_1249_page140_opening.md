# Batch 1249: Page 140 opening

This checkpoint adds **19** documented first source inspections and
**11** cited findings (**6 high**, **5 medium**), including **2** verified
named employers. Page 140 now has documented first inspections for
**22 of 46** profiles. The remaining **24** are still in the first-inspection
queue. A first inspection is not a completed prehistory.

- **Irving Fajans:** The [Tamiment acquisitions
  account](https://albavolunteer.org/wp-content/uploads/2019/11/Volunteer2006-december-lowres.pdf#page=9)
  identifies his stock-clerk job at Macy’s, Department Store Employees
  Union organizing, Spanish Civil War service, and later transfer from
  U.S. Army infantry into OSS in Italy. The [7th Infantry Regiment
  roster](https://worldwartwoveterans.org/wp-content/uploads/2020/08/7th-Infantry-Regiment-3rd-Infantry-Division.pdf#page=12)
  agrees with the name and Second Lieutenant grade. The transfer is
  separate from the earlier job; no source reviewed names his last
  civilian employer or exact subunit at transfer.
- **Oscar Falnes:** The [NYU finding
  aid](https://findingaids.library.nyu.edu/archives/mc_135/) dates his
  history-faculty appointment at Washington Square College to 1927.
  A [1940 newspaper
  notice](https://oregonnews.uoregon.edu/lccn/sn90066132/1940-08-02/ed-1/seq-2/ocr/)
  corroborates the faculty role. NYU reports a 1941 leave for wartime
  intelligence but calls the destination OSS; the [National Archives
  timeline](https://www.archives.gov/research/military/ww2/oss/timeline)
  dates formal OSS creation to June 1942. The NYU employment is secure
  without identifying his immediately prior OSS affiliation.
- **Army comparisons:** Twelve exact protected-field hits yielded
  six civilian categories without employers, one residual category
  without a specific occupation, and five different-name conflicts. Of
  the six occupational categories, only Jack Farash’s August 1941 entry
  securely predates OSS creation. Two pairs of similar indexed surnames
  were not merged. The four saved newspaper leads for these reviews
  were not counted as inspected. No original A1-224 personnel dossier
  was examined.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a documented first inspection | 23,606 / 23,933 |
| First-inspection gaps overall / page 140 | 327 / 24 |
| Profiles with a verified named employer | 775 |
| Profiles with a verified affiliation or status | 1,926 |
| Profiles assessed for archival follow-up | 23,623 |
| Citation records / unique source documents | 13,003 / 8,050 |

Both imports were replayed without duplicating the 19 attempts or 12
candidate decisions. SQLite integrity, foreign keys, citation support
and protected-field checks passed. See the [coverage
report](research_coverage.md) for confidence and status totals. This
checkpoint does not update the deployed public snapshot. All **860**
Python tests passed.

With the private Batch 1249 checkpoint selected:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 140 --limit 46
```
