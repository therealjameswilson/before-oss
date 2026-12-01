# Batch 1247: Page 139 opening

This checkpoint adds **22** first source inspections and **16**
cited findings (**3 high**, **13 medium**). The **16** exact Army
field reviews yielded **12** accepted identity comparisons, **2**
provisional comparisons and **2** rejected different-name matches.
Six saved newspaper requests returned HTTP 403; no article or
occupation was attributed from those requests. The original
indexed personnel dossiers were not inspected.

- **Salvador Fàbrega:** [Josep Maria Poblet’s March 1946 profile](https://pandora.irla.cat/pandora/high.raw?attachment=19460315-La+Nostra+Revista+%5BCiutat+de+M%C3%A8xic%2C+1946-1954%5D.pdf&id=0000205863&name=00000001.original.pdf#page=29),
  based on a personal interview, and [Martí Crespo’s account](https://www.vilaweb.cat/noticies/salvador-fabrega-el-figuerenc-condecorat-pels-eua-per-haver-se-infiltrat-rere-les-linies-nazis/)
  place him as an interpreter for the Barcelona-based Compañía
  Trasatlántica before the Spanish Civil War. The interview also
  records a kitchen placement offered in Toulouse and a voyage
  aboard *Robert Luckenbach*. Neither establishes a contract or
  paid employer. Spanish Republican service, reported French
  Foreign Legion service, and United States Army service are
  separate findings. The Copacabana lead is not verified, and no
  affiliation is marked immediate or last.
- **Two chronology checks:** The matching Army card is dated July
  1943, while Crespo reports 1942 as the enlistment year. The
  available evidence does not say whether they refer to different
  events. The [CIA study’s reprint of a May 1945 statement](https://www.cia.gov/resources/csi/static/Roderick-Steve-Hall.pdf#page=24)
  agrees on the distinctive full name but differs from the index
  by one digit in its protected field. That discrepancy is not a
  silent correction or an exact match. The [National Park Service
  history](https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm)
  independently identifies the wartime interpreter. A crew-register
  follow-up is mapped to the [Museu Marítim de Barcelona](https://www.mmb.cat/blog/recerca/digitalizacion-de-un-fondo-sobre-las-tripulaciones-de-la-compania-trasatlantica-espanola/).
- **Ralph E. Fair and other holds:** A [Dallas directory](https://texashistory.unt.edu/ark:/67531/metapth806916/m1/1254/)
  names the firm, and [municipal history](https://www.fairoaksranchtx.org/DocumentCenter/View/2057/FOR-2018-2019-Budget-FINAL#page=22)
  documents the earlier oilman. Neither identifies him as the
  unnumbered OSS filing. He does not qualify for Oil Companies
  on this evidence. The two Ruth E. Evans originals are separate
  profiles in the same possible-duplicate group. The Robert K K
  Everest and Ralph Evans Army matches remain provisional; no
  occupation or school was assigned from them.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a documented first inspection | 23,563 / 23,933 |
| Remaining first inspections overall / on page 139 | 370 / 24 |
| Profiles with a verified named employer | 773 |
| Profiles with verified affiliation or status | 1,922 |
| Profiles assessed for archival follow-up | 23,580 |
| Citation records / unique source documents | 12,975 / 8,028 |

All **860** tests passed. The replay, field masking, confidence
separation, cited claim and separate-original checks passed.
The [coverage report](research_coverage.md) gives exact counts
by confidence and status. The site was not rebuilt or redeployed
from this checkpoint.

With the private Batch 1247 checkpoint selected:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 139 --limit 46
```
