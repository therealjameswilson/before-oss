# Batch 1428: Box 692 documentary review

Visually checked **34** filings on [printed p. 417, rows 12–45](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=417).
All are at `230/86/40/03`. The printed `no first n` notes
belong to Scory and Scott at rows 17–18; `British Ci`
is beside Herbert W. Scott (34), not Gordon Scott (33).
This corrects the opening note, not any printed/database field.
The spelling Dharles R. Scott is retained. No printed data,
memberships, or earlier claims were removed.

## Decisions

- **Patrick E. Scoleri.** The nonshared protected match dates
  Army intake to March 2, 1943. The [University of Genoa thesis](https://unire.unige.it/bitstream/handle/123456789/12510/tesi33178836.pdf?group=an&isAllowed=y&sequence=1#page=128)
  and the [historical roster](https://ossog.info/personnel.html)
  corroborate a compatible Scoleri in wartime OSS work documented
  in August 1944. They are context, not direct evidence for the
  intake date, initial OSS posting or civilian employer. The thesis
  section was inspected via indexed document text; direct retrieval
  from the university returned HTTP 403. No restriction was
  bypassed. The intake code lacks a verified label in the list consulted.
- **John W. Scoggin and Delbert Scott.** Exact cards record
  October 1943 and July 1945 intake, respectively. Both give the
  official student category, without a school, employer or end
  of enrollment. Neither date identifies a first assignment.
- **Carl A., George H. and James M. Scott.** Separate exact
  cards support a railroad clerks category at Carl's October
  1942 reserve entry, a combined filling-station/parking-lot
  category at George's October 1943 intake, and embalmers and
  undertakers at James's January 1944 intake. None identifies
  a business. George H.'s card adds a documented Sr. variant,
  not a correction to his printed name or proof that he worked
  for an oil company. The [Independence directory holding](https://www.slcl.org/research-learn/genealogy/city-directories/missouri-excluding-st-louis-city-and-county)
  is a follow-up lead only.
- **Repeated filings.** The three Edward F. Scott and two
  Marianne Scott records remain separate in their existing
  possible-duplicate groups. One Edward F. exact lookup missed;
  the others do not inherit his number or the sergeant's grade.
  Missing names and initials alone do not establish a career.

Seven exact comparisons yielded **6** matches and **1** miss.
Four padded short comparisons missed. **20** bounded literal
queries found candidates and **2** saturated. The two records
missing first names were not searched by surname alone.
Unbridged literal leads were not used for employment claims.

## Coverage and validation

Added **34** reviewed attempts and **11** affiliations and claims
(**6** high, **5** medium), with **24** claim-source links
and **9** citation records. The Box dispositions are **14**
identity review, **6** temporal review, and **14** primary
archival review. Replay was idempotent. SQLite integrity and
foreign keys passed. **6** existing evidence assessments
were refined without changing original fields or memberships.

All **23,978** printed rows remain linked to **23,930** active
profiles. Documented attempt, source inspection, and archival
assessment coverage are **100%**. The checkpoint has **44,895**
attempts, **16,711** citations, and **9,651** distinct documents.
Verified named employers remain **821** (**3.4308%**);
verified affiliations remain **2,222** (**9.2854%**).
**11,367** profiles have primary archival-review status. See
[confidence and disposition counts](research_coverage.md).

The static build has **26,273** HTML files, including **23,930**
direct profiles in **26** shards and **11** legacy redirects.
The separate index inventory has **26,272** routes plus a
stand-alone 404 page; no route was lost. All internal links
resolve. **55,798** external URLs were inventoried, not all
fetched. **67** manifest assets matched (**203,857,281** bytes);
the protected-identifier scan found no unexpected matches in
**26,345** artifacts. Manifest SHA-256:
`ef25b85e33258cbc54b59024bf9162a00adf4941e0e6eb699c29a6aeb0eda175`.

The Python suite ran **1,531** tests with one checkpoint-dependent
skip; **4** tests in the affected module passed separately with
the populated checkpoint. The automated 200-profile audit and
type checks passed. All **90** selected browser checks passed:
**9** Box 692, **12** Box 691 regression, **33** core,
**6** analysis and **30** axe checks. The first build ran out
of scratch space; the verified rerun removed only reproducible
local build output after retaining the earlier manifest and
route inventory. No data was dropped. GitHub Pages still serves
the independently rechecked [Batch 1424 release](release_batch_1424.md).

Replay on a private copy of the Batch 1427 database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box692-closeout_batch-1428_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 693](../research/box693-opening_2026-12-06.md), **5** filings.
