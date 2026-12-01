# Batch 1205: page 144 source-inspection closeout

This checkpoint adds **20** source inspections and **3** cited claims
(**2 high**, **1 qualified medium**). All **46** originals on printed
page 144 now have at least one source inspection recorded. The page
has **26** cases needing identity review, **13** requiring archival
review, **4** occupation-only, **1** with a conflict, **1** with a
documented earlier employer, and **1** with a verified immediate employer.
No physical personnel file was inspected.

The index prints **Wesley Eugen Fesler**; the College Football Hall of
Fame independently gives the complete name Wesley Eugene Fesler.
A [December 1947 profile](https://www.pikearchive.org/wp-content/uploads/2017/11/PKA_SD_1947_DEC.pdf#page=48)
describes his Wesleyan coaching and leave to join OSS in **1944**. It
supports Wesleyan University as both the immediate prior affiliation
and the last named civilian work before OSS. It does not say his
employment terminated on any particular day. A
[December 1940 Harvard notice](https://www.thecrimson.com/article/1940/12/5/fesler-to-coach-at-wesleyan-pthe/)
documents his earlier Harvard work and the announced move to Wesleyan.
The 1947 profile gives 1942 as the coaching start, while the
contemporary announcement and Hall of Fame support a 1941 football
season; the difference is preserved. Princeton came later. Loren W.
Fessler remains separate.

The Italian service journal [Gnosis](https://gnosis.aisi.gov.it/Gnosis/Rivista49.nsf/ServNavig/12)
names **Pietro Ferraro** as a delegate of the Bolzano magnesium and
alloy company and reports his departure from civilian responsibilities
after the September 1943 armistice. The Padua finding aid and
archival scholarship identify an Italian leader of the Margot-Hollis
OSS network. The original retains “Italian P” without expansion; it
does not give an independent personnel-file identifier or rank that
would settle this same-name match. The company claim is qualified
and is not counted in verified employer analytics. This is
metallurgy, not oil-company employment.

| Measure | Working count |
| --- | ---: |
| Original index rows linked to active profiles | 23,978 / 23,978 (100%) |
| Active profiles with a recorded attempt | 23,933 / 23,933 (100%) |
| Active profiles with recorded source inspection | 22,711 / 23,933 |
| Verified named employers | 751 / 23,933 (3.1379%) |
| Verified affiliations or other eligible statuses | 1,836 / 23,933 (7.6714%) |
| Assessed for archival follow-up | 22,777 / 23,933 (95.1698%) |

The remaining **1,222** inspection gaps include **924** in progress,
**269** candidate found, **27** needing identity review, and **2**
marked conflict. Other profiles have open historical questions even
with an inspected source. There are **717** possible duplicate groups,
**733** conflict flags, **12,390** citations, and **7,566** unique
evidence documents. All claim grades: **2,113** confirmed, **6,944**
high, **4,636** medium, **535** low, **514** conflicting, **5**
unresolved. The [coverage ledger](research_coverage.md) lists all
research dispositions.

This snapshot adds **70** positive source inspections and **26**
cited findings since the Batch 1201 release. It includes earlier
work for [Sara N. Morris](research_batch_1202_sara_morris.md),
[the page 142 cohort](research_batch_1203_source_reviews.md),
[Stanbrough Fernald](research_batch_1204_fernald.md), and the
[other page 144 findings](research_batch_1204_page144_source_reviews.md).

SQLite integrity and foreign keys passed. All **851** Python tests,
**78** browser checks (including **30** accessibility checks), and
seven checks on a stratified **200**-profile sample passed. The build
rendered **25,920** HTML pages. The local asset copy hit a disk limit;
the partial generated copy was replaced with links to the same
verified assets for local testing. The manifest, internal links,
and protected-identifier scan passed. The link checker inventoried
**54,537** external URLs; it did not fetch them all.

## Resume

Use private `research/backups/batch1205-page144-closeout.sqlite`
or replay on the Batch 1204 page 144 source-inspection checkpoint:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page144-closeout_batch-1205_2026-12-01.json
python3 -m scripts.list_source_inspection_gaps --database CHECKPOINT --page 146 --limit 50
```
