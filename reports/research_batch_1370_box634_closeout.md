# Batch 1370: Box 634 documentary review

Reviewed **44** filings at **230/86/39/02**, printed p. **384** rows
**33–46** and p. **385** rows **1–30**. The rendered pages preserve
`Record`, `French`, and the clipped `photogra` label. None is
interpreted as an earlier occupation. The raw transcription is unchanged.

## Findings

- **Conyers Read.** The [AHA memorial](https://www.historians.org/person/conyers-read/)
  dates his part-time executive secretary role to 1933–1941.
  The [1940 annual minutes](https://www.historians.org/wp-content/uploads/2024/08/1940-Annual-Report.pdf#page=33)
  confirm a paid reappointment in 1941. The role overlapped with his
  [Penn professorship](https://archives.upenn.edu/collections/finding-aid/upt50r282/);
  leave was not a termination date, and neither employer is designated
  the uniquely last civilian job. Read's immediate government affiliation
  remains the Coordinator of Information. Earlier Chicago history teaching
  is corroborated by the [university's 1912 staff list](https://campub.lib.uchicago.edu/text/?docId=mvol-0001-0018-0000).
  The AHA account alone supports a qualified Princeton instructorship.
- **Gregory S. Razran.** The [Queens College account](https://nameexplorer.urbanarchive.org/pr/nameexplorer/post/9cd5be2d-ec6b-4357-9c0f-74aefbc9bd1b)
  dates his teaching from 1940. His [1942 JAMA byline](https://doi.org/10.1001/jama.1942.02830380058027)
  independently records the department. The source does not date his
  first OSS consultancy exactly or establish Queens as last or immediate.
  One Queens College employment claim remains public; the separate
  superseded last-employer claim is not published. Earlier Columbia
  affiliation remains documented without a disputed end date.
- **Virginia Rathbun.** [Skidmore](https://www.skidmore.edu/news/2019/0307-virginia-stuart.php)
  and the [Army historical account](https://www.dvidshub.net/news/580465/virginia-rathbun-joins-oss-nov-1943)
  document graduation followed by November 1943 OSS entry. The Army account
  also records an unsuccessful application to the WAVES in the interval.
  That is not Navy service, and neither source supplies her exact status
  immediately before OSS. Skidmore remains an earlier student affiliation.
- **Daniel Ravenel.** The [Charleston Propeller Club's roster](https://www.propellerclubchs.com/past-presidents)
  documents a 1941–1942 presidency. It does not establish paid employment
  or activation in the Naval Reserve.
- **Tadeusz Rawski.** [Micgiel's study](https://www.universitas.com.pl/en/books/1167-project-eagle-polscy-wywiadowcy-w-raportach-i-dokumentach-wojennych-amerykanskiego-biura-sluzb-strategicznych.html),
  pp. 160–161, note 205, cites RG 226, Entry 210, Box 5, Folder 29.
  It links Rawski with Tadeusz Hahn and describes compulsory German Army
  service preceding his documented OSS-associated activity. The Polish
  rank reported in the secondary sources differs from the index grade.
  The military finding is qualified pending comparison of the original
  files; it is not a civilian employer or an immediate OSS predecessor.
- **Army records.** Nine exact-name protected-field matches date Army
  intake; eight carry usable broad civilian codes. One recorded student
  category gives no school. An earlier Army use of that number is not
  assumed to have the same meaning before the verified amendment.
  Three conflicting field matches receive no Army chronology or
  occupation. The earlier Army intakes for Rath and Rawle predate formal
  OSS, but neither establishes a unit or direct transfer.

## Checkpoint and verification

Added **44** research attempts, **22** affiliations and **22** claims;
revised **4** affiliations and **5** claims in place. Net changes:
**53** claim-to-source links, **32** citations, **15** unique source
documents and **2** organizations. The Box 634 dispositions are **27**
archival reviews, **10** temporal reviews, **3** conflicts, **1** identity
review, **1** earlier-employer finding, **1** verified employer and **1**
occupation-only profile.

All **23,978** printed rows remain linked to **23,932** active profiles.
All profiles have documented attempts and archival assessments, totaling
**43,409** attempts; that is not completed research. **807** profiles have a
verified employer (**3.3721%**); **2,106** have a verified affiliation
(**8.7999%**); **11,995** remain in archival-review status. The database
holds **15,429** citations to **9,021** distinct documents. See
[coverage counts](research_coverage.md) for the complete disposition and
confidence distributions.

SQLite integrity, foreign keys, immutable row fields and person links
passed. Re-importing preserves evidence keys and record counts. The
[200-profile audit](profile_audit.md) passed all seven checks. Test
discovery ran **1,291** tests, including one fixture skipped there and
passed separately against the private checkpoint.

The staged export contains **16,026** public claims. All **67** assets
verified (**194,159,512 bytes**); manifest SHA-256
`82a408268538ee1c81438d8e6ba4ada3fba58a4801326f906f8327af88be3116`.
Seven direct profile assertions passed, and the identifier scan found no
unexpected full identifiers in **69** public artifacts.

The profile projection now withholds sensitive record-type notes but
retains all original index fields in private SQLite. This batch did not
access any underlying sensitive records. No production build or deployment
was performed. The live site remains at [Batch 1360](release_batch_1360.md).

Replay the [reviewed bundle](../research/evidence-box634-closeout_batch-1370_2026-12-05.json)
against a private working copy with:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box634-closeout_batch-1370_2026-12-05.json
```

Next: Box **635**, printed p. **385** rows **31–46** and p. **386**
rows **1–6 and 9**. Printed rows 7 and 8 are Box 636.
