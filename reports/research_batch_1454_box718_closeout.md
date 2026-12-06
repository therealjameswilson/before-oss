# Batch 1454: Box 718 documentary review

Reviewed **24** filings at `230/86/40/07`: [printed p. 431,
rows 35–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=431)
and [printed p. 432, rows 1–12](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=432).
The only printed rank is `Capt` for F A Slocum. The
original rows, normalized source fields and row-to-person
membership are unchanged. F A Slocum is not Tokutaro N Slocum.

## Findings

- **Tokutaro N Slocum:** The [North Dakota World War I
  roster](https://www.veterans.nd.gov/sites/www/files/documents/resource/S_0.pdf#page=195)
  and the OSS filing agree on the protected identifier. The
  roster gives student status at induction in February 1918,
  Battery B, 338th Field Artillery through April 1, and
  Company M, 328th Infantry through discharge in June 1919.
  [Densho](https://encyclopedia.densho.org/Tokutaro%20Slocum?format=api)
  describes Minnesota and Columbia study and later OSS work.
  The two records differ on birth year (1894 versus 1895);
  neither is selected here. The [National Park Service history](https://www.npshistory.com/publications/manz/hrs/chap9.htm)
  identifies his JACL-backed citizenship campaign and
  *Rafu Shimpo* editorial board work. A [dated War Relocation
  Authority photograph](https://encyclopedia.densho.org/sources/en-denshopd-i226-00022-1/)
  independently locates him at the JACL headquarters in 1942.
  The civic and editorial roles do not establish salary or
  uninterrupted tenure; no immediate OSS predecessor is claimed.
- **Lee A Slockbower:** The visually checked [October 1938
  Drew Acorn masthead](https://digitalcollections.drew.edu/DHSI/TheAcorn/1938/19381006-reduce.pdf#page=2)
  names him on the business staff. A [1941 alumnotes column](https://digitalcollections.drew.edu/DHSI/TheAcorn/1941/19410925-reduce.pdf#page=2)
  independently gives the same name, class and Army assignment.
  Newspaper participation is not campus payroll employment.
  The [railroad roster compilation](https://www.lhry.org/employees)
  is not independently linked to the alumnus or OSS filing.
  The indexed identity remains probable.
- **Michael Slauta:** The [Army Quartermaster history](https://history.army.mil/portals/143/Images/Publications/catalog/10-15.pdf)
  supports a wartime Quartermaster role, not its sequence
  relative to OSS or a prior civilian employer. The padded
  comparison missed; the documented wartime role is qualified.
- **Edward L Slepicka and A N Slotkin:** The Army data omit
  Slepicka's middle initial and expand Slotkin's matching
  initials to Aaron N. Exact protected matches and consistent
  names support the Army records. The student and
  secondary-school occupational categories name neither
  schools nor employers. Retain the original printed names.
- **Army checks:** **13** nonshared exact comparisons and **3**
  padded comparisons (all padded misses). The exact comparisons
  yielded **9** name agreements, the **2** just-described
  spelling/alignment cases and **2** misses. **12** filings
  had literal-name hits; no such hit alone establishes identity.
  Nine broad student or occupation categories are supported.
  Andrew J Slesicki's June 1946 Army event postdates formal
  OSS and does not support an earlier civilian or military role.

## Database audit

Added **24** saved attempts, **27** affiliations and **28**
claims (**2** confirmed, **12** high, **13** medium and **1**
conflicting). The review itself also upgraded the existing
Slocum identity claim. Counts remained stable after a second
import. SQLite integrity, foreign keys, unchanged original
fields and row links, and the 200-profile audit passed.

Box 718 dispositions: **12** temporal reviews, **6** primary
archival reviews, **5** identity reviews and **1** occupation
or affiliation finding. Cumulative: **45,551** attempts,
**17,380** citations, **9,931** distinct source documents,
and **10,955** primary archival reviews. **827** people
(**3.4559%**) have a verified named employer and **2,257**
(**9.4317%**) have a verified affiliation. All **23,978**
printed rows are linked; all **23,930** active profiles have
a logged attempt, a source inspection and an archival
assessment. These are coverage measures, not proof that all
pre-OSS histories are finished.

## Staged projection

**26,323** HTML files, **26,322** routes plus 404. No routes
were added or lost. All **23,930** profiles match the **26**
public shards, all **11** former routes resolve, and all
internal link checks passed. **56,018** external URLs were
inventoried, not all requested. Static type checks,
**1,646** Python tests and **87** selected browser checks
passed, including **30** accessibility checks across
phone, tablet and desktop.

All **67** manifest assets match (**209,002,662** bytes).
The independent privacy scan found **0** unexpected identifier
matches in **26,395** artifacts. Manifest SHA-256:
`a70f24eda0cb639c9cc59d0ff077d78edecec5f839490efed02d01542cd0a8a0`.
This is staged; [Batch 1452](release_batch_1452.md) remains
public until the next cumulative release.

Replay on a private copy of Batch 1453:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box718-closeout_batch-1454_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" audit-profiles --sample-size 200
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

The generator independently verifies the World War I match
with a local copy of the cited state PDF passed as
`--wwi-roster` and never emits the identifier.

Next: [Box 719](../research/box719-opening_2026-12-06.md), **7** filings.
