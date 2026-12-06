# Batch 1453: Box 717 documentary review

Reviewed **17** filings in [printed p. 431, rows 18–34](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=431),
location `230/86/40/07`. All ranks and notes are blank.
Bidirectional checks found no changes to original fields or
source-row membership. Frank J Skokoski is not Sidney P
Skokos in Box 716. Earl and Harold Slack and the Slabicki
and Slabik filings remain separate.

## Findings and corrections

- **George P Skouras:** [TIME's February 1932 report](https://time.com/archive/6748720/business-interregnum-in-hollywood/)
  identifies George separately and reports the Warner Bros.
  connection and 1931 resignation. The [obituary reprinted
  in the Congressional Record](https://www.govinfo.gov/content/pkg/GPO-CRECB-1964-pt4/pdf/GPO-CRECB-1964-pt4-11.pdf#page=17)
  describes George's management work under Spyros and later
  leadership of the Skouras Circuit. It dates the merger to
  1929, while TIME dates the sale to 1928. No exact contract
  start is inferred. A [1940 AP item](https://newspapers.swco.ttu.edu/bitstream/handle/20.500.12255/342251/Midland_Reporter_Telegram_1940_08_30.pdf?isAllowed=y&sequence=1#page=1)
  separately supports part ownership. There is no sourced
  1944 end date or verified last civilian affiliation.
- **Frank J Skokoski:** The [Army history](https://arsof-history.org/articles/v11n1_skokoski_page_1.html)
  records high school before intake, the 79th Infantry Division
  and the 541st Parachute Infantry Regiment, then an unnamed
  Army replacement depot in Ireland. He was approached by OSS at
  that depot, not directly from the 541st. Neither the depot name
  nor formal transfer day is given.
- **Gertrude W Sladek:** Her [Washington Post obituary](https://www.washingtonpost.com/archive/local/1987/12/12/robert-taylor-harpsichord-importer-dies/6b4d3bdd-8f7e-40e8-939d-2c3486f73a79/)
  places the Library of Congress specialist position before
  her OSS work, but does not say she moved directly between
  them. Preserve the verified earlier employer without an
  exact transfer or final civilian role. The [Czechoslovak
  Society memorial](https://files.scriptum.cz/scriptum/zpravy-svu/zpravy-svu_1988_01_ocr.pdf#page=19)
  records a Prague doctorate in 1931 and Rome study in 1934.
- **Folke K Skoog and Peter J Skurla:** The [National Academy
  memoir](https://www.nationalacademies.org/read/11429/chapter/18)
  and [Caltech dissertation](https://thesis.library.caltech.edu/10909/1/Skoog_F_1936.pdf#page=1)
  distinguish study, a Berkeley fellowship, and a 1938 Hawaii
  visit from employment. The 1944 Quartermaster assignment does
  not establish any OSS appointment. Skurla's fraternity
  rosters show [Navy in 1941](https://www.alphasigmaphiarchives.org/wp-content/uploads/2017/08/1941_Dec.pdf#page=22),
  [ensign in September 1942](https://www.alphasigmaphiarchives.org/wp-content/uploads/2017/08/1942_Sep.pdf#page=22)
  and [lieutenant junior grade in December 1942](https://www.alphasigmaphiarchives.org/wp-content/uploads/2017/08/1942_Dec.pdf#page=19).
  These are roster observations, not promotion orders or a
  direct OSS link. Both index matches remain probable.
- **Other checks:** Seven nonshared exact Army comparisons
  yielded seven name agreements, including three reserve
  cards. Both comparison-only padded fields missed. The
  codebook supports five grouped occupations or student
  entries; codes on Skokoski and Harold Slack were not used
  to infer a trade. The [Nuremberg certificate](https://nuremberg.law.harvard.edu/documents/7361-certificate-listing-occwc-personnel?mode=text)
  gives Emile Skraly a July 1946 authorization, not a pre-OSS
  job. The Stanley Slabik roster and Rudolph Slapansky
  amateur callbook remain leads, not accepted employment.

## Audit and coverage

Added **17** saved attempts, **20** affiliations, **20** claims
(**1** confirmed, **10** high and **9** medium), and **1**
historical organization. The coverage report counts **27** more
citations and **15** more distinct documents. Re-import did
not increase totals. SQLite integrity, foreign keys, and the
automated 200-profile audit passed.

Box 717 dispositions: **7** temporal reviews, **5** identity
reviews, **2** primary archival reviews, **1** occupation-only
finding, **1** documented earlier employer finding, and **1**
verified-employer finding. Cumulative totals: **45,527** attempts,
**17,354** citations, **9,921** distinct documents, and **10,972**
primary archival reviews. All **23,978** printed rows are linked.
All **23,930** active profiles have a logged attempt, a source
inspection and an archival assessment. **827** people (**3.4559%**)
have a verified named employer and **2,256** (**9.4275%**) a
verified affiliation. An assessment is not a completed prehistory.

## Public projection

The staged Pages-base build has **26,323** HTML files, including
**26,322** routes and a 404 page. One organization route was added
and none was lost. All **23,930** public profiles match the
**26** public shards and all **11** former routes resolve.
Internal link checks passed; **56,011** external URLs were
inventoried, not all fetched. Static type checking and all
**1,641** Python tests passed. All **96** selected browser
checks, including **30** accessibility checks, passed across
the initial run and reruns. Two browser timeouts were rerun
successfully in isolation with no code or data changes.

All **67** staged data assets match (**208,759,714** bytes).
The independent privacy scan found **zero** unexpected identifier
matches across **26,395** artifacts. Manifest SHA-256:
`1d390c02202e8c610f06fe013050bcecbbb8f6c2e925002dabc228f49375bed6`.
No intermediate Pages release was triggered; [Batch 1452](release_batch_1452.md)
remains public.

Replay on a private copy of the audited Batch 1452 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box717-closeout_batch-1453_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" audit-profiles --sample-size 200
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 718](../research/box718-opening_2026-12-06.md), **24** filings.
