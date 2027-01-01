# Batch 1604: Box 864 reviewed

December 13, 2026. Reviewed all 23 Box 864 filings at location 230/86/43/07 (index PDF image 521, rows 11–33). Verified the pinned PDF hash and visually checked the name, rank, box, and notes columns without copying full protected fields. Inspected 16 individual Catalog descriptions; another reference pointed only to an Army collection. No original personnel jacket was examined in this batch.

- **Leopold Zippin:** [CUNY's minutes](https://policy.cuny.edu/policy/wp-content/uploads/sites/6/page-assets/minutes/Minutes04282008.pdf#page=24) document the mathematician's Queens College employment, but the protected military identity evidence disagrees with the [mathematician's biographical birth year](https://mathshistory.st-andrews.ac.uk/Biographies/Zippin/). The [1948 OSS assessment book's staff credits](https://wellcomecollection.org/works/z9va5p3c) provide OSS context, not an identity bridge to the academic appointment. The index identity and the proposed academic match are separate decisions; no Queens College job was attributed to the filing.
- **Alphonse Zinner:** The [wartime NARA awards packet](https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=110) anchors the wartime identity. [Research on wartime exile in Marseille](https://upcommons.upc.edu/bitstream/handle/2117/95050/TSLB3de7.pdf%3Bjsessionid%3D4C8270F364699311FB715470D5E1E8C2?sequence=3#page=4) supports the qualified identification as Alfons Zinner, a journalist in 1941. It does not name a newspaper employer.
- **Theodore Zissu:** A [House report](https://www.govinfo.gov/content/pkg/SERIALSET-12663_02_00-022-0696-0000/pdf/SERIALSET-12663_02_00-022-0696-0000.pdf#page=2) and [property-claims determination](https://www.govinfo.gov/content/pkg/GOVPUB-PR32_5700-9fd1ac619345eb97cdc17b42e2ece3ea/pdf/GOVPUB-PR32_5700-9fd1ac619345eb97cdc17b42e2ece3ea.pdf#page=10) document pre-service business dealings and a claimed interest in Industria Romana Mecanica si Chimica S.A. That establishes an earlier professional affiliation, not payroll employment, proven ownership, or a transfer from that business into OSS. No tie to the business was imputed to Jean Zissu.
- **Paul E. Zinner:** The [Tufts yearbook](https://dl.tufts.edu/downloads/70795n930?filename=qb98mt80f.pdf#page=31) lists him among student fellows and assistants in comparative anatomy. This supports a student affiliation and records the assistantship without assuming it was paid. **George H. Zollinger:** A [wartime Rexburg newspaper](https://contentdm.lib.byu.edu/digital/api/collection/RexburgNews/id/21377/download#page=1) documents Quartermaster officer training, commissioning, and a depot assignment, but does not establish a direct transfer from that depot into OSS. **Jack Zlotnick:** The Army and OSS stages remain documented separately; an unsupported immediate-transfer label was removed.
- **Variant handling:** Frank V. Zabatta and Frank V. Zobatta remain separately indexed with a possible-duplicate relationship. Protected field agreement alone did not justify combining the filings or moving occupation evidence between them. Thirteen intake-derived histories were tightened where intake dates had been used as if they were employment dates.

Batch dispositions: **12 occupation only, 7 identity reviews, 3 temporal reviews, 1 evidence conflict**. The import processed 25 affiliation rows and 27 claims, 28 source citations, and 97 links for support and context. An independent replay compared ten stable tables, confirmed no unauthorized change outside the cohort, and passed integrity and foreign-key checks.

| Measure | Count |
| --- | ---: |
| Index rows preserved and linked | 23,978 / 23,978 |
| Active profiles with recorded attempt and documented source inspection | 23,930 / 23,930 |
| Retained research attempts | 49,662 |
| Profiles with confirmed/high published employer | 871 (3.6398%) |
| Profiles with confirmed/high published affiliation | 2,443 (10.2089%) |
| Profiles primarily requiring archival examination | 9,505 |
| Personnel jackets marked digitized / actually reviewed | 11 / 8 |
| Unresolved identities | 10,009 |
| Possible duplicate groups / conflict-flagged profiles | 720 / 843 |
| Commissioned profiles / all others, including unknown | 2,407 / 21,523 |
| Citation records / unique documents | 20,446 / 11,423 |
| Claim-to-source links | 50,490 |

Employment and self-employment claims, including work with no named employer (not unique people): **126 confirmed, 1,341 high, 580 medium, 22 low, 3 unresolved, 9 conflicting**. Across all claim types: **2,207 confirmed, 8,868 high, 7,005 medium, 660 low, 14 unresolved, 629 conflicting**. See the [full coverage report](research_coverage.md) for the separate research dispositions. Research-attempt coverage does not mark cases awaiting identity, temporal, or physical-file checks as historically complete. The change in the primary archival queue reflects reclassification, not eight more jacket inspections. The private archival pull list contains 23,383 rows. The stratified 200-profile audit passed structural checks; it was not an independent reconstruction of 200 careers.

## Resume

Run `python3 -m scripts.prepare_box_review --database "$CHECKPOINT" --army-archive "$ARMY_ZIP" --box 865` and use the Box 865 opening notes. Its 25 filings are the last sequential box in this pass, not the full unresolved backlog. The [local static-site QA](browser_qa_batch_1604.md) is separate from the public deployment.
