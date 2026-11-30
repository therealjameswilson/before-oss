# Batch 1117 — page 207 Army and career checkpoint

This checkpoint saves **17** first reviews and resolves all **13**
remaining Army comparison decisions from the official bulk sweep.
**12** identity comparisons are accepted; **1** is rejected for career
attribution. Accepted records supply **10** dated occupation
observations without employers. Code 999 is left uninterpreted for the
two 1941 entries (Stephen Higgins and George E. Higgs); it is not
evidence of unemployment, study, or retirement. A later Army-entry
date and a civilian occupation do not by themselves establish the
sequence relative to individual OSS service.

- **Joseph L. Hilger:** a [May 1944 OSS board interview](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full)
  matches the name and protected field (printed p. 72, interview XXII).
  It identifies his civilian job with the State of Illinois as an
  accountant. He entered the Army in March 1942 and was assigned to OSS
  in August 1943. The final Army unit, civilian department, and dates
  of civilian employment are not stated.
- **David Baines Higginbottom:** the [Princeton memorial](https://paw.princeton.edu/memorial/david-baines-higginbottom-41)
  names his undergraduate history studies, then Army service starting
  in July 1941 and later OSS service. Princeton is an educational
  affiliation and not an employer. The exact pre-OSS transfer is unknown.
- **Francis M. Higuchi:** the [January 1943 camp newspaper](https://upload.wikimedia.org/wikipedia/commons/8/83/Heart_Mountain_Sentinel_%28Vol._2%2C_no._1_-_January_1%2C_1943%29_-_DPLA_-_81a0d131b5338004cf08932087469648.pdf)
  and [March 1943 report](https://upload.wikimedia.org/wikipedia/commons/4/42/NDL4010300_Report_on_Manchurian_highway_and_waterway_transportation%2C_12_March_1943._Report_No._19-b%2822%29%2C_USSBS_Index_Section_6.pdf)
  agree that a Francis Higuchi taught at the Navy school in Boulder.
  They lack the index middle initial, protected field and OSS
  appointment. The lead is qualified and excluded from verified analytics.
- **Namesakes:** the Army comparator for George J. Hilger has a
  different surname. The older newspaper publisher Robert G. Hiden
  died in 1925, before the indexed person's 1943 Army entry. The
  psychology publications for a Jane Hildreth do not connect that
  researcher to Jane B. Hildreth's OSS filing.

Working totals: **23,978/23,978** linked source rows; **20,454/23,934
(85.4600%)** people with attempts, **641 (2.6782%)** verified named
employers, **1,461 (6.1043%)** verified affiliations and **19,217
(80.2916%)** assessed for archival follow-up. **3,480** await first
review, of whom **28** are on page 207. There are **9,859** citations
across **5,756** source documents. No public deployment changed.

Resume from `batch1117-page207-army.sqlite`. To replay from the page
207 opening snapshot, import the following evidence and decisions:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page207-army-careers_batch-1117_2026-11-29.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-29_batch1117_page207_army_careers.csv
```
