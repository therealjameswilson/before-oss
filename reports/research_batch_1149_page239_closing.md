# Batch 1149 — page 239 closeout

**46 of 46** printed rows on page 239 now have individually saved
research outcomes. Following the
[Francis Kalnay opening review](research_batch_1149_page239_opening.md),
this checkpoint adds 45 first reviews, not just search dispatches.
Neither the original index rows nor the person count changed. Some
cases still need in-person records to resolve names or chronology.

## Evidence decisions

- **Karl W. Kalassay:** The [Senate payroll image](https://www.govinfo.gov/content/pkg/GPO-CRECB-1941-pt4/pdf/GPO-CRECB-1941-pt4-13.pdf#page=15)
  lists him as **assistant clerk in the Press Intelligence
  Division, Office of Government Reports, on December 31, 1940**.
  The original table's ditto mark follows the assistant-clerk
  title. His expanded name and later documented OSS/CIA career
  support identity. The payroll establishes earlier employment,
  not his hire date, last civilian job, or a transfer into OSS.
  The [OGR record-group guide](https://www.archives.gov/research/guide-fed-records/groups/044.html)
  records an institutional transition; it is not proof that he
  moved with the organization.
- **Mendel S. Kaliff:** A [trade obituary](https://amusementtoday.com/backissues/AT-April-2016-LoRes.pdf)
  reports an Army commission and later OSS assignment. The
  [March 1943 St. Mary's alumni-service list](https://texashistory.unt.edu/ark:/67531/metapth842205/m1/4/)
  corroborates service by that date, not an exact commission or
  transfer date. The Army pathway is qualified. [Kaliff Insurance](https://kaliff.com/history)
  dates his entry into the firm to **after** the war; it is not
  counted as his pre-OSS employer.
- **George Kaloudes:** An [OSS field report forwarded in February 1945](https://www.elia.org.gr/userfiles/pdf_archieve/1945%202-2045%20Ionian%20Islands%2C%20Corfu%2C%20Erikoussa%2C%20Othon%CE%BFi%2C%20EDES%2C%20EAM-ELAS%2C%20Guerrillas%2C%20Metaxas%2C%20British%2C%20Ekonomou%2C%20%5B48%20pgs%5D%20226-210-WN7690.pdf)
  describes the recruiting contact arising from interest in a boat
  he used. It is context for the identity and recruitment, not
  evidence of fishing, paid maritime employment or naval service.
- **Army evidence:** **21 of 24** exact field comparisons reached
  an Army record; the **three** optional padded comparisons reached
  none. **15** case records were accepted as attributable Army
  observations and **six** remain probable candidates. The accepted
  observations include **14 civilian categories** and **one Army
  entry without an interpreted civilian occupation** (Spiros H.
  Kaleyias). Four observations predate formal OSS creation; the
  other 11 are qualified and do not establish individual
  pre-OSS timing. No civilian code supplies an employer or a
  military specialty. The [original codebook](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf)
  distinguishes, for example, civilian sailors/deckhands from the
  U.S. Navy, outside-factory shoemaking from factory work, and
  motor-vehicle mechanics from other repair work. Aaron D.
  Kaminstein's Army observation is retail management; the
  [Register of Copyrights biography](https://www.copyright.gov/about/registers/kaminstein/kaminstein.html)
  is for Abraham L. Kaminstein and is not assigned to Aaron.
- **Identity boundaries:** The original image retains Medard K.
  **Kalich** and Lieutenant Medard **Kalick** as separate rows in
  Box 388. The Army spelling and the [local paper's index](https://musserpubliclibrary.org/local-history-genealogy/birth-marriage-death-index/?pg=K)
  point to Kalick but do not resolve the other field or directly
  document the commission. James **Kalexatos** (Box 388) and James
  K. **Alexatos** (Box 9) share a protected field, but neither row
  nor the Denver archive documents why there are two filings.
  They are held for comparison, not merged or counted twice as
  verified employment. The pre-OSS work leads for other unlinked
  names are held; no candidate occupation was promoted on name
  alone, and no printed document was corrected in place.

## Coverage and verification

| Working measure | Count | Coverage |
| --- | ---: | ---: |
| Printed rows linked | 23,978 / 23,978 | 100% |
| Profiles with a saved research attempt | 21,837 / 23,933 | 91.2422% |
| Verified employer | 675 / 23,933 | 2.8204% |
| Broader verified affiliation | 1,578 / 23,933 | 6.5934% |
| Assessed for archival follow-up | 20,561 / 23,933 | 85.9107% |

**2,096** profiles have no first review yet; **11,494** are explicitly
in the archival-review status. On page 239, two have earlier
employers, three have occupation-only findings, 14 need chronology
review, 19 need identity review and eight are archival referrals.
None were marked no-result-after-protocol in this checkpoint.
Across all claim types: **2,099 confirmed**, **6,485 high**,
**4,109 medium**, **531 low**, **509 conflicting** and **5 unresolved**.
There are **10,811** citations, **6,414** unique source documents,
**716** possible duplicate groups and **649** conflicting profiles.

All 45 incoming profile, row and box links were verified. The 21
Army candidate IDs and record ordinals were checked against the
project's pinned **9,200,232-record** Army payload; see the
[comparison provenance](research_batch_1148_page238_documentary.md).
Repeat imports preserved durable evidence IDs and skipped duplicate
decisions. SQLite integrity and foreign keys passed. The public
projection check withheld all held employment leads and masked
all **28** populated index fields on this page; **616** Python tests
passed. No live API key was needed. The last deployed site remains
[Batch 1148](release_batch_1148.md); this checkpoint did not deploy.

## Resume

Restore the private `batch1149-page239-closed.sqlite` snapshot,
or replay the following into a copy of the private
[opening checkpoint](research_batch_1149_page239_opening.md):

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-karl-kalassay_batch-1149_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page239-army_batch-1149_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1149_page239.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page239-closing_batch-1149_2026-11-30.json
```

Prepare the reviewed release and continue page 240, where **42 of
46** profile rows remain in the first-review queue.
