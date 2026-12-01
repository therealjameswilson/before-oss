# Batch 1224: Page 127 closeout

The final **15** profiles on page 127 received documented first source
inspections. All **46** separately printed rows now have linked source
reviews. This batch added **19** source citations (16 newly counted
distinct documents) and **no** employment, affiliation, or military
claims. No physical personnel folder was opened.

- **James H. Dunaway Jr.** has a same-name [wartime Army lead in the
  Wilkesboro municipal register](https://wilkesboronc.org/images/documents/Finance/Cemetery-List-of-Burials_11-05-2025_Sorted-by-Last-Name-Alphabetic.pdf#page=2).
  The unnumbered OSS index row cannot select that veteran, and a
  different James Howard Dunaway in a 1931 University of Texas record
  cannot establish the Wilkesboro candidate's prior education or work.
- **Lloyd A. Dunbar** appears in a [Kentucky association directory](https://digitalcommons.wku.edu/cgi/viewcontent.cgi?article=2002&context=theses#page=156),
  which does not name an employer or establish a link to OSS. Its date
  heading as transcribed is later than the bound thesis title page;
  the separate original directory should be checked before dating the
  membership. No teaching post is assigned.
- **Alice C. Duncan:** the reachable official OCR passage names Alice
  A. Duncan; the page image was inaccessible. Five saved Washington
  newspaper pointers for **Robert D. Duncan** and one Oakland, Maryland
  pointer for **William G. Dunham** timed out. All seven newspaper
  candidates remain unreviewed at image level. The index, Army
  comparisons, and independently accessible sources for those profiles
  were inspected; failed newspaper requests were not counted as
  inspections.
- The two **Joe B. Duncan** and two **Russell Duncan** filings remain
  separate. Neither the similarity between **Joseph P. Dunkley** and
  **Joseph P. Dunckley** nor a comparison-only leading zero for
  **Vincent A. Duncan** establishes identity. The dossier requests
  record what corroboration is needed for each person.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Profiles with a documented source inspection | 23,053 |
| Profiles still lacking a first documented inspection | 880 |
| Uninspected profiles on page 127 | 0 |
| Uninspected profiles on page 128 | 42 |
| Profiles with verified named employers | 759 |
| Profiles with verified affiliations or status | 1,862 |
| Profiles assessed for archival follow-up | 23,104 |

The [coverage report](research_coverage.md) gives exact dispositions and
claim-confidence counts. A source inspection is not completed research,
and incomplete dossiers remain open. SQLite integrity, foreign keys,
and protection of page 127 service fields were checked. All **854**
Python tests passed, with non-failing SQLite resource warnings. This
checkpoint was not built or deployed to the public site.

Resume from the private Batch 1224 checkpoint. With it as `CHECKPOINT`:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 128 --limit 42
```

The page 128 name and protected-field comparisons have been generated
from the pinned Army release. Among those 42 profiles, 13 have one exact
protected-field hit whose name markers agree and one has a conflicting
name. These are review leads, not findings or new inspection counts.
