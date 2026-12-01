# Batch 1191: page 281 closeout

All **46** [original rows](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=281)
have separate profiles and a source-reviewed outcome beyond earlier
library discovery. The [documentary checkpoint](research_batch_1191_page281_documentary.md),
Army review and closeout record **47 follow-ups** (**46** second
attempts and **one** third attempt) and **17 cited claims** (**6 high**,
**11 visibly qualified medium**). The number of people with a first
recorded attempt does not change in this batch.

- [Princeton](https://www.princeton.edu/~ferguson/Old_files/colls1.htm.back)
  documents two roles for **William Wirt Lockwood** at the **American
  Council of the Institute of Pacific Relations** before and during
  early wartime. The parent organization remains separate and is
  linked on the Council page. The exact 1943 transition to Army OSS
  service is not determined.
- [Robert B. Loftfield's oral history](https://econtent.unm.edu/digital/api/collection/nmhhc/id/18/download#page=5)
  separates Harvard study from unnamed summer factory work and
  places OSS-associated research before his reported 1944 draft.
  The matching Army card records March 1945. It corroborates
  identity but does not establish these are the same event. No
  new employment or overriding date was inferred from the Army code.
- The [Nebraska alumni record](https://www.huskeralum.org/s/1620/bp23/interior.aspx?gid=1&no_cookie=1&pgid=493&sid=1620)
  places **Francis R. Loetterle** in the class of 1940. A [participant
  interview](https://www.latimes.com/archives/la-xpm-1987-11-29-mn-25253-story.html)
  independently corroborates the distinctive name and OSS service.
  Neither earlier employment nor a specific degree discipline is adopted.
- A [memorial](https://clubrunner.blob.core.windows.net/00000000727/en-ca/files/homepage/andy-loher-s-life/Andyobit8-30-2010v2.pdf#page=1)
  describes earlier airport and Signal Corps work for **Andrew L.
  Loehr**. The original prints **ndrew L. Loehr**. The candidate
  evidence is qualified; neither the printed name, jurisdiction of
  the 1939 work nor the date of a later OSS appointment is resolved.
- The four **Loconto/Loeb** originals remain separate. The Army
  card names Max Loeb; the identical field on the Patsy W. Loconto
  and Robert D. Loeb rows does not transfer work to them. The
  lieutenant Max Loeb has a different field.
- The [Director's Office roll list](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/directors-microfilm-roll-list.pdf#page=13)
  gives a pull pointer for **Lois Lombard** but no career date. The
  **Fritz Loenholdt** report on El Salvador is separately dated 1953;
  it is not earlier work, even though the Cornell finding aid places
  it in a folder headed by an earlier date range.

The **18** Army candidate decisions comprise **11 accepted** (including
the Loftfield identity comparison only), **5 held**, and **2 rejected**.
Page outcomes: **26 identity referrals**, **12 occupation or non-
employer affiliation outcomes**, **5 archival referrals**, **2
conflicts**, **1 documented earlier employer**. No physical file was
examined.

| Measure | Count |
| --- | ---: |
| Linked original index rows | 23,978 / 23,978 (100%) |
| Active profiles | 23,933 |
| Recorded research attempt | 23,509 (98.2284%) |
| Verified named employer | 734 (3.0669%) |
| Verified affiliation | 1,789 (7.4750%) |
| Assessed for archival follow-up | 22,307 (93.2060%) |
| Awaiting first attempt | 424 |
| In progress | 984 |
| Archival-review disposition | 11,860 |
| Possible duplicate groups | 717 |
| Citations / distinct evidence documents | 12,060 / 7,322 |

Whole-database claims: **2,112 confirmed**, **6,859 high**, **4,561
medium**, **535 low**, **513 conflicting**, **5 unresolved**.
SQLite integrity, foreign keys, **792 Python tests**, the 200-profile
structural audit, and **78 browser checks** passed, including **30
accessibility checks**. The site verified **23,933** matching direct
profiles and internal links across **25,882 HTML pages**. **54,407**
external URLs were inventoried, not all fetched. All **67** manifest
assets matched locally, with zero unexpected full protected identifiers
across **25,954 public artifacts**.

## Resume

Use private `research/backups/batch1191-page281-final.sqlite`, or replay
on a copy of the [documentary checkpoint](research_batch_1191_page281_documentary.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page281-army_batch-1191_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1191_page281_army.csv
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page281-closeout_batch-1191_2026-12-01.json
```

Continue from the [page 282 opening checkpoint](research_batch_1192_page282_opening.md).
Further historical work is still needed after an identity, conflict
or archival referral.
