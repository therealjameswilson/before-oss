# Batch 1379: Box 643 documentary review

Reviewed **38** printed filings on p. **391**, rows **2–39**, at
**230/86/39/03**. They represent **37** active profiles. The public-safe
column renders preserve both Roy K. surname spellings, the two distinct
Allen R. Richter entries, both printed suffixes and the literal notes.
No clipped note was expanded into a job, nationality or allegation.

## Findings

- **Allen Robert Richter — last documented civilian employer.** The
  [1941 Broadcasting yearbook, printed p. 122](https://www.worldradiohistory.com/Archive-BC-YB/1941/Radio-All-BC-YB-1941.pdf#page=20)
  lists *Allen Richter* on the
  chief engineer line for **WOC**, Davenport, Iowa. It names
  **Tri-City Broadcasting Co.** as licensee. His [obituary](https://www.dignitymemorial.com/obituaries/rogers-ar/allen-richter-8245542)
  corroborates Davenport, radio training and 1941 Army entry, and
  the [NPS history](https://www.nps.gov/articles/oss-in-action-the-pacific-and-the-far-east.htm)
  independently corroborates prior communications work. The directory
  supports a named role before Army service, not an exact hiring or
  departure date. The older occupation observation was updated in
  place rather than counted as an additional job.
- **Army training and the COI transition.** [Sacquety, p. 36, n. 52](https://oaktrust.library.tamu.edu/server/api/core/bitstreams/b13e7264-3688-47ef-84eb-6cd0f833fb92/content#page=45)
  cites Richter's account of leaving Fort Monmouth officer training
  for an enlisted assignment with the **Coordinator of Information**.
  The [Eisenhower Library finding aid, EL-VOH-WWII-250](https://www.eisenhowerlibrary.gov/sites/default/files/finding-aid/Video%20Oral%20History%20WWII%20finding%20aid.pdf#page=65)
  independently links him to the Signal Corps and Fort Monmouth.
  Fort Monmouth precedes COI; COI directly precedes the formal OSS
  transition. The reported Kansas City trade schooling is a qualified
  affiliation, not employment. None of the new affiliations was
  copied onto the adjacent captain's filing.
- **Melvin Richter.** His [biographical profile](https://www.melvinrichter.com/profile/)
  places Mandarin study at the **University of Pennsylvania** before
  his OSS assignment in China; [IAS](https://www.ias.edu/scholars/melvin-richter)
  records the language training in 1944. His earlier Boston Latin
  and Harvard studies, and the dated February 1943 Army intake,
  are listed separately. Penn is not an employer, and the record
  does not establish a program title or his first OSS effective date.
- **Roy Kirby Rickerson.** The [LSUS index to *The Fighting Men of Louisiana*](https://nwla-archives.org/indexes/fightingMenLaIndex.pdf#page=46)
  provides his full name and points to printed p. 189; the actual
  biography still needs inspection. Shared protected evidence and the
  published [Army lieutenant](https://www.dvidshub.net/news/427311/pfc-weiss-begins-his-adventure-southern-france)
  and [NPS captain](https://www.nps.gov/parkhistory/online_books/oss/chap9.pdf#page=78)
  references support the existing consolidated profile. Neither
  published grade dates an earlier assignment or a civilian job.
- **Other Army comparisons.** Seven same-name exact cards support
  dated intake. Categories such as retail management, sales, painting,
  glass production, student and automobile manufacturing name no
  firm or school. A short-field hit without corroboration and a
  different-name, post-OSS card were excluded. Eight comparisons had
  no hit, including two tests of Rickerson's already-linked filings.

## Checkpoint and verification

Added **37** reviewed attempts, **19** net affiliations and claims,
**2** organizations and **23** net citations to **10** additional
distinct documents. Scope outcomes: **28** archival-review profiles,
**7** temporal reviews, **1** unresolved conflict and **1** verified
employer.

All **23,978** printed rows remain linked to **23,932** active
profiles. All active profiles have a logged attempt, a source
inspection and an archival assessment. The checkpoint has **43,691**
logged attempts; **811 / 23,932** verified named-employer profiles
(**3.3888%**), **2,133 / 23,932** verified-affiliation profiles
(**8.9128%**), and **11,918** profiles requiring archival review.
It contains **15,654** citations to **9,128** distinct documents.
See the [coverage report](research_coverage.md) for the full
status and confidence breakdown. Logged attempts are not completed
research histories.

SQLite integrity, unchanged printed fields and person links,
foreign keys and repeat import passed. The 200-profile audit passed
all seven checks. Six staged profiles passed direct content
checks. Python discovery ran **1,334** tests, with the one skipped
database fixture passed separately. The staged projection has
**16,227** public claims and **67** verified assets (**195,989,035
bytes**); no unexpected full service identifiers appeared across
**69** scanned artifacts. Staged manifest SHA-256:
`799d5579a27df4c71f62bf6c0e6facb7bd70bf25c4c4a9ced85e8d56575298f3`.
Batch 1379 was staged, not deployed.

Replay the [reviewed evidence](../research/evidence-box643-closeout_batch-1379_2026-12-05.json)
against a private copy of the preceding checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box643-closeout_batch-1379_2026-12-05.json
```

Resume with Box **644**, **27** filings on p. **391**, rows **40–46**,
and p. **392**, rows **1–20**.
