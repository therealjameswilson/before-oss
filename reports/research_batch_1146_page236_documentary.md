# Batch 1146 — page 236 documentary and Storrs follow-up

This checkpoint adds **12** first reviews on printed page 236 and
one second review for Cleveland H. Storrs (printed p. 451). Together
with the [opening checkpoint](research_batch_1146_page236_opening.md),
**18 of 46** people on page 236 now have individually recorded first
reviews. Two cases are conflicts, two have an occupation-only result,
three need chronology review, and 11 still need identity review.
The remaining **28** are in the first-review queue.

- **Ross A. Jones:** A nonshared protected field and initialed name
  agree with the March 10, 1942 Army record. Civilian code 7-83
  documents mechanic or repair work not elsewhere classified in the
  national codebook (physical p. 177). It names no employer, trade
  specialty, unit, or job start. A different same-name Army entry
  was not joined.
- **Ruth L. Jones:** The printed auxiliary identifier agrees with
  the May 22, 1943 Army entry after accounting for the hyphen
  convention, with corroborating name, auxiliary grade and branch
  codes. Record the Women's Army Auxiliary Corps status as a
  qualified affiliation, separately from the civilian stenography
  or typing code (1-37, physical p. 171). The
  [1942 statute](https://www.govinfo.gov/content/pkg/STATUTE-56/pdf/STATUTE-56-Pg278.pdf#page=1)
  establishes the auxiliary's legal context; it does not date her
  duties or transfer. No posting, later WAC entry, civilian employer,
  immediate predecessor, or individual date of OSS entry is inferred.
- **Loyd E. Jones** and **William M. Jones Jr.** have substantive
  name conflicts with the Army rows retrieved using their protected
  fields. Neither gets a borrowed occupation. Eight other exact
  field candidates, including the indexed corporal Joseph P.
  Jones and staff sergeant Robert E. Jones, lack an additional
  identity bridge and remain held. The original ranks and spelling
  are unchanged.
- **Cleveland H. Storrs:** The
  [Yale bulletin transcription](https://doczz.net/doc/4300983/1949-1950-obituary-record-of-graduates-of-yale-university)
  gives his full name, wartime intelligence service as an OSS major,
  and his presidency of the Oil Reclamation Company of Oklahoma in
  1923–1927. The [Medford notice](https://oregonnews.uoregon.edu/lccn/sn97071090/1950-02-01/ed-1/seq-1/)
  independently matches the full name, rank and wartime intelligence
  service, not the oil work. Two other dated roles from the bulletin
  are separately recorded: investment-firm vice president in 1927–1931
  and a corporate board chair beginning in 1941. The board title is
  an affiliation, not a payroll or immediate-predecessor claim. All
  three are medium-confidence; the
  [archived Yale scan](https://web.archive.org/web/20220817092740/http://mssa.library.yale.edu/obituary_record/1925_1952/1949-50.pdf)
  was located but not compared. The oil-company role is marked
  qualified, not counted as a verified named employer in the analytics.

## Auxiliary candidate recovery

The opt-in Army comparison now distinguishes printed `A` prefixes
from reconstructed prefixes for bare six-digit fields. It checks
names, auxiliary grade and branch, and cross-page field reuse before
saving candidates. The pinned bulk-file scan found **37 distinct
matching fields out of 89** explicitly prefixed fields considered,
plus **22** name agreements under the separately reported reconstructed
comparison. Only Ruth's printed-prefix match was adjudicated here.
Four of the other printed-prefix leads are on people without a first
review. No person was marked researched just because the scan found
a candidate. The replay file appended the **37** printed-prefix
candidate rows and one separately recovered ordinary Army candidate;
existing candidate and attempt payloads were preserved.

## Coverage and verification

| Measure | Count |
| --- | ---: |
| Printed index rows linked | 23,978 of 23,978 |
| Active person profiles | 23,933 |
| Profiles with a saved research attempt | 21,671 (90.5486%) |
| Profiles awaiting a first attempt | 2,262 |
| Verified named employer | 671 (2.8037%) |
| Broader verified affiliation evidence | 1,561 (6.5224%) |
| Assessed for archival follow-up | 20,404 (85.2547%) |
| Requires archival review status | 11,462 |
| Possible duplicate groups / people with conflicts | 716 / 647 |
| Citation entries / unique source documents | 10,654 / 6,294 |

Across all claim types, the checkpoint has **2,099 confirmed**, **6,451
high**, **4,076 medium**, **531 low**, **509 conflicting** and **5
unresolved** claims. These are not employer counts. SQLite integrity,
foreign keys and public-export redaction checks passed, as did all
**600 Python tests**. The public projection kept the Army conflicts
unassigned and did not convert Jones's two observations to an immediate
role or civilian employer. The local Oil Companies projection returns
**17** people at **17** firms, including Storrs as a qualified entry.
The deployed site remains the previous **16-person** release.

## Resume

Use the private `batch1146-documentary-storrs.sqlite` checkpoint.
To replay into a copy of the opening checkpoint:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-adapter-checkpoints research/adapter_attempt_checkpoints.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page236-documentary_batch-1146_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1146_page236_documentary.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-storrs-early-work_batch-1146_2026-11-30.json
```

Continue with the **28** first reviews on page 236 and the separate
auxiliary follow-up queue. A case with a saved attempt still needs
the full review protocol before it can be considered complete.
