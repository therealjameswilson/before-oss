# Batch 1063 opening checkpoint: page 153 and student-code follow-up

Research date: November 28, 2026. This checkpoint is in the research
database, not yet in the Batch 1062 public deployment.

- Three previously unstarted profiles have reviewed, dated evidence and saved
  first attempts. Bruno Q. Fox's pre-service employer was the Manitowoc
  Herald Times, where he worked in rural circulation. The later newspaper
  account establishes wartime OSS service but does not establish the direct
  transfer from a military unit.
- Arthur R. Frackenpohl attended the Eastman School of Music before Army and
  OSS service. The school's existing canonical record was reused, and it is
  not an employer for this person. The Army entry date and interview-based
  chronology are disclosed without selecting one as the activation date.
- Rosamond Frame taught at the North China American School, attested in
  dated 1939 and 1940 letters. This is a prewar professional affiliation:
  neither salary nor the final affiliation immediately before her OSS service
  is established. The North China American School and Peking American School
  are kept separate.
- The schema-checked bundle uses 11 sources, two new organization records
  and one previously canonical organization, three high-confidence
  affiliations, and 14 claim-source links. A disposable import and the
  canonical import passed SQLite integrity and foreign-key checks. A disposable
  public-data build verified all three projections without modifying the live
  release. Bundle SHA-256:
  `617ee35380935f71a70851de28d08bdb120adeaa18ea5821b72a44cb3a70e71e`.
- A separate follow-up bundle resolves the code left undecoded for Henry H.
  Meigs and Richard L. Meigs in Batch 1060. A fresh check of the Army file
  confirmed two nonshared exact-name matches. The wartime amendment provides
  qualified student status only; both remain in archival review, with no
  named school or employer. The follow-up added three citations, two
  qualified claims and two review attempts. Follow-up bundle SHA-256:
  `0bad9141447fa089586590fdb5ef6f70a6a380e98d460a3f89cf408b71681899`.
  All three focused Batch 1063 tests passed.
- The local totals are 23,978 linked index rows, 23,935 active people;
  17,992 research attempted (75.1703%), 1,264 verified affiliations
  (5.2810%), 579 verified employers (2.4191%), and 16,874
  archival dispositions assessed (70.4993%). There are 5,943 not started,
  1,262 in progress, and 10,512 requiring archival review. The source register
  contains 8,404 citations across 4,729 distinct source documents, with
  33,367 saved research attempts. Claim confidence counts (all claim types):
  2,050 confirmed, 5,734 high, 3,414 medium, 266 low, 480 conflicting,
  and 2 unresolved.

## Resume

Continue page 153, where 43 profiles are still unstarted. The name-column
render confirms the printed spellings and that Philip Frances's T-3 is in
the middle-initial column; review that displaced grade separately from the
immutable cells. The official bulk-file pass returned 15 exact or compatible
nonshared matches for 16 eligible rows; two of those matches were used here.
Recheck the other 13 against the occupation codebook and published biographies,
and run targeted official and predecessor-affiliation checks for the remaining
profiles. Do not infer a match for the one eligible no-hit or for people
without identity-bearing fields. No authenticated Catalog request was made.

To regenerate the two checkpoint bundles, use
`python3 -m scripts.generate_batch1063_opening_bundle`. Replay with
`python3 -m oss_research import-reviewed-evidence` and each corresponding
`research/evidence-page153-...` or `research/evidence-page315-...` Batch 1063
path. Export and rebuild public data after completing the next publishable
batch; keep the public and local coverage measures distinct until then.
