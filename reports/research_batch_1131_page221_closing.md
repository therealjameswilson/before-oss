# Batch 1131 — page 221 individual reviews

All **46** printed rows now have an individual research outcome. The
page had already been screened through earlier discovery attempts, so
these reviews do not increase the overall attempt count. The outcomes
are **1** verified employer, **2** documented earlier employers, **2**
occupation-only findings, **1** temporal question, **30** identities
needing review and **10** requiring archival review. No item was
declared a completed search protocol on the strength of a discovery query.

- **Allan Oakley Hunter:** His [November 1968 career statement](https://www.nixonlibrary.gov/sites/default/files/virtuallibrary/documents/whsfreturned/WHSF_Box_06/WHSF6-09.pdf)
  and the [House biography](https://history.house.gov/People/Detail/15488)
  document his FBI employment in 1940–44 before entry into the Naval
  Reserve with OSS. The FBI is identified as the last documented
  civilian employer, not a proved immediate military predecessor.
- **Robert L. Hungarland:** [Eastern Kentucky University's interviews](https://oralhistory.eku.edu/items/show/3325)
  separate 1942 Signal Corps entry from his [later OSS communications work](https://oralhistory.eku.edu/items/show/3326).
  The official Army comparison corroborates the entry and records a
  telegraph-operator category. The interview's civilian topic tag is
  not independent evidence of a job or dates at Western Union.
- **Alfred Humm:** The [French defense finding aid](https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2019-10/SHDGR_INV_28P4_DOSSIERS_DES_AGENTS_DES_RESEAUX_0.pdf)
  provides an original dossier locator. The [OSS award-board record](https://documents3.theblackvault.com/documents/jfkfiles/NARA-Oct2017/NARA-Nov-2017/104-10165-10120.pdf)
  identifies his French DGER assignment and cooperation with OSS,
  not a transfer into U.S. service.
- **Ian M. Hunter:** His Army row records the category for authors,
  editors, and reporters, not an exact job, publication or employer.
- **Edward Hunter:** A [congressional career statement](https://www.govinfo.gov/content/pkg/GPO-CRECB-1968-pt6/pdf/GPO-CRECB-1968-pt6-1-3.pdf)
  documents a same-named journalist's earlier employers. A separate
  congressional record places that journalist in OSS. The uninitialed
  filing needs an additional identity bridge before the claims are assigned.
- The [opening checkpoint](research_batch_1131_page221_opening.md)
  documents E. Howard Hunt's earlier scriptwriting and LIFE reporting and
  Ellery C. Huntington Jr.'s two Colgate coaching seasons.

The official Army file reproduced **6** existing identity candidates,
with **2** accepted and **4** kept probable after human review. Four
seven-digit fields were checked separately with left-padding, with no
exact hit; that method cannot exclude a commission or service elsewhere.
The Daniel D. Hunter records remain a possible pair with distinct rows
and no shared prehistory. No physical file was pulled.

## Coverage

- **23,978/23,978** rows linked; **23,933** active person entities;
  **716** possible duplicate groups and **631** recorded conflicts.
- **21,067 (88.0249%)** with a saved attempt; **2,866** await any attempt.
- **664 (2.7744%)** with a verified named employer; **1,510 (6.3093%)**
  with a verified affiliation. Named-employer claims: **90** confirmed,
  **855** high, **309** medium, **4** low and **2** conflicting.
- **19,798 (82.7226%)** assessed for archival follow-up; **11,364**
  specifically require it. **10,324** citations and **6,083** unique
  source documents. Full statuses and all-claim counts are in the
  [coverage report](research_coverage.md).

Resume from the private `batch1131-page221-closing.sqlite` checkpoint,
or replay into a copy of the page 221 opening database:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page221-documentary_batch-1131_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1131_page221_documentary.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page221-closing_batch-1131_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1131_page221_closing.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```
