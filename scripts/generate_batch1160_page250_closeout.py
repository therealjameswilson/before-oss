"""Record individual first reviews and archival actions for the remaining page 250 entries."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1160-p250-close-"
OUT = ROOT / "research/evidence-page250-closeout_batch-1160_2026-11-30.json"
AMHERST = "https://www.amherst.edu/library/archives/exhibitions/presidents"
HELLMAN = "https://www.newyorker.com/magazine/1951/04/28/doctor-is-there-one-in-the-house-or-how-to-get-a-ph-d"
IRR = "https://www.archives.gov/iwg/declassified-records/IRR%20Personal%20Name%20List_1.html"
PROBATE = "https://akgenweb.whalen-family.org/pdfs/aids/probatek.pdf#page=7"
DASH = "https://www.cagenweb.org/mendocino/mci/bdm%20volume%204%20-%201930-1939.pdf#page=140"
I, R = "needs_identity_review", "requires_archival_review"

# Printed spelling, count agreeing on supplied initial, bare-name count,
# disposition, applied search family, why no attribution, original-file target.
CASES = {
    1: ("Donald S King",3,169,I,"Donald S. King; Army, wartime archive and occupation",
        "Three Army entries agree on S.; general census discovery turns up other Donald Kings with no index or assignment bridge.",
        "Recover full S., prior locality and named employer or branch."),
    2: ("Donald M King",8,169,I,"Donald M. King; exact field, wartime archives and 1940 occupation",
        "The printed field returns no exact hit; eight name entries agree on M. Neither Donald S. nor an uninitialized census entry can substitute.",
        "Check the original field label, full M., locality and prior employment statement."),
    3: ("Dorothy W King",1,8,I,"Dorothy W. King; historical occupational and archive discovery",
        "One Army name agrees on W.; none carries an independent index marker. Dorothy King namesake profiles without W. and context do not select it.",
        "Get the signed full W., contemporary other names if present, and earliest job."),
    4: ("Douglas J King",2,25,I,"Douglas J. King; Captain, wartime rolls and civilian work",
        "A bounded seven-character diagnostic returned no Army field hit. Two entries agree on J. but are not verified as this captain.",
        "Check commission branch, the original field type, full J. and prior unit."),
    5: ("Emma King",0,0,I,"Emma King; wartime index and archive, contemporary census and press discovery",
        "Multiple census and press namesakes lack an independent locality, middle name or dated US government posting.",
        "Find the original signed name, work locality and employer or unit."),
    6: ("Evelyn King",0,4,I,"Evelyn King; wartime government, archived press and census leads",
        "Four bare-name Army entries and multiple press namesakes do not identify the uninitialized filing. Later biographies do not bridge this record.",
        "Check signed full name, contemporaneous name variants, office and previous workplace."),
    7: ("Francis T King",1,93,I,"Francis T. King and Francis King; wartime archives and work discovery",
        "Only one Army entry agrees on T., but the index does not supply an independent marker. Other dated Francis Kings are not corroborative.",
        "Find full T., original locality and first wartime work or duty."),
    8: ("Frank C King",10,165,I,"Frank C. King; Corporal, dated Army and employment discovery",
        "The bounded seven-character check returned no field hit. Ten Army results agree on C.; a generic grade does not select one.",
        "Verify the original service field, full C. and prior unit or work."),
    9: ("Gertrude L King",0,0,R,"Gertrude L. King; archive and historical employment discovery",
        "No literal Army given/surname result. Regional obituary discovery includes a differently named Gertrude; no dated employer is tied to this filing.",
        "Check full L., a signed civilian work statement and locality."),
    10: ("Howard C King",6,122,I,"Howard C. King; wartime archive, period directories and occupational discovery",
        "Six Army candidates agree on C.; namesake directories and obituaries do not provide a common independent marker.",
        "Find full C., office or service branch and prior employment locality."),
    11: ("Imo J King",0,0,R,"Imo J. King, Imo King; wartime employment, CIA/LOC discovery and period press",
        "No literal Army given/surname entry. Search results with ‘Imo’ as a place or OCR fragment do not document a person or employer.",
        "Preserve Imo as printed; inspect the original signature, expanded J., and hiring office."),
    12: ("James W King",76,885,I,"James W. King; wartime archive, military chronology and civilian occupation",
        "Seventy-six Army name entries agree on W.; census and directory identities cannot be tied to the unnumbered filing.",
        "Find the complete W., location and earliest documented service or employer."),
    14: ("James E King",115,885,I,"James E. King; wartime Archive/LOC context and dated work",
        "The six-character field was not treated as an eight-digit or padded Army match. 115 Army entries agree on E.; a name-only record is not sufficient.",
        "Identify the printed field type, full E. and prior occupation or department."),
    15: ("James F King",31,885,I,"James F. King; wartime Army, Navy, archives and civilian employment",
        "No hit from a bounded seven-character diagnostic, and 31 Army name entries agree on F. No occupation is attributable.",
        "Obtain the signed full F., branch and first dated work or military record."),
    16: ("John King",0,852,I,"John King; exact name, official OSS archive and contemporary work",
        "The bare name returns 852 Army records. Initials or longer surnames in archival discovery cannot substitute for a second identifier.",
        "Find the complete signature, locality and first role; keep separate from John E. and John J."),
    19: ("L K King",1,14,I,"L. K. King and L K King; wartime archive, initials and occupation",
        "One of 14 literal first-field/surname Army candidates agrees on K. Neither initial should be expanded by guesswork.",
        "Get the full signed given and middle names or original alias and prior assignment."),
    20: ("Lawrence G King",1,82,I,"Lawrence G. King; Army, historical locality and dated work",
        "Only one Army result agrees on G., but there is no field or worksite tying that candidate to this filing. Do not transfer Lawrence C.'s occupation.",
        "Obtain the expanded G., branch or agency, and civilian work entry."),
    23: ("Muriel A King",0,0,R,"Muriel A. King; historical work records and wartime archive discovery",
        "No literal Army result. Uncorroborated title, middle initial and same-name record hits do not identify a dated workplace.",
        "Find the full A., earlier locality and signed work or hiring-office evidence."),
    24: ("Norman C King",5,56,I,"Norman C. King; WWII archives and period occupation",
        "Five Army entries agree on C.; a longer-name genealogy lead has no independent marker linking it to the indexed person.",
        "Find the signed C., relevant suffix where documented, prior employer or service locality."),
    25: ("Samuel C King",4,72,I,"Samuel C. King; lieutenant colonel, wartime archive and civilian occupation",
        "Four of 72 Army name entries match C. The six-character index field is not an Army enlistment linkage; available namesakes do not establish prior unit or branch.",
        "Check the branch and commission, original field type, full C., and pre-OSS assignment."),
    27: ("Stanley King",0,41,I,"Stanley King; Amherst archive, wartime OSS memoir and Army comparison",
        "Amherst documents its president's career; Hellman places him at a wartime social event but does not call him an OSS colleague or employee. No padded field hit; 41 bare-name Army records do not identify this filing.",
        "Read the Box 406 field label and signed identity, then test whether the Amherst president actually has a corroborated service link."),
    28: ("Stephen B King",1,20,I,"Stephen B. King; exact field, official wartime rosters and period employment",
        "No exact field hit; one of 20 Army name records agrees on B. Neither fact verifies the indexed Stephen's prior role.",
        "Check the original field, signed B., branch or employer and location."),
    30: ("William J King",61,854,I,"William J. King; wartime archive, Army and dated civilian jobs",
        "Sixty-one Army name entries agree on J. Census, casualty and burial leads cannot select a particular person without location or service evidence.",
        "Read the complete J., prior role and place or branch from the original file."),
    34: ("Robert T Kingsbury",1,19,I,"Robert T. Kingsbury; wartime army, archival discovery and civil occupations",
        "The single initialized T. Army candidate has no confirming index field. Other middle initials in period namesake records were not substituted.",
        "Check full T., branch or agency and occupational locality."),
    38: ("Vera C Kinnett",0,0,R,"Vera C. Kinnett; contemporary school, press and work archive discovery",
        "No Army given/surname match. Neither contemporary surname variants nor later same-name records verify the indexed C. or an earlier job.",
        "Find signed spelling and full C., location, first hiring office and previous work."),
    39: ("James C Kinney",3,66,I,"James C. Kinney; exact field, military archive and earlier workforce",
        "No exact field hit. Three Army candidates agree on C.; none is identifiable independently from the printed row.",
        "Inspect original field and complete C., then compare named employer, branch and locality."),
    40: ("Mary Z Kinney",0,5,I,"Mary Z. Kinney; wartime archival and period employment search",
        "Five Army given/surname entries disagree with Z. Similar spellings and other Kinney records cannot replace the exact filing.",
        "Confirm signature and full Z.; request earlier workplace and date of first wartime job."),
    41: ("Carl E Kinnunen",0,2,I,"Carl E. Kinnunen and Carl Edward Kinnunen; field, wartime service and work",
        "No exact field hit and two Army names have other initials. A transcription of a same-initial death notice ends in 1932, before the OSS era, and does not substantiate an indexed wartime career.",
        "Check original field, expanded E., spelling and regional work evidence before attributing any namesake."),
    42: ("Toshio Kinoshita",0,0,I,"Toshio Kinoshita and Kinoshita Toshio; NARA IRR, Densho and earlier work",
        "An exact-name IRR list entry lacks a link to the unnumbered OSS filing and does not establish the person's role. Other records under Tom or different forenames are not aliases without evidence.",
        "Compare the original signed name, script and dated assignment with the IRR file locator; establish identity before assigning a workplace or nationality."),
    43: ("Dale P Kinsell",1,1,I,"Dale P. Kinsell and Dale Kinsell; Alaska probate, wartime archives and earlier employment",
        "No bounded padded field hit. A sole initialized Army name and an Alaska probate-index entry from 1955 are leads, but neither verifies linkage or a wartime occupation.",
        "Verify the original field type, full P. and prior workplace; compare Valdez case 435 only if independent details agree."),
    44: ("Perl L Kinsman",1,1,I,"Perl L. Kinsman, Perl Kinsman; Pearl as discovery-only, official archives and period work",
        "One Army name agrees on L., without an independent field. Hawaii research mentions different given names; it does not show an earlier military or civilian role for this filing.",
        "Verify the literal Perl spelling, full L., original locality and signed work or service statement."),
    45: ("William Kip",0,2,I,"William Kip; wartime archive, dated work and spelling alternatives",
        "Two Army bare-name results and additional period references do not identify the unnumbered filing. Kip and Kipp are not assumed identical.",
        "Check the original spelling, signature and employer or first wartime affiliation."),
    46: ("Cheryl L Kirby",0,0,R,"Cheryl L. Kirby and Cheryl Kirby; WWII archival discovery and historical work records",
        "No literal Army name entry. The school and later civic records found do not corroborate L. in the relevant period.",
        "Request original full L., active dates and prior workplace without inferring an identity from later namesakes."),
}
NO_FIELD_HIT = {
    2:"exact_eight_digit", 4:"seven_digit_zero_padded_lead", 8:"seven_digit_zero_padded_lead",
    15:"seven_digit_zero_padded_lead", 27:"seven_digit_zero_padded_lead", 28:"exact_eight_digit",
    39:"exact_eight_digit", 41:"exact_eight_digit", 43:"seven_digit_zero_padded_lead",
}
INSPECTED = {27: (AMHERST, HELLMAN), 41: (DASH,), 42: (IRR,), 43: (PROBATE,)}


def build(db, census, comparison, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("The review cannot finish before it begins.")
    pinned = (ARMY_BULK_SHA256, ARMY_BULK_RECORDS)
    if (census["payload_sha256"], census["army_records_audited"], census["source_page"]) != (*pinned,250) or (
        comparison["payload_sha256"], comparison["source_records_scanned"]
    ) != pinned:
        raise ValueError("Use pinned page 250 source comparisons.")
    rows = db.execute("""
        SELECT r.source_row_number,p.person_id,p.display_name,r.box_number
        FROM source_records r JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        WHERE r.source_page=250 AND p.research_status='not_started'
        ORDER BY r.source_row_number
    """).fetchall()
    if {r[0] for r in rows} != CASES.keys():
        raise ValueError("The unreviewed page 250 cohort changed.")
    items = {item["row"]: item for item in comparison["rows"] if item["page"] == 250}
    for row, basis in NO_FIELD_HIT.items():
        if items[row]["comparison_basis"] != basis or items[row]["matches"]:
            raise ValueError(f"Recheck negative field comparison at row {row}.")
    index, army, *_ = official()
    docs = [
        dict(index, key=P+"index", stable_url=index["stable_url"]+"#page=250",
             archival_identifier="RG 226, Entry A1-224, Boxes 405–407", locator="Printed p. 250; original index fields"),
        dict(army, key=P+"army", locator="Pinned Army name census; exact and bounded field-negative comparisons"),
        source(P+"amherst", AMHERST, "Presidential Gallery", "Amherst College Archives and Special Collections",
               "Amherst College", None, "Stanley King section; presidency documented, identity link not established", B),
        source(P+"hellman", HELLMAN, "Or, How to Get a Ph.D.", "Geoffrey T. Hellman",
               "The New Yorker", "1951-04-21", "Opening paragraph describes a reception for King's college, not his OSS employment", C),
        source(P+"irr", IRR, "IRR Personal Name List", "National Archives and Records Administration",
               "National Archives and Records Administration", None, "Toshio Kinoshita entry; potential cross-reference only, no identity or employment attribution",
               "A_direct_official"),
    ]
    attempts, updates = [], []
    for row, pid, name, box in rows:
        expected, agrees, total, status, query, note, action = CASES[row]
        counts = census["counts_by_printed_row"][str(row)]
        if (name, box, counts.get("middle_agrees",0), sum(counts.values())) != (
            expected, 405 if row<=9 else 406 if row<=29 else 407, agrees, total
        ):
            raise ValueError(f"Printed or Army census evidence changed at row {row}.")
        inspected = INSPECTED.get(row, ())
        next_step = f"Box {box}: {action}"
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=1,started_at=started,completed_at=completed,
            query_text=f"Printed p. 250/{row}, Box {box}; pinned Army comparison; {query}.",
            query_variant_type="historical_work_and_disambiguation_first_review",outcome="source_reviewed",
            sources_reviewed=2+len(inspected),research_notes=note+(" Reviewed: "+"; ".join(inspected)+"." if inspected else ""),
            rejection_reasons=note,next_action=next_step,research_agent_version=P+"v1"))
        updates.append(dict(person_id=pid,identity_status="ambiguous" if status==I else "unresolved",
            identity_evidence=note,research_status=status,manual_review_required=True,
            archival_review_priority="high" if status==I else "medium",next_action=next_step))
    return dict(bundle_version=P+"v1",reviewer="Before OSS evidence review: page 250 remaining identities",
                sources=[dict(doc,access_date=DATE) for doc in docs],person_updates=updates,research_attempts=attempts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("database","name-census","comparison"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,json.loads(args.name_census.read_text()),json.loads(args.comparison.read_text()),
                       args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
