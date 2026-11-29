# Batch 1067 opening checkpoint: Richard Frye and Daniel Fuchs

Reviewed November 29, 2026 (America/New_York). Both profiles are saved in
SQLite and are not part of the Batch 1066 public release.

- Page 157, row 28, Box 254 lists Richard N. Frye. The
  [Harvard faculty minute](https://officeofthesecretary.fas.harvard.edu/sites/g/files/omnuum2291/files/2024-11/Frye%20Memorial%20Minute.pdf)
  identifies his 1939 graduate study and later OSS service.
  [A. Shapur Shahbazi's biography](https://richardfrye.org/files/Richard_N._Frye_Bio_by_Prof._Sh._Shahbazi.pdf)
  separately names the Harvard-Yenching Institute fellowship and dates
  his initial Afghan desk assignment to the Coordinator of Information.
  The faculty minute uses the OSS name retrospectively in its account of
  the 1941 sequence. The assignment is qualified; require orders for the
  exact COI/OSS transition and the nature of Navy status. Neither student
  status nor fellowship support is treated as employment.
- Page 157, row 36, Box 254 lists Daniel Fuchs. The
  [Michener Art Museum profile](https://bucksco.michenerartmuseum.org/artists/daniel-fuchs/)
  dates elementary teaching in the New York public-school system to
  1930–1937. Fuchs's
  [firsthand interview](https://www.theparisreview.org/blog/2014/07/16/the-golden-west-an-interview-with-daniel-fuchs/)
  documents his prewar Warner Bros. work; the
  [Museum of Modern Art film program](https://press.moma.org/wp-content/press-archives/PRESS_RELEASE_ARCHIVE/james_wong.pdf)
  corroborates the studio's screenwriting credit. His
  [Los Angeles Times obituary](https://www.latimes.com/archives/la-xpm-1993-08-10-me-22229-story.html)
  identifies Navy and OSS service. It does not establish a direct
  studio-to-OSS transfer, a last civilian employer, or a dated Navy posting.
- Bundle SHA-256:
  `f3f2151421d1a423af093cb9f620ba0ec995c09d40a25805ba2f7d9b7edd4509`.
  There are nine source registrations, five affiliations and claims,
  17 claim-source links and two first-attempt records. Disposable and
  canonical imports passed SQLite integrity and foreign-key checks.

Working totals: **23,978/23,978 linked rows**, **23,935 active profiles**,
**18,175 attempted (75.9348%)**, **1,280 verified affiliations (5.3478%)**,
**588 verified employers (2.4567%)**, **17,052 archival dispositions
assessed (71.2429%)**. There are 5,760 not started, 1,262 in progress,
10,599 requiring archival review, 33,551 attempt records and 8,512
citations across 4,809 distinct documents. Claims: 2,053 confirmed, 5,763
high, 3,465 medium, 276 low, 480 conflicting and two unresolved.

## Resume

Review the remaining 44 entries on page 157. The dry run scanned
9,200,232 Army records and confirmed 15 eligible index rows, 14 hits,
one nonhit (row 30), 12 name agreements and two name conflicts (rows
31 and 34). No identifiers were shared and no additional claims were written. Check the exact
occupation codes and variant identities before making claims. Keep
Richard L. Fry, Richard N. Frye, and the three Fuchs records separate.

Regenerate the opening dossier with
`python3 -m scripts.generate_batch1067_opening_bundle`. The next public
build should follow the remaining individual reviews.

The Batch 1066 push warned about the build-time aggregate
`site/src/data/generated/people.json`: it is 84,530,073 bytes and is
read by the person and analysis page builders. This did not block the
release, but the growing file risks
[GitHub's single-file limit](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github).
Use the compressed aggregate or the validated profile shards in the
build, remove the redundant uncompressed aggregate from tracking, and
verify that the full profile set and analytics are unchanged before
publishing that migration.
