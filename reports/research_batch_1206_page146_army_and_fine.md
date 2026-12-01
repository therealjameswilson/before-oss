# Batch 1206: exact Army comparisons and Sherwood Fine

This checkpoint adds **15** individually reviewed profiles on printed page
146, **14** Army candidate decisions, and **6** cited findings: **3 high**
and **3 qualified medium**. The earlier mixed matches for William W.
Firman and one of the two James Fischer originals were not reviewed again.
Including those and the other Fischer filing adds **18** inspections over
the live Batch 1205 release. No physical personnel files were inspected.

## Documentary findings

[Sherwood Fine’s 1980 interview with Marlene Mayo](https://prangecollection.wordpress.com/wp-content/uploads/2016/10/finesherwood.pdf#page=1)
places his Treasury Department work after his Columbia oral examinations
and before a fellowship year at Harvard. The interview also places his
undergraduate economics study at NYU’s Washington Square College in
1932–1936. The [FRASER bibliographic record](https://fraser.stlouisfed.org/files/docs/historical/brookings/17601_03_0001.pdf#page=141)
links the same economics dissertation to Sherwood M. Fine. The
[Hitotsubashi catalogue](https://hermes-ir.lib.hit-u.ac.jp/hermes/ir/re/30800/az0287000_1.pdf#page=61)
expands his name to Sherwood Monroe Fine. Only Treasury is counted as an
employer; the fellowship and undergraduate study are distinct affiliations.
The Treasury post's title, tenure and exact relation to his eventual OSS
appointment are unknown. His remembered OSS start around 1941 or 1942 is
not treated as a precise agency or transfer date. The transcript and
bibliography also distinguish a reported thesis date from the printed
book's 1944 publication; the degree date is not needed for these claims.

Henry L. Finger, Irwin R. Fink and Fritz S. Fischl have qualified recorded
civilian categories (store department heads/buyers, student, and chauffeurs
and drivers respectively). These are dated Army-entry categories, not job
histories, named employers, identified schools, or proof of immediate
pre-OSS status. No student category was assigned to Louis V. Fiorella
or Mario Fischetto because the effective timing of the verified codebook
instruction does not support applying it to their entry dates.

Eight Army candidates remain in identity review. Irving R. Finold's exact
field retrieves a differently initialed name; the candidate was rejected
and the disagreement retained. Frank F. Fiore Jr.’s held candidate has a
petroleum-refining lead but identifies neither an employer nor a plant.
It adds no person to Oil Companies. Albert J. Fisher and Albert Fisher
remain distinct. The 14 decisions comprise **5 accepted links**, **8 held
candidates**, and **1 rejected candidate**; accepted links are not proof
of the person’s first OSS duty.

## Coverage

| Measure | Working checkpoint |
| --- | ---: |
| Linked index rows | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a recorded source inspection | 22,729 / 23,933 |
| Active profiles with a verified named employer | 752 / 23,933 (3.1421%) |
| Active profiles with a verified affiliation or status | 1,837 / 23,933 (7.6756%) |
| Active profiles assessed for archival follow-up | 22,795 / 23,933 (95.2451%) |

There are **1,204** inspection gaps (**27** on page 146), **717** possible
duplicate groups, **736** conflict flags, **12,401** citation records
covering **7,572** distinct source documents, and **36,811** claim-to-source
links. Active claim counts: **2,113** confirmed, **6,947** high, **4,639**
medium, **535** low, **514** conflicting, **5** unresolved. Dispositions:
**552** verified employer, **440** documented earlier employer, **3,534**
occupation only, **362** completed, **1,150** no reliable result after
protocol, **11,957** archival review, **3,841** identity review, **258**
temporal review, **653** conflicting, **2** blocked by source access,
**268** candidate found and **916** in progress. None are `not_started`.
An attempt is not the same as a source inspection or a completed prehistory.

SQLite `quick_check` and foreign-key checks passed. The first Python test
run encountered a temporary SQLite I/O error; all **852** tests passed on
rerun in a fresh temporary directory. These changes have not been deployed;
home and Oil Companies were independently reachable on the previous release.

## Resume

Use the private `research/backups/batch1206-page146-fine.sqlite` checkpoint
or replay the following on a copy of the Batch 1206 collision checkpoint:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page146-army_batch-1206_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1206_page146_army.csv
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page146-fine_batch-1206_2026-12-01.json
python3 -m scripts.list_source_inspection_gaps --database CHECKPOINT --page 146 --limit 50
```
