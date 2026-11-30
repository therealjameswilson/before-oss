# Batch 1133 — page 223 opening checkpoint

Compared the printed names on PDF page 223 with the database. The
opening review saved four first attempts. One other person on this
page already had an archival outcome; **41 of 46** still need a
first review. This checkpoint is local and is not part of Batch 1132.

- **Chiyoki Ikeda:** The [CIA biography](https://www.cia.gov/legacy/honoring-heroes/heroes/chiyoki-ikeda)
  records University of Hawaii engineering studies from 1941,
  joining the U.S. Army as a second lieutenant in March 1943,
  and Army assignment to OSS in January 1944. [Memorial remarks
  reproduced by the CIA](https://www.cia.gov/resources/csi/static/Review-Nisei-Linguists.pdf)
  establish earlier 442nd Regimental Combat Team service but do not
  establish the final unit before transfer. [The language-school
  registry](https://www.javadc.org/MISLS%20Registry%2002-02-03.pdf)
  independently matches the protected officer identifier and OSS
  association; the [National Park Service account](https://www.nps.gov/articles/oss-in-action-the-pacific-and-the-far-east.htm)
  matches the indexed captain rank. The Army is the immediate
  affiliation at branch level. University enrollment and unit
  membership are earlier affiliations; neither names a civilian
  employer.
- **Eddie Yasuhei Imazu:** The [1979 *Pacific Citizen* obituary](https://downloads.densho.org/ddr-pc-51/ddr-pc-51-22-mezzanine-3ddd95b95e.pdf)
  and [Densho biography](https://encyclopedia.densho.org/Eddie_Y._Imazu/)
  document a distinctive full name and prewar MGM art direction.
  The [Academy record](https://www.oscars.org/oscars/ceremonies/1937)
  corroborates the period role. None links that career directly to
  the OSS record. The employer stays a candidate, not a public claim;
  the separate Aiko Anna Imazu row is not assigned a career by association.
- **Kasper Idland:** The [museum](https://www.nia.no/menneskene/)
  and [Sandnes municipal historical guide](https://www.sandnes.kommune.no/globalassets/kulturfritid/friluftsliv/tur-og-bydelskart/folder_figgjo_bydel.pdf)
  document 1940 postal employment and later Allied military service
  for this exact name. The index annotation remains unexplained
  and the precise OSS-record relationship has not been independently
  established. Do not publish the employer as belonging to the row yet.
- **Henry B. Hyde:** A [reputable obituary](https://www.latimes.com/archives/la-xpm-1997-04-11-mn-47768-story.html)
  connects Henry Baldwin Hyde to wartime OSS service, and the
  [family-paper finding aid](https://findingaids.library.nyu.edu/nyhs/ms319_james_hazen_hyde/all/)
  distinguishes him by date from a much older namesake. Neither
  establishes a prewar law firm. Review Box 360 for the earlier chronology.

The working database now records **21,116/23,933 (88.2296%)** with
a saved research attempt, **665** with a verified named employer,
**1,514** with a verified affiliation, and **19,842** assessed for
archival follow-up. **2,817** people await a first attempt; **11,371**
specifically require archival review. SQLite integrity and foreign
key checks passed. No physical file was reviewed.

Resume from the private `batch1133-page223-opening.sqlite`, or import
the reviewed evidence into a copy of the Batch 1132 closing checkpoint:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page223-opening_batch-1133_2026-11-30.json
```
