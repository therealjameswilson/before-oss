# Batch 1274: Revisit 26 page-76 dispositions

All **26** single-log negative dispositions on printed page 76 now have
a second documented outcome. **Sixteen** need original-file follow-up
and **ten** need identity review. No new employer or earlier affiliation
was verified, no identities were merged, and no original OSS jacket
was directly inspected.

## What the sources establish

**Mary Chan.** Brian Masaru Hayashi's [account of hiring in Kunming](https://www.konan-u.ac.jp/souken/wp-content/uploads/2015/02/c862d92851678fdb21da1dbafe00cdc9.pdf#page=52)
places her at OSS in June 1944. The [article's note 3](https://www.konan-u.ac.jp/souken/wp-content/uploads/2015/02/c862d92851678fdb21da1dbafe00cdc9.pdf#page=69)
specifies RG 226, Entry 224, Box 116, **File 39**, and identifies three
wartime or immediate-postwar items in that jacket. This makes a precise
request possible; it does not tell us what Chan did before OSS, and
the same-name Army return cannot be attached to her.

**The Channing index entries stay separate.** The [Lenox town register](https://www.townoflenox.com/DocumentCenter/View/255/Church-on-the-Hill-Cemetery-Burials#page=10)
records the full name Aleid Kathleen Channing. The [Stonington service roster](https://www.stoningtonveteransmonument.org/search.html)
uses A Kathleen Channing. Those spellings give a concrete lead for
Box 117 rows 39 and 41. They do not show that both jackets concern
the same person. Pull both and compare signatures, appointments and
any cross-reference. For the separate Hayden Channing entry, a
[1936 Harvard student account](https://www.thecrimson.com/article/1936/9/26/glen-cunningham-to-greet-cross-country/)
and a [1952 CIA record](https://www.archives.gov/files/research/jfk/releases/2022/104-10225-10000.pdf#page=13)
do not establish continuity through the indexed wartime person.

**Namesake exclusions and dated leads.** The [Rhode Island Historical Society](https://www.rihs.org/dear-howard/)
places Howard Millar Chapin's death in September 1940. His library career
is not attached to the OSS index. Separately, [Yale's Benét finding aid](https://ead-pdfs.library.yale.edu/5845.pdf#page=17)
locates a June 1936 Helen Chapin letter in Box 8, Folder 311, with an
uncertain middle-name expansion. Compare the actual letter and the OSS
jacket before accepting that match. The [Museum of Chinese in America interview index](https://ohms.mocanyc.org/viewer/render.php?cachefile=2007_006_071_1695668205.xml)
gives a 1935 graduation lead for an Elsie Chang, while [Pacific Union College](https://www.puc.edu/_media/pdf/alumni/viewpoint/2009/Viewpoint_Spring_09.pdf#page=9)
documents its Elsie F.S. Chang graduating in 1943. Neither is a match
for Elsie I Chang without more evidence, and neither institution is
assigned as an employer.

## Original-file routing

RG 226, Entry A1-224, [printed page 76](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=76).
All 26 rows show archival location **230/86/28/05**. The rendered index
was checked with the protected column off-frame. Preserve the printed
forms Commandate E Champeau, Rene C Champollon and Dreama I Chambers
until original evidence establishes an alternative.

| Box | Page-76 rows | Priority questions |
| --- | --- | --- |
| 116 | 1, 4, 6–10, 13, 15, 19–21, 23–26 | Mary Chan File 39: earlier work or education in the hiring papers. Check William P. Chambers and William E. Chambers Jr. separately. Verify Champeau's given name and rank without presuming a French military title. |
| 117 | 28, 30, 33, 38–42, 45–46 | Request both Channing jackets and the separate Hayden Channing application. Compare Elsie I Chang and Helen B Chapin to the cited leads. Verify Howard M Chapin independently of the prewar namesake. |

The replay bundle gives a separate next action for every row. The
[pinned Army file](https://catalog.archives.gov/id/1263923) was checked
over **9,200,232** records. Two eligible exact fields and two
machine-only leading-zero comparisons returned no hits. No six- or
nine-character field was altered to force a match. The literal name
bands are candidate counts, not identified people or proof of no service.

## Coverage and replay

| Measure | Working checkpoint |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with documented first inspection | 23,933 / 23,933 |
| Active profiles with an archival assessment | 23,933 / 23,933 |
| Active profiles with a logged original file review | 8 |
| Verified employment or self-employment | 783 |
| Verified affiliation | 1,959 |
| Requires archival review | 12,322 |
| Negative-protocol dispositions | 1,022 |
| Negative dispositions with one nonplanned log | 656 |
| Known commissioned within that one-log group | 90 |

Full status and confidence counts are in the [coverage report](research_coverage.json).
The public release remains [Batch 1264](release_batch_1264.md).

Apply to a writable Batch 1273 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-page76-recheck_batch-1274_2026-12-01.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

One log can document several searches; this is an audit filter, not a
verdict that the previous work was inadequate or complete.
The next selection begins on page 77, Box 117, row 2. The commissioned
selection still starts on page 322, Box 527, row 36.

Replay left **26** unique new attempts and **no** new claims. No printed
field or link membership changed; Mary Chan's existing identity note
was refreshed to point to File 39. SQLite integrity and foreign-key
checks passed. None of the nine populated protected fields appeared in
the new artifacts. All **885** Python tests passed. The site was not
rebuilt or redeployed.
