# Batch 1290: Box 551 Free Thai and earlier Army affiliations

Rechecked all **21** Box 551 negative dispositions with one
nonplanned log. Five profiles need individual chronology review,
seven need identity review, five gained only qualified occupational
evidence, and four require original-file research. The batch
adds five verified earlier affiliations, eleven qualified claims,
and no named civilian employer.

## The two Free Thai filings

The [Pridi Banomyong Institute's history](https://pridi.or.th/th/content/2022/08/1210)
identifies **Chok Na Ranong**, indexed **Chok Naranong**, as the
person who proposed the name *Seri Thai* at a U.S. organizing
meeting. It places the organizing period between December 1941
and May 1942, before formal OSS creation. A [Thai retrospective](https://mgronline.com/onlinesection/detail/9590000033103)
independently identifies him at that meeting and calls him a
Harvard student. The organizing affiliation is supported at high
confidence. The named study claim remains qualified: no registrar
record, degree, paid position, or individual OSS accession date
was verified.

The printed **A. Napombejara** supplies an initial only.
[E. Bruce Reynolds's index](https://assets.cambridge.org/052183/6018/index/0521836018_index.pdf#page=1)
links the romanizations *Anon na Phomphet* and *Anonda na
Pombejara*. An [institutional history](https://pridi.or.th/th/content/2025/02/2354)
places that candidate in the first U.S. Free Thai group, while
[Phoonsuk Banomyong's memoir](https://pridi.or.th/th/content/2021/12/909)
describes his study in the United States before joining the
movement. The memoir does not name a school. The likely match
needs a signed record; the study claim is qualified and the
proposed expanded name is not installed as a confirmed alias.

## Army records before formal OSS creation

| Person | Recorded date | Military affiliation |
| --- | --- | --- |
| John B. Napoles | September 25, 1941 | U.S. Army enlistment |
| Boleslaus V. Narewski | May 5, 1942 | U.S. Army enlistment |
| Ralph R. Napolitano | May 14, 1942 | Enlisted Reserve Corps entry |
| Joseph J. Nardi | May 18, 1942 | U.S. Army enlistment |

The [matched Army records](https://catalog.archives.gov/id/1263923)
record these events after COI began and before the formal creation
of OSS. They establish neither direct transfers nor immediate
predecessor units. The reserve date does not establish the date
Napolitano entered active duty. A [Polish historical compilation](https://archiwum.ipn.gov.pl/download/1/18434/1-34074.pdf#page=108)
lists Narewski with OSS personnel in Yugoslavia; it does not
identify his first OSS posting or an earlier workplace.

Nine [Army civilian categories](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf)
name no workplace: Napoles, miner or mining-machine operator;
Napolitano, actor; Dino Nardi, sales to consumers; Joseph J.
Nardi, bartender; Warren L. Nardin, commercial artist; Narewski,
meat cutter outside slaughtering and packing houses; John S.
Nash, photographer; Thomas N. Nassoor, mechanical engineer;
Orlando P. Nastri, guard or watchman other than a crossing
watchman. Edward J. Napieralski's code 999 is left uninterpreted.

## Namesakes and original-file route

The [Rollins College Archives](https://blogs.rollins.edu/libraryarchives/2023/05/11/in-remembrance-gold-stars-of-rollins-during-the-armed-conflicts-of-the-twentieth-century/)
documents the education and Air Corps service of Albert
Phillip Nassi. The matching Reserve Corps candidate has a
different protected reference from the index's Albert Nasi.
Those school affiliations are not attributed to this filing.
Consult original commission and predecessor records for Charles
P. Nash, Herman T. Nash, and Colonel John Nash; nearby Sergeant
John S. Nash is a separate filing.

Request Entry A1-224, Box 551, location **230/86/37/04**,
[printed page 337](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=337)
or [printed page 338](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=338).
No original personnel file was newly reviewed.

## Checked working totals

| Measure | Working total |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with documented source inspection | 23,933 / 23,933 |
| Profiles assessed for archival follow-up | 23,933 / 23,933 |
| Logged original-file reviews | 8 |
| Verified employment or self-employment | 789 (3.2967%) |
| Verified affiliation | 1,983 (8.2856%) |
| Requires archival review | 12,424 |
| Negative-protocol dispositions | 728 |
| Negative dispositions with one nonplanned log | 362 |
| Known commissioned within the one-log group | 45 |

Source inspection does not certify the full research protocol.
The [coverage report](research_coverage.json) records all
claim and status totals. Next: Box 552, page 338, row 7
(or row 9 for the commissioned queue).

Replay on a writable Batch 1289 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box551-recheck_batch-1290_2026-12-02.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

Replay retained **21** unique review logs and **16** claims
(five high and eleven qualified medium). All **936** Python tests
passed. SQLite integrity, foreign keys, printed data, profile links
and scans for **17** populated protected fields passed. One Free
Thai organization was added; the existing Army and Harvard entries
were reused. The website was not redeployed.
