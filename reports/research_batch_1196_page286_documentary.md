# Batch 1196: page 286 documentary checkpoint (working data)

Two first reviews on [page 286](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=286)
provide **8** cited claims: **1 confirmed**, **6 high**, and **1
qualified medium**. **43** profiles on the page await a first
attempt. Betty Lussier’s existing review is retained.

- **LaRue Robbins Lutkins** [says in his oral history](https://tile.loc.gov/storage-services/service/mss/mfdip/2004/2004lut01/2004lut01.pdf#page=8)
  that OSS pulled him out of Army basic training at **Fort Belvoir**.
  He recalled November or December 1944; the exact transfer date
  is not established. Spaced **La Rue** on the Army record is
  supported independently by the exact protected field, 1944 induction
  and the published full name. The 1942 [Foreign Service Journal](https://afsa.org/sites/default/files/fsj-1942-03-march_0.pdf#page=39)
  and [Monthly Labor Review](https://fraser.stlouisfed.org/files/docs/publications/bls_mlr/bls_mlr_194208.pdf#page=33)
  corroborate earlier civilian government service, separate from
  his Army posting. Yale and St. Mark’s School are education.
- **Angelo N. Lygizos:** His [obituary](https://www.dignitymemorial.com/obituaries/san-jose-ca/angelo-lygizos-5551324)
  documents earlier employment at the **Gavallas restaurant in
  New York**. His last documented civilian work was at an **unnamed
  Holyoke restaurant**, not Gavallas. **Nea Hellas** is a documented
  vessel, not an employer of record; the [maritime catalog](https://catalogs.marinersmuseum.org/object/CL10228)
  verifies its history, not his crew contract. The [Greek group roster](https://ossog.info/balkans/greek_05.html)
  and matching Army card corroborate identity. Camp Carson remains
  qualified and is not asserted to have been the immediate OSS
  predecessor: the recollection puts OSS formation after his 1943
  Army entry, but [NARA dates formation to June 1942](https://www.archives.gov/research/military/ww2/oss).

Working totals: **23,978** linked rows; **23,933** active profiles;
**23,690 (98.9847%)** with a recorded attempt; **743 (3.1045%)**
verified named employers; **1,808 (7.5544%)** verified affiliations;
**22,478 (93.9205%)** assessed for archival follow-up; **243** awaiting
a first attempt and **984** in progress. There are **12,183** citations
and **7,415** unique source documents. Claim grades: **2,113 confirmed**,
**6,899 high**, **4,582 medium**, **535 low**, **513 conflicting**,
and **5 unresolved**. SQLite integrity, foreign keys, and both new
regression tests passed. These results are not on the
[currently deployed site](release_batch_1195_page285.md).

Resume from private `research/backups/batch1196-page286-documentary.sqlite`
or replay on a copy of the [page 285 final database](research_batch_1195_page285_closeout.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page286-lutkins_batch-1196_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page286-lygizos_batch-1196_2026-12-01.json
```

During the Army candidate pass, preserve both documentary outcomes.
Lutkins’s spacing difference is independently supported and should
not be treated as an unrelated literal match. Lygizos’s category code
does not replace the signed-name and dated civilian chronology.
