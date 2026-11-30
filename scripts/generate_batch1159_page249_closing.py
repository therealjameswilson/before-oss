"""Preserve the last 21 first-pass outcomes on printed page 249."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P="b1159-p249-closing-"
OUT=ROOT/"research/evidence-page249-closing_batch-1159_2026-11-30.json"
DPAA="https://www.dpaa.mil/Portals/85/WWIIAccounting/wwii_una_CIVILIAN_20200403.pdf#page=21"
YALE="https://as13dev-new.library.yale.edu/5402.pdf#page=19"
DARTMOUTH="https://archive.dartmouthalumnimagazine.com/article/1945/12/1/thayer-dean-elected"
NANCY="https://pawwii.wordpress.com/2011/09/26/nancy-kincaid-breslin-37/"
I,R="needs_identity_review","requires_archival_review"

# Number-free evidence, query families actually checked, and next document targets.
CASES={
  4:("Lorene Kile",0,0,R,"Lorene Kile / Lorene Kyle as a search-only variant; wartime archive and historical work records",
     "No literal Army given/surname result. Related spellings and surname-only directory or press hits do not independently identify a dated job.",
     "Request the signed spelling, locality and employer or hiring office in Box 403."),
 10:("Harold J Killen Jr.",0,0,R,"Harold J. Killen Jr. / Harold Killen; Army wartime rosters and period work",
     "No Army given/surname result and no corroborated source preserving the Junior suffix. Public surname and casualty rosters do not identify the indexed person’s prior employer.",
     "Check the signed suffix, middle name and earlier work or duty statement in Box 404."),
 11:("Iona E Killian",0,0,R,"Iona E. Killian / Iona Killian; historical school, official archives and press work discovery",
     "No literal Army result. School census and newspaper surname leads do not give a corroborating full E., employer or period.",
     "Use the original full E., employer or location and the first hiring office in Box 404."),
 12:("Lucie C Killin",0,0,R,"Lucie C. Killin / Lucy Killin as a search-only variant; wartime directory and occupational records",
     "No literal Army name result. Similar given names and spellings do not establish that this filing corresponds to a dated workplace.",
     "Compare the signed C. and spelling in Box 404 before selecting an employer or variant."),
 13:("Edith T Killoran",0,0,R,"Edith T. Killoran / Edith Killoran; period newspaper, work and archive discovery",
     "No literal Army given/surname hit. Broad occupational and institutional records did not match the initialized name and an independent time or place.",
     "Check Box 404 for her full T., locality and prior employer statement."),
 14:("Maribel M Kilmartin",0,0,I,"Maribel M. Kilmartin / Maribel Martin Kilmartin; Yale China American Schools, museum and historical work",
     "A Yale folder identifies a Maribel Martin Kilmartin in alumni correspondence. Neither it nor later museum and university leads establishes a bridge to the M. index filing or a date-bounded pre-OSS job.",
     "Obtain signed full M., work history or original hiring office in Box 404; compare Yale Box 19, Folder 19 before assigning the education or career."),
 17:("Chin H Kim",0,0,I,"Chin H. Kim, Kim Chin H. as a search variant; wartime archives and occupational discovery",
     "No literal given/surname Army result. Alternate transliterations and similarly named historical people do not supply a matching name, prior unit or dated job.",
     "Verify the source filing name in relevant scripts, wartime unit and signed former workplace in Box 404."),
 20:("James D Kim",0,7,I,"James D. Kim / James Kim; period Army, archives and employment",
     "Six Army records with this given name and surname bear another initial, one has none, and none agrees explicitly with D. The generic WWII hits do not establish a match.",
     "Check the full D. and an independent earlier unit or locality in Box 404 before attributing an employer."),
 21:("Kwang Kim",0,0,I,"Kwang Kim and Kim Kwang discovery variants; wartime historical and earlier employment",
     "No literal Army given/surname result and no corroborated full-name variant. A broader name search is insufficient to assign an occupation or nationality.",
     "Transcribe the full signed name and first assignment or employing organization in Box 404."),
 25:("Dean C Kimball",0,0,R,"Dean C. Kimball / Dean Kimball; press and military history, distinguishing a title from a forename",
     "No exact Army name result. Search results using ‘Dean’ as an academic title do not identify a man indexed with Dean as a given name.",
     "Check the signed full C. and earliest occupation or employer in Box 404; do not merge other Kimball entries."),
 27:("Helen F Kimball",0,1,I,"Helen F. Kimball / Helen Kimball; contemporary newspapers and institutional job discovery",
     "The lone Army name bears a different middle initial. Period namesakes and broad press leads do not independently identify Helen F.",
     "Compare the original full F., locality and work statement in Box 404."),
 28:("Mildred A Kimball",0,1,I,"Mildred A. Kimball / Mildred Kimball; prewar professional directories and wartime archives",
     "A same given/surname Army name has a different initial. The trade-publication and education leads did not give an attributable dated job with matching identity evidence.",
     "Find the complete A., earlier job and office or locality in Box 404."),
 29:("Nelson W Kimball",0,1,I,"Nelson W. Kimball / Nelson Kimball; wartime roster, period work and archive discovery",
     "The one exact given/surname Army result uses another initial. Name-similar records do not identify the person or worksite.",
     "Compare the signed full W., service branch and work or duty from Box 404."),
 30:("Richard S Kimball",2,34,I,"Richard S. Kimball / Richard Kimball; wartime Army, historical work and official archival discovery",
     "Two Army candidates agree with S. and 32 carry a different initial. No independent index field, unit or corroborated prior work selects a match.",
     "Check the expanded S., original locality and a dated unit or prior employer in Box 404."),
 31:("William A Kimbel",0,6,I,"William A. Kimbel / William Kimbel; Kimbell and Kimball as search-only alternatives; wartime and employment records",
     "All six literal Army given/surname entries disagree with A. The Dartmouth item identifying William P. Kimball is neither the printed surname nor initial.",
     "Find the signed full A., spelling and work or branch in Box 404 before attaching any engineering or Army career."),
 32:("Leroy D Kimbrough",0,1,I,"Leroy D. Kimbrough / Leroy Kimbrough; wartime Army and period occupation records",
     "One literal Army given/surname result disagrees with D. Historical surname records do not provide a corroborated earlier role.",
     "Check the full D., signed prior work and dated assignment in Box 404."),
 35:("Arlow A Kin-Cade",0,0,R,"Arlow A. Kin-Cade / Arlow Kincade as a search-only spelling; technical sergeant and wartime work",
     "The rendered page preserves Kin-Cade with its hyphen. There is no literal Army result or documented corroboration for an alternate surname or named job.",
     "Use the Box 405 signature, full A., branch and earlier work statement before normalizing or attributing a name variant."),
 36:("Kenneth R Kincaid",1,12,I,"Kenneth R. Kincaid / Kenneth Kincaid; wartime archive, paratroop roster and civilian work discovery",
     "Only one of 12 Army name results agrees on R., but the unnumbered index cannot tie it to the candidate independently. Unit and employment discovery do not confirm the bridge.",
     "Find the complete R., branch and dated prior unit or employer in Box 405."),
 37:("Nancy Kincaid",0,0,I,"Nancy Kincaid / Nancy Kincaid Breslin; wartime local, archive and school alumni work",
     "A school wartime remembrance under an expanded name is a discovery pointer; the item was not accessible in this review. No Army result and no independent link to the unnumbered filing.",
     "Confirm indexed spelling, locality, wartime hire and any verified married-name sequence in Box 405 before using the alumni source."),
 39:("Norbert Kindangen",0,0,R,"Norbert Kindangen / Kindangen, Norbert; official casualty roster, occupational and wartime locality discovery",
     "The Defense POW/MIA Accounting Agency’s civilian roster gives the distinctive exact name and Office of Strategic Services. It corroborates wartime identity, not previous military status, hiring date or employment.",
     "Request the earlier employer, assignment and local affiliation in Box 405; keep the official wartime roster separate from pre-OSS evidence."),
 45:("Bayard L King",0,1,I,"Bayard L. King / Bayard King; wartime military, newspapers, and occupational archives",
     "The one Army given/surname hit uses a different middle initial. Name fragments and later period occupation leads do not substantiate either identity or dated work.",
     "Check the full signed L., prior workplace and first unit or department in Box 405."),
}
INSPECTED={14:(YALE,),31:(DARTMOUTH,),39:(DPAA,)}


def build(db,census,started,completed):
    if (census["payload_sha256"],census["army_records_audited"],census["source_page"])!=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS,249):
        raise ValueError("Use the pinned page 249 name census.")
    indexed=db.execute("""
        SELECT r.source_row_number,p.person_id,p.display_name,r.box_number,
               length(coalesce(r.serial_number_normalized,'')),coalesce(r.rank_raw,'')
        FROM source_records r JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE r.source_page=249 AND p.research_status='not_started'
        ORDER BY r.source_row_number
    """).fetchall()
    if {r[0] for r in indexed}!=set(CASES):
        raise ValueError("The outstanding page 249 cohort changed.")
    index,army,*_=official()
    docs=[
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=249",locator="Printed p. 249, Boxes 403–405"),
        dict(army,key=P+"army",locator="Pinned given-name/surname comparison; protected fields not reproduced"),
        source(P+"yale",YALE,"Guide to the China American Schools Collection",None,"Yale University Library",None,
               "PDF image 19, Box 19, Folder 19; no identity or affiliation credited",B),
        source(P+"dartmouth",DARTMOUTH,"Thayer Dean Elected",None,"Dartmouth Alumni Magazine","1945-12",
               "William P. Kimball, excluded distinct name",C),
        source(P+"dpaa",DPAA,"World War II civilian accountability roster","Defense POW/MIA Accounting Agency","Department of Defense","2020-04-03",
               "PDF image 21, Norbert Kindangen; wartime OSS identity only",A),
    ]
    attempts,updates=[],[]
    for number,pid,name,box,length,grade in indexed:
        expected,init,total,status,query,note,action=CASES[number]
        counts=census["counts_by_printed_row"][str(number)]
        if (name,box,length,grade,counts.get("middle_agrees",0),sum(counts.values()))!=(
            expected,403 if number==4 else 404 if number<=34 else 405,0,"T/Sgt" if number==35 else "",init,total):
            raise ValueError(f"Original spelling, rank, box or count changed on row {number}.")
        confidence="high_confidence" if number==39 else "ambiguous" if status==I else "unresolved"
        pointer=" Discovery pointer only, not inspected: "+NANCY+"." if number==37 else ""
        sources=INSPECTED.get(number,())
        seen=" Inspected context: "+"; ".join(sources)+"." if sources else ""
        updates.append(dict(person_id=pid,identity_status=confidence,identity_evidence=note,research_status=status,
            manual_review_required=True,archival_review_priority="high" if status==I or number in (35,39) else "medium",next_action=action))
        attempts.append(dict(key=P+f"attempt-{number}",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=1,started_at=started,completed_at=completed,query_text=f"Printed p. 249/{number}, Box {box}: {query}; pinned Army name census.",
            query_variant_type="first_wartime_archive_and_employment_review",outcome="source_reviewed",
            sources_reviewed=2+len(sources),research_notes=note+seen+pointer,rejection_reasons=note,
            next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer="Before OSS evidence review: page 249 closeout",
                sources=[dict(d,access_date=DATE) for d in docs],person_updates=updates,research_attempts=attempts)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","name-census"):
        parser.add_argument("--"+flag,required=True,type=Path)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,json.loads(args.name_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
