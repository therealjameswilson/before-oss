# Batch 1187: page 277 Army working checkpoint

This unpublished checkpoint adjudicates all **15** exact Army field
leads on [printed p. 277](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=277).
It records **15** first reviews: **12** accepted matches and **3**
holds. All 12 occupation or student claims are **medium** because the
Army cards postdate OSS’s creation and do not establish each person's
first OSS date. None names an employer or a school.

- **Harold Liebman:** the card's given name lacks the final letter.
  That is a plausible lead, not an accepted identity or student claim.
- **Alfred N. Lilenthal:** the card differs in both surname spelling
  and middle initial. The independent dossier check is pending. No
  occupation, dates or namesake's career is copied to the profile.
- **Sam Lieberman:** the uninitialized name has at least nine literal
  Army candidates and is not separately corroborated by a duty or
  locality. The laboratory category is not published for this file.
- The date and treatment of the principal category were checked against
  the [official Army codebook](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf).
  The 1945 Lightsey record does not show the date of his first OSS duty
  or a specific profession. Student codes for Liebenau, Lim and Lin
  do not identify institutions or establish enrollment.

All **46** printed name fields were visually reviewed. Original
spellings including Jaques Lidji and Alfred N. Lilenthal are preserved.
The single-given-name count did not treat the two excluded fields
(compound Betty Jean and `*` for Lieb) as negative lookups. Three
additional exact fields and five padded short fields did not produce
candidates. There are **31** page 277 profiles awaiting a first review.

Working totals: **23,343/23,933 (97.5348%)** have a recorded attempt,
**729** have a verified named employer, **1,767** a verified affiliation,
and **22,119** have been assessed for archival follow-up. **590** await a
first review. The SQLite integrity and foreign-key checks passed, as
did regression checks for the different publication treatments.

Resume from the private `research/backups/batch1187-page277-army-working.sqlite`
or replay after the page 276 closeout:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page277-army_batch-1187_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1187_page277_army.csv
```
