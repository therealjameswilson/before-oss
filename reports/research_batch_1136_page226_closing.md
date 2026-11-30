# Batch 1136 — page 226 first-review closure

All **46** printed entries have saved individual outcomes. **44**
first reviews are new; the two Iwamatsu profiles already had reviewed
evidence. Page statuses are **24** need identity review, **4** need
timing review, **10** occupation only, **6** require archival review,
**1** documented earlier employer, and **1** verified employer.
This is first-attempt coverage, not completion of every historical
protocol or examination of the physical files.

- **George Iwatsubo:** His [wartime resettlement card](https://digicoll.lib.berkeley.edu/record/176513/files/cubanc_35_1_01277506ta_part_5.pdf#page=18)
  names F. Yoshida and Stern McGivney & Co. His
  [1943 Canal High School yearbook](https://digicoll.lib.berkeley.edu/record/174579/files/cubanc_35_1_00260437ta.pdf#page=22)
  gives separate student evidence. The shipping-clerk job has no
  leaving date. Neither job is described as his immediate predecessor.
- **Chito Isonaga and Sender Jaari:** The [opening review](research_batch_1136_page226_opening.md)
  saves Isonaga's schooling in Japan; her later Army or CIA service is
  not equated with OSS. The [Danish school annual](https://skolehistorie.dk/701876.pdf#page=52)
  and [alumni memorial](https://slaegtsbibliotek.dk/2024/943276.pdf#page=17)
  establish Jaari's schooling under the Jankelow name. The memorial
  describes his early work in business in Finland but does not name
  a firm.
- **Bernard N. Iverson:** A [1945 report reproduced in *Among the Firsts*](https://www.casematepublishers.com/9781636241210/among-the-firsts-lieutenant-colonel-gerhard-l-bollands-unconventional-war/)
  matches the exact name and Technician Fifth Grade rank. Its
  protected field bridges to one dated Army entry. Civilian code
  316 means general farm hand. The December 1942 observation is
  qualified: no farm is named, and no exact OSS intake date or
  immediate predecessor is documented.
- **Held leads:** The [*Pacific Citizen*](https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.027_%2309_Aug_28_1948.pdf#page=3)
  places Frank Iwase's textile work after the war. The
  [Heart Mountain exhibit](https://exhibits.heartmountain.org/bungei/works-by-heart-mountain-tanka-association/)
  and [literary history](https://discovernikkei.org/en/journal/article/3987/)
  support a wartime editorial lead for Yoshiaki Iwamuro but do
  not establish paid work or its relation to OSS. The George Ivanco
  and George Ivankovic profiles, the three Israel entries, and the
  Charles Regin Jackson namesakes remain separate.

## Coverage

- **23,978/23,978** source rows linked to **23,933** active entities.
  **716** possible duplicate groups and **633** recorded conflicts.
- **21,291/23,933 (88.9608%)** have a saved attempt; **2,642** await
  their first. **666 (2.7828%)** people have verified named employers;
  **1,532 (6.4012%)** have broader verified occupations or affiliations.
- **20,009 (83.6042%)** assessed for archival follow-up; **11,404**
  explicitly require it. The database has **10,440** source records
  representing **6,163** unique documents. The public export selected
  **8,608** source entries. See the [complete coverage report](research_coverage.md)
  and [database audit](profile_audit.md).

The private copy is `batch1136-page226-closing.sqlite`. To replay
the closure into a copy of the [preceding checkpoint](research_batch_1136_page226_reviewed.md):

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page226-closing_batch-1136_2026-11-30.json
```
