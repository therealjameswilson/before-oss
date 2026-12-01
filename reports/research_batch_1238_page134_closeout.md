# Batch 1238: Page 134 closeout

This checkpoint adds **26** first source inspections and **eight**
cited findings (seven high-confidence, one qualified medium-confidence).
The **15** citation records represent **14** newly counted distinct
documents. All **46** printed entries and **46** distinct profiles
on page 134 have a documented first inspection. No original personnel
dossier was examined.

- **Charles Howard Ellis:** [Frank Cain’s Australian Dictionary of
  Biography entry](https://adb.anu.edu.au/biography/ellis-charles-howard-dick-10113)
  identifies earlier work for Melville & Mullen, the British Chamber
  of Commerce in Vienna, and the London Morning Post. The newspaper
  role overlaps with reported intelligence work; separate pay or
  exact contractual dates are unknown. The [CIA publication](https://www.cia.gov/resources/csi/static/79e782d89c68d0827905b742d4892109/Unclassified-Extracts-Studies-68-3-September-2024.pdf#page=86)
  and the biography date the British posting differently. Both
  chronologies remain visible. British Security Coordination was an
  Allied counterpart role, not evidence of employment by OSS. The
  [Australian soldier and accountant](https://www.awm.gov.au/collection/C1256478)
  with exactly the same expanded name died in 1918 and was excluded.
- **Sverre Ellingsen:** [Borgersrud’s historical account](https://larsborgersrud.no/boker/ryghkollen.pdf#page=71)
  documents the building trade, 2A resistance membership, and later
  Stockholm affiliation. [Lindgjerdet’s account](https://gjefsjo.no/2015/03/artikkel-om-operasjon-rype-i-tidsskriftet-milit%C3%A6rhistorie/)
  identifies him as a Norwegian contact for both OSS and SOE. The
  firm, first liaison date and exact sequence are unresolved; no
  job is transferred from an unlinked maritime candidate.
- **Wetherill Elkins:** The [Penn Law memorial](https://www.law.upenn.edu/alumni/journal_archive/PLJ2012summer.pdf#page=69)
  corroborates the separate Box 829 captain’s education and wartime
  service. The unnumbered reversed-name Box 216 row remains a
  possible duplicate, separately preserved without the other
  profile’s claims. William Kane Eliscu’s OSS identity is documented
  without treating a postwar film credit as earlier employment.
- **Archival work:** Two exact and one padded Army comparisons had
  no hit. There were **31** saved pointers to **26** distinct
  newspaper pages; none opened or counted as inspected. These
  candidates and the separate Charles E. Ellis filing remain
  available for follow-up.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a documented source inspection | 23,363 |
| Profiles still lacking a first inspection | 570 |
| Inspection gaps on page 134 / next page 135 | 0 / 44 |
| Profiles with verified named employers | 767 |
| Profiles with verified affiliations or status | 1,906 |
| Profiles assessed for archival follow-up | 23,391 |
| Citation records / unique source documents | 12,854 / 7,938 |

All **854** Python tests passed. SQLite integrity, foreign keys,
claim citations, field masking, the original row links, and absence
of unsupported immediate or last-civilian flags also passed. The
[coverage report](research_coverage.md) lists all confidence and
disposition counts. This working checkpoint was not built for the
website or deployed.

Resume with the private, verified Batch 1238 database as `CHECKPOINT`:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 135 --limit 46
```
