# Batch 1655 — Distinguishing employment, study and wartime service

December 17, 2026. The batch reviews **26** people, positions 77–102 in the
[1950 State Department Biographic Register](https://archive.org/details/biographicregist1950unit)
queue. It adds **27** affiliation versions, **53** claim versions and **134**
claim-to-source links. **Eight** identity assessments now have stronger
documentary support. **Six** additional people have a verified employer
or self-employment history. No people or printed rows were merged.

- **Edwin Milton Wright:** The [register, p. 556](https://archive.org/details/biographicregist1950unit/page/556/mode/1up)
  identifies Presbyterian mission school leadership in 1921–37 and a
  separate Columbia history lectureship in 1938–41. His
  [Truman Library interview](https://www.trumanlibrary.gov/library/oral-histories/wright)
  explains the earlier school work and concurrent Columbia studies.
  The [Presbyterian Historical Society finding aid](https://pcusa.org/historical-society/collections/research-tools/guides-archival-collections/rg-91)
  gives the mission-record context, not dates for each school appointment.
- **James S. Kaylor:** A [wartime board interview](https://digitalcollections.hoover.org/internal/media/dispatcher/331585/full#page=119)
  names the Washington Gas Light purchasing section. The
  [register, p. 270](https://archive.org/details/biographicregist1950unit/page/270/mode/1up)
  dates broader gas-company work to 1934–42 but does not give the
  dates of his purchasing appointment. A gas utility is not classified as
  an oil company.
- **Margaret Joy Tibbetts:** Her [Library of Congress interview](https://tile.loc.gov/storage-services/service/mss/mfdip/2004/2004tib01/2004tib01.pdf#page=61)
  and [register entry, p. 505](https://archive.org/details/biographicregist1950unit/page/505/mode/1up)
  support graduate student status immediately before OSS, not employment
  by Bryn Mawr.
- **Thomas Lynn Beyer:** A [1937 Morningside faculty announcement](https://libprod.morningside.edu/omeka/files/original/e59f9f6059b3fa842be3792b52a6de28.pdf#page=1)
  corroborates the English professorship in the
  [register, p. 42](https://archive.org/details/biographicregist1950unit/page/42/mode/1up).
  His later campus printed only as Lawrence College remains qualified.
- **Herbert Block:** The register retrospectively calls his 1944
  institution the Industrial College of the Armed Forces. The
  [National Archives administrative history](https://www.archives.gov/research/guide-fed-records/groups/334.html)
  places that redesignation in 1946. The profile uses Army Industrial
  College for the 1944 affiliation, without inferring a precise OSS transfer.
- **William L. Magistretti:** The [register, p. 319](https://archive.org/details/biographicregist1950unit/page/319/mode/1up)
  identifies a Navy Department consulting, research and translation role
  before Army service. [An OSS colleague's interview](https://warfarehistorynetwork.com/article/an-interview-with-elizabeth-p-mcintosh/)
  independently connects the same Japanese-trained specialist to OSS.

The John Alfred and John Lafayette Barrett biographies remain separate
identity candidates. Robert N. Anderson's Utah-born Navy namesake is
not a match to the exact indexed Army observation. These and other
unresolved employer leads are not counted as verified results.

| Coverage measure | Count |
| --- | ---: |
| Printed index rows linked | 23,978 / 23,978 |
| Active profiles with documented source inspection | 23,929 / 23,929 |
| Logged research attempts | 50,555 |
| Verified employer or self-employment | 1,021 / 23,929 (4.2668%) |
| Verified affiliation, any eligible type | 2,596 / 23,929 (10.8488%) |
| Chiefly requiring archival review | 9,448 |
| Original personnel-file material examined | 9 |
| Citation entries / distinct source documents | 22,260 / 12,638 |
| Possible duplicate groups | 719 |
| Register leads remaining | 123 |

All claim versions: **2,284 confirmed**, **9,296 high**, **7,068 medium**,
**694 low**, **631 conflicting**, and **14 unresolved**. These are not
counts of verified employers. The cohort includes six documented earlier
employer outcomes, one completed affiliation review, one occupation-only
outcome, one temporal review, two identity reviews and 15 archival-review
outcomes.

Two independent SQLite imports agreed on the reviewed content and
preserved every printed field, archival flag, protected classification
and out-of-cohort record. Five older affiliations and their five claims
were superseded without deletion. No additional original personnel file
was examined. The low-disk exporter verified all 67 public assets using
the closed checkpoint and left the private evidence out of the site.

Local browser checks passed at all three screen sizes (**24** cases).
Astro and TypeScript checks passed, the four new exporter guard tests
passed, and the public identifier scan found no unexpected matches.
The first local run of the full Python suite encountered storage I/O
errors while creating seven temporary test databases. That run is not
treated as a pass; consult the release CI run for the full result.
