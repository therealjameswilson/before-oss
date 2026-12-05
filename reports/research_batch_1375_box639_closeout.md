# Batch 1375: Box 639 documentary review

Reviewed **32** printed filings linked to **32** profiles at **230/86/39/03**:
printed p. **388**, rows **2–21** and **23–34**. The page image shows row
**22** belongs to **Box 657** at **230/86/39/05**. It was excluded, not
deleted. The clipped `photogra`, `French c`, `Certificat`, `no folder`
and `enlistme` notes were retained without turning them into occupations,
nationality, or military assignments.

## Findings

- **Anton H. Remenih.** A [February 1943 U.S. Department of Justice
  report, printed p. 6](https://upload.wikimedia.org/wikipedia/commons/d/da/NDL4010295_Report_on_city_of_Oita%2C_2_February_1943._Report_No._19-b%289%29%2C_USSBS_Index_Section_6.pdf#page=8)
  describes him studying at the **American Television Institute** in
  Chicago as a **Signal Corps enlisted reservist**. The match to his
  November 9, 1942 Army card independently dates Reserve enrollment, not
  active-duty reporting. The school is a student affiliation, not an
  employer, and the first OSS date is still unverified. The Army's
  author/editor/reporter code does not establish a named newspaper.
- **Charles F. Remer.** The original [1922 title page of *Readings in
  Economics for China*](https://upload.wikimedia.org/wikipedia/commons/2/21/Readings_in_economics_for_China%2C_selected_materials_with_explanatory_introductions_%28IA_readingsineconom00remeiala%29.pdf#page=5)
  and a [contemporary Chinese publication notice](https://upload.wikimedia.org/wikipedia/commons/5/5b/NLC404-01J000041-9123_%E5%A4%AA%E5%B9%B3%E6%B4%8B_1922%E5%B9%B43%E5%8D%B78%E6%9C%9F.pdf#page=42)
  document his earlier professorship at **St. John's University,
  Shanghai**. This does not replace the indexed person's later University
  of Michigan employer or predecessor government assignment at COI.
- **Erich M. Remarque.** The [Remarque Peace Center chronology](https://www.remarque.de/de/der-mensch-remarque/biografie/kindheit-und-jugend-in-osnabrueck-1898-1921/)
  dates substitute teaching in **Lohne**, **Klein-Berßen**, and **Nahne**
  in 1919–1920, then identifies the Osnabrück tombstone firm **Heinrich
  Vogt und Söhne** as an employer. The school employers were not named
  in the chronology. These are earlier roles, not immediate predecessors
  to his OSS contribution.
- **Edmund Reiss.** [OSS Personnel Assignment Order 21, paragraph 5](https://documents2.theblackvault.com/documents-5/OSS/Hayden_Sterling_Hamilton_John_Capt.pdf#page=64)
  names him as a civilian in an April 1945 reassignment; an [archival
  study by Veronika Diem](https://edoc.ub.uni-muenchen.de/25439/2/Diem_Veronika.pdf#page=144)
  corroborates the distinctive name and wartime colleague. The identity
  match improved, but the order documents no pre-OSS employer, first
  appointment, or citizenship. The clipped filing note remains unexpanded.
- **Army comparisons.** Fourteen exact-name comparisons support
  historical dates and occupational categories. Chris Reinisch, Leonard
  Reisig and Milton Reissman have entries before both COI and OSS.
  Gilbert Reiter's cook classification supports the broad occupation
  without independently verifying the still-qualified café attribution.
  Morris Reisman's candidate has a materially different name; Tommie
  Remmage's field is shared. Raymond Rene's October 1945 card is later
  than OSS and was excluded from his pre-OSS history.
- **Hilton Remley.** A WGN engineering staff chart corroborates
  the same person in 1946. The 1950 seniority list extraction does not
  safely align his row to an exact hire date, so it was not used to
  strengthen the 1944 WGN claim or infer an early job title. His
  documented 1937 New Mexico Power Company job remains separate.

## Checkpoint and verification

Added **32** reviewed attempts, **34** affiliations and claims, **76**
claim-to-source links, **20** citations to **10** additional distinct
documents, and **2** organizations. Box outcomes: **13** archival-review
cases, **13** temporal reviews, **2** conflicts, **2** earlier-employer
profiles and **2** verified-employer profiles.

**23,978 / 23,978** printed rows remain linked to **23,932** active
profiles. All active profiles have a documented attempt, source
inspection and archival assessment; **43,549** attempts are logged.
**808 / 23,932** profiles have a verified employer (**3.3762%**);
**2,122 / 23,932** have a verified affiliation (**8.8668%**). **11,951**
remain in archival-review status. The database holds **15,541**
citations to **9,067** distinct documents. [Full coverage](research_coverage.md)
distinguishes attempts, evidence and reviewed dispositions.

SQLite integrity, foreign keys, original printed data, link membership
and repeated import passed. The only link-status change is Reiss;
the printed record is unchanged. A regression test caught the default
two-digit date parser assigning a 2040s century to WWII observations;
the bundle and private checkpoint were rebuilt from Batch 1374 with
explicit 1900s parsing and checked again. The 200-profile audit passed
all seven checks. Python discovery ran **1,316** tests, with one fixture
skipped there and passed separately. Six staged profiles passed direct
content checks. The public projection contains **16,136** claims and
**67** verified assets totaling **195,125,432 bytes**. The **69** scanned
artifacts contained no unexpected full service identifiers. Staged
manifest SHA-256:
`23fffe7e925fb18a61d1f8ccad8c46c9b1c318962d170072df19b4a422960063`.
Batch 1375 was staged but not deployed.

Replay the [reviewed bundle](../research/evidence-box639-closeout_batch-1375_2026-12-05.json)
against a private copy of the preceding checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box639-closeout_batch-1375_2026-12-05.json
```

Next: **Box 640**, **42** filings at the same location, printed
p. **388** rows **35–46** and p. **389** rows **1–30**.
