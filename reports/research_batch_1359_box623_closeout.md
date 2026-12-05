# Batch 1359: Box 623 documentary review

Reviewed **20** printed filings on page **379**, rows **2–21**,
at **230/86/38/07**. Visually verified the index's name/rank and
box/notes columns. The neighboring Box 622 and 624 filings are
excluded. **Extract fr** and **French** remain literal.

## Findings

- **Alice R. Provensen:** The dated
  [OSS Presentation Branch roster](https://wartimearchive.com/document/oss-liquidation-files-oss-liquidation-presentation-branch)
  lists her as an illustrative draftsman at the identical SP-8 grade.
  Public preview images 2 and 4 were checked against the date,
  role and name; no paid download was needed. Scholarship on
  [the branch](https://manifold.umn.edu/read/assembly-by-design/section/f817d608-5dc0-4f0e-97c4-b1d509717392)
  independently identifies the illustrator. The
  [trade obituary](https://www.publishersweekly.com/pw/by-topic/childrens/childrens-industry-news/article/76747-obituary-alice-provensen.html)
  and [illustration center](https://www.nccil.org/artists/alice-and-martin-provensen)
  document her earlier employment with Walter Lantz. The three
  teaching institutions are recorded as study. No source gives her
  studio departure day or a direct transfer to OSS. The original
  initial is not expanded and the clipped note is not interpreted.
- **Knox P. Pruden:** The 1941
  [Thirty-Seventh Division yearbook](https://worldwartwoveterans.org/wp-content/uploads/2022/02/Pictorial-history-Thirty-Seventh-Division-United-States-Army-1.pdf#page=22),
  printed p. 17, records his assistant adjutant general title,
  February 1941 promotion to major, earlier enlisted infantry
  service and attendance at Ohio State University and Sidney High
  School. The caption identifies his role; the generic description
  above it refers to the 38th Division. No degree or dated transfer
  to OSS is implied. The separate Ohio auditor and National Guard
  claims were retained.
- **Henry A. Prunier:** His August 1942 Army card is a reserve
  record, not an active-duty or OSS date. His
  [recollection](https://historynet.com/ho-giap-and-oss-agent-henry-prunier/)
  says he could finish his Assumption junior year after enlisting;
  [CBS](https://www.cbsnews.com/boston/news/89-year-old-army-vet-finally-gets-college-degree-from-assumption/)
  places attendance through 1942. No source supports the old 1944
  Assumption endpoint. The
  [National Park Service](https://www.nps.gov/articles/oss-in-action-the-pacific-and-the-far-east.htm)
  corroborates the separate Berkeley language study. The interview
  places Missouri cryptology training after Berkeley and before the
  OSS order, but does not date the effective transfer. Both old
  affiliation IDs were retained with their unsupported end years
  removed. The reserve card's civilian manufacturing category is an
  observation, not a named employer.
- **Other records:** The six nonshared exact Army matches all yielded
  coded categories rather than employer names. Four short-field
  comparisons yielded no match; they cannot rule out naval or
  commissioned service. Charles Provenzano's Navy service remains
  qualified and undated relative to OSS; Palmiro Provenzano is a
  separate person. For Virginia Pryor, a
  [second source](https://www.washingtonpost.com/archive/local/1989/08/25/obituaries/6c7db877-f65b-4fc6-8594-9f367d3871a2/)
  corroborates OSS service in Ceylon but supplies no prior employer.

## Checkpoint and QA

Added **24** claims (**1 confirmed**, **8 high**, **15 qualified
medium**) and revised **3** existing claims in place. Added **23**
affiliations, **66** claim-to-source links and **20** research attempts.
Batch dispositions: **12** archival review, **5** temporal review,
**2** documented earlier employers, and **1** occupation-only result
retained pending a named employer.

Working coverage is **23,978** index rows linked to **23,932**
active profiles, all with a documented source inspection and
archival assessment; **804 (3.3595%)** have verified employment or
self-employment, **2,089 (8.7289%)** a verified affiliation, and
**12,098** retain requires-archival-review status. The database
holds **15,204** citations to **8,917** distinct source documents.
See the [coverage report](research_coverage.md) for all confidence
and status counts. Source inspection is not completed research.

SQLite integrity, foreign keys, repeated import without duplicate
evidence, frozen printed fields/mappings, and the targeted public
projection passed. Only Alice Provensen's linked identity status
changed; the underlying index spelling, grade, and review flags
were preserved. All seven checks of the
[200-profile audit](profile_audit.md) passed. **1,240** tests passed
in the checkout; the private fixture passed separately. The
Batch 1341 public site was not rebuilt or redeployed.

Resume from the private `batch1359-box623-recheck.sqlite` checkpoint.
To reproduce it, import the bundle into a private copy of the Box
622 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box623-closeout_batch-1359_2026-12-05.json
```

Next: **Box 624**, **27** filings on printed p. 379, rows 22–46,
and p. 380, rows 1–2.
