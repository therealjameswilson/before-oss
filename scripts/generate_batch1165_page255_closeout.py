"""Record the remaining page 255 outcomes without promoting weak namesakes."""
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

P = "b1165-p255-close-"
OUT = ROOT / "research/evidence-page255-closeout_batch-1165_2026-11-30.json"
REVIEWER = "Before OSS source review: page 255 namesakes, prior workplaces and archival referrals"
I, R = "needs_identity_review", "requires_archival_review"
# Printed form, Army census (agreeing/total), specific discovery route and disposition.
CASES = {
    1: ("Nick Kochopolus",0,0,I,
        "Nick Kochopolus, Kuchopolus as separately printed, and Kochopoulos for discovery; community veterans' roll and Army",
        "The shared field and spelling variant in the separate Nick Kuchopolus dossier (p. 260, Box 423) are strong comparison pointers. The Army exact field returned no card. A community WWII list gives Nick Kochopolus but no earlier job or independent link to both files.",
        "Request both signed files from Boxes 414 and 423. Preserve both index rows and verify which spelling and dated job belong to each filing."),
    3: ("Dorothy G Kodadek",0,0,R,
        "Dorothy G. Kodadek and uninitialized name; federal index, historical press and named employers",
        "No literal Army name, corroborated G. or dated employment bridge in the consulted discovery material.",
        "Verify the full G. and any documented earlier surname, working locality and signed employment history."),
    4: ("Richard C Kody",0,0,R,
        "Richard C. Kody, Richard Kody, lieutenant and 1940s career searches",
        "The index’s first lieutenant grade is not supported by an independently matched commission or a dated job. No literal Army name result.",
        "Get full C., branch and signed appointment and transfer orders before looking for the civilian employer."),
    5: ("Raymond Kodys",0,0,I,
        "Raymond Kodys, possible suffixes and the exact surname; period newspaper and Army sources",
        "The Army census did not match this name. A later Connecticut newspaper entry with an initialized name cannot establish wartime identity or earlier work.",
        "Recover middle name and signed location, and find a dated employment or service entry before using later notices."),
    11: ("Vernon E Koenig",0,1,I,
        "Vernon E. Koenig and uninitialized version; Army name comparison and wartime employer",
        "The one literal Army first/last name has different middle data. Neither surname nor older rank-search results can replace the indexed E.",
        "Check the signed full name and locality, earliest wartime duty and actual civilian work."),
    12: ("Victor P Koenig",0,2,I,
        "Victor P. Koenig, exact Army field, named wartime employer or training",
        "No exact Army field hit. One literal name has a different middle initial and one omits it. Later memorial or namesake results cannot identify the index filing.",
        "Confirm protected field type and P., and compare dated Army and employment orders before accepting a match."),
    13: ("Hedwig C Koepke",0,0,R,
        "Hedwig C. Koepke, Hedwig Koepke and Köpke; period directories and agency discovery",
        "Same-name sources with other initials and family references do not document the indexed C. or her own earlier occupation. No literal Army hit.",
        "Recover the signed C., workplace and dates, and check aliases or change of surname only if independently documented."),
    15: ("R B Koeppler",0,0,R,
        "R. B. Koeppler, unpunctuated initials and Köppler; period print and agency files",
        "The original has initials rather than known expanded names. Surname matches in periodical indexes do not establish both initials, service, or work.",
        "Obtain the signed given names and original filing date, then seek a dated corroborating school, agency or employer record."),
    18: ("Charles H Koesel",1,1,I,
        "Charles H. Koesel, Charles Koesel; Army census, dated workplace and local records",
        "A single Army name agrees with H., but no independent field, locality or assignment ties it to this unnumbered index row.",
        "Read the original Army or agency appointment and dated job history; compare any locality or signed name with the census lead."),
    19: ("Amanda Koester",0,1,I,
        "Amanda Koester, Amanda Köster; dated filing, archives and occupational names",
        "One literal Army name exists without index middle data, but the printed alphanumeric field is outside the numeric comparison. Neither the candidate nor later notices verify an employer.",
        "Identify the meaning of the printed field, signed name and independent locality. Check a civilian dossier or original personnel appointment."),
    24: ("Elena A Kohler",0,0,R,
        "Elena A. Kohler, Elena Kohler and Köhler search variants; institutional records and work",
        "No literal Army hit and no dated employment source identified the initialized name. Surname leads alone do not fix nationality or employment.",
        "Request signed full A., locality, wartime role and dated civilian work or education."),
    26: ("Hilda Kohn",0,0,R,
        "Hilda Kohn and Kohnová as a search variant only; archival finding aids and period work records",
        "The name appears in unrelated archival settings. No independent link establishes which person had the unnumbered OSS filing or her earlier work.",
        "Find signed full name, earlier jurisdiction, dated office or military assignment and own work history. Do not borrow the biography of another Kohn."),
    29: ("Michiyoshi Kohno",0,0,R,
        "Michiyoshi Kohno, Kono or Kōno as variants; period Japanese American print discovery",
        "A period newspaper discovery lead could not be verified as this person’s role. A modern same-name occupation and a bare obituary name are insufficient.",
        "Verify signed name in original script if present, earlier locality and possible employer; compare the 1943 press lead after confirming identity."),
    33: ("Shigeru Koizumi",0,0,R,
        "Shigeru Koizumi and variant Romanizations; dated press and American/Japanese archival discovery",
        "Neither general wartime references nor same-name contemporary results substantiate this person’s earlier affiliation or establish the correct name characters.",
        "Read the folder for signed Japanese characters and wartime job dates, nationality only if documented, and a separately dated earlier role."),
    34: ("Peter Kokanovich",0,1,I,
        "Peter Kokanovich, Peter Kokanovic and Kokanović search variants; wartime Army and earlier work",
        "The literal Army name census has one result but supplies no corroborated field or locality for the unnumbered filing. No earlier employer is assigned.",
        "Compare the signed name, field and posting with the Army candidate and trace dated work if independently identified."),
    37: ("James G Kokinis",0,0,I,
        "James G. Kokinis, variant name, Army field matrix, divisional roster and obituary",
        "No exact Army field hit or literal bulk name. A divisional roster and obituary both identify an Army veteran with this full name but do not link him to the printed field or date this duty before OSS.",
        "Compare divisional roster with the signed file and original protected field; establish the chronological unit sequence and obtain the civilian work statement."),
    41: ("Ruth E Kolb",0,0,R,
        "Ruth E. Kolb and Ruth Kolb; period directories, archival names and prewar employment",
        "No literal Army match. Initial-free period items and later material are not enough to verify the indexed E. or assign civilian work.",
        "Get full E., original locality, date of initial wartime service and the earlier civilian appointment or employer."),
}
EXTRAS = {1:("marktown","cross-index"),37:("kokinis-roster","kokinis-obit")}


def build(db, comparison, census, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pin = ARMY_BULK_SHA256, ARMY_BULK_RECORDS
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    )!=(*pin,255):
        raise ValueError("Use the pinned page 255 comparison.")
    field_rows = {v["row"]:v for v in comparison["rows"] if v["page"]==255}
    for r in (1,12,37):
        row = field_rows[r]
        if row["comparison_basis"]!="exact_eight_digit" or row["matches"] or row["shared_identifier"]!=(r==1):
            raise ValueError(f"Recheck the negative comparison at {r}.")
    linked = db.execute("""
        SELECT s.source_page,s.source_row_number,p.display_name,s.box_number,p.possible_duplicate_group
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        WHERE s.serial_number_normalized=(SELECT serial_number_normalized FROM source_records
             WHERE source_page=255 AND source_row_number=1) ORDER BY 1,2
    """).fetchall()
    group = "p255-p260-nick-kochopolus-kuchopolus-b618"
    if linked!=[(255,1,"Nick Kochopolus",414,group),(260,23,"Nick Kuchopolus",423,group)]:
        raise ValueError("Recheck the paired index spelling before saving the outcome.")
    rows = db.execute("""
        SELECT s.source_row_number,p.person_id,p.display_name,s.box_number,p.research_attempt_number
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=255 AND p.research_status='not_started' ORDER BY 1
    """).fetchall()
    if {r[0] for r in rows}!=CASES.keys():
        raise ValueError("Recheck the remaining page 255 cohort.")
    idx,army,*_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=255",
             archival_identifier="RG 226, Entry A1-224, Boxes 414–416",locator="The original printed index p. 255"),
        dict(idx,key=P+"cross-index",stable_url=idx["stable_url"]+"#page=260",
             archival_identifier="RG 226, Entry A1-224, Box 423",locator="Original p. 260, row 23; separate printed spelling"),
        dict(army,key=P+"army",locator="Pinned literal name census and bounded field comparisons, not a named workplace"),
        source(P+"marktown","https://marktown.org/pdf/marktown-may04.pdf#page=5",
               "Mark Community Veterans of WWII",None,"Marktown Preservation Society community newsletter","2004-05",
               "PDF image 5, community WWII names including Nick Kochopolus",C),
        source(P+"kokinis-roster","https://www.63rdinfdiv.com/files/254th_Infantry_Regiment_Roster2.pdf#page=51",
               "254th Infantry Regiment Roster",None,"63rd Infantry Division veterans’ archive",None,
               "PDF image 51; James G. Kokinis, grade and same-name Army lead only",B),
        source(P+"kokinis-obit","https://www.legacy.com/us/obituaries/chicagotribune/name/james-kokinis-obituary?id=2776515",
               "James Kokinis Obituary",None,"Chicago Tribune","2008-09-28",
               "Opening line, full name and wartime Army service, no OSS link",C),
    ]
    updates,attempts = [],[]
    for r,pid,name,box,prior in rows:
        expected,agree,total,status,query,why,follow = CASES[r]
        counts = census["counts_by_printed_row"][str(r)]
        if (name,counts.get("middle_agrees",0),sum(counts.values()),prior,box)!=(
            expected,agree,total,0,414 if r<=13 else 415
        ):
            raise ValueError(f"Recheck the original row and private name comparison at {r}.")
        extras = [d["stable_url"] for d in docs if d["key"] in {P+k for k in EXTRAS.get(r,())}]
        note = why+(" Reviewed: "+"; ".join(extras)+"." if extras else "")
        action = (follow if r==1 else f"Box {box}: {follow}")
        updates.append(dict(person_id=pid,identity_status="ambiguous" if status==I else "unresolved",
            identity_evidence=note,research_status=status,manual_review_required=True,
            archival_review_priority="high" if status==I else "medium",next_action=action))
        attempts.append(dict(key=P+f"attempt-{r}",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=1,started_at=started,completed_at=completed,
            query_text=f"Printed p. 255/{r}, Box {box}; original index, pinned Army census; discovery: {query}.",
            query_variant_type="archival_research_and_disambiguation",outcome="source_reviewed",
            sources_reviewed=2+len(extras),research_notes=note,rejection_reasons=why,next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(d,access_date=DATE) for d in docs],
                person_updates=updates,research_attempts=attempts)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for k in ("database","comparison","name-census"):
        parser.add_argument("--"+k,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
