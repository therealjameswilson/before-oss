# Batch 1382: Box 646 documentary review

Reviewed all **19** printed filings on p. **393**, rows **1–19**, at
**230/86/39/04**. Visual comparison confirms the literal `Record`
and `possible` notes, suffixes, and civilian and military grades.

## Findings

- **Janet Rioch.** The [Rochester staff directory, p. 168](https://www.sas.rochester.edu/his/sites/campus-history/MC/1936FirstDecade.pdf#page=187)
  lists her medical and surgical training and surgical assistant work
  in 1930–32. The [alumni register, p. 179](https://www.sas.rochester.edu/his/sites/campus-history/MC/1936FirstDecade.pdf#page=198)
  names her Columbia department but supplies no appointment title.
  Keep these roles separate from her later employment at
  **Presbyterian Hospital**. The [hospital’s 1944 report, printed p. 53](https://upload.wikimedia.org/wikipedia/commons/4/44/Annual_report_of_the_Presbyterian_Hospital_in_the_City_of_New_York._%28IA_annualreportofpr00pres_3%29.pdf#page=65)
  says she resigned from the pediatric psychiatric clinic for federal
  research in Washington. [The OSS assessment staff’s account, p. 5](https://wellcomecollection.org/works/z9va5p3c)
  independently names her on its Washington team in 1944.
  The combination supports a strongly date-bounded transition;
  neither source gives an effective transfer day.
- **S. Dillon Ripley.** [Yale’s finding aid, MS 1066](https://ead-pdfs.library.yale.edu/4372.pdf#page=4)
  and [the institutional biography](https://siarchives.si.edu/history/s-dillon-ripley)
  support a 1936 Yale undergraduate degree, notwithstanding a
  [different Smithsonian finding aid](https://sirismm.si.edu/EADpdfs/SIA.FARU9591.pdf#page=3)
  that transposes his two degree institutions. The [scholarly biography](https://academic.oup.com/american-national-biography/reference/63042/reference-article-abstract/570543281)
  places Columbia zoology study before the Pacific fieldwork, and
  [Smithsonian image record 84-8121](https://siarchives.si.edu/collections/siris_sic_10680)
  identifies him as an ornithological collector on the 1937–38
  Denison-Crockett expedition. None of these earlier roles replaces
  his documented later job at the U.S. National Museum.
- **Robert H. Riplow.** The [CIA Museum](https://www.cia.gov/legacy/museum/artifact/oss-ike-jacket/)
  identifies an initial Army tank destroyer unit and separately dates
  his OSS detail to 1944. It does not say that the unit was his last
  posting before OSS or date his departure from it. The existing
  stable claim and affiliation keys were retained but corrected to
  remove the immediate flag and inferred 1944 end date.
- **Leonard L. Rinaldi.** The [veteran personnel roster](https://ossog.info/italy/spokane-sewanee.html)
  gives the exact name and first-lieutenant grade. [Carlo Romeo’s
  documentary sources, p. 47](https://heyjoe.fbk.eu/index.php/artrsc/article/download/698/698#page=3)
  separately name him in an OSS report. This verifies the index match
  at high confidence, not a prior job or earlier Army posting.
- **Army and withheld leads.** Three exact-field Army matches
  establish intake dates. Andrew Rinko’s decoded category
  “machinists’ apprentices” identifies no shop. The other two
  occupation codes are not assigned without an independently
  validated codebook entry. A [1982 Baytown directory](https://texashistory.unt.edu/ark:/67531/metapth1582432/m1/180/)
  cannot establish pre-OSS refinery work for Raymond J. Ripkowski.
  Nor does a 1936 byline prove Lyman E. Rinker’s identity or employer.

## Checkpoint and verification

Added **19** documented attempts, **9** net public affiliations,
**10** net public claims (**8** high, **2** medium), **2** distinct
organizations, and **24** citation records for **14** additional
distinct documents. Box outcomes: **12** archival-review,
**4** temporal-review, **2** verified-employer profiles, and
**1** occupation-only profile.

All **23,978** printed rows remain linked to **23,932** active
profiles. Each active profile has a logged attempt, a source
inspection and an archival assessment; **43,763** attempts are
recorded in total. **811 / 23,932** profiles have a verified named
employer (**3.3888%**); **2,137 / 23,932** have a verified affiliation
(**8.9295%**). **11,904** profiles remain in archival-review status.
The database contains **15,727** citations to **9,173** unique
documents. The [coverage report](research_coverage.md) distinguishes
inspection and employer coverage and gives all status and confidence
counts.

SQLite integrity, foreign keys, repeat import, preserved extraction
fields and stable link keys passed. Eight Box 646 link/row rationales
were updated; the existing Rinaldi link was promoted based on the new
source support. The 200-profile audit and six staged profile checks
passed. Python discovery ran **1,349** tests, with one checkpoint-only
fixture passing separately. The staged projection contains **16,267**
public claims and **67** manifest assets (**196,385,759 bytes**), with
no unexpected full service identifiers across **69** scanned artifacts.
Manifest SHA-256:
`708af4d3d3f8f14e71ebf3c653ac82130735daa46057b4cae3db3b6dc23163cc`.

Replay the [evidence bundle](../research/evidence-box646-closeout_batch-1382_2026-12-05.json)
on a private copy of the preceding checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box646-closeout_batch-1382_2026-12-05.json
```

Resume with Box **647**, **17** filings spanning printed p. **393**,
rows **20–37** except row **33**, which belongs to Box **648**.
