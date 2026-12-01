# Batch 1213: page 123 Army review and Edward O. Downes

Reviewed **11** previously uninspected profiles from printed page 123
against original sources. Saved **11** individual candidate decisions and
**6** cited claims: **3** high-confidence employer claims for one person
and **3** qualified Army categories that do not name an employer.

- **Edward O. Downes:** the [Ohio State oral-history study and period press
  transcription](https://etd.ohiolink.edu/acprod/odb_etd/ws/send_file/send?accession=osu1204660078&disposition=inline#page=75)
  document work at the **New York Post** before joining the **Boston Evening
  Transcript** as a music critic. The [Metropolitan Opera
  Archives](https://archives.metopera.org/MetOperaSearch/record.jsp?dockey=0367718)
  preserves one of his signed Boston reviews from 1940. The [CBC program
  guide](https://www.worldradiohistory.com/CANADA/CBC-Times/1958/CBC-Times-1958-12-14.pdf#page=21)
  places him at **CBS-W67NY** in 1941–42 as music commentator and assistant
  program manager. The December 1942 Army entry is dated, but the station
  separation and OSS assignment are not. None of these three roles is
  marked immediate or definitively last. Donald C. Downes remains separate.
- **Photios C. Doukas**, **Dave C. Dowd**, and **Walter G. Dowell** have
  dated, qualified Army categories for metalworking, vehicle mechanics, and
  general farm work, respectively. These are historic reporting groups, not
  employer names, specific jobs, or civilian hiring dates.
- **Robert E. Doughty's** candidate records a different name; nothing was
  transferred. **Spyridon Doukatas's** shared field is printed on three
  index lines and retrieves a separately indexed name. All three filings
  stay separate. **Michael E. Dowgwill's** spelling difference is a lead,
  not a recorded alias. **Francis N. Douglas, Gilbert W. Douglas, Jack H.
  Douglass, and William T. Douglass** need additional identifiers. The two
  previously reviewed Doundoulakis profiles were not counted again.

| Working coverage | Count |
| --- | ---: |
| Index rows linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a recorded source inspection | 22,852 / 23,933 |
| Profiles with a verified named employer | 755 / 23,933 (3.1546%) |
| Profiles with a verified affiliation or status | 1,847 / 23,933 (7.7174%) |
| Profiles assessed for archival follow-up | 22,912 / 23,933 (95.7339%) |

The **1,081** profiles without a source inspection include **29** on page
123. The release remains [Batch 1209](release_batch_1209.md); this checkpoint
did not run a website build or deployment and adds no confirmed oil-company
job. No physical personnel files were inspected.

Research dispositions: **554** verified employer, **441** earlier employer,
**3,551** occupation/status only, **362** completed, **1,150** no reliable
result after protocol, **11,978** archival review, **3,916** identity review,
**258** temporal review, **656** conflicting, **2** blocked by source access,
**231** candidate found, **834** in progress, and **0** not started. Claim
counts: **2,113** confirmed, **6,962** high, **4,654** medium, **535** low,
**514** conflicting, and **5** unresolved. There are **717** possible
duplicate groups, **739** conflict flags, **12,451** citations,
**7,606** unique documents, and **36,920** claim-to-source links.

All **854** Python tests passed. The private checkpoint passed SQLite
integrity and foreign-key checks and contains all **11** new attempts.

Resume from private `research/backups/batch1213-page123-army-and-downes.sqlite`,
or replay these files on the Batch 1212 database:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page123-army-and-downes_batch-1213_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1213_page123_army.csv
python3 -m scripts.list_source_inspection_gaps --database CHECKPOINT --page 123 --limit 50
```
