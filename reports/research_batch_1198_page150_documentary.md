# Batch 1198: page 150 documentary checkpoint (working data)

Five first reviews add **4 cited claims** on
[page 150 of the index](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=150).
Together with the [Army checkpoint](research_batch_1198_page150_army.md),
there are **13** new first reviews on the page. **30** rows still
await one. No new named employer is verified by this checkpoint.

- **Ian Forbes Jr.** appears as a Bachelor of Science candidate under
  the College of Agriculture in the
  [University of Maryland commencement program, June 7, 1941](https://archive.hshsl.umaryland.edu/bitstream/10713/3875/1/1938-1948.pdf#page=63).
  The [wartime OSS roster](https://www.archives.gov/files/research/jfk/releases/2018/104-10165-10141.pdf#page=6)
  independently corroborates the name and protected field. This is
  earlier education, not employment or a claim that the degree was
  conferred. His university training and later published turfgrass
  research do not establish an earlier paid appointment.
- **Odilon J. Fontaine** is strongly linked to the
  [Signal Corps Officer Candidate School class of September 12, 1942](https://www.armysignalocs.com/classes/ww2/42_08.html).
  The [October 16, 1942 OCS roster](https://www.armysignalocs.com/archived/ww2/42_09.html)
  lists Richard Edward Foltz, a **probable** match to **Richard E. Foltz**.
  The course dates are known; first OSS postings are not. Both entries
  are qualified military training records, not immediate transfers or
  civilian jobs.
- The [University of Wisconsin Regents’ minutes](https://asset.library.wisc.edu/1711.dl/VQNTLWYSEUNFD9D/E/file-49a19.pdf?dl=#page=19)
  name **Tze Ching Fong** as a chemical engineering instructor for
  1941–42. The appointment is documented, but the identification with
  the ungraded OSS original is **probable**, so the claim is qualified
  and excluded from default employer totals. The
  [1945 directory](https://upload.wikimedia.org/wikipedia/commons/8/8d/SSID-11458074_%E6%97%85%E7%BE%8E%E4%B8%AD%E5%9C%8B%E5%90%8C%E4%BA%BA%E9%8C%84.pdf#page=42)
  lists Shell with no starting date. It is a lead, not a verified
  pre-OSS job or an Oil Companies entry.
- **Chamrat Follett** is named in a dated group-photograph caption in
  [E. Bruce Reynolds’s history](https://assets.cambridge.org/97805218/36012/frontmatter/9780521836012_frontmatter.pdf#page=7).
  The photograph includes both volunteers and friends at the Thai
  Legation. It does not establish a specific commission, citizenship,
  employment, or the date of the OSS appointment. No affiliation claim
  was made; the original personnel and photograph records are the
  follow-up.

Working database: **23,978 / 23,978** original rows linked; **23,933**
active profiles; **23,791 (99.4067%)** with a recorded attempt; **747
(3.1212%)** with a verified named employer; **1,819 (7.6004%)** with a
verified affiliation; **22,575 (94.3258%)** assessed for archival
follow-up. **142** await first review globally; **984** are in progress.
There are **12,256** citations and **7,467** distinct evidence
documents. Claims: **2,113 confirmed**, **6,919 high**, **4,600
medium**, **535 low**, **514 conflicting**, **5 unresolved**.

Resume from private `research/backups/batch1198-page150-documentary-and-fong.sqlite`,
or replay on a copy of the [Army checkpoint](research_batch_1198_page150_army.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page150-documentary_batch-1198_2026-12-01.json
```

SQLite integrity, foreign keys, the full-field redaction check, and
all **824** Python tests passed. The first suite run encountered
intermittent SQLite setup errors while available local space was low.
Removing the rebuildable local copy of the verified site freed space
for successful reruns; tracked public assets were unchanged.
The [live site](release_batch_1197_page287.md) still serves the page 287
release; these page 150 results have not been published.
