# Batch 1150 — page 240 Army comparison

This checkpoint saves **14 first reviews** and a **15th attempt** for
Richard T. Kanter, who already had research activity. Page 240 now has
**20 of 46** individually reviewed profiles. **26** still await a first
review; the comparison alone does not count as an attempt for them.

## Documentary results

- The [Army data](https://catalog.archives.gov/id/1263923) gave **15 hits
  in 19 exact field comparisons**. Seven printed short fields produced
  **no hits** in exploratory padded comparisons; no original field was
  altered. A full name-only scan of the same pinned **9,200,232-record**
  payload measured ambiguity without printing or storing protected
  identifiers. The manual decisions accept **11** records, hold
  **2** as probable, and retain **2** conflicts.
- **James E. Kanazawa:** The [Amache newspaper](https://tile.loc.gov/storage-services/service/sgp/sgpbatches/batch_dlc_clarendon_ver01/data/sn83025522/00237288713/1945022101/0463.pdf)
  and [December 1942 coverage](https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.015_%2331_Dec_31_1942.pdf)
  identify him as an Amache block representative before he left for
  Army language training at Camp Savage. The
  [Military Intelligence Service registry](https://java-us.org/wp-content/uploads/2023/09/8.pdf)
  corroborates the expanded name and December class marker. The
  documented representative role is distinct from involuntary
  confinement, payroll employment, and training. The sources do not
  give a graduation date or the date of his first OSS assignment.
  The camp newspaper is no longer a canonical alias for the camp.
- **Demetrios G. Kamvouris** and **Charles N. Kanes** have separate
  original OSS roster corroboration. Their Army civilian entries
  respectively describe a sailor or deckhand outside the U.S. Navy
  and a paymaster, payroll clerk, or timekeeper. The later
  [Kanes OSS memorandum](https://www.elia.org.gr/userfiles/pdf_archieve/1945%204-1645%20Peloponnesus%2C%20Kalamata%2C%20Meligalas%2C%20OSS%20Missions%2C%20Helot%2C%20Gibson%2C%20Fatseas%2C%20%5B7%20pgs%5D%20226-190-Folder%2062%20%28Admin%29.pdf#page=1)
  does not turn his wartime radio role into his prior occupation.
- The [original Army codebook](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf)
  gives **eight** civilian occupational observations and **three**
  student observations. In particular, Richard T. Kanter's 9-02
  category describes automobile manufacturing (not aircraft or an
  identified employer), and Percy Kaplan's March 1942 purchasing
  category is not linked to the undated *Decision Magazine* lead.
- **William Kammerer** and **Hyman Kaplan** each have a protected-field
  candidate but insufficient independent support in a broad same-name
  group. **Hans M. Kang** differs from the Army candidate **Han M. Kang**.
  The field for the uninitialed **Jacob Kaplan** reaches a different
  name entirely and is not conflated with the adjacent **Jacob J.
  Kaplan**. No work history is imported for these four profiles.

The checkpoint contributes **13** cited claims: **3 high** and
**10 qualified medium**. No new named employer is counted. Working
coverage is **23,978/23,978** printed rows linked; **21,853/23,933
(91.3091%)** researched; **676/23,933 (2.8246%)** with verified named
employers; **1,582/23,933 (6.6101%)** with verified affiliations; and
**20,577/23,933 (85.9775%)** assessed for archival follow-up. **2,080**
profiles still await a first review, separate from the reviewed
cases that still need better evidence.

## Verification and next leads

**625** Python unit tests passed. SQLite integrity and foreign-key
checks passed, and all **15** decisions changed the intended candidate's
state. A private public-data preview matched **67** manifest assets
(**163,825,386** bytes); the identifier audit found no unexpected
matches. Kanazawa's preview has separate occupation, camp representative
and Army training entries, with neither an immediate OSS predecessor
nor a last civilian employer asserted. The live release remains
at **21,837** attempted and **675** verified named employers.

For the next set of individual reviews:

- The [Cambridge index](https://assets.cambridge.org/052183/6018/index/0521836018_index.pdf)
  cross-references Somchit Kangsanon (Kansananda) on pp. 36 and 307 of
  E. Bruce Reynolds's *Thailand's Secret War*. Consult the actual
  chapters and archival references before assigning the variant or
  a role to the Somchitr Kansananda index row. Do not substitute a
  different given name from British records.
- Locate the notice about Jacques Kapralik in the
  [November 1937 *Variety* scan](https://archive.org/details/variety128-1937-11),
  checking the November 17 issue, and compare it with
  [American Heritage Center collection 4064](https://www.uwyo.edu/ahc/_files/annual-reports/ahc-annual-report-2011-12.pdf).
  Contemporary artwork and studio credits can establish work without
  showing payroll status or independently identifying the OSS filer.

Resume from the private `research/backups/batch1150-page240-army-reviewed.sqlite`
checkpoint under the active research folder. The number-free name scan
can be rerun with `python3 -m scripts.count_army_name_candidates
--database CHECKPOINT --file PINNED_ARMY_ZIP --page 240`. Before the
evidence import, the batch generator requires a database path and checks
every candidate against its actual printed row, box, and person.
The public site still reflects Batch 1149.
