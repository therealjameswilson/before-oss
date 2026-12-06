# Batch 1423: Box 687 documentary review

Visually checked **25** Box 687 filings:
[p. 414 rows 28–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=414)
and [p. 415 rows 1–6](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=415).
P. 414 row 28 is at `230/86/40/02`; all other filings in
the box print `230/86/40/03`. The clipped `Schonae` note and
both `French` notes remain as printed. The two Marcel
spellings, two Otto P. Schonfield filings, and three Samuel A.
Schreiner filings remain separate. No printed fields or person
mappings were changed.

## Documentary decisions

- **Carl E. Schorske.** In his [1987 ACLS lecture](https://www.acls.org/wp-content/uploads/2021/11/Haskins_1987_CarlSchorske.pdf#page=13)
  he identifies his Harvard **History I graduate teaching
  assistantship in 1940**. This is a newly verified named earlier
  employer, separate from graduate study and his recruitment
  out of Harvard. The [Princeton biography](https://www.princeton.edu/news/2015/09/19/carl-schorske-who-reshaped-study-cultural-history-dies-100)
  corroborates the education and wartime service. Earlier Columbia
  study is recorded as education. The lecture retrospectively uses
  the OSS name for work before Pearl Harbor; the
  [NARA timeline](https://www.archives.gov/research/military/ww2/oss/timeline)
  dates formal OSS establishment to 1942. No exact predecessor
  appointment, teaching end date, or direct handoff from the
  teaching position is inferred.
- **Frank Schoonmaker.** His [1933](https://www.newyorker.com/magazine/1933/11/18/moselle-and-rhine-wines)
  and [1935](https://www.newyorker.com/magazine/1935/02/02/wines-and-liquors)
  New Yorker bylines document wine writing, not a staff position.
  A different [1937 wine column](https://www.newyorker.com/magazine/1937/10/02/markets-and-menus)
  independently lists his importing business. A [1958 profile](https://www.newyorker.com/magazine/1958/05/17/a-dreamer-of-wine)
  describes prewar staffing and the firm's 1942 shutdown. The
  importing company retains its identifiers and existing place
  in his pre-OSS chronology, without inferring the date of a
  magazine hiring or the exact day of OSS transfer.
- **Elizabeth P-I Schorske.** A [1943 periodical marriage notice](https://wiki.kkg.org/images/7/77/THE_KEY_VOL_60_NO_3_OCT_1943.pdf#page=68)
  corroborates the Rorke/Schorske name connection, and a
  [later obituary](https://www.latimes.com/local/obituaries/la-me-carl-schorske-20150919-story.html)
  dates the marriage to 1942. Neither links her directly to
  this particular personnel filing. The prior identification remains
  probable. The source crop and coordinate check put `P-I` in the
  middle-initial column, not RANK; it remains unexpanded.
- **Anton B. Schrader and the French filings.** The
  [Museum Engelandvaarders biography](https://digitaalmonument.museumengelandvaarders.nl/namen/l92hin-ysb8w4-kpbc4g)
  documents his earlier 1939 Indology study at Utrecht. It is
  not employment and does not replace his documented paid
  food-supply bureau role. The two French annotated cases remain
  separately linked to their prior wartime documentation.
  Neither the Henri Schouler history nor Émile Schouwer's
  defense-file and award references identifies a civilian job
  or dates a prior posting.
- **Protected Army checks.** Of **12** exact-field comparisons,
  **8** returned cards and **4** missed. **Two** shorter,
  lead-only comparisons missed. One exact card returned a
  substantively different name for Lawrence S. Schottenham,
  now explicitly recorded as an identity conflict with no role
  attributed from that card. Two name-matched cards date to
  **1946** and are not used as earlier work. The remaining
  **five** named intake matches give **five** qualified civilian
  occupation categories but name no employer. Only the third
  Samuel A. Schreiner filing has the exact bridge to the **Jr.**
  Army form.

## Coverage and validation

Added **25** attempts, **14** affiliations, **14** claims, and
**27** citation records; revised one existing affiliation and
two claims. Box outcomes: **8** primary archival, **8** identity
and **5** temporal review statuses; **1** conflict;
**2** documented earlier employer outcomes; and **1** verified
employer status.

All **23,978** printed rows remain linked to **23,930** active
profiles. All profiles have a documented attempt, source inspection
and archival assessment. That does not mean every prehistory is
established. SQLite records **44,764** attempts, **16,615**
citations and **9,616** distinct source documents. **820**
people have a verified named employer (**3.4267%**) and **2,216**
have a verified affiliation (**9.2603%**). **11,443** profiles have
primary archival-review status.
[Exact statuses and confidence counts](research_coverage.md).

SQLite integrity, foreign keys and the 200-profile automated audit
passed. The bundle replays without increasing the number of
attempts or claims. No printed fields or source-to-person membership
changed.

The staged `/before-oss` build has **26,266** HTML routes,
with none lost. It retains **23,930** direct profiles in **26**
shards, **11** former-profile redirects, and adds Utrecht
University. All internal links resolved. **55,773** external
URLs were inventoried, not all fetched. All **67** manifest
assets matched (**203,086,016** bytes); SHA-256:
`968719b3c04f87ee8d086afc85d071d88c820ed26430c91205b3f7373b37171f`.
The protected-identifier scan found no unexpected matches in
**26,338** public artifacts. The live site is still
[Batch 1417](release_batch_1417.md).

The Python suite ran **1,510** tests with one checkpoint-dependent
skip; the affected file passed separately on the populated database.
All **81** staged browser checks passed across desktop, phone
and tablet: **12** Box 687, **33** core, **6** analysis, and
**30** axe accessibility checks.

Replay on a private copy of the Batch 1422 database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box687-closeout_batch-1423_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 688](../research/box688-opening_2026-12-06.md), **19**
filings on p. 415 rows **7–25**, then the next public snapshot.
