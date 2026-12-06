# Batch 1444: Box 708 documentary review

Visually checked **22** printed filings, Marshall E Shroyer
through Helen K Shynn, at `230/86/40/06`,
[p. 426 rows 10–31](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=426).
Preserve `W G Shuling` and the exact truncated `docume`
note on Helen's row. The printed data and row memberships
did not change; six existing identity-evidence annotations
were updated.

## Documentary decisions

- **W G Shuling / William G. Suhling Jr.** The [Virginia
  historic-register nomination, image 21](https://www.dhr.virginia.gov/VLR_to_transfer/PDFNoms/005-5329_Hanshill_2011_FINAL_NR_nomination.pdf#page=21)
  identifies the 8th Evacuation Hospital executive officer
  before OSS. The [unit history](https://www.med-dept.com/unit-histories/8th-evacuation-hospital/)
  reports a transfer from that Army unit to OSS while the
  unit was at Teano in early 1944. Publish the sequence as a
  qualified immediate military affiliation; the original
  order, effective date and intervening orders were not
  inspected. The [university collection inventory](https://arvasarchive.org/catalog/viu_repositories_7_resources_112_c144)
  locates Suhling's own recollections, not the transfer order.
  The specific **Suhling & Company** presidency remains
  supported by the 1939 VMI register transcription; [the
  state nomination's business discussion](https://www.dhr.virginia.gov/VLR_to_transfer/PDFNoms/005-5329_Hanshill_2011_FINAL_NR_nomination.pdf#page=20)
  corroborates the family-company context, not his term or
  an exact last civilian employer. The cadet listing is
  educational, not military unit service or employment.
- **Doosik Shynn.** [Park Young Hun's scholarly study](https://www.kci.go.kr/kciportal/landing/article.kci?arti_id=ART002743436)
  identifies Doo Sik Shynn (申斗湜) as editor in chief of
  *The New Korea* in 1938. The [National Institute of Korean
  History's account](https://contents.history.go.kr/mobile/kc/view.do?levelId=kc_o402110)
  independently names him among the Korean-language editors.
  The [1935](https://db.history.go.kr/modern/level.do?levelId=npsh_1935_07_25_v0001_0230)
  and [1937](https://db.history.go.kr/modern/level.do?levelId=npsh_1937_07_15_v0002_0080)
  newspaper index entries name the candidate, not his
  appointment or separation dates. The editorial role
  remains qualified because the wartime match is probable,
  not independently established. Nothing in these sources
  assigns the occupation to Helen K Shynn.
- **Shared and disagreeing identifiers.** The Box 708
  Kenneth D Shuckers and Box 688 Kenneth D Schuckers
  filings remain separate; the shared field and Army name
  disagreement establish no job for the Box 708 filing.
  The exact field for Emily L Shwetzer also points to a
  different given name. The candidate's late October 1945
  event supplies no pre-OSS chronology. No claim or
  affiliation was copied from either disputed card.
- **Exact Army comparisons.** Five full-name agreements from
  **eight** eligible exact fields, two disagreements and one
  miss. Nine filings yielded bounded literal leads, none
  saturated. Four dated civilian groupings supply no named
  employer. Marshall J Shumate's **September 3, 1941** intake
  precedes formal OSS, but neither an occupational role nor a
  personal transfer order was established. The Foreign Service
  notices for Bertha Shurtok and Rachel M Shugars are identity
  leads, not corroboration of earlier careers.

## Coverage and QA

Added **22** saved reviews, **11** affiliations and **11**
claims (**5** high; **6** medium), **24** citations and
**11** distinct documents. Two earlier affiliations and
six existing claims were revised. Re-importing did not
increase counts. SQLite integrity, foreign keys and the
automated **200-profile** stratified audit passed.

Box 708 dispositions: **9** identity reviews, **6** primary
archival reviews, **5** temporal reviews and **2** documented
earlier employer profiles. The checkpoint has **23,978**
linked printed rows and **23,930** profiles, **45,294** logged
attempts, **17,104** citations, **9,824** distinct documents
and **11,124** cases primarily awaiting archival review.
Verified named employer coverage is **824** profiles
(**3.4434%**); verified affiliation coverage is **2,247**
(**9.3899%**). Index linkage, logged attempts, first source
inspection and archival assessment each cover **100%**;
these do not establish that all cases are resolved.
See the [full coverage and disposition tables](research_coverage.md).

## Site and resume

The initial site build and test run hit the host's disk-space
limit. Removed only reproducible old public projections for
Batches 1378 and 1382; their manifests and database checkpoints
were retained. The regenerated site is staged, not deployed.
The live [Batch 1438 release](release_batch_1438.md) and
[Oil Companies share page](https://therealjameswilson.github.io/before-oss/oil-companies/)
were verified again.

The staged build contains **26,308** HTML files (**26,307**
indexed routes plus 404): one added, none lost. All **23,930**
profiles match the **26** shards, all **11** legacy redirects
and all internal links resolve, and **55,940** external URLs
were inventoried rather than individually fetched. The
verifier matched **67** assets (**206,867,811** bytes);
the privacy audit found no unexpected matches across
**26,380** artifacts. Manifest SHA-256:
`67081fa8e3f1219dfdb508293d67f0345e3bcf4aa23bbb2a9fcf06197b5bee23`.
Static type checking and all **1,592** Python tests passed
after retry. All **195** browser checks passed, including
**30** axe accessibility checks on desktop, phone, and tablet.

Replay using a private copy of the Batch 1443 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box708-closeout_batch-1444_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" audit-profiles --sample-size 200
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 709](../research/box709-opening_2026-12-06.md), **21**
filings, then the cumulative public release.
