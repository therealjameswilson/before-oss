# Official NARA bulk index: RG 226 discovery run

The [NARA open-data documentation](https://www.archives.gov/developer/national-archives-catalog-dataset)
identifies an anonymous export scoped to RG 226. On December 12, 2026 the
project listed the group prefix, then read **400** JSONL objects
(**210,815,763** bytes) with two downloads at a time. No Catalog API key or
query quota was used. No digital personnel-file objects were downloaded.

The comparator selected direct file-unit children of [series 1593270](https://catalog.archives.gov/id/1593270).
The snapshot contained **23,735** such descriptions out of **56,495** RG 226
records. NARA's [personnel-files guide](https://www.archives.gov/research/military/ww2/oss/personnel-files.html)
describes **23,973** Catalog descriptions; the snapshot is not necessarily
the current Catalog and does not map one to one to every printed row.

- **18,093** of **23,978** printed rows have at least one pointer candidate;
  **24** rows have multiple candidates.
- **8,309** pointers are one to one within the tier with exact normalized
  name, protected serial and box agreement. The wider set includes **8,347**
  three-field candidate pairs, **75** with a box discrepancy despite name
  and serial agreement, **9,564** name/box pairs, and **131** name-only pairs.
  The **3,124** same-name/box serial disagreements are rejected comparisons,
  not adjudicated conflicts or counts of people.
- **7** descriptions list digital objects, including **1** pointer in the
  one-to-one tier. A listed object is not proof of a complete, accessible,
  or reviewed personnel file.
- Box 849 has **14** three-field candidates and **12** name/box leads.
  Box 850 has **15** three-field candidates and **16** name/box leads.

The comparator retains source-record/person IDs, NAIDs, comparison basis,
whether an object was listed, and per-object version, checksum and count
metadata. It does not retain the raw payload, titles, serials, or object URLs.
The private result is `data/private/nara-bulk/batch1588-rg226/` (ignored by
Git). The inventory SHA-256 is
`b459bd373738082e8a59c7efc0a6150d1d3994a961a30c963873292719cb6789`.
Replay from the filtered checkpoints made no network requests. A changed
database or a changed inventory requires a new run directory.

As an independent spot check, five of the six named NAIDs published in the
[NARA guide](https://www.archives.gov/research/military/ww2/oss/personnel-files.html)
appeared as candidates for the expected printed person: Bunche, Casey,
Goldberg, Hayden and McWilliams. Their tiers differ; only Goldberg met the
three-field comparison in this set. The published Dulles pointer did not
surface through exact normalized names, a known recall gap. The published
guide also links digitized files beyond the one-to-one digital result;
absence of an object flag is not proof of nondigitization.

Replay from the project checkout:

```sh
catalog_run=data/private/nara-bulk/batch1588-rg226
python3 -m scripts.discover_oss_catalog_bulk \
  --database "../before-oss-active-20261025/research/backups/batch1588-box849-audited.sqlite" \
  --inventory "$catalog_run/official-listing.xml" --directory "$catalog_run"
```

The pointers have **not** been imported or published. A reproducible
`review-sample.json` contains **75 pending comparisons**: 25 one-to-one
three-field matches, 20 name/box matches, 15 name/serial matches with box
disagreement, and 15 name-only leads. The selection prioritizes digital
flags within each tier and deterministically samples the rest. Next:
verify direct Catalog links and review suffixes, common names, conflicting
boxes and a listed object before a separate import. Name/box-only matches
remain leads. No pointer is employment evidence or a substitute for
examining the indexed file.
