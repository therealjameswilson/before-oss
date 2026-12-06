# Batch 1450: Box 714 documentary review

Reviewed all **27** filings at `230/86/40/06):
[p. 429 rows 24–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=429)
and [p. 430 rows 1–4](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=430).
Preserved `LT CMD`, `T/5`, the printed Wendel spelling and
Vivian V Simpson's clipped `folder se` note. Bidirectional
checks found no changes to raw or normalized row data or
row-to-person membership. Twelve identity annotations changed.

## Documentary decisions

- **Lee Simonson:** MoMA's [November 1933 announcement](https://www.moma.org/momaorg/shared/pdfs/docs/press_archives/152/releases/MOMA_1933-34_0019_1933-11-22.pdf#page=1),
  visually checked, names him as a Theatre Guild director
  and director of the International Theatre Art exhibition.
  The [January 1934 opening release](https://www.moma.org/momaorg/shared/pdfs/docs/press_archives/158/releases/MOMA_1933-34_0025_1934-01-13.pdf#page=1)
  corroborates both roles and dates the planned exhibition.
  Distinguish the Guild role from the MoMA project; neither
  document proves a salaried museum post or an immediate OSS
  predecessor. [Yale's Theatre Guild archive](https://ead-pdfs.library.yale.edu/1590.pdf#page=206)
  inventories correspondence, not inspected contracts.
- **Nathan Sinai:** [Yale's finding aid, p. 4](https://ead-pdfs.library.yale.edu/3854.pdf#page=4)
  dates his Stockton sanitation directorship to 1916–21,
  city health officer appointment to 1921–23, and three
  Michigan faculty stages to 1924–32. Preserve the
  full professorship as a separate appointment from 1932.
  The [Stockton annual report](https://ead-pdfs.library.yale.edu/3854.pdf#page=12)
  is inventoried, not inspected. The [wartime scholarship](https://www.tandfonline.com/toc/rjih20/2/1?nav=tocList)
  places academic duties alongside OSS work but does not
  establish a direct departure, exclusive last civilian role,
  or first OSS appointment date. The verified earlier
  university employment remains in the profile.
- **Wendel K. Simpson:** The Army card differs by one L in
  the given name but agrees in the nonshared protected field,
  surname and middle initial. Its birth year corroborates
  [Wendell Kohl Simpson's obituary](https://obituaries.mysuburbanlife.com/us/obituaries/chicagosuburbannews/name/wendell-simpson-obituary?id=24306970);
  [DePauw](https://www.depauw.edu/about/history-traditions/the-rector-scholarship/rector-directory/1930s/)
  independently confirms the 1937 class listing. The 1941
  Northwestern law degree is reported in the obituary; an
  original commencement roll was not inspected. Publish
  education and the Army's legal occupational grouping,
  not a named employer, exact legal practice, or later
  insurance-association career.
- **Ronald S Simpson:** The [New York State military roster](https://museum.dmna.ny.gov/unit-history/conflict/world-war-2-1939-1945/27th-infantry-division-world-war-two/27th-infantry-division-world-war-two-men-who-were-federalized-1940/27th-infantry-division-world-war-two-men-who-were-federalized-1940-last-names-beginning-s)
  matches the protected field and identifies Troop E, 101st
  Cavalry. Preserve its October 8, 1940 enlistment date and
  the Army card's January 27, 1941 event without equating
  them or using roster enlistment and separation fields as
  continuous company posting dates. The card's insurance
  sales grouping does not name a firm.
- **Protected Army review:** **10** exact nonshared fields had
  **8** name agreements, **1** minor spelling difference
  independently corroborated (Wendel), and **1** unresolved
  middle-initial disagreement (Deurell C Simpson).
  Thirteen filings yielded literal-name leads; none established
  protected linkage by itself. Deurell's and Percy E Sims's
  1946 Army events postdate formal OSS and supply no pre-OSS
  occupation. Seven dated Army events and eight civilian
  categories are modeled separately from employers, including
  dates before COI for William P Sims and Howard A Sinclair.

## Coverage and reproducibility

Added **27** attempts, **21** affiliations, **22** claims
(**12** high, **9** medium, **1** conflicting), **30** citations
and **8** distinct source documents. Revised three prior
affiliations and ten claims; the Wendel biography assessment
rose from low to high. Reimport did not increase the counts.
SQLite integrity, foreign keys and the automated 200-profile
audit passed.

Box 714 dispositions: **10** temporal reviews, **8** identity
reviews, **7** primary archival reviews, **1** occupation-only
finding and **1** verified-employer finding. Cumulative:
**45,450** attempts, **17,260** citations, **9,878** source
documents and **11,021** primary archival reviews. All
**23,978** printed rows are linked. All **23,930** people
have a logged attempt, a first source check and an archival
assessment. **824** (**3.4434%**) have a verified named
employer and **2,255** (**9.4233%**) a verified affiliation.
An assessment does not complete the research protocol.
See [coverage](research_coverage.md).

## Public projection

The staged Pages-base build has **26,316** HTML files:
**26,315** directory routes plus 404. Two organization pages
were added and no routes were lost. All **23,930** profiles
match the **26** public shards; all **11** legacy redirects and
internal links resolve. **55,982** external URLs were
inventoried, not all fetched. Static type checking, all
**1,624** Python tests and all **126** selected browser
checks passed, including **30** axe checks on phone, tablet
and desktop.

All **67** manifest assets match (**208,045,698** bytes).
The independent privacy scan found **0** unexpected identifier
matches in **26,388** artifacts; two aggregate-count
coincidences were accounted for by the checker. Manifest SHA-256:
`ac6ac449d1ef883b30e65972e0e08c3e91c7b80c459efb6a0ce451035223a9b6`.
This batch is staged, not deployed. The [Batch 1445
release](release_batch_1445.md) remains public.

Replay on a private copy of the audited Batch 1449 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box714-closeout_batch-1450_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" audit-profiles --sample-size 200
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 715](../research/box715-opening_2026-12-06.md), **23** filings.
