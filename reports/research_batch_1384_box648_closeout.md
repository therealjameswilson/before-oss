# Batch 1384: Box 648 documentary review

Reviewed all **19** printed filings at **230/86/39/04**: p. **393**
row **33** and rows **38–46**, and p. **394** rows **1–9**.
The page images confirm the Box 647 interruption on p. 393 and
preserve the literal `Record`, `also 1st` and `extract fr` notes.

## Findings

- **Alphonse Rizzo.** [Rochester’s 1938 directory](https://www.libraryweb.org/rochcitydir/images/1938/1938q-r.pdf#page=22)
  and [1943 directory](https://www.libraryweb.org/rochcitydir/images/1943/1943q-r.pdf#page=25)
  list the same Rochester tailor, while the [1944 edition](https://www.libraryweb.org/rochcitydir/images/1944/1944q-r.pdf#page=25)
  marks him in the Army. The exact Army card’s Monroe County residence,
  tailor category and July 1943 intake corroborate the match. Place
  of enlistment is a separate field; it does not name an employer.
  The directory observations do not identify a shop, prove
  self-employment, or establish continuous work between listings.
- **Fred R. Riveglia.** A comparison-only check of all eight distinct
  one-deletion variants of the printed field returned six cards.
  Five had conflicting names and were rejected. The remaining card
  agrees on given name, surname, Rhode Island birth code and 1924
  cohort; it omits the middle initial. [Brown’s memorial](https://www.brownalumnimagazine.com/obituaries/page/16/),
  a [veteran personnel roster](https://ossog.info/italy/spokane-sewanee.html),
  and a [veterans register transcription](https://www.interment.net/united-states/rhode-island/veterans-burials/transcription/734.php?page=13&sort=za)
  corroborate the identity and grade. The March 1943 card records a
  textile-weavers category, not a named mill. No candidate number
  is made public and the printed field is not overwritten.
- **Francis B. Rives.** A [contemporary Yale program](https://upload.wikimedia.org/wikipedia/commons/a/a5/London_assurance%3B_a_comedy_in_five_acts_%28IA_londonassurancec00bou%29.pdf#page=29)
  lists Francis Bayard Rives, class of 1911. The [World War I roll](https://museum.dmna.ny.gov/application/files/1116/4614/6002/105th_MG_Bn-roll_of_service.pdf#page=144)
  records duties in the Military Intelligence Division and with the
  American Expeditionary Forces in Siberia. The [secondary OSS list](https://spinzialongislandestates.com/OSSCIA.pdf#page=6)
  links the full name to OSS. Without a signed appointment or direct
  jacket linkage, these earlier affiliations remain qualified as a
  probable match. No relative’s civilian career is assigned to him.
- **Benjamin Rivlin.** His [first-person account](https://ralphbuncheinstitute.org/ralphbunchecentenary/textremembering.html)
  dates his OSS assignment to within six months of a guest lecture
  during Army training. It does not date the end of training or rule
  out an intervening posting. The existing claim retains its stable
  key but no longer supplies a documented immediate predecessor.
- **Ovid Rizzolo.** The [1936 amateur radio callbook](https://leehite.org/callbooks/Spring_1936_Radio_Amateur_Callbook.pdf#page=42)
  documents earlier amateur activity. The [1940 Guard roster](https://www.nj.gov/military/museum/NJ%20National%20Guard%201940.pdf#page=86)
  and December 1943 Army card establish separate military observations.
  The card’s radio-operator category does not prove a broadcasting job
  or an uninterrupted Guard-to-OSS sequence.
- **Other holds and observations.** David Rivers’s early Army record
  gives a farm-hands category without a farm name. Antonio A. Rizzo’s
  card names a rubber-goods production category without a manufacturer.
  Alvis Ritter’s late-October 1945 card is identity context only.
  William Rivchin and Ishmael Rivera retain separate unresolved
  Army-name issues. The same-name tennis professional’s Woodmont
  Country Club job is documented as a candidate only; it is withheld
  from the public projection until an OSS identity bridge is found.

## Checkpoint and verification

Added **19** reviewed attempts, **14** net public affiliations and
claims, **1** held affiliation and claim, and **32** new citation
records to **18** additional distinct documents. Box outcomes:
**9** archival-review, **6** temporal-review, **3** identity-review
and **1** occupation-only. Revised Rivlin chronology moved one
claim from confirmed to high; overall confidence and status totals
are in the [coverage report](research_coverage.md).

All **23,978** printed rows remain linked to **23,932** active
profiles, each with a documented attempt, inspection and archival
assessment. **43,799** attempts are logged. **811** profiles have
a verified named employer (**3.3888%**); **2,139** have a verified
affiliation (**8.9378%**). **11,900** remain in archival-review
status. There are **15,785** citations to **9,206** unique documents.
Inspection is not completion of research.

SQLite integrity, foreign keys, repeat import, and preserved
extraction fields and link keys passed. Identity changes are scoped
to Box 648. The 200-profile audit passed seven checks, and eight
staged profiles passed targeted checks, including Riveglia’s
identifier redaction and the withheld Woodmont candidate. All
**1,362** Python cases passed, including one checkpoint-dependent
fixture skipped during discovery and passed separately. The staged
snapshot has **16,287** public claims and **67** verified
assets (**196,612,720 bytes**); no unexpected full service
identifiers appeared across **69** scanned artifacts. Manifest
SHA-256:
`83e371210b45498bb970dfbc0b53c80d8ad0ca5a524d3940505554721958f1c7`.
Batch 1384 was staged, not deployed. Live stats still reported **811**
verified-employer and **2,137** verified-affiliation profiles.

Replay the [evidence bundle](../research/evidence-box648-closeout_batch-1384_2026-12-05.json)
against a private copy of the preceding checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box648-closeout_batch-1384_2026-12-05.json
```

Resume with Box **649**, **36** filings on printed p. **394**,
rows **10–45**, location **230/86/39/04**.
