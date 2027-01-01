# Verified OSS file locators from the official RG 226 snapshot

This run extends the [discovery pass](nara_bulk_rg226_discovery_2026-12-12.md)
against [NARA's public open-data export](https://www.archives.gov/developer/national-archives-catalog-dataset)
and the immutable printed-index database. It selects direct file-unit
descriptions from OSS Personnel Files, [series 1593270](https://catalog.archives.gov/id/1593270).
No Catalog API key or quota was used. No digital personnel-file objects
were fetched and no file was marked reviewed.

## Pilot and full qualifying tier

An independent comparison reopened the original objects using their
version and byte-level SHA-256. It compared the literal description's
initialized name, protected field, and container to the corresponding
source row. Of 75 selected comparisons, **25** qualified as file locators,
**34** stayed as leads, **15** had box disagreements and **1** failed the
independent agreement check. The complete Box 850 cohort separately
yielded **15** verified locators and **16** weaker leads.

The widened review reopened **400** objects and evaluated all **8,309**
isolated pairs with three-field agreement from discovery. It accepted
**8,255** file locators, withheld **52** with competing candidates and
**2** with different existing person-level locators. Name-only and
name/box-only results were not promoted. The bulk snapshot is not treated
as a live check of every Catalog page; its count need not match the
current Catalog. A locator is a link to a description, not evidence that
the file is accessible, digitized, complete, or read.

## What changed

After the separate Box 850 research import, the catalog-only import wrote
provenance for **8,255** locators. It changed **8,239** profiles' locator
fields (including **751** generic Army dataset links replaced with
individual OSS file-unit links) and documented **16** fields that already
matched. The preceding Box 850 import had included 15 individual locators,
5 of which replaced the same generic link. The generic NAID is
[NARA's Electronic Army Serial Number Merged File description](https://www.archives.gov/files/calendar/genealogy-fair/2015/handouts/session-7-legloahec-handout-7of7.pdf#page=18),
not an individual OSS personnel jacket. Those Army citations remain in
place.

The replay found **8,255** rows already reviewed by this procedure and
made no further updates. An independent comparison across **19** stable
tables found no changes to source rows, person links, historical identity
and research statuses, claims, attempts, digitization or file-review
flags, or any unrelated data. There are still **11** personnel files
marked digitized and **8** marked reviewed in the research database; the
new locator count is not a change in either coverage measure.

The ignored private artifacts are under
`data/private/nara-bulk/batch1589-file-locator-reviews/`. The full review
SHA-256 is `77131072054cb50fdd9628058d079aff0ad7c1af2ab7cceee5820a9a917b999c`.
The database provenance table stores the stable IDs, comparison version,
original-object and inventory checksums, and previous locator if any.
It does not store raw titles, protected numbers, API responses or object URLs.

The unresolved tiers remain in the discovery worksheet. The next useful
actions are to test documented aliases of known missed links, assess weaker
name/box results case by case, and request or examine the relevant jackets.
