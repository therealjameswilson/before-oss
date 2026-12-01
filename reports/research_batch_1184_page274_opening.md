# Batch 1184: page 274 working checkpoint

This unpublished checkpoint adds **2 first reviews** and **1 qualified
claim** for the separate Edmond Lesout dossiers. The page contains
**46** printed entries: Jane Lester had an earlier review and **43**
entries still await a first attempt. All original names were checked
in a crop without protected identifiers.

A published [cemetery transcription](https://www.interment.net/data/bel/ardennes-american-cemetery/records-i-m.htm)
gives an exact field match only to the **second** original entry,
p. 274/12, which lacks the printed rank. An [archival biography of
Maurice Lepage](https://www.libreresistance.com/wp-content/uploads/2019/03/Bulletin-N%C2%B041-V8b-BD.pdf#page=24)
describes Lesout’s work for the Compagnie Générale Transatlantique.
It supplies neither a work date nor a job title for Lesout. The claim is
qualified and does not enter default employer analytics. Do not attribute
Lepage’s work as a cook or on the `Normandie` to Lesout.

The separately printed lieutenant at p. 274/11 has a different field
and is not merged. Verify both files and field types in Box 447.
The page-level comparison found two exact-field negatives and one
short-field negative against the pinned Army release; these do not
establish civilian employment or rule out a commission.

The working database has **23,195/23,933 (96.9164%)** with a recorded
attempt, **727 (3.0376%)** with a verified named employer, **1,758 (7.3455%)**
with a verified affiliation, and **21,982 (91.8481%)** assessed for
archival follow-up. **738** still have no first attempt. All **23,978**
printed rows remain linked. SQLite integrity, foreign keys, and the
checkpoint regression test passed.

Use the private backup `research/backups/batch1184-page274-working.sqlite`,
or replay on a copy of the [page 273 final database](research_batch_1183_page273_closeout.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page274-lesout_batch-1184_2026-12-01.json
```

Next checks: distinguish the separately indexed Constantine and Gus
Levathes records before assigning any history; the [Athens administrative
report](https://www.elia.org.gr/userfiles/pdf_archieve/1946%202-146%20OSS%20Base%2C%20Athens%2C%20Emmanuel%2C%20%5B6%20pgs%5D%20226-210-WN13370-6%20%28Admin%29.pdf#page=2)
mentions an ensign but does not document earlier work. For the printed
Jaques Leroyer, compare the [French military finding aid](https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/137b.pdf#page=51),
GR 28 P 4 36–219, and [CND–Castille's Jacques Leroyer entry](https://www.cnd-castille.org/resistant/leroyer-jacques)
against the original index before assigning that career.
