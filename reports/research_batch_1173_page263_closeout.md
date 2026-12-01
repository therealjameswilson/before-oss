# Batch 1173: page 263 closeout

All **46** printed entries on [page 263](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=263)
have individually recorded research dispositions. The batch adds **45**
first reviews and **23** cited claims (**13 high**, **10 medium**);
Conrad LaGueux already had a review. The [opening checkpoint](research_batch_1173_page263_checkpoint.md)
describes its 22 reviews separately.

## Findings and limits

- **Clinton A. Lageson** built bridges with the Civilian Conservation Corps
  before his wartime Army service, according to a
  [transcribed obituary](https://www.genlookups.com/mn/webbbs_config.pl/noframes/read/1856)
  that expressly names his later OSS appointment. The
  [North Dakota service register](https://www.veterans.nd.gov/sites/www/files/documents/resource/L.pdf#page=4)
  dates his Army entry at Fort Snelling to November 24, 1942. The protected
  fields differ by one digit; the unusual literal “A9?” is preserved.
  Neither claim names the immediate pre-OSS assignment or the final
  civilian employer.
- **Alan F. Laidlaw** is a candidate, not a settled identity. The [1939
  University of Minnesota forestry publication](https://doczz.net/doc/1861653/the-gopher-peavey-1939---department-of-forest-resources)
  records the Soil Conservation Service project biologist. The
  separately dated forestry degree establishes education, not a
  university job.
- Lieutenant-colonel **Roger Lafont** and **André Lafontaine** have
  qualified candidate histories. The first identifies earlier French
  military assignments; the second distinguishes a June 1943 Allied
  assignment from a later role expressly associated with OSS. The
  French finding aid corrects a mistyped dossier reference in an earlier
  compilation. Neither candidate is counted in default employer analytics.
- **Nick Lalich** has an earlier Army Signal Corps affiliation and an
  unnamed teaching job. The school identified after the war is not
  carried backward. **Marilyn Lahmer** was at Smith College as a
  student, not as its employee. An OSS award-board record for **Louis
  Lallou** identifies wartime assistance and gives no earlier employer.
- The name variants and two same-field pairs on this page remain separate.
  Negative matches are specific to the checked name and number comparisons;
  they are not proof that someone did not serve. Paper files were not reviewed.

Page dispositions: **3 completed**, **6 conflicts**, **13 identity
referrals**, **12 occupation-only**, and **12 archival referrals**.

## Coverage

| Measure | Count |
| --- | ---: |
| Linked original index rows | 23,978 / 23,978 |
| Active person profiles | 23,933 |
| Profiles with a recorded attempt | 22,786 (95.2075%) |
| Profiles with a verified named employer | 718 (3.0000%) |
| Profiles with a verified affiliation | 1,729 (7.2243%) |
| Profiles assessed for archival follow-up | 21,576 (90.1517%) |
| Profiles without a recorded attempt | 1,147 |
| Profiles requiring archival review | 11,741 |
| Citations / unique documents | 11,632 / 7,003 |

Whole-database claims: **2,105 confirmed**, **6,759 high**, **4,404 medium**,
**535 low**, **513 conflicting** and **5 unresolved**. See the
[coverage report](research_coverage.md) for full disposition counts.

## Resume

Use the private backup `research/backups/batch1173-page263-closed.sqlite`
in the active workspace. From a copy of the page 263 opening checkpoint:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page263-closeout_batch-1173_2026-11-30.json
```

Continue with page 264. The 1,147 profiles without a documented attempt
are not the only work remaining: identity referrals, incomplete protocols,
and physical-file review also remain open.
