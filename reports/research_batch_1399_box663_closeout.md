# Batch 1399: Box 663 documentary review

Reviewed all **27** filings at `230/86/39/06`: [printed p. 401](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=401),
rows **36–46**, and [printed p. 402](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=402),
rows **1–16**. Checked the printed names, grades, box and location against
renderings with the service-number column omitted. Neither shared-field pair
was merged or attributed a role from the comparison.

## Findings

- **Theodore D. Rousseau Jr.** The [Metropolitan Museum finding aid](https://www.libmma.org/digital_files/archives/Theodore_Rousseau_records_b18461839.pdf#page=4)
  documents Eton, the Sorbonne and Harvard as places of study. It also
  describes research on medieval French art in Europe without naming an
  employer or sponsor. The [National Gallery](https://www.nga.gov/about/monuments-officers)
  supplies his separate 1940–1941 Assistant Curator of Painting appointment.
  The [National Archives](https://www.archives.gov/research/holocaust/art/oss-art-looting-investigation-unit-reports.html)
  corroborates the intervening naval attaché work in Spain and Portugal.
  An exact direct transfer date into OSS is still unverified.
- **Leland L. Rounds.** The [University of Edinburgh dissertation](https://era.ed.ac.uk/server/api/core/bitstreams/7eef966a-a33d-4d7c-b11b-5b71243d079e/content#page=28)
  links the American vice consul at Oran to earlier volunteer flying in
  French service. The [1917 roster](https://oregonnews.uoregon.edu/lccn/sn83045782/1917-12-23/ed-1/seq-9/ocr/)
  and [Air Force Academy finding aid](https://usafa.insigniails.com/Library/DigitalMedia/Finding%20Aid_MS%2019-Lafayette%20Flying%20Corps%20Association1b05e45fea8c4abcb487cd7d2f5482d4.pdf#page=10)
  corroborate the name and aviation association, not precise squadron dates.
  The [Foreign Service Journal](https://afsa.org/sites/default/files/fsj-1979-06-june_0.pdf#page=28)
  describes a separate 1942 Allied Force Headquarters consultation in London;
  that is neither a new civilian employer nor a dated OSS transfer.
- **Robert R. Rovzar.** His [obituary](https://www.legacy.com/us/obituaries/providence/name/robert-rovzar-obituary?id=16065331)
  reports 82nd Airborne service beginning in January 1941, but the
  [Army's unit history](https://www.army.mil/article/181163/podcast_series_explores_100_year_history_of_82nd_airborne_division)
  says the division was reactivated in March 1942 and reorganized as airborne
  in August 1942. The original record now preserves the reported service with
  its explicit conflict, without a calendar start or immediate-transfer flag.
  The obituary separately names the American School in Mexico City before
  Georgetown; the school claim remains qualified.
- **Army comparison.** Of **13** exact eligible fields, **4** unshared name
  agreements support dated intake for Walter Rothschild, Paul Rothstein,
  Lars N. Rottinger and Marcello G. Rotundo. The records give only broad
  civilian categories: residual professional work, stenography/typing,
  sailors/deckhands and student status respectively. Reserve entry is not
  activation. No card establishes a company, ship, school or OSS transfer.
  **7** field results disagree with the printed names, including the shared
  Rottenberg/Rattenberg field; **2** miss, including the shared
  Rottersmann/Rettersmann field. Both pairs remain separate. The two
  unbridged James Rothschild and John Rovello identity leads stay private.

## Coverage and validation

Added **27** attempts, **15** new public affiliations, **8** public evidence
conflicts and **2** private leads; amended **4** existing affiliations and
their claims under stable IDs. Box 663 dispositions: **10** archival review,
**8** conflicts, **5** temporal review, **2** identity review, **1** verified
employer, **1** documented prewar employer. Neither employer disposition
represents a newly verified named employer in this batch.

The checkpoint preserves **23,978** linked index rows and **23,931** active
profiles. All have a recorded research attempt, a source inspection and an
archival assessment. That is not the same as a documented prehistory for
everyone. There are **44,174** attempts, **16,081** citations, **9,375** unique
cited documents, and **718** possible duplicate groups. **813** people have
verified employers (**3.3973%**); **2,166** have verified affiliations
(**9.0510%**); **11,734** profiles explicitly require archival review. Employer
affiliation records (named employers or self-employment) by claim tier:
**92 confirmed**, **1,017 high**, **399 medium**, **3 low**, **4 conflicting**,
**1 unresolved**. See the [coverage report](research_coverage.md) for the
complete distribution of statuses and all claim tiers.

Repeat import, SQLite integrity and foreign-key checks passed. Printed
fields, row-to-person mappings and supersessions are unchanged. All **27**
public projections match SQLite, including four distinct public profiles
for the two shared-field pairs. The automated audit passed on **200**
stratified profiles. The verified public manifest covers **67** assets
(**198,820,061 bytes**); the identifier scan found zero unexpected full
service numbers in **26,276** files. Manifest SHA-256:
`a375ee7d8491ad7934380eb81bdbd4e8e627c26d366df3fc9a2a7fd3c688f14d`.

The Astro build produced **26,204** routes under `/before-oss`, including
all **23,931** profiles and **10** legacy profile redirects. Internal links
passed; **55,575** external URLs were inventoried, not all fetched. The
Python suite ran **1,437** tests including one ingestion-dependent skip,
which passed separately against the checkpoint. All **18** targeted browser
checks passed on desktop, tablet and phone.

This batch is staged, not deployed. The [live site](https://therealjameswilson.github.io/before-oss/)
still serves verified Batch 1396, including the [oil-company category](https://therealjameswilson.github.io/before-oss/oil-companies/).

Replay on a private copy of the previous checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box663-closeout_batch-1399_2026-12-05.json
```

Next: **Box 664**, **29** visually checked filings on printed p. **402**,
rows **17–45**. Preliminary comparison of **13** eligible Army fields
(including **2** shorter fields used only as leads) returned **6** name
agreements, **4** disagreements and **3** misses. These are not yet
identity or affiliation decisions. For David N. Rowe, the [Hoover finding aid](https://cdn.calisphere.org/data/13030/kd/kt3p3034kd/files/kt3p3034kd.pdf#page=3)
and [biographical note in a contemporary volume](https://d-nb.info/981104053/04#page=14)
are starting points for separating academic appointments, government
assignments and the COI-to-OSS transition. The [Truman Library photograph](https://www.trumanlibrary.gov/photograph-records/97-1770)
names Colonel Sidney S. Rubenstein in 1950; it is an identity lead, not
evidence of a pre-OSS job.
