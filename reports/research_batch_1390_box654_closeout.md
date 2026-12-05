# Batch 1390: Box 654 documentary review

Reviewed all **20** Box 654 filings on printed p. **397**, rows
**11–30**, at `230/86/39/05`. Printing and source links are retained.
David Rodnick's `P-4` is literally in the middle-initial column;
the blank raw rank and separately normalized grade remain intact.

## Evidence

- **Édouard H. Roditi.** A [contemporary membership list](https://cdn.ymaws.com/aesthetics-online.org/resource/resmgr/Historic/1944_Proceedings_1st_Pt_2.pdf#page=19)
  and a [signed byline](https://kenyonreview.org/piece/october-1948-wilde-goodman-and-roditi/)
  corroborate the distinctive initialized name. The
  [UCLA finding aid](https://oac.cdlib.org/findaid/ark:/13030/ft5j49n8ft/)
  and [scholarly biography](https://www.degruyterbrill.com/document/doi/10.1515/9780228023364-013/html)
  place Roditi at the **University of Kansas City** as a teacher in
  1940. The teaching job is a documented earlier role, neither a claimed
  last civilian job nor an immediate transfer. Earlier Chicago study
  and a Berkeley fellowship are not employment. The UCLA chronology
  labels 1941 federal work as OWI, but [Executive Order 9182](https://www.govinfo.gov/content/pkg/FR-1942-06-16/pdf/FR-1942-06-16.pdf#page=3)
  established OWI in June 1942. The [BOMB interview introduction](https://bombmagazine.org/articles/1983/11/01/edouard-roditi/)
  corroborates French shortwave work during the war; the exact appointment
  date, any predecessor agency and any OSS transfer are not assigned.
- **David Rodnick.** [Mindy J. Morgan's archival study](https://www.academia.edu/6308052/This_Piece_of_Authentic_Work_Many_a_Novice_Has_Failed_to_Get_Critiquing_Anthropological_Knowledge_in_the_Montana_Writers_Project)
  identifies his earlier employment in the Bureau of Indian Affairs'
  **Applied Anthropology Unit**, not the Montana Writers' Project.
  The [NPS administrative history](https://npshistory.com/publications/gewa/adhi.pdf#page=52)
  documents his arrival at Popes Creek as **Civilian Conservation Corps
  Camp SP-19 senior foreman and historian** on 28 August 1941. The
  [NPS museum history](https://www.nps.gov/parkhistory/online_books/curatorship/pdf/3.pdf#page=32)
  places him in St. Louis as an additional curator in early 1942.
  None of those assignments is shown to directly precede OSS.
- **Selden Rodman Jr.** The [Library of Congress chronology](https://findingaids.loc.gov/exist_collections/ead3pdf/mss/2021/ms021016.pdf#page=3)
  now corroborates the Yale finding aid's *Common Sense* editorship and
  1943–1945 OSS association. A negative exact-field lookup in the Army
  enlistment file does not override the archives.
- **Joseph Rodrigo.** The [May 5, 1943 Farm Credit periodical](https://upload.wikimedia.org/wikipedia/commons/0/08/The_Farm_credit_club_grapevine_%28IA_CAT11083488018%29.pdf#page=6)
  distinguishes his former employment with the Federal Intermediate
  Credit Bank of Berkeley from his wartime job as a lieutenant colonel
  and tour aide. The cover date was inspected; it is an observation
  date, not the date he left the bank. The tour role's timing relative
  to his initial OSS appointment remains uncertain.
- **George E. Rodgers** and **Manuel Rodrigues** have two exact Army
  matches. The [NARA classification](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=174)
  gives the combined chauffeur/driver category and the non-process
  firemen category, respectively. Neither card names a firm or
  particular job duties. Manuel's January 1941 date predates OSS;
  George's June 1943 date alone does not prove a pre-OSS sequence.
- **Pierre P. Rodrigues** remains an identity-review case. The
  [Entry 210 finding aid](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/entry-210.pdf#page=211)
  names reporter Pierre Rodrigues as a source of information in 1942,
  but neither gives the indexed middle initial nor proves OSS
  employment. The candidate is retained privately. **Alfonso Rodriguez's**
  documented Army G-2 assignment remains his immediate predecessor;
  his research status no longer implies a verified civilian employer.

## Checkpoint and verification

Added **20** research attempts, **11** public claims (**7 high**, **4
medium**) and **1** private low-confidence lead. Three existing
affiliations and their citations were updated under their stable keys.
The cohort has **11** archival-review, **3** temporal-review, **2**
identity-review, **1** occupation-only, **1** earlier-employer,
**1** verified-employer and **1** completed research status.
No original personnel jacket was examined during this batch.

All **23,978** index rows link to **23,932** active profiles. All have a
documented attempt, source inspection and archival assessment; **11,847**
still have archival-review status. Working coverage is **811** verified
named-employer profiles (**3.3888%**) and **2,152** verified-affiliation
profiles (**8.9921%**). The database contains **43,958** attempts and
**15,901** citations to **9,279** unique source documents. See the
[coverage report](research_coverage.md) for all status and confidence counts.

SQLite integrity, foreign keys, repeat import, preservation of printed
fields and link keys, the stratified 200-profile audit and all **20**
targeted staged profiles passed. The Python suite ran **1,395** tests;
the one database-dependent case passed separately against the private
checkpoint. The public projection includes **16,376** claims. The
manifest verifier matched **67** assets (**197,459,509 bytes**), and
redaction checks found no unexpected full service identifiers in **69**
artifacts. Manifest SHA-256:
`57e939b3b7d25c0d1e15d075a217c1261b78287af992ec2c0441200f89ee578d`.

Batch 1390 was staged, not deployed. Live Batch 1389 still reports
**810** verified named employers and **2,150** verified affiliations.

Replay the [evidence bundle](../research/evidence-box654-closeout_batch-1390_2026-12-05.json)
into a private copy of the previous checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box654-closeout_batch-1390_2026-12-05.json
```

Next: **Box 655**, with **19** filings on printed p. **397** rows
**31–46** and p. **398** rows **1–3**.
