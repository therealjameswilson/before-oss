# Batch 1371: Box 635 documentary review

Reviewed **23** filings at **230/86/39/02**: printed page **385**, rows
**31–46**, and page **386**, rows **1–6 and 9**. Visual inspection
confirms that the index briefly switches to Box 636 at rows 7 and 8,
then returns to 635 for Joseph F. Reddish. Both intervening Redding
records remain unchanged in Box 636. `Name pl`, `Record`, `photogra`,
and `Extract fr` are retained as printed, not expanded into occupations.

## Findings

- **Olive I. Reddick.** Hood College's student yearbooks confirm that
  Reddick was a **Professor of Economics and Sociology**: see
  [1939, PDF image 17](https://api.mdsoar.org/server/api/core/bitstreams/55d9d1f9-0d8a-4172-94cb-03ec07200b6a/content#page=17)
  and [1942, image 20](https://api.mdsoar.org/server/api/core/bitstreams/2b1f8102-e573-4068-8c92-de1051f8d139/content#page=20).
  The affiliation has been corrected in place from qualified
  institutional association to verified earlier employment.
  The sources do not establish the exact appointment, leave, or
  OSS start date. The same faculty listing credits degrees from Ohio
  Wesleyan, Columbia and Radcliffe, recorded separately as education
  with no inferred attendance years or jobs at those schools.
- **Constantino Reboa.** The [wartime interview, CIII, printed pp. 24–25](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=24)
  records civilian work as a radio officer in the Italian Merchant
  Marine. It places him in U.S. internment at OSS recruitment and
  describes Army induction through OSS, corroborated by the August
  1943 Army intake. The merchant service is retained as his documented
  civilian work, but the interview identifies no shipowner or company.
  Internment is his status at recruitment, not a job or an earlier
  active U.S. Army assignment. The facility is not named.
- **Margot F. Reck and Willis C. Reddick.** [Reck's obituary](https://www.legacy.com/us/obituaries/kansascity/name/margot-reck-obituary?id=4262627)
  reports a Smith College design degree and OSS cartography.
  The education is qualified, with no verified date or immediate
  designation; the dates of her aviation service were not resolved
  from the official class register. For Willis C. Reddick, the
  [secondary historical account](https://www.psywarrior.com/FrederickJohnsonOSS.html)
  describes an Army-to-OSS sequence and earlier printing. The Army
  sequence is qualified, and no employer, original transfer order,
  dates of service or named unit were established.
- **Louis M. Ream and Army cards.** [Donald C. Stone's September 1945
  memorandum](https://history.state.gov/historicaldocuments/frus1945-50Intel/d16)
  independently confirms the deputy, not his prior work. The younger
  executive's biography is not his prehistory. Five exact-name Army
  cards include Reboa and give dates and broad categories; none names
  a prior employer. A pre-amendment category for Daniel R. Reason is
  not expanded. Vincent Rebar's amended category gives no school.
  Joseph F. Reddish's laboratory category and James J. Redding's
  bakery-production category give neither named employers nor precise
  duties.

## Checkpoint and verification

Added **23** reviewed attempts, **13** affiliations, **13** claims, **30**
net claim-to-source links and **22** citations to **9** additional distinct
documents. Revised two affiliations and two claims in place, with no new
organizations. Box dispositions: **15** archival review, **5** temporal
review, **2** occupation-only and **1** documented earlier employer.

Index linkage remains **23,978 / 23,978**. All **23,932** active profiles
have documented attempts, source inspections and archival assessments.
There are **43,432** logged attempts, **807** verified employer profiles
(**3.3721%**), **2,108** verified affiliation profiles (**8.8083%**), and
**11,989** profiles in archival-review status. Reboa no longer counts as
a named-employer profile, offsetting the addition of Reddick. There are
**15,451** private citations to **9,030** distinct documents. See the
[coverage report](research_coverage.md) for full status and confidence
counts. Documented attempts do not establish completed research.

SQLite integrity, foreign keys, immutable printed fields, person links
and repeat import passed. All seven [200-profile audit](profile_audit.md)
checks passed. Python discovery ran **1,296** tests; the private-source
fixture skipped there passed separately. The staged public projection contains **16,039** claims,
with all **67** assets verified (**194,285,783 bytes**, manifest SHA-256
`fa01ffd1be09150524c76237639827f1d0698b841fc89452dc46d946e7071211`).
The identifier audit found no unexpected full values in **69** staged
artifacts.

Replay the [reviewed bundle](../research/evidence-box635-closeout_batch-1371_2026-12-05.json)
into a private copy of the preceding checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box635-closeout_batch-1371_2026-12-05.json
```

Next: Box **636**, **27** filings on printed page **386**, rows **7–8
and 10–34**.
