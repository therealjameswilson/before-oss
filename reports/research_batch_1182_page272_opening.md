# Batch 1182: page 272 opening checkpoint

This unpublished checkpoint adds **1 first review** and **4 cited claims**:
**2 high**, **2 medium**. **45** of the 46 page 272 profiles still await
their first review.

The [Austrian biographical register](https://www.bmeia.gv.at/fileadmin/user_upload/Zentrale/Publikationen/5307_10_Wildner_1945_Kern_end.pdf#page=182)
and [U.S. diplomatic papers](https://history.state.gov/historicaldocuments/frus1945v03/d386)
identify **Ernst Lemberger**, also documented as Jean Lambert. The printed
**Ernest Lemberger** spelling remains unchanged. Peter Pirker's
[archival study](https://www.doew.at/cms/download/40g47/jb2014_pirker.pdf#page=3)
connects the same person with wartime OSS collaboration, not a confirmed
employment or first appointment.

- A [Carmaux local history](https://www.ladepeche.fr/article/2014/10/23/1977463-ernst-lemberger-resistant-et-ambassadeur.html)
  dates his hiring in a mine to 1941. [DIE ZEIT](https://www.zeit.de/2025/36/besatzung-oesterreich-sowjetunion-karl-renner-vergewaltigung/seite-2)
  independently describes coal mining. The operator and exact end date
  are not established.
- The early legal traineeship and reported French Foreign Legion service
  are qualified. The account does not name the legal practice, identify
  a military unit, or resolve conflicting dates for work and exile.
- His local French Resistance affiliation is supported, but the
  chronology does not establish a direct transition into an OSS job.
  No role is taken from an uncorroborated art-market namesake.

The working database has **23,102/23,933 (96.5278%)** with a recorded
attempt, **725 (3.0293%)** with a verified named employer, **1,754 (7.3288%)**
with a verified affiliation, and **21,903 (91.5180%)** assessed for
archival follow-up. **831** profiles overall still have no first attempt.
All **23,978** original rows remain linked.

Both checkpoint regression tests and the SQLite integrity and foreign-key
checks passed. Reimport preserved the exact claim and attempt counts.

Use private `research/backups/batch1182-page272-working.sqlite` or replay
this on a copy of the page 271 final database:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page272-lemberger_batch-1182_2026-11-30.json
```

The page 272 Army comparison identified **18** exact-field rows and **16**
with candidates, plus **7** short-field comparisons with **1** lead. The
comparison and name census are discovery, not accepted matches.
