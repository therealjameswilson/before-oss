# Batch 1378: Box 642 documentary review

Reviewed **32** printed filings linked to **32** profiles at archival
location **230/86/39/03**: p. **390** rows **16–46**, and p. **391** row
**1**. Safe-column images confirmed the box boundaries, the literal
suffixes, and the notes `French`, `also Cpl` and `Record`. The notes
do not independently identify a nationality, appointment, or employer.

## Findings

- **Atherton Richards's immediate government assignment.** The
  [Office for Emergency Management handbook, image 71](https://www.govinfo.gov/content/pkg/GOVPUB-PR32_400-272047ac9380087c028e8ef11451a17f/pdf/GOVPUB-PR32_400-272047ac9380087c028e8ef11451a17f.pdf#page=71)
  and [Treasury memorandum of February 13, 1942, numbered p. 143](https://upload.wikimedia.org/wikipedia/commons/3/39/Volume_496%2C_February_12_%E2%80%93_February_13%2C_1942_-_DPLA_-_56c86d66db5ba64d9002f03164bf29a5.pdf#page=161)
  independently identify him as **Deputy Coordinator of Information**.
  The [National Archives chronology](https://www.archives.gov/research/military/ww2/oss/timeline)
  dates formal OSS creation to June 13; an [archival guide, reel 1,
  frame 0184](https://pq-static-content.proquest.com/collateral/media2/documents/11212.pdf#page=20)
  identifies him as an OSS correspondent by August 8. The evidence
  strongly bounds the succession, but does not date his personal
  transfer order or establish his exact first day of duty.
- **Last civilian employer.** The [FBI file summary, image 16](https://vault.fbi.gov/William%20J%20Donovan%20/William%20J%20Donovan%20Part%2002/at_download/file#page=16)
  documents Richards's Hawaiian Pineapple Company presidency in its
  account of Donovan's 1941 recruitment. The company remains his
  last documented civilian employer **before COI**; it no longer
  occupies the immediate pre-OSS slot. The old claim ID stays in the
  private audit trail as superseded. Neither payroll separation nor
  the exact career-transition date was inferred.
- **Earlier roles.** A [signed December 29, 1928 agreement](https://data.capitol.hawaii.gov/sessions/session2008/Testimony/HB2323_TAC-WLH_LATE_02-11-08_.pdf#page=17)
  identifies him as **treasurer of Territorial Hotel Company, Limited**.
  The [ranch history](https://www.kahua-ranch.com/our-legacy.html)
  and [state preservation nomination](https://dlnr.hawaii.gov/shpd/files/2019/07/HI_Hawaii_RonaldKamehamehaokahaeHawaiivonHoltResidence_StateRegister_Revised_052019.pdf#page=11)
  support **Kahuā Ranch co-founder and financial backer**, not ranch
  manager. Neither corporate affiliation establishes pay or continuous
  employment. The [Paniolo Hall of Fame biography](https://www.hicattle.org/paniolo-hall-of-fame/inductees/joseph-atherton-richards)
  supports the complete name **Joseph Atherton Richards**, 1915
  Wesleyan graduation and separate First World War Army service.
  The Congressional Record nomination is corroboration only.
- **Army cards.** Eleven exact-field, same-name cards support dated
  Army intake or Reserve enrollment; two predate formal OSS. Eight
  historical occupational categories were verified. None names a
  civilian employer, and neither Reserve card establishes activation.
  Two same-name cards postdate OSS; a different-name card and a
  shortened-field same-name lead did not support an early-career
  claim. Six eligible comparisons returned no hit. Code 999 and
  two occupational labels without a sufficiently verified mapping were
  not used to assign work.

## Checkpoint and verification

Added **32** reviewed attempts, **24** affiliations, **24** claims,
and citations to **10** additional distinct documents (**23** net
citations). Box outcomes: **19** archival-review profiles, **11**
temporal-review profiles, **1** conflict and **1** verified-employer
workflow status. No new named employer from this box changed the
verified-employer count.

All **23,978** printed rows remain linked to **23,932** active profiles.
All active profiles have a recorded attempt, source inspection and
archival assessment, with **43,654** logged attempts in total.
**810 / 23,932** have a verified named employer (**3.3846%**);
**2,130 / 23,932** have a verified affiliation (**8.9002%**).
**11,924** remain in archival-review status. The database holds
**15,631** citations to **9,118** distinct documents. See
[coverage details](research_coverage.md) for counts by status and
claim confidence. Logged attempts are not proof of completed histories.

SQLite integrity, foreign keys, unchanged printed fields and person
links, and repeat import passed. The 200-profile audit passed seven
checks. Seven staged profiles passed direct content tests. Python
discovery ran **1,330** tests with one database fixture skipped there
and passed separately. The staged public projection contains
**16,208** claims and **67** verified assets totaling **195,798,972**
bytes. No unexpected full service identifiers appeared across **69**
scanned artifacts. Staged manifest SHA-256:
`ef58d6aec20946a12c14a0e342791db77d1ae2cb88a6663ba19053f18a5531cf`.
Batch 1378 was staged, not deployed.

Replay the [reviewed bundle](../research/evidence-box642-closeout_batch-1378_2026-12-05.json)
against a private copy of the preceding checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box642-closeout_batch-1378_2026-12-05.json
```

Resume Box **643**: **38** filings on printed p. **391**, rows **2–39**.
