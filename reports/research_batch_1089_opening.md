# Batch 1089 opening: page 179

Eleven first research dispositions were recorded November 29, 2026
(America/New_York). They are not in the Batch 1088 release; 35 of the 46
printed page 179 rows still need first review.

- The [May 1944 OSS Personnel Board proceedings](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=48)
  give Everett M. Greaser's January 1941 Army entry through the National
  Guard, December 1942 commission and August 1943 OSS assignment. The
  [1938 West Virginia roster](https://worldwartwoveterans.org/wp-content/uploads/2020/10/National-Guard-of-the-State-of-West-Virginia-1938-PDF-Book.pdf)
  independently names him as a private first class in the 201st Infantry
  headquarters company at Terra Alta. The subsequent Army branch is
  strongly date-bounded as the immediate predecessor; its final unit
  and any civilian employer remain unknown.
- The [same board's May 16 proceedings](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=43)
  identify Edward J. Green as the Navy's regional public-relations
  executive immediately before OSS. Earlier industrial-relations
  consulting is an occupation, not a named employer or proof of
  self-employment. An identically named Marine is not the indexed officer.
- The [translated Vassiliev notebooks](https://www.wilsoncenter.org/sites/default/files/media/documents/publication/Yellow_Notebook_No.2_Translated1.pdf#page=45)
  give overlapping earlier work for Stanley Graze at Brookings and the
  New York Bankers Association, and subsequent Treasury and War Production
  Board assignments. The [1953 Senate report](https://www.scribd.com/document/694985923/1953-Interlocking-Subversion-in-Government-Departments)
  independently names the War Production Board and Army service, not
  the exact appointment dates. The four claims are qualified and
  excluded from verified employer analytics. No last civilian employer,
  immediate assignment or specific college is inferred.
- Eight privately reviewed nonshared Army matches support seven
  occupational categories without a named employer. The February 1945
  entry of the person printed as MIllard L. Gray is retained as private
  identity evidence, not published as pre-OSS employment.

The page 179 checkpoint has eight `occupation_only_found` and three
`needs_temporal_review` dispositions. Four targeted tests passed.
`python3 -m scripts.generate_batch1089_opening_bundle` recreates 11 attempts,
15 affiliations and claims, 46 claim-source links, eight source
registrations and eight Army identity decisions. Two replays retained
11 distinct attempts and eight decisions, with SQLite integrity and
foreign-key checks passing. Five reused organization records retain
their prior normalization metadata. Bundle SHA-256:
`9d89fb24cf56215edc0876df6a61239914bf7c48143ae396af9ddc0ebc1e4fb6`.
No authenticated Catalog call or examination of a physical file was used.

| Measure | Checkpoint | Coverage |
| --- | ---: | ---: |
| Printed rows linked | 23,978 of 23,978 | 100% |
| People with a saved attempt | 19,177 of 23,935 | 80.1212% |
| People with a verified affiliation | 1,339 of 23,935 | 5.5943% |
| People with a verified employer or self-employment finding | 595 of 23,935 | 2.4859% |
| People assessed for archival follow-up | 18,016 of 23,935 | 75.2705% |

There are 4,758 unstarted profiles, 1,259 in progress, 10,788 requiring
archival review and 34,558 saved attempts. There are 8,914 source
registrations and 5,075 distinct source documents. Claim counts:
2,069 confirmed, 5,876 high, 3,737 medium, 288 low, 487 conflicting and
two unresolved.

Next: review the remaining 35 rows. The [Hoover alphabetical index](https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full#page=8)
points to Eleanor Greco in an Algiers roster; inspect the corresponding
separate board section before assigning an occupation. Do
not identify the T-initial Julian Green in the index as the writer
Julian Hartridge Green on the basis of surname and forename. Compare
the two separately indexed Robert H. Greens against their original
folders instead of merging them based on Navy rank and name.

For the next Army review, the original NARA codebook, physical PDF p. 173
(printed XIV), identifies Louis L. Greco's group 827 as fabrication of
textile products, not elsewhere classified. It names no employer. Keep
his filing distinct from Peter and Eleanor Greco. The Howard W. Green
candidate has a protected match but not the indexed middle initial in
the Army name; examine the raw alignment and any unrelated same-name
service record before taking an identity decision.
