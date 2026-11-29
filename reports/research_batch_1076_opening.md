# Batch 1076 opening checkpoint: Gerbner and Getzels

Reviewed November 29, 2026 (America/New_York). These three saved
outcomes are in the working database, not in the Batch 1075 website.

- **Page 166, row 9, Box 268.** The [Annenberg archive biography](https://gerbner.annenbergschool.org/sectionID-18.html),
  the [Los Angeles Times obituary](https://www.latimes.com/archives/la-xpm-2005-dec-29-me-gerbner29-story.html),
  and an [autobiographical draft and January 1943 byline](https://kgerbner.substack.com/p/the-san-francisco-chronicle)
  document George Gerbner's work for the San Francisco Chronicle.
  The archive describes Army paratrooper training and a subsequent
  transfer to OSS. The Army is the immediate affiliation at branch level;
  the order date and immediately preceding unit are not established.
  The newspaper role is not treated as the immediate predecessor, and
  its end date is not established. UC Berkeley is a student affiliation.
- **Page 166, row 10, Box 268.** The separate lieutenant entry remains
  distinct. A [transcribed wartime recommendation](https://kgerbner.substack.com/p/day-3-nara)
  makes an enlisted-to-officer link plausible but does not connect the
  lieutenant entry's separate protected field. No earlier role is
  transferred to this profile.
- **Page 166, row 46, Box 269.** The [Illinois House resolution](https://www.ilga.gov/Documents/legislation/legisnet92/hrgroups/hr/920HR0274LV.html)
  and [independent obituary](https://www.washingtonpost.com/archive/local/2001/04/16/education-professor-jacob-getzels-89-dies/e77dc2a8-bc7d-43f5-b865-b17a70b26590/)
  document Jacob W. Getzels's degrees from Brooklyn College in 1935 and
  Columbia University in 1939. The [OSS Assessment Staff roster](https://wellcomecollection.org/works/z9va5p3c)
  corroborates the full name and technician grade. The matched Army
  field supports a qualified secondary-school teacher or principal
  category, but names no school and does not establish which role.
  The later Harvard degree and University of Chicago employment are
  postwar and not assigned as pre-OSS affiliations.

## Reproduction and resume

`python3 -m scripts.generate_batch1076_opening_bundle` reproduces three
attempts and updates, six claims, five affiliations, 26 claim-source links,
11 source registrations, five reused organizations and two accepted Army
identity decisions. Evidence SHA-256:
`498d8b36d1a31193bb428d40ac190a4985ae6eb16bbd9abc0d0f247166d7f5ba`.
The disposable replay, all 229 Python tests (including the three
dedicated tests), SQLite integrity check and foreign-key check passed.
No authenticated Catalog API access or physical personnel-file
consultation occurred.

Working coverage: **23,978/23,978** linked rows and **23,935** active
person profiles; **18,583** attempted (77.6394%); **1,304** verified
affiliations (5.4481%); **580** verified employer findings (2.4232%);
**17,439** assessed for archival follow-up (72.8598%). **5,352** are not
started, **1,262** in progress and **10,687** require archival review.
The database contains **33,960** logged attempts and **4,927** distinct
source documents. Claim confidence: 2,058 confirmed; 5,811 high; 3,561
medium; 288 low; 485 conflicting; two unresolved.

Page 166 has **42** unstarted profiles and four existing dispositions,
including one employment finding before this checkpoint. A bounded
Army bulk scan reviewed coverage for 19 eligible rows and found 15
already checkpointed candidates (eight name agreements, seven differences,
and one protected field shared across index rows). Investigate the
shared field for Isisdoros Georgitsis without collapsing it with the
distinct Ray Georges entry on page 165. Resume individually against the
original page image and record employer, military, student and career
evidence separately.
