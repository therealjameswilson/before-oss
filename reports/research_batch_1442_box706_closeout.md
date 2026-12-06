# Batch 1442: Box 706 documentary review

Visually checked **30** printed filings, James S Shinn through
Frank Shoonmaker, at `230/86/40/05`,
[p. 425 rows 6–35](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=425).
Printed source values and links to person entities are unchanged.
Nine existing identity evidence annotations were updated.

## Documentary decisions

- **Maurice Shire.** The [OSS Society memorial](https://www.ossreborn.com/files/OSS_Sum10_Final.pdf#page=73)
  and [2003 jewelry trade profile](https://www.jckonline.com/magazine-article/maurice-shire-honored-by-agta/)
  identify earlier education at the École de Travail in Paris.
  The [ORT history](https://ortarchive.ort.org/fileadmin/d/history_books/d04a016.pdf#page=57)
  places that school's entry into the ORT network after the war.
  The trade profile also reports work for **Harry Winston**,
  but its stated birth year and age at departure from occupied-era
  Paris do not agree. The employer is qualified as reported; the
  start, end, title, legal employing entity and immediate OSS
  relationship are not assigned. The memorial dates Maurice
  Shire Inc. to 1965, so that company is not a predecessor.
- **Julius Shiskin.** The [1977 Senate hearing, image 23](https://www.govinfo.gov/content/pkg/CHRG-95shrg99122O/pdf/CHRG-95shrg99122O.pdf#page=23)
  confirms Rutgers instruction in **1934–38**, NBER staff work
  in **1938–42**, and entry into the War Production Board in
  **1942**. [Wallis and Moore's 1941 acknowledgment](https://www.nber.org/system/files/chapters/c9924/c9924.pdf#page=8)
  corroborates the NBER research context, not authorship.
  Separate the Rutgers degrees and 1936–37 Columbia graduate
  study from the teaching job. The [BLS biography](https://www.bls.gov/bls/history/commissioners/shiskin.htm)
  supports the reported endpoint of the Board role, but the
  bridge to the individual OSS filing is probable, not confirmed.
- **Herbert B Sholar.** The [wartime assessment, item LV](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=56)
  identifies the **upper** filing's civilian Air Staff A-2
  analyst post before **July 2, 1943** Army intake. That makes
  it his last documented civilian job, not a demonstrated
  immediate affiliation before OSS. The lower filing has a
  different, shorter protected field and remains separate;
  it does not inherit the same employment or Army date.
  Susan K Sholar's [documented university study](https://www.washingtonpost.com/archive/local/1998/03/03/obituaries/38f790c2-a128-488c-9ff7-a09df41409b8/)
  remains a student affiliation. Neither the school nor
  Herbert's job is assigned to her as an employer.
- **Other Army and identity cases.** Six of eight eligible
  exact comparisons matched names; the padded Ralph E
  Shipley comparison missed. Thirteen filings yielded bounded
  literal candidates, none saturated. Five matched cards
  establish dated Army or Reserve events that merit predecessor
  review. William E Shockley's December 1945 event is outside
  the formal OSS period and is not presented as an earlier
  assignment. David L Shoemaker's drivers category supplies
  no carrier. Edwin L Sholine's school evidence may overlap
  **September 1942 Reserve entry**, which is not active duty;
  the education is still documented but its relation to OSS
  is uncertain. Frank Shoonmaker remains a separate,
  unresolved variant candidate for the Box 687 Schoonmaker
  profile. Neither folder has been discarded or merged.

## Coverage and QA

Added **30** saved reviews, **11** affiliations and **11**
claims (**6** high; **5** medium), **24** citations and
**9** distinct documents. Five existing affiliations and
seven prior claims were revised in place. The second import
did not increase counts. SQLite integrity, foreign keys and
the **200-profile** automated stratified audit passed.

Box 706 dispositions: **13** primary archival reviews, **9**
identity reviews, **4** temporal reviews, **2** occupation-only
profiles, **1** documented earlier employer and **1** verified
employer. The full checkpoint has **23,978** linked rows and
**23,930** profiles, with **45,252** logged attempts, **17,058**
citations, **9,806** distinct documents and **11,144** primary
archival reviews. Verified named employers cover **825**
profiles (**3.4476%**). Verified affiliations cover **2,246**
(**9.3857%**), one fewer than the previous checkpoint because
Sholine's student affiliation no longer counts as proved prior
to OSS. Linkage, attempts, first source inspection and
archival assessment each remain at **100%**; they are not
equivalent to completing everyone's historical research.
See [full coverage, disposition and confidence totals](research_coverage.md).

## Site and resume

The staged build under `/before-oss` contains **26,302** HTML
files (**26,301** indexed routes plus 404) with no earlier route
lost. The **23,930** static profiles match the **26** shards,
and the **11** legacy redirects and all internal links resolve.
The link check inventoried **55,922** external URLs rather than
fetching them. The verifier matched **67** assets (**206,532,370**
bytes); the privacy audit found no unexpected identifier matches
in **26,374** artifacts. Manifest SHA-256:
`929c20d64bd8b3a9ce66f1d1e2dd118dcc9e5de9547491becf071e8b4b4ac333`.

Static checks and all **1,584** Python tests passed. All **177**
selected desktop, phone and tablet browser checks passed,
including **30** axe accessibility checks.
The live [Batch 1438 release](release_batch_1438.md) and
[Oil Companies share page](https://therealjameswilson.github.io/before-oss/oil-companies/)
were verified again; Batch 1442 is not deployed.

Replay using a private copy of the Batch 1441 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box706-closeout_batch-1442_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" audit-profiles --sample-size 200
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 707](../research/box707-opening_2026-12-06.md), **20**
filings from Elizabeth Shoop through Shirley Shropshire.
