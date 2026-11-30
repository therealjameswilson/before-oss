# Batch 1119 — page 209 first-review closure

All **46** printed lines in Boxes 335–337 now have individual saved
first reviews. This batch adds **45**; Charles J. Hitch's already
reviewed profile was not changed. The name columns were visually
checked against the original PDF. The closing pass saved **30**
outcomes, **10** pending identity review and **20** requiring
archival review, rather than treating negative searches as proof
that a person had no previous employer.

- **Kenneth W. Hinks:** the [September 1942 trade notice](https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1942/1942-09-07-BC.pdf)
  identifies him as vice president and account executive at J. Walter
  Thompson Co. in Chicago and reports his Navy commission. Earlier
  [trade coverage](https://www.worldradiohistory.com/Archive-BC/BC-1937/1937-07-01-BC.pdf)
  records his account work in 1937. This is his last documented
  civilian employer before naval service. The exact OSS entry date
  and immediate previous Navy assignment are not established.
- **Hisako Hirakawa:** the [Army school roster](https://storage.googleapis.com/mnhs-finding-aids-public/library/findaids/01314/pdfa/01314-00024.pdf)
  corroborates the indexed identity by name and protected field.
  [Brian Masaru Hayashi, printed p. 65](https://www.konan-u.ac.jp/souken/wp-content/uploads/2015/02/c862d92851678fdb21da1dbafe00cdc9.pdf)
  explicitly identifies the Women's Army Auxiliary Corps Third
  Training Center at Fort Oglethorpe as the preceding affiliation.
  This was military service, not a civilian employer. The later
  Fort Snelling roster is not an OSS appointment record.
- **Gilbert Grandval:** the [French military records finding aid](https://museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/196.pdf)
  and [Ordre de la Libération biography](https://www.ordredelaliberation.fr/fr/compagnons/gilbert-grandval)
  support the identity behind the original indexed **Ollendorf Yves
  Hirsch**. He was commercial director of an unnamed subsidiary
  of Phosphates de Constantine and was mobilized as a pilot in 1939.
  The parent is not counted as his employer and the final wartime
  transition is not inferred.
- **Philip Hanson Hiss:** the [opening review](research_batch_1119_page209_hiss.md)
  dates author and photographer work, without turning the publisher
  or repositories into employers.
- **Melvin J. Hjeltness** and **Rhoda K. Hirsch:** the
  [99th Infantry roster](https://history.denverlibrary.org/sites/history/files/10th_mountain_index_0.pdf)
  does not establish assignment dates relative to OSS; Ann Todd's
  study identifies Rhoda's wartime role but not earlier work.
- **Army comparisons:** five of eight were accepted for identity
  only, three remain plausible with no occupational attribution,
  and an additional duplicate-case decision records the Hipp/Pipp
  collision. Three dated civilian-code observations name no employer
  or precise individual OSS sequence. The post-dissolution Joe D.
  Hines record cannot establish earlier work. The Hirchberg and
  Hirschberg filings remain separate.

## Working coverage

- Index: **23,978/23,978** rows linked to **23,934** active person
  entities; **715** possible duplicate groups.
- Saved research attempt: **20,572/23,934 (85.9530%)**. **3,362**
  await first review; some reviewed profiles still need follow-up.
- Verified named employers: **644 (2.6907%)**. Verified affiliations:
  **1,470 (6.1419%)**.
- Assessed for archival follow-up: **19,318 (80.7136%)**. Of these,
  **11,216** carry `requires_archival_review`; assessment does not
  mean inspection.
- **9,952** claim-linked citations across **5,822** source documents.
  The [coverage ledger](research_coverage.md) lists all research
  dispositions and claim-confidence counts. Under the conservative
  named-employer rule, excluding uncertain chronology, stored claims
  total **86 confirmed**, **844 high**, **296 medium**, **3 low**,
  **2 conflicting**, and **0 unresolved**. These are claim counts, not
  people or publication counts.

Resume from the restricted `batch1119-page209-closing.sqlite`
checkpoint. To replay from the page 209 Hiss opening snapshot:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page209-army-careers_batch-1119_2026-11-29.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-29_batch1119_page209_army_careers.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page209-focused_batch-1119_2026-11-29.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page209-closing_batch-1119_2026-11-29.json
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```

Continue with page 210 and the saved archive and identity follow-up
queues; a first review is not the end of a career investigation.
