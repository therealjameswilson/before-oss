# Batch 1343: Box 607 documentary review

**December 5, 2026.** Reviewed all **18** filings at location 230/86/38/05:
[printed p. 370, rows 27–44](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=370).
Redacted page crops confirm the name spellings, box boundaries, and notes
**French**, **British N**, and **Extract fr** as printed. No original
Box 607 personnel jacket was opened.

- **Otto Godfrey Pitz:** The [1944 Official Army Register](https://www.archives.gov/files/foia/pdf/nprc-crg-part6-508.pdf#page=147)
  matches his protected officer reference and documents enlisted Coast
  Artillery service in 1908–11 and a commissioned transfer to that branch
  in 1920. The [Army order of battle](https://www.armyupress.army.mil/Portals/7/combat-studies-institute/csi-books/OrderofBattle2.pdf#page=556)
  names him as commander of the 1st Battalion, 66th Coast Artillery Regiment,
  beginning February 1940. A [September 1940 transfer order](https://ufdcimages.uflib.ufl.edu/AA/00/09/74/26/01555/1940091201.pdf#page=8)
  names Fort H. G. Wright, but does not prove when the order was executed.
  The database leaves the battalion end date and immediate pre-OSS posting
  open.
- **Fausto Romano Pitigliani:** [Sapienza’s personnel-file chronology](https://1938-sapienza-leggirazziali.it/Sito/p_dettaglio.php?id=3923)
  identifies him as director of the economic projects office of the Survey
  of Foreign Experts in New York from 1942 to 1945. This wartime affiliation
  may overlap his OSS work. The individual OSS start date, paymaster, and
  meaning of the British annotation are unverified. His earlier Rivista
  editorial and Brookings affiliations remain separate.
- **André Robert Pissier:** The Service historique de la Défense
  cross-references his [individual dossier](https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/137b.pdf#page=170)
  and [administrative Resistance file](https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_P.pdf#page=477).
  The inventory dates describe the papers, not a term of service. The
  broad Resistance affiliation remains qualified; no specific pre-OSS
  transfer or civilian employer is asserted.
- **James Piteri:** The [wartime OSS board’s item III](https://digitalcollections.hoover.org/internal/media/dispatcher/331570/full#page=3)
  retains his Army-to-OSS sequence and civilian salesman occupation without
  a company. The Hearst role above it belongs to another officer. His
  named beverage business followed military retirement.
- Three Army records support civilian categories for Giovanni Pische
  (drilling in mineral extraction or construction), Frank S. Pittillo
  (aircraft building), and Lawrence R. Pitts (stenography or typing).
  These are not employers. In particular, Pische’s broad classification
  does not identify an oil company. A mismatched name on the Army card
  returned for Robert F. Pitts remains a conflict; the card’s history is
  not attributed to him.

Added **11** cited claims (**2 confirmed**, **1 high**, **8 qualified
medium**), **26** claim-to-source links and **18** research outcomes.
Batch dispositions: **1** retained occupation-only finding, **1**
retained conflict, **4** identity reviews, **6** temporal reviews, and
**6** archival reviews. The working database contains **14,892** citations
to **8,784** distinct documents.

All **23,978** printed rows remain linked to **23,932** active profiles,
each with a documented source inspection and archival assessment. These
are not all completed research protocols. **800 (3.3428%)** have verified
employment or self-employment, **2,058 (8.5994%)** have a verified
affiliation, and **12,241** remain in requires-archival-review status.

SQLite integrity, foreign keys, repeat import, frozen source data and
row-to-person mappings, public claim projection, and the
[200-profile audit](profile_audit.md) passed. Of **1,162** Python tests,
**1,161** passed in the checkout and the one database-dependent test passed
separately against the private checkpoint. The **11** files in this update
passed a scan for the box’s protected references. The
[public snapshot](release_batch_1341.md) remains unchanged.

Resume from the private `batch1343-box607-recheck.sqlite` checkpoint.
To reproduce it, apply the reviewed bundle to a private copy of the
Box 606 database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box607-closeout_batch-1343_2026-12-05.json
```

Next: **Box 608**, p. 370 rows 45–46 and p. 371 rows 1–26, at the same
location. Start with the [ICA Boston chronology](https://www.icaboston.org/about/history/)
and [NARA’s Art Looting Investigation Unit records](https://www.archives.gov/research/holocaust/art/oss-art-looting-investigation-unit-reports.html)
for James S. Plaut. The museum’s history identifies its first director
and says acting directors stepped in during his wartime absence; check the
dated bridge between that directorship, any intervening service, and OSS.
