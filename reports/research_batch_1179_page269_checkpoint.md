# Batch 1179: page 269 documentary checkpoint

This is an unpublished research checkpoint for [printed page 269](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=269).
Of **46** original rows, **1** had already been reviewed and **3** received
first reviews here. Page 269 has **42** first reviews remaining.

- **Lewis Leary** taught on a short-term contract at the **American
  University of Beirut** in the late 1920s, as documented by [M. D. Walhout,
  p. 21](https://api.pageplace.de/preview/DT0400.9780755634156_A40252179/preview-9780755634156_A40252179.pdf#page=28).
  He was an **English professor at the University of Miami** when he edited
  the inaugural 1941 issue of [*Tequesta*](https://ufdcimages.uflib.ufl.edu/UF/00/10/14/46/00001/00041_1.pdf#page=1),
  as the journal’s [institutional history](https://ufdcimages.uflib.ufl.edu/UF/00/10/14/46/00050/00090_1.pdf#page=73)
  documents. The teaching and editorship are distinct; no separate journal
  payroll or last civilian employer is claimed. His Cairo OSS memorandum
  corroborates identity, not his first appointment date.
- **Jacques Lucien LeBaigue** was posted to the **U.S. Army Coast Artillery
  Corps** after commissioning and before OSS recruited him in September
  1943. The [archival study](https://www.academia.edu/33477933/El_enigma_del_mito_y_la_historia_Basque_code_talkers_en_la_Segunda_Guerra_Mundial_La_OSS_y_el_Servicio_Vasco_de_Informaci%C3%B3n_la_Organizaci%C3%B3n_Airedale)
  cites his Box 439 file; [General Orders no. 87](https://valor.militarytimes.com/hero/22373/)
  corroborates his branch and OSS service. This is an immediate military
  affiliation, not a civilian employer; an effective transfer date remains
  unverified.
- **Eleanor B Leacock** stays in identity review. The [University of Michigan
  Library biography](https://blogs.lib.umich.edu/beyond-reading-room/eleanor-burke-leacock-feminist-anthropologist)
  and the American Ethnological Society describe the likely namesake’s
  schooling but neither links her to the indexed OSS appointment. No
  education or employment claim was attached to the profile.

**4** new high-confidence claims; **3** individually documented first
reviews. The working database has **23,013/23,933 (96.1559%)** with a
recorded research attempt, **723 (3.0209%)** with a verified named employer,
**1,748 (7.3037%)** with a verified affiliation, and **21,780 (91.0041%)**
assessed for archival follow-up. **920** still await a first attempt overall.
All **23,978** original rows remain linked. No physical personnel file
was inspected. All **731** Python tests and the SQLite integrity and
foreign-key checks passed. Re-importing the checkpoint did not duplicate
any claims or research attempts or increment the person attempt counters.

## Resume

Use the private `research/backups/batch1179-page269-working.sqlite`, or
replay the checked-in evidence on a copy of the verified page 268 database:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page269-documentary_batch-1179_2026-11-30.json
```

Continue the bounded, layout-aware Army comparison and the civilian
literature/archival checks. Preserve the shared Lawton/Lax field as an
identity conflict unless separately corroborated, and do not accept
a padding-only hit where the literal name disagrees. The cross-check
for Julius Leblanc returns two conflicting Army candidates; retain both
for review and do not take an occupation from either.
