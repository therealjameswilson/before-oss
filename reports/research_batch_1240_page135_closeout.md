# Batch 1240: Page 135 closeout

This checkpoint adds **26** first source inspections, **two** high-confidence
earlier employment claims, and **12** citation records (**nine** newly
counted unique documents). All **46** printed entries and **46** active
profiles on PDF page 135 have a recorded source inspection.

- **Andreas Elviken:** [St. Olaf College's faculty roster](https://wp.stolaf.edu/norwegian/faculty-1888-today/)
  records him in the Norwegian department in 1922–24. The
  [March 1930 Congressional Record](https://www.govinfo.gov/content/pkg/GPO-CRECB-1930-pt5-v72/pdf/GPO-CRECB-1930-pt5-v72-5.pdf#page=6)
  names him as a Temple University history instructor. The [1940 AHA
  report](https://www.historians.org/wp-content/uploads/2024/08/1940-Annual-Report.pdf#page=50)
  and [January 1941 book-review byline](https://academic.oup.com/ahr/article-abstract/46/2/364/62793)
  still credit Temple, but do not prove continuous employment or
  unchanged rank. The [June 1945 OSS personnel order](https://documents2.theblackvault.com/documents-5/OSS/Hayden_Sterling_Hamilton_John_Capt.pdf#page=67)
  records an internal transfer to the Norway mission, not the initial OSS
  hire. Neither employer is labeled immediate or last civilian.
- **Gilbert W. Embury:** The [1939 Wisconsin Guard roster](https://worldwartwoveterans.org/wp-content/uploads/2020/10/National-Guard-of-the-State-of-%E2%80%93-Wisconsin-1939.pdf#page=41)
  identifies a captain of this name and initial. The searchable OSS
  award text gives a different middle initial and officer field, so the
  earlier Guard role remains a candidate pending comparison of the
  original images and signed personnel file. No affiliation is
  attributed on that basis.
- **Other unresolved cases:** Three exact-field comparisons and three
  padded short-field comparisons returned no matches. Ted and Theodore
  Ellis remain separate in the possible-duplicate group. Of **27** saved
  newspaper pointers across eight profiles, **19** were distinct and
  none opened. These pages were not counted as inspected. Each profile
  has a person-specific disposition and next archival step. No original
  indexed personnel file was examined.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a documented source inspection | 23,407 / 23,933 |
| Profiles still lacking a first inspection | 526 |
| Inspection gaps on pages 135 / 136 | 0 / 43 |
| Profiles with a verified named employer | 769 |
| Profiles with verified affiliations or status | 1,910 |
| Profiles assessed for archival follow-up | 23,432 |
| Citation records / unique source documents | 12,879 / 7,956 |

All **855** Python tests passed. SQLite quick check and foreign keys
passed. Both new claims have supporting citations, and no published
or qualified claim lacks a citation. **52** existing published or
qualified claims with citations but without a source explicitly labeled
as supporting are unchanged; their source roles need separate review.
The working data were not rebuilt for the website or deployed.

Resume from the private Batch 1240 database:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 136 --limit 46
```
