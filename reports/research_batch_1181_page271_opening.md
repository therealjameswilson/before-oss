# Batch 1181: page 271 opening checkpoint

This unpublished checkpoint adds **2 individual follow-up reviews** and
**4 high-confidence claims**. Both profiles already had recorded attempts,
so there is no change to first-attempt coverage.

- **Otto Leichter** was the economics and labor editor of Vienna's
  **Arbeiter-Zeitung** from 1925 to 1934. The [University of Graz editorial
  bibliography](https://agso.uni-graz.at/archive/webarchiv/agsoe02/bestand/09_agsoe/09bib.htm)
  and the [City of Vienna](https://presse.wien.gv.at/2009/10/15/ehrenmedaille-in-gold-der-stadt-wien-fuer-henry-und-franz-leichter)
  identify the job. The bibliography separately dates editorial
  affiliations with **Österreichischer Nachrichtendienst** and **Die
  Gewerkschaft**; neither is a separate verified paycheck. A
  [May 1944 OSS memorandum finding aid](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/entry-210.pdf#page=22)
  corroborates the person and labor context, not a formal first appointment.
  The 1942–46 New York editorial span is held for temporal review.
- **Gertrude Sanford Legendre** collected specimens for the **American
  Museum of Natural History** on the 1931–32 Indochina expedition, as
  documented in the [College of Charleston finding aid, Box 276](https://speccoll.cofc.edu/wp-content/uploads/2019/04/LegendreFA03-21-17.pdf#page=34).
  This is different from the Abyssinia expedition already in her dossier.
  Neither expedition is treated as a salary, staff appointment or her
  immediate pre-OSS role.

The working database has **23,101/23,933 (96.5236%)** with a recorded
attempt, **725 (3.0293%)** with a verified named employer, **1,753 (7.3246%)**
with a verified affiliation, and **21,862 (91.3467%)** assessed for
archival follow-up. All **23,978** original rows remain linked. **832**
profiles still have no first attempt overall.

Both checkpoint regression tests and the SQLite integrity and foreign-key
checks passed. Reimport preserved claim and attempt counts.

Use `research/backups/batch1181-page271-working.sqlite` in the active
private workspace, or replay on a copy of the page 270 final database:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page271-documentary_batch-1181_2026-11-30.json
```

Initial comparison counts for page 271: **16** exact-field rows,
**14** with a candidate, and **6** short-field comparisons. These are
discovery, not adjudications. Review other individual histories and
preserve the separate Lefler and Lecalvez/Legalvez index rows.
