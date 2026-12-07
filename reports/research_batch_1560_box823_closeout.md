# Batch 1560: Box 823 documentary review

Reviewed **34** printed filings at **230/86/43/01**,
p. 495 rows **3–36**. The Army comparison recovered
**13** cards at **12** filing positions, including a
discordant card at one position. Three further
comparisons missed. Literal-name discovery returned
leads for **18** filings; none reached its cap.

- **Richard Weil Jr.** The [March 1943 Summit Herald](https://www.digifind-it.com/summit/DATA/newspapers/herald/1943/1943-03-18.pdf#page=15)
  records leave from L. Bamberger & Co. and an Army
  commission for OSS service. The leave establishes
  the transition, not permanent resignation; earlier
  Macy's employment and study remain distinct.
- **Robert J. Weiler.** The [May 1944 OSS board report](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=54)
  identifies the filed officer and records Army entry,
  recruitment in Cairo and civilian teaching. The
  school is unnamed. Ordnance at the interview is
  not treated as proof of his exact unit at transfer.
- **George Weiner.** The [same OSS report](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=53)
  identifies the second filing by its officer field
  and documents federal and radio work without ordering
  them. The name Federal Works Administration is
  retained as reported; the [contemporary federal record](https://www.govinfo.gov/content/pkg/SERIALSET-10457_00_00-002-0187-0000/pdf/SERIALSET-10457_00_00-002-0187-0000.pdf#page=43)
  distinguishes the Federal Works Agency from component
  administrations. No bureau or radio employer is
  inferred. The separate enlisted filing is not assigned
  this employer.
- **Guido G. Weigend.** A [scholarly biographical dictionary](https://www.degruyterbrill.com/document/doi/10.1515/9783110968545-063/pdf#page=20)
  documents secretarial and typing work for the
  Estonian consul in Sofia in 1938–39. Chicago study
  and the disagreement over degree chronology remain
  separate. The threat of a draft does not establish
  German military service.

Both Morris Weil, Daniel J Weiner and George Weiner
filing pairs remain separate. Eleven occupational
observations no longer carry artificial civilian end
dates. Box outcomes: **10** identity review, **12**
occupation-only, **9** chiefly archival and **3**
verified employer. Source rows and links did not change.

## Verification and continuation

The evidence bundle reproduced byte for byte. Two
independent imports matched across **10** tables.
Reimport did not duplicate attempts. Six outside-box
comparisons, SQLite integrity and foreign keys, **1,820**
Python tests and a **200-profile** structural audit passed.

[Coverage](research_coverage.md): **23,978** rows
linked to **23,930** active profiles with a recorded
source inspection and archival-need assessment each.
The checkpoint contains **48,468** attempts, **850**
verified-employer profiles (**3.5520%**), **2,396**
verified-affiliation profiles (**10.0125%**), **9,950**
chiefly archival profiles, **19,510** citations and
**10,844** distinct source documents. Source inspection
is not a claim of terminal research or physical access.

Named employment or self-employment claim counts
before public filtering: **112** confirmed, **1,215**
high, **423** medium, **13** low, **8** conflicting,
and **2** unresolved.

Resume from `research/backups/batch1560-box823-audited.sqlite`.
SHA-256: `6d79d1626e470a440af6d0136096eaec2bb3b9c8cc88d0014a8623c6d4dc80d0`.
Next: [Box 824](../research/box824-opening_2026-12-07.md).

```sh
python3 -m oss_research --db PATH_TO_PRIOR_CHECKPOINT_COPY import-reviewed-evidence \
  research/evidence-box823-closeout_batch-1560_2026-12-07.json
```
