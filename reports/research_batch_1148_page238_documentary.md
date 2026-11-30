# Batch 1148 — page 238 documentary checkpoint

The checkpoint saves **15 first reviews**, including the related
Solomon B. Kobocow filing on printed page 254. Including the earlier
Juran review, **15 of 46** page 238 profiles now have a saved outcome;
**31** still await a first review. It does not change the original PDF
rows or merge any people.

## Evidence decisions

- **Arthur D. Kahn:** His [university-press memoir](https://www.psupress.org/books/titles/978-0-271-02314-4.html)
  explicitly places two years of high-school English teaching and
  graduate study at Rutgers before his OSS application. It does not
  name the high school. He recalls brief research work with Arnold
  Forster of the Anti-Defamation League around the time of the
  application. The employer of record and the date the research
  ended are not given. The ADL link is qualified and is not counted
  as verified employment or an immediate OSS predecessor.
- **Army observations:** Raymond J. Julian's 1941 entry documents
  general mechanics and repair work, not an employer. Gene W. Juliano,
  William J. Kadlubowski, Harry Kahn Jr., and Manfred Kahn have
  qualified wartime observations for painting, mineral extraction,
  general office work, and sales work other than direct sales to
  consumers, respectively. The [Army codebook](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf)
  distinguishes the mineral-extraction category from petroleum
  production; no oil-employment claim is made. Kaarby's matched Army
  entry names the recorded grade of Private. Its civilian value 993
  is left uninterpreted, not called unemployment. The wartime
  observations do not establish the timing of the individual OSS
  transitions.
- **Separate filings:** The original index spells one Solomon entry
  Kabocow (p. 238, Box 387) and another Solomon B. Kobocow (p. 254,
  Box 414). The shared field reaches a single Army entry with
  Kobocow but no B. The two filings are linked for manual review,
  not merged or given an Army occupation. The spelled and initialed
  differences for Edward J./Edward H. Judels and for
  Tvonimir/Zvonimir Jurisic also remain intact.
- **Held leads:** George J. Kafka's Army candidate is held because of
  additional same-name rows and no independent theater link.
  The [Dortmund finding aid](https://www.dortmund.de/dortmund/projekte/rathaus/verwaltung/institut-fuer-zeitungsforschung/dokumente/findbuecher-kleinere-nachlaesse/deutsche_blaetter_findbuch.pdf#page=15)
  records a 1944 book by Kurt Juhn; it does not link the writer to the
  personnel folder. The [Marine Biological Laboratory institutional index](https://history.archives.mbl.edu/people-and-courses/institution/cornell-university-medical-college)
  alone cannot resolve the Morton C. Kahn filing or establish a
  pre-OSS Cornell appointment.

## Comparison provenance

The [official Army ZIP](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/ASNEF.FIN.zip)
was checked against `data/provenance/army_bulk_manifest.json`. Its
185,043,578 bytes match archive SHA-256
`80c46e83937c6483d11def47fbb1629cab0ac135694fdfa09268b66d826f1066`;
the streamed 9,200,232-record member matches SHA-256
`db10dbf90f0ef95dc327b0e8f8f0489923941b65399cf79bba71ac4b45d07e5b`.
Page 238 returned **eight of 16** exact-field hits and **zero of four**
optional padded hits. Padding was a search comparison only. A bounded
read-ahead on pages 239–242 identified additional leads; it did not add
research attempts. The Army ZIP, source documents and protected field
values are not in the release assets. The Catalog API key was not used.

## Coverage

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed index rows linked | 23,978 / 23,978 | 100% |
| Active profiles with saved attempts | 21,760 / 23,933 | 90.9205% |
| Verified named employer | 672 / 23,933 | 2.8078% |
| Broader verified affiliation evidence | 1,569 / 23,933 | 6.5558% |
| Assessed for archival follow-up | 20,486 / 23,933 | 85.5973% |

**2,173** profiles await a first review; **11,478** are explicitly
marked for archival review. The checkpoint adds **three high** and
**six medium** claims across all relationship types, **33**
claim-to-source links and no newly verified named employer. Overall
claim counts are **2,099 confirmed**, **6,465 high**, **4,091 medium**,
**531 low**, **509 conflicting** and **5 unresolved**. SQLite contains
**10,733** citation records for **6,353** documents, **716** possible
duplicate groups and **649** conflicting profiles. Counts are not a
claim that all documented attempts exhausted the research protocol.

Row and candidate linkage, SQLite integrity and foreign keys, and
repeat imports were verified. All 608 Python tests passed. Public assets remain on
[verified Batch 1147](release_batch_1147.md); this is an unpublished
research checkpoint.

## Resume

Use the private `batch1148-page238-documentary.sqlite` backup or
replay into a copy of the [opening checkpoint](research_batch_1148_page238_opening.md):

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page238-army_batch-1148_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1148_page238.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-arthur-d-kahn_batch-1148_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page238-identity-holds_batch-1148_2026-11-30.json
```

Continue with the 31 remaining page 238 cases. For the shared-field
pair, request the signed names and field labels from Boxes 387 and
414; the fact that the field matches is not proof of a merger.
