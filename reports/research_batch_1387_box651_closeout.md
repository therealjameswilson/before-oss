# Batch 1387: Box 651 documentary review

Reviewed all **21** filings at **230/86/39/04**: printed p. **395**,
rows **28–46**, and p. **396**, rows **1–2**. Redacted page crops
confirmed the literal `possible` note for Thomas A. Robertson and
the printed Robey, Robich, Robichaud, Robins, and Robinson spellings.
No filing was deduplicated or expanded from a neighboring entry.

## Earlier affiliations and corrections

- **Geroid T. Robinson.** [Columbia's 1941 annual report](https://upload.wikimedia.org/wikipedia/commons/0/0a/Annual_report_%28IA_annualreport1941colu%29.pdf#page=17)
  names the history professor as head of the Russian Section in the
  Office of the Coordinator of Information (COI). A
  [December 1941 letter described by Boston University](https://www.bu.edu/library/wp-assets/finding-aids/Seroff-Victor-1707.pdf#page=12)
  gives his COI title as East-European Section chief. These are
  reported period titles, not interchangeable branch names inferred
  from his later OSS position. The [Columbia finding aid](https://www.columbia.edu/cu/libraries/inside/projects/findingaids/scans/pdfs/38_REI-RU_11.pdf#page=2)
  connects his earlier faculty work to wartime USSR Division
  leadership. COI replaces Columbia in the immediate pre-OSS field;
  Columbia remains the last documented civilian employer before his
  federal assignment, with no claim that he resigned his faculty post.
  A [1922 contributor notice](https://www.gutenberg.org/files/68385/68385-h/68385-h.htm)
  and [contemporary trade report](https://upload.wikimedia.org/wikipedia/commons/a/a9/Editor_and_Publisher_1922-11-25-_Vol_55_Iss_26_%28IA_sim_editor-publisher_1922-11-25_55_26%29.pdf#page=26)
  document earlier editorial work at **The Dial** and **The Freeman**,
  separately from his earlier World War I Air Service affiliation.
- **Arthur H. Robinson.** The [CIA cartographic history](https://www.cia.gov/stories/story/the-mapmakers-craft-a-history-of-cartography-at-cia/)
  dates his COI appointment to **October 16, 1941** and documents
  Cartography Section leadership by February 1942.
  [Jeremy Crampton's research](https://icaci.org/files/documents/ICC_proceedings/ICC2011/Oral%20Presentations%20PDF/B4-Maps%2C%20GIS%2C%20security%20and%20planning/CO-174.pdf#page=1)
  distinguishes his earlier Ohio State study and mapmaking for
  Roderick Peattie from his government appointment. The project
  keeps both earlier observations without assigning a university
  payroll job or calling his 1941 COI appointment OSS. The
  [1942 military order listing](https://www.govinfo.gov/content/pkg/SERIALSET-10836_00_00-003-0019-0000/pdf/SERIALSET-10836_00_00-003-0019-0000.pdf#page=46)
  dates the institutional redesignation, not either person's
  individual transfer paperwork.
- **Albert Robichaud.** The exact Army record reads **April 24,
  1942**, while [Derwin Gregory's archival study](https://doi.org/10.4324/9781315180106)
  says **1941**. His [obituary](https://obits.dallasnews.com/us/obituaries/dallasmorningnews/name/albert-robichaud-obituary?id=7730674)
  describes officer training between induction and OSS. The former
  direct-transfer claim is now a visible date and sequence conflict.
  The obituary places his earlier teaching in **Lewiston, Maine**;
  neither it nor the Army teacher/principal category names a school.
  The [Maine State Archives catalog entry](https://digitalmaine.com/alien_docs/21497/)
  points to a 1940 registration. The image request returned 403,
  so its workplace fields remain uninspected.
- **Marcel Robich.** A [published historical account](https://militaryphs.org/articles/propaganda/cornflakes/cornflakes.pdf#page=108)
  reports a 34th Bombardment Group assignment at Bolling Field.
  The [official squadron history](https://www.dafhistory.af.mil/Portals/16/documents/Studies/51-100/AFD-090601-110.pdf#page=106)
  places group units elsewhere at the relevant time. This does not
  disprove individual attachment or temporary duty, but does not
  support a verified direct assignment. The original claim key is
  retained with a visible conflict, and civilian business work
  remains qualified and unnamed.
- **Other records.** Exact March 1941 and October 1940 Army cards
  date William D. Robertson's and Louis E. Robichaud's entry before
  OSS was established. Their civilian occupation categories name no
  business. Darrell S. Robins and Gerald B. Robinson have qualified
  wartime occupation observations without identifiable employers.
  Edward F. Robichaud's and David W. Robinson's October/November
  1945 records are post-dissolution identity corroboration, not
  pre-OSS employment evidence. The apparent Grace D. Rochester
  lead is a Turner entry, not a matching Robinson.

## Checkpoint and verification

Added **21** reviewed attempts, **14** net public claims, and
**18** citation records to **12** additional distinct documents.
Net claim-confidence changes: **+6 high**, **+6 medium**, and
**+2 conflicting**, including revisions to existing claims.
Box outcomes: **11** archival-review, **4** temporal-review,
**3** occupation-only, **2** conflict, and **1** verified-employer.

All **23,978** printed rows remain linked to **23,932** active
profiles, each with a documented attempt, source inspection, and
archival assessment. **43,884** attempts are logged. **811** have
a verified named employer (**3.3888%**) and **2,140** a verified
affiliation (**8.9420%**), with **11,875** in archival-review
status. There are **15,834** citations to **9,236** distinct
documents. The [coverage report](research_coverage.md) lists all
status and confidence counts. Inspection is not completion.

SQLite integrity, foreign keys, repeat import, exact preservation
of source fields and links, seven 200-profile audit checks, and all
**21** targeted staged profiles passed. All **1,378** Python cases
passed including the checkpoint-only fixture run separately. The
local snapshot includes **16,327** public claims; **67** manifest
assets (**196,981,791 bytes**) verified, and **69** artifacts
showed no unexpected full service identifiers. Manifest SHA-256:
`c928b134ff266f79790df91d65a792021180eff2c59460ea9909f05e32fe769d`.
This batch was staged, not deployed. Live Batch 1382 still reports
**811** verified-employer and **2,137** verified-affiliation profiles.

Replay the [evidence bundle](../research/evidence-box651-closeout_batch-1387_2026-12-05.json)
against a private copy of the preceding checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box651-closeout_batch-1387_2026-12-05.json
```

Next: Box **652**, **30** filings on printed p. **396**, rows **3–32**.
