"""Review the 25 original single-log dispositions in Box 568."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, PRINTED_BASIS,
    _eligible_rows, _verified_scan, historical_entry_date,
)
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, HQ, IDENTITY, OCCUPATION, OLD, TEMPORAL, Case, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE = "2026-12-03"
OUT = ROOT / f"research/evidence-box568-recheck_batch-1304_{DATE}.json"
PAGE, BOX, P, LOCATION = 347, 568, "b1304-p347-", "230/86/37/07"
ODA, JUSTIN, INITIALS, MYRL = 18, 27, 28, 30
RAYMOND, ODDO, ODELL, WILLIAM = 13, 20, 22, 33
OBITUARY = "https://www.washingtonpost.com/archive/local/1983/08/26/je-odonnell-dies/cc0b8010-9b3f-45f0-a01c-f4b8017be14f/"
SENATE = "https://www.archives.gov/files/research/jfk/releases/2022/157-10014-10106.pdf#page=5"
COLLEGE = "https://beaconarchives.wilkes.edu/BS1.7.pdf#page=3"
COLLEGE_MARCH = "https://beaconarchives.wilkes.edu/BS1.10.pdf#page=3"
ADJUTANT = "https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=105"
WAAC_HISTORY = "https://history.army.mil/portals/143/Images/Publications/catalog/70-57.pdf#page=96"
ODA_ROSTER = "https://digicoll.lib.berkeley.edu/nanna/record/171891/files/cubanc6714_b316w2_0421_1.pdf?registerDownload=1&version=1&withMetadata=0&withWatermark=0"
ODA_OBIT = "https://www.legacy.com/us/obituaries/latimes/name/miyoji-oda-obituary?id=26253148"
ODENEAL = "https://iucat.iu.edu/iub/1914989"

CASES = {
    9: Case("Edward V Oconnor",(2,6,117),"ambiguous",IDENTITY,
        "The print reads CSP and also AS. Padding the numeric field gave no Army hit. Neither the initials nor the Army name band establishes branch, prior unit or the meaning of AS.",
        "Inspect the original grade and routing annotation, branch record and earliest OSS appointment before expanding either abbreviation."),
    10: Case("Evelyn F Oconnor",(0,0,1),"unresolved",ARCHIVE,
        "The lone Army name-band entry has a different initial. The earlier obituary lead does not independently identify this Caf-2 filing or its preceding job.",
        "Request signed full name, civilian application and earlier work."),
    12: Case("Joseph A Oconnor",(16,6,132),"ambiguous",IDENTITY,
        "Sixteen A-compatible Army names are not a second identifier for this civilian Caf-7 filing.",
        "Verify exact signed name, agency and original appointment, then compare earlier employers."),
    RAYMOND: Case("Raymond R Oconnor",(2,1,32),"probable",IDENTITY,
        "Restoring one leading zero produces one name-compatible Army card dated February 13, 1939. The as-printed field is shorter, two Army names align on R, and the checked external material does not confirm the reconstructed reference or unit. This is a lead only.",
        "Compare the signed service number and first service orders before assigning the 1939 Army entry or the civilian category."),
    14: Case("Robert C Oconnor",(5,2,114),"ambiguous",IDENTITY,
        "The seven-digit comparison produced no hit. Five C-compatible Army entries do not establish the printed lieutenant’s branch or prior appointment.",
        "Obtain the signed commission, full middle name and dated predecessor assignment."),
    15: Case("Vincent Oconnor",(15,0,0),"ambiguous",IDENTITY,
        "The filing gives no middle identifier or rank. Fifteen literal Army records and press namesakes lack the corroboration needed to select one.",
        "Use signed full name and two independent markers to identify civilian work or military service."),
    16: Case("William F Oconnor",(22,7,161),"ambiguous",IDENTITY,
        "Twenty-two F-compatible and seven incomplete literal Army records cannot identify the unnumbered filing. No preceding employer or posting is attributed.",
        "Retrieve original application or orders and corroborate the full name, branch and first posting."),
    17: Case("James G Oconor",(0,0,1),"unresolved",ARCHIVE,
        "The colonel’s printed field is outside the eligible enlisted comparison, and the single literal Army record differs in initial. The spelling Oconor is retained.",
        "Check exact signed surname, full name, commission and preceding assignment before selecting any O’Connor candidate."),
    ODA: Case("Miyoji Oda",(0,0,0),"high_confidence",ARCHIVE,
        "The prior reviewed War Relocation Authority roster and the later death notice support the distinctive identity. The roster could not be reopened in this pass. Neither record names an employer or dates the first OSS appointment; incarceration is not employment.",
        "Use the original Box 568 file to date the transition from the documented wartime WRA context and to establish any prior work.",
        ("oda-roster","oda-obit")),
    ODDO: Case("Joseph J Oddo",(2,2,6),"high_confidence",ARCHIVE,
        "The exact nonshared protected field and printed name match the November 18, 1942 Army entry. The checked occupation tables do not establish a meaning for code 993; no work, lack of work, or earlier employer is inferred.",
        "Request signed civilian work history and initial Army/OSS assignment dates.",("tech",)),
    21: Case("John A Odea",(0,0,11),"unresolved",ARCHIVE,
        "The short captain’s field is outside the eligible comparison. Eleven literal Army records have different initials, and the namesake search does not establish a branch or preceding duty.",
        "Check signed spelling, commission and dated predecessor."),
    ODELL: Case("William K Odell",(3,3,54),"high_confidence",ARCHIVE,
        "The exact matched Army entry is August 7, 1946, after OSS disbanded. It supports identity only. Neither that entry nor its civilian code dates a pre-OSS role.",
        "Obtain wartime appointment and contemporaneous work or service history; do not project the 1946 card backward.",("tech","timeline")),
    23: Case("John F Odeneal",(0,0,1),"probable",IDENTITY,
        "The earlier Gloucester student lead and library record for the later author share the uncommon name. The author record does not prove OSS service, and the one literal Army entry differs in initial.",
        "Verify the full name and date of wartime appointment before assigning student status or an occupation.",
        ("odeneal",)),
    24: Case("Mary J Odgers",(0,0,0),"unresolved",ARCHIVE,
        "The filing has no rank or protected bridge. The older cemetery or genealogy namesakes do not identify this wartime filing or an employer.",
        "Obtain signed middle name, signed appointment and prior occupation."),
    26: Case("John C Odonnell",(13,12,277),"ambiguous",IDENTITY,
        "The name and Caf-11 grade do not connect this filing to a newspaper or government-office namesake. Thirteen Army records align on C without independent corroboration.",
        "Request signed civilian employment application and prior agency or employer."),
    JUSTIN: Case("Justin E Odonnell",(1,0,1),"high_confidence",TEMPORAL,
        "The obituary gives the full initialized name, Army commissioning and subsequent OSS transfer. The declassified Senate summary independently states prior OSS service, and the Wilkes-Barre student paper is consistent with the obituary’s Bucknell history. The padded comparison does not verify the officer field.",
        "Obtain the signed commission, transfer out of Counter Intelligence Corps in Panama, first OSS orders and dates of legal study or civilian work.",
        ("obit","senate","student","student-march")),
    INITIALS: Case("M G Odonnell",(0,0,0),"unresolved",ARCHIVE,
        "Only M and G are printed, with Caf-2. The adjacent Marian G filing is Caf-9. Neither page position nor compatible initials establishes duplication.",
        "Retrieve both signed files and compare full names, grades and effective dates without merging them."),
    29: Case("Marian G Odonnell",(0,0,0),"unresolved",ARCHIVE,
        "Caf-9 and the literal Marian spelling are preserved. Marion variants and the adjacent initials-only Caf-2 record do not establish a prior workplace or shared identity.",
        "Verify signed name spelling, agency appointment and earlier work."),
    MYRL: Case("Myrl K Odonnell",(1,0,0),"confirmed",TEMPORAL,
        "The literal nonshared protected field and exact name match the Women’s Army Auxiliary Corps entry. The Adjutant’s Office award list names T/3 Myrl O’Donnell. The image’s middle character is partly underlined and reads as K; some OCR reads L. The exact matched Army card and printed index are the stronger independent check.",
        "Find the signed WAAC enrollment, conversion or reassignment orders and first OSS duty; obtain the named prior civilian office.",
        ("tech","adjutant","waac-history","code-171")),
    31: Case("Robert N Odonnell",(0,3,78),"ambiguous",IDENTITY,
        "Three literal Army records omit the initial and 78 differ. There is no agreement on N or signed appointment to resolve the unranked filing.",
        "Verify the full signed name, appointment and prior civilian or military work."),
    32: Case("William G Odonnell",(0,8,126),"ambiguous",IDENTITY,
        "The P-1 filing supplies no protected linkage. None of the literal Army records agrees on G, and the eight missing initials do not confirm civilian work.",
        "Check the signed personnel application before using any same-name employer."),
    34: Case("Dorothea E Odonnoghue",(0,0,0),"unresolved",ARCHIVE,
        "The print gives Caf-5 and Odonnoghue. The searched spelling variants do not corroborate this filing’s E, wartime appointment or previous job.",
        "Verify signed surname and middle name and inspect prior employment."),
    35: Case("Elsie E Odunne",(0,0,0),"unresolved",ARCHIVE,
        "The printed form Odunne and Caf-3 do not establish a job title or employer. No checked variant links the signed wartime appointment to earlier work.",
        "Inspect Box 568 for signed spelling, appointment and previous employment."),
}
# Name, literal band, date, code, manual image, public category, printed grade.
CARDS = {
    11: ("John A Oconnor",(21,7,423),"080343","717",174,"Pattern or model maker, except paper","Pfc"),
    WILLIAM: ("William H Odonnell",(8,8,118),"160940","727",174,"Construction or maintenance painter","T-5"),
}
COMPARISONS = {k: v[2:4] for k,v in CARDS.items()} | {RAYMOND:("130239","599"),ODDO:("181142","993"),ODELL:("070846","590")}
PADDED = {9,RAYMOND,14,JUSTIN}
RANKS = {9:"CSP",10:"Caf-2",11:"Pfc",12:"Caf-7",13:"T/Sgt",14:"Lt",17:"Col",20:"Cpl",21:"Capt",
         22:"Pvt",26:"Caf-11",27:"1st Lt",28:"Caf-2",29:"Caf-9",30:"T-3",32:"P-1",33:"T-5",34:"Caf-5",35:"Caf-3"}


def validate_baseline(db,archive):
    selected = {r["source_row_number"] for r in audit_dispositions(db,limit=500,single_attempt=True)["people"]
                if (r["source_page"],r["box_number"]) == (PAGE,BOX)}
    if selected != CASES.keys()|CARDS.keys():
        raise ValueError("Recheck the original Box 568 dispositions.")
    fields = {r["row"]:r for r in compare(db,archive,PAGE,PAGE,True,True)["rows"] if r["row"] in selected}
    if fields.keys() != PADDED|COMPARISONS.keys():
        raise ValueError("Recheck exact and padded field eligibility.")
    for r,f in fields.items():
        observed = [(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],
                     m["private_card_context"]["layout"]) for m in f["matches"]]
        expected = [("name_agrees",*COMPARISONS[r],"enlistment")] if r in COMPARISONS else []
        limit = "seven_digit_zero_padded_lead" if r in PADDED else "exact_eight_digit"
        if f["shared_identifier"] or f["comparison_basis"] != limit or observed != expected:
            raise ValueError(f"Recheck protected comparison at row {r}.")
    factory = db.row_factory
    try:
        db.row_factory = sqlite3.Row
        prefixed,_ = _eligible_rows(db,source_page=PAGE,row_start=MYRL,row_end=MYRL,include_waac_prefix=True)
    finally:
        db.row_factory = factory
    refs = [r for group in prefixed.values() for r in group]
    if len(refs)!=1 or refs[0].comparison_basis!=PRINTED_BASIS or refs[0].shared_identifier:
        raise ValueError("Recheck eligible, nonshared as-printed WAAC comparison.")
    hits,_,_,_ = _verified_scan(archive,prefixed,ARMY_BULK_SHA256)
    if [(m.army_name,m.alignment,m.entry_date_code,m.occupation_code,m.card_layout) for m in hits] != [
            ("ODONNELL MYRL K","name_agrees","310343","104","enlistment")]:
        raise ValueError("Recheck matched auxiliary name, field and date.")
    names = []
    for r,l,f,m,rank,loc,note in db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,
           rank_raw,archive_location,notes_raw FROM source_records WHERE source_page=? AND box_number=?""",(PAGE,BOX)):
        if r in selected:
            if (rank,loc,note or "") != (RANKS.get(r),LOCATION,"also AS" if r==9 else ""):
                raise ValueError(f"Recheck rank, routing note or location at row {r}.")
            names.append((r,l,f,m))
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as stream:
        bands,n,digest = count_candidate_prefixes(names,stream)
    if (n,digest) != (ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or bands.keys() != selected-{INITIALS}:
        raise ValueError("Recheck corpus and literal cohort selection.")
    for r,b in bands.items():
        band = b["middle_agrees"]+b["middle_not_required"],b["middle_absent"],b["middle_differs"]
        if band != (CARDS[r][1] if r in CARDS else CASES[r].counts):
            raise ValueError(f"Recheck literal name band at row {r}.")


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("End precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate_baseline(db,archive)
    idx,army,tech,codes = official()
    docs = [
        dict(index_doc(idx,P,PAGE,9,BOX),locator=f"Printed p. {PAGE}, selected Box {BOX} rows, {LOCATION}"),
        dict(army,key=P+"army",locator="Pinned Army extract; exact, protected short-field and WAAC comparisons and literal band"),
        dict(tech,key=P+"tech",locator="Army technical documentation; entry layout and civilian category, not a signed OSS appointment"),
        source(P+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
               "Formal OSS establishment and disbanding; dates do not establish individual service",A),
        source(P+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services","National Archives",None,
               "Box 100 locator only; not review of an original personnel jacket",A),
    ]
    for img in (171,174):
        docs.append(dict(codes,key=P+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                         locator=f"PDF image {img}; visually verified civilian category labels"))
    for k,url,title,creator,repo,date,loc,quality in (
        ("obit",OBITUARY,"J.E. O'Donnell Dies",None,"The Washington Post","1983-08-26",
         "Biographical paragraphs; Bucknell and Dickinson School of Law, Army entry, Counter-Intelligence Corps in Panama and later OSS transfer",C),
        ("senate",SENATE,"Summary of Expected Testimony of Justin O'Donnell","U.S. Senate Select Committee",
         "National Archives","1975-06-09","PDF image 5, record 157-10014-10106; identifies earlier OSS service, not the date or source of his transfer",A),
        ("student",COLLEGE,"The Bison Stampede, January 17, 1935",None,"Bucknell University Junior College (Wilkes University archive)",
         "1935-01-17","PDF image 3; Justin O'Donnell named as sophomore class president",C),
        ("student-march",COLLEGE_MARCH,"The Bison Stampede, March 21, 1935",None,"Bucknell University Junior College (Wilkes University archive)",
         "1935-03-21","PDF image 3; Justin O'Donnell named in the sophomore class",C),
        ("adjutant",ADJUTANT,"Adjutant's Office: unit commander's certificate of merit list","Office of Strategic Services",
         "National Archives",None,"Release 104-10165-10120, PDF image 105; T/3 Myrl O'Donnell, middle letter partly obscured, approval column",A),
        ("waac-history",WAAC_HISTORY,"Biennial Reports of the Chief of Staff of the United States Army","George C. Marshall",
         "U.S. Army Center of Military History",None,"PDF image 96; historical WAAC designation; not her individual file",A),
        ("oda-roster",ODA_ROSTER,"Evacuee roster, name-by-name list, part 1","War Relocation Authority","The Bancroft Library, UC Berkeley",
         "1942-1946","Prior reviewed citation, Bancroft MSS 67/14 c, roster entry 3277; item did not reopen on this pass",A),
        ("oda-obit",ODA_OBIT,"Miyoji Oda Obituary",None,"Los Angeles Times (Legacy reproduction)","2005-11-23",
         "Name corroboration only; no previously identified employer or OSS accession date",C),
        ("odeneal",ODENEAL,"Computer time sharing for managers / John F. Odeneal",None,"Indiana University Libraries",None,
         "Catalog author heading for a later book; not a wartime identity bridge",C),
    ):
        docs.append(source(P+k,url,title,creator,repo,date,loc,quality))
    orgs = [
        existing_org(db,P+"army-org",ARMY_ID),
        existing_org(db,P+"cic","2ece9212-2389-59a1-9d2a-0e28e44ac283"),
        existing_org(db,P+"waac","13cb93ac-0a5a-5267-8bc3-4a0c36294476"),
        dict(key=P+"bucknell-jr",canonical_name="Bucknell University Junior College",historical_name="Bucknell University Junior College",
             organization_type="junior college",sector="academia_and_research",city="Wilkes-Barre",state_or_region="Pennsylvania",
             country="United States",normalization_notes="The historical Wilkes-Barre junior college named in the student paper; not replaced by the modern university."),
        dict(key=P+"dickinson",canonical_name="Dickinson School of Law",historical_name="Dickinson School of Law",
             organization_type="law school",sector="academia_and_research",city="Carlisle",state_or_region="Pennsylvania",
             country="United States",normalization_notes="Historical name used in the biographical source. No exact enrollment or graduation date established."),
    ]
    cases = {r:(c.name,BOX,OLD,2,c.identity,c.status,None,c.assessment,f"Box {BOX}: {c.follow}",("army","hq",*c.refs),[])
             for r,c in CASES.items()}
    j = list(cases[JUSTIN])
    j[6] = ["Justin E. O’Donnell","Justin O’Donnell"]
    j[-1] = [
        result("bucknell-jr","Bucknell University Junior College","Student and sophomore class president","student","high",C,
               "Recorded January and March 1935","documented_prewar",
               "Two 1935 issues of the Junior College student paper name Justin O’Donnell as the sophomore class president.",
               "The obituary independently gives the Wilkes-Barre and Bucknell educational connection. Student leadership is not employment.",
               ("student","student-march"),("obit",),start="1935",location=("Wilkes-Barre","Pennsylvania","United States")),
        result("dickinson","Dickinson School of Law","Law student; graduation reported","student","medium",C,
               "Reported graduation; attendance and graduation years unverified","temporal_relation_uncertain",
               "The obituary reports graduation from the Dickinson School of Law.",
               "The obituary does not supply a completion date. No law firm, legal practice, or order relative to the first OSS appointment is established.",
               ("obit",)),
        result("army-org","Army","Entered Army as a private (reported)","military_assignment","medium",C,
               "Wartime, before commissioning and later OSS transfer","documented_prewar",
               "The obituary says O’Donnell began his wartime service as an Army private.",
               "The first posting, date and protected officer reference are not independently verified.",
               ("obit",),("senate",)),
        result("cic","Counter-Intelligence Corps","Commissioned assignment in Panama (reported)","military_assignment","medium",C,
               "Wartime Panama duty reported before OSS; exact dates unverified","probable_immediate",
               "The obituary describes a commissioned Counter-Intelligence Corps assignment in Panama followed by transfer to OSS.",
               "The dates and any intervening duty are unverified. This is the documented likely predecessor, not an explicit signed direct transfer.",
               ("obit",),("senate",),immediate=True,location=(None,None,"Panama")),
    ]
    cases[JUSTIN] = tuple(j)
    m = list(cases[MYRL])
    m[6] = ["Myrl K. O’Donnell"]
    m[-1] = [
        result("waac","Women's Army Auxiliary Corps","Auxiliary entry","government_assignment","medium",A,
               "Entry dated March 31, 1943; first OSS appointment not dated","temporal_relation_uncertain",
               "The matched Army card records auxiliary entry on March 31, 1943.",
               "The original designation is WAAC. The award list describes OSS personnel context, but does not establish the auxiliary-to-OSS transfer or exact timing.",
               ("army",),("tech","adjutant","waac-history"),start="1943-03-31"),
        result(None,None,"General clerk (Army civilian category)","unknown","medium",A,
               "Category recorded March 31, 1943","temporal_relation_uncertain",
               "The matched auxiliary card records civilian category 104, general clerks.",
               "The card names no office, employer or exact dates of civilian work. It does not prove the last civilian employer.",
               ("army","code-171"),("tech",)),
    ]
    cases[MYRL] = tuple(m)
    for r,(name,_,date_code,code,image,label,_) in CARDS.items():
        day = historical_entry_date(date_code)
        parts = [result(None,None,f"{label} (Army civilian category)","unknown","medium",A,
                   f"Category recorded {day}","documented_prewar" if r==WILLIAM else "temporal_relation_uncertain",
                   f"The exact-match Army card records civilian category {code}: {label.lower()}.",
                   "The code does not identify a named workplace, detailed job duties or exact work dates.",
                   ("army",f"code-{image}"),("tech","timeline"))]
        if r == WILLIAM:
            parts.insert(0,result("army-org","United States Army","Army enlistment","military_assignment","high",A,
                      f"Army entry recorded {day}","documented_prewar",
                      "The matched Army card records enlistment before the creation of both COI and OSS.",
                      "The record names no intervening military posting or direct OSS transfer.",
                      ("army",),("tech","timeline"),start=day))
        cases[r] = (name,BOX,OLD,2,"high_confidence",TEMPORAL if r==WILLIAM else OCCUPATION,None,
                    f"Name and exact nonshared protected field agree with the {day} Army enlistment.",
                    f"Box {BOX}: retrieve earliest dated OSS orders and named prior employer.",("army","hq","tech"),parts)
    out = assemble(db,started,completed,docs,orgs,cases,page=PAGE,prefix=P,reviewer="Before OSS: Box 568 documentary review")
    out["bundle_version"] = "b1304-box568-v1"
    for doc in out["sources"]:
        doc["access_date"] = "2026-10-03" if doc["key"]==P+"oda-roster" else DATE
    for a in out["research_attempts"]:
        r = int(a["key"].rsplit("-",1)[-1])
        n = CARDS[r][1] if r in CARDS else CASES[r].counts
        notes = ("Initial-only first name; excluded from literal Army name-band pass." if r==INITIALS else
                 f"Literal Army name band: {n[0]} compatible or initial not required, {n[1]} missing initial, {n[2]} differing initial. Records, not people.")
        a.update(query_text=f"{cases[r][0]}: original index, eligible protected Army fields, exact and variant OSS and earlier work checks, institutional or press review.",
                 query_variant_type="single_log_disposition_manual_revisit",research_notes=notes,
                 rejection_reasons=cases[r][7] if r in CASES else "The code and Army entry do not identify a named employer or direct OSS transfer.")
    for u in out["person_updates"]:
        old, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if old in {"high","critical"}:
            u["archival_review_priority"] = old
        if u["name_variants"] == ["Justin E. O’Donnell","Justin O’Donnell"]:
            u["personnel_category"] = "commissioned_army_officer"
            u["commissioned_officer"] = True
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
