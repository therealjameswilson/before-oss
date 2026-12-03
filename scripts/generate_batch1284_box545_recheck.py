"""Document Box 545's confirmed matches without inferring employment or transfers."""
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
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, HQ, IDENTITY, OCCUPATION, Case, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1281_box542_recheck import OLD

DATE = "2026-12-02"
BOX = 545
OUT = ROOT / f"research/evidence-box545-recheck_batch-1284_{DATE}.json"
SCHOOL = "939e34d7-609e-50bb-b0b4-c967399c81a1"
SCHOOL_ROSTER = "https://www.javadc.org/MISLS%20Registry%2002-02-03.pdf#page=90"
SCHOOL_HISTORY = "https://encyclopedia.densho.org/wiki/Military_Intelligence_Service_Language_School/"
MEMORIAL = "https://www.uswarmemorials.org/html/people_details.php?PeopleID=24763"
MUMMA = "https://mail.arsof-history.org/articles/v3n2_det_404_page_1.html"
MULLING = "https://www.congress.gov/79/crecb/1946/06/27/GPO-CRECB-1946-pt6-12-1.pdf#page=109"

CASES = {
    (333,33): Case("Edward E Muhs",(1,0,0),"ambiguous",IDENTITY,
        "The 1940 Army entry agrees on the literal name and middle initial, but no matching reference or commission bridges it to the indexed lieutenant.",
        "Request signed commission and any early enlisted-to-officer chain before using the 1940 occupation.",("hq",)),
    (333,36): Case("Stanley L Mulare",(0,0,0),"unresolved",ARCHIVE,
        "The original reads Mulare and gives no grade. Exact and variant searches and the literal Army band do not identify a wartime predecessor.",
        "Verify signed spelling and first appointment in the jacket; compare variants only with independent identifiers."),
    (333,37): Case("Donald V Mulcahy",(0,0,2),"unresolved",ARCHIVE,
        "The original gives V. Both literal Army candidates have another initial. Similar names do not establish wartime identity or earlier work.",
        "Obtain the signed middle name, grade and first assignment or earlier employer."),
    (333,38): Case("Francis J Mulcahy",(4,0,7),"ambiguous",IDENTITY,
        "Four same-initial Army records do not match the eligible private reference. A name and Pvt alone do not select one.",
        "Pull at 230/86/37/02, not /03. Match the signed full name, Army or branch record and actual earliest work.",("hq",)),
    (333,42): Case("Mary J Mulford",(0,0,1),"unresolved",ARCHIVE,
        "The grade is Caf-7 and the initial J. The Army candidate disagrees on the initial; directory and civilian-status leads lack a wartime bridge.",
        "Request the signed civilian appointment and prior employer or work status."),
    (333,43): Case("James L Mulhen",(0,0,0),"unresolved",ARCHIVE,
        "The visual spelling is Mulhen, not Mulhern. The adjacent Joseph filing and wider variants provide no identity or employer for James.",
        "Read the signed name, original appointment and any predecessor work. Keep the printed surname unchanged."),
    (333,44): Case("Joseph J Mulhern",(3,0,6),"ambiguous",IDENTITY,
        "Three literal Army names agree on J; the comparison-only shortened field has no hit. Index grade and a near-name officer result are not an independent match.",
        "Confirm the full middle name and branch commission, then seek prior duties and appointments.",("hq",)),
    (333,45): Case("Jean A Mull",(0,0,1),"unresolved",ARCHIVE,
        "The source gives A and Caf-4. The single Army name candidate differs on the initial, and no independently linked civilian employer was found.",
        "Review the signed civil-service application, earliest office and previous work or school."),
    (334,2): Case("Grace M Mullen",(0,0,0),"unresolved",ARCHIVE,
        "A blank grade and absent candidate band do not identify this wartime filing among similarly named civilians.",
        "Obtain signed full or alternative name and earliest appointment, then check dated employer records."),
    (334,3): Case("Irving L Mullen",(1,0,0),"ambiguous",IDENTITY,
        "One November 1942 Army entry agrees in name and initial but not by the comparison-only officer field. A later exact-name lead does not establish a commission bridge.",
        "Find the signed officer reference, full middle name, earlier postings and previous workplace.",("hq",)),
    (334,5): Case("Floyd M Muller",(0,0,0),"unresolved",ARCHIVE,
        "The visible row gives Floyd M Muller, Lt. Neither the eligible comparison-only field nor the literal Army name band supplies an individual candidate.",
        "Confirm the signed surname spelling and branch and earliest commission or transfer before assigning a predecessor.",("hq",)),
    (334,6): Case("Robert Muller",(38,0,0),"ambiguous",IDENTITY,
        "The first-name and surname band yields 38 Army entries, and the row has no initial, grade or protected reference to distinguish any one. No public biographical match was assigned.",
        "Request a full name and two independent identifiers before using any better-known Robert Muller biography."),
    (334,7): Case("August J Mullich",(0,0,0),"unresolved",ARCHIVE,
        "The print gives Mullich and Cpl. The eligible field has no Army hit and no literal name returned; spelling variants are not corrections or independent evidence.",
        "Locate the signed surname, original protected reference and first service chronology.",("hq",)),
    (334,8): Case("Eugene G Mulling",(0,0,0),"probable",IDENTITY,
        "The 1946 Congressional Record lists Eugene G. Mulling, Junior, with an Air Corps designation. This corroborates the existing possible officer lead but does not link the private index field or establish a pre-OSS assignment.",
        "Verify suffix, original commission, wartime unit and first OSS appointment. Do not move later Air Force records into the pre-OSS timeline.",("mulling","hq")),
    (334,10): Case("James H Mullins",(13,9,114),"ambiguous",IDENTITY,
        "The index has a naval rating, PHM 1/c. Thirteen literal Army candidates agree on H, but the shortened-field comparison is negative and the Army file does not cover Navy musters.",
        "Request original naval reference and station and check earlier civilian qualifications separately; a Navy rating is not a civilian job.",("hq",)),
    (334,11): Case("Dorothy Mulloly",(0,0,0),"unresolved",ARCHIVE,
        "The printed CAF-3 entry reads Mulloly, not Mulloy. Same-name leads lack a dated predecessor and an OSS bridge.",
        "Pull at 230/86/37/02, not /03. Verify signed name and wartime appointing agency and earlier work."),
    (334,12): Case("Donna E Mulloy",(0,0,0),"unresolved",ARCHIVE,
        "The original spells Mulloy and gives E. Malloy, Molloy and nearby names are search variants, not supported corrections or employers.",
        "Obtain the signed name, grade or civilian program and an early work history."),
    (334,14): Case("Thomas P Mulvey",(2,0,15),"ambiguous",IDENTITY,
        "Two Army-name candidates agree on P. An unranked, unnumbered row and wartime namesakes do not distinguish them.",
        "Request signed full middle name, kind of personnel filing and two independent corroborating identifiers."),
    (334,16): Case("Walther Mumm",(0,0,0),"unresolved",ARCHIVE,
        "The row prints Walther Mumm with no grade. The biography of Walther von Mumm supplies business and aviation leads but lacks a Box 545 identity bridge.",
        "Request signed full name, country or branch and evidence of the actual first affiliation. Do not assign a champagne employer from surname alone."),
    (334,17): Case("Van I Mumma",(0,0,0),"high_confidence",ARCHIVE,
        "An official Army history identifies the distinctive Captain Van Mumma in OSS service in August 1945. This is evidence of OSS identity, not of an earlier employer, unit or accession date.",
        "Read original signed officer orders and the earliest appointment; identify civilian work independently of the photographed wartime assignment.",("mumma","hq")),
    (334,18): Case("Kaye M Munari",(1,0,0),"ambiguous",IDENTITY,
        "One literal Army entry agrees on the initialized name, but the printed Caf-3 does not identify the Army candidate. No earlier named job has an independent linkage.",
        "Verify the civilian appointment, full middle name and predecessor employment before attaching the Army candidate."),
}

# name, literal counts, DDMMYY, occupation code, manual page, category
CARDS = {
    (333,31): ("Elinor L Muenster",(1,0,0),"100343","031",171,"Secondary-school teacher or principal"),
    (333,32): ("Armando J Muglia",(1,0,0),"040641","050",171,"Laboratory technician or assistant"),
    (333,34): ("Wallace S Mukai",(1,0,0),"121142","050",171,"Laboratory technician or assistant"),
    (333,35): ("Gust Mukanos",(1,0,0),"240243","993",None,None),
    (333,39): ("William L Mulcahy",(1,2,19),"120744","266",172,"Police officer or detective, public service"),
    (333,40): ("Cornelius A Mulder",(1,0,0),"100243","738",174,"Railroad brakeman"),
    (333,41): ("John L Mulford",(2,0,4),"171242","070",None,None),
    (333,46): ("George E Mullaney",(1,0,0),"230942","134",171,"Shipping or receiving clerk"),
    (334,4): ("Patrick A Mullen",(2,1,11),"230242","123",171,"Messenger, errand worker or office assistant"),
    (334,9): ("Bennie Mullins",(5,0,0),"190940","736",174,"Chauffeur or bus, taxi, truck or tractor driver"),
    (334,13): ("Joseph E Mulroy",(1,0,3),"161040","134",171,"Shipping or receiving clerk"),
}
PREFIXED = (333,31)
SHORT = {(333,44),(334,3),(334,5),(334,10)}
UNMATCHED_NUMERIC = {(333,38),(334,7)}


def validate_baseline(db,archive):
    flagged={(r["source_page"],r["source_row_number"]) for r in
             audit_dispositions(db,limit=500,single_attempt=True)["people"] if r["box_number"]==BOX}
    if flagged!=CASES.keys()|CARDS.keys():
        raise ValueError("Review the original Box 545 single-log selection.")
    exact=CARDS.keys()-{PREFIXED}
    fields={(r["page"],r["row"]):r for r in compare(db,archive,333,334,True,True)["rows"]
            if (r["page"],r["row"]) in flagged}
    if fields.keys()!=exact|SHORT|UNMATCHED_NUMERIC:
        raise ValueError("The set of comparison-eligible fields changed.")
    for k,f in fields.items():
        basis="seven_digit_zero_padded_lead" if k in SHORT else "exact_eight_digit"
        found=[(h["name_alignment"],h["army_entry_date_code"],h["civilian_occupation_code"],h["private_card_context"]["layout"])
               for h in f["matches"]]
        expected=[("name_agrees",*CARDS[k][2:4],"enlistment")] if k in exact else []
        if f["comparison_basis"]!=basis or f["shared_identifier"] or found!=expected:
            raise ValueError(f"Recheck protected field at {k}.")
    db.row_factory=sqlite3.Row
    try:
        selected,eligible=_eligible_rows(db,source_page=333,row_start=31,row_end=31,include_waac_prefix=True)
    finally:
        db.row_factory=None
    matches,n,sha,_=_verified_scan(archive,selected,ARMY_BULK_SHA256)
    h,=matches
    if (eligible,n,sha,h.army_name,h.alignment,h.comparison_basis,h.shared_identifier,
        h.entry_date_code,h.occupation_code,h.card_layout)!=(
        1,ARMY_BULK_RECORDS,ARMY_BULK_SHA256,"MUENSTER ELINOR L","name_agrees",PRINTED_BASIS,False,"100343","031","enlistment"):
        raise ValueError("Recheck the letter-prefixed record.")
    names=[((p,r),l,f,m) for p,r,l,f,m in db.execute("""
        SELECT source_page,source_row_number,last_name,first_name,middle_name_or_initial
        FROM source_records WHERE box_number=?""",(BOX,)) if (p,r) in flagged]
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as stream:
        counts,n,sha=count_candidate_prefixes(names,stream)
    if (n,sha)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256):
        raise ValueError("Unverified Army name-band input.")
    for k,c in counts.items():
        expected=CASES[k].counts if k in CASES else CARDS[k][1]
        if (c["middle_agrees"]+c["middle_not_required"],c["middle_absent"],c["middle_differs"])!=expected:
            raise ValueError(f"Recheck literal name band at {k}.")
    for p,r,loc in db.execute("SELECT source_page,source_row_number,archive_location FROM source_records WHERE box_number=?",(BOX,)):
        if (p,r) in flagged and loc!=("230/86/37/02" if (p,r) in {(333,38),(334,11)} else "230/86/37/03"):
            raise ValueError(f"Recheck original archive location at {p}/{r}.")


def page_bundle(db,page,started,completed):
    p=f"b1284-p{page}-"
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,p,page,31 if page==333 else 2,BOX),locator=f"Printed p. {page}, selected Box 545 name and rank cells"),
        dict(army,key=p+"army",locator="Pinned 9,200,232-record extract; ten exact numeric matches and one printed-prefix match across both pages"),
        dict(tech,key=p+"tech",locator="Reference copy, images 44–46; civilian groups and entry-date fields"),
        source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives and Records Administration",
               None,"Institutional benchmark: COI July 1941; OSS June 13, 1942",A),
        source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
               "National Archives and Records Administration",None,"Box 100; service and surname ranges only, no individual original consulted",A),
    ]
    for img in sorted({a[4] for k,a in CARDS.items() if k[0]==page and a[4]}):
        docs.append(dict(codes,key=p+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                         locator=f"Physical PDF image {img}; civilian occupational group checked visually"))
    prior=2 if page==333 else 1
    orgs=[]
    if page==333:
        docs.extend([
            source(p+"misls",SCHOOL_ROSTER,"Military Intelligence Service Language School Registry 1941–46",
                   None,"Japanese American Veterans Association",None,
                   "Image 90, entry 3408: Wallace Sada Mukai, Camp Savage December 1942 class notation; protected reference withheld",B),
            source(p+"densho",SCHOOL_HISTORY,"Military Intelligence Service Language School",None,"Densho Encyclopedia",
                   None,"Institutional history of Camp Savage; no person-specific OSS handoff",B),
            source(p+"mukanos",MEMORIAL,"Gust Mukanos",None,"American War Memorials Overseas",None,
                   "Biography: February 1943 Army entry in Pennsylvania and later Greek Battalion OSS service; its day differs from the Army file",C),
        ])
        orgs=[existing_org(db,p+"misls-org",SCHOOL),existing_org(db,p+"army-org",ARMY_ID)]
    else:
        docs.extend([
            source(p+"mulling",MULLING,"Congressional Record, June 27, 1946",None,"U.S. Government Publishing Office",
                   "1946-06-27","Names Eugene G. Mulling, Junior, AC; postwar identification lead only",A),
            source(p+"mumma",MUMMA,"Office of Strategic Services Detachment 404",None,"U.S. Army Special Operations History",
                   None,"Caption identifies Captain Van Mumma in August 1945; does not name pre-OSS work",B),
        ])
    cases={r:(c.name,BOX,OLD,prior,c.identity,c.status,None,c.assessment,f"Box {BOX}: {c.follow}",("army",*c.refs),[])
           for (pg,r),c in CASES.items() if pg==page}
    for (pg,r),(name,_,entry,code,img,label) in CARDS.items():
        if pg!=page:
            continue
        day=historical_entry_date(entry)
        comparison="printed letter-prefixed" if (pg,r)==PREFIXED else "eight-digit"
        note=(f"The indexed name and nonshared {comparison} reference agree with the {day} Army entry. "
              "The entry names neither a civilian employer nor a school.")
        context=["army","tech","timeline"]
        roles=[]
        identity="high_confidence"
        aliases=None
        follow="Find the actual civilian employer and duties and the earliest OSS posting."
        if label:
            timing=("The dated recording precedes COI and OSS; employment dates and employer are not recorded."
                    if day<"1941-07-11" else
                    "The dated recording precedes formal OSS creation but not COI; the employer and personal sequence remain unknown."
                    if day<"1942-06-13" else
                    "The recording date does not establish the duration of work or its timing relative to this person's first OSS assignment.")
            roles.append(result(None,None,f"{label} (Army civilian category)","unknown","medium",A,
                f"Recorded {day}","documented_prewar" if day<"1942-06-13" else "temporal_relation_uncertain",
                f"{name}'s matched Army entry records the civilian category {label.lower()} on {day}.",
                timing,("army",f"code-{img}"),("tech","timeline")))
            context.append(f"code-{img}")
        else:
            note+=f" Code {code} is retained as an uninterpreted field; it does not establish an occupation or unemployment."
        if (pg,r)==(333,34):
            context.extend(("misls","densho"))
            aliases=["Wallace Sada Mukai"]
            identity="confirmed"
            note+=(" The registry supplies Wallace Sada Mukai and matches the exact protected reference. "
                   "The registry's December 1942 Camp Savage class notation does not date a personal transition to OSS.")
            roles.append(result("misls-org","Military Intelligence Service Language School","Camp Savage class member","military_assignment","high",B,
                "Class marked December 1942; exact attendance or graduation dates unknown","temporal_relation_uncertain",
                "The registry links Wallace Sada Mukai by name and protected reference to the December 1942 Camp Savage class.",
                "The registry supplies a class notation, not an exact graduation date, civilian employer or documented OSS handoff.",
                ("misls",),("densho","army"),location=("Camp Savage","Minnesota","United States")))
            follow="Obtain school orders, signed civilian laboratory employer and first OSS date; do not infer a graduation or transfer date."
        if (pg,r)==(333,35):
            context.append("mukanos")
            note+=(" The memorial's OSS career sketch agrees on the rare name and enlistment month, but it gives February 23 instead of the Army's February 24. "
                   "Use month precision for the common chronology and preserve both dates in the evidence.")
            roles.append(result("army-org","Army","Enlisted Army member","military_assignment","high",A,
                "February 1943; Army February 24 and memorial February 23","temporal_relation_uncertain",
                "Army and memorial sources both place Mukanos's enlistment in February 1943. The memorial documents his later OSS service.",
                "The exact enlistment day differs. Neither source dates the individual OSS accession or establishes his specific immediate Army unit.",
                ("army","mukanos"),("timeline",),start="1943-02"))
            follow="Obtain signed enlistment and OSS orders to resolve the day and earlier unit or civilian occupation. Do not decode the unclear civilian field."
        if (pg,r)==(333,41):
            follow="Request signed employment and first assignment; do not attach a job title to the unresolved Army code."
        if (pg,r)==PREFIXED:
            follow="Request the named school, grade or office and dates. The Army category does not distinguish teacher from principal."
        cases[r]=(name,BOX,OLD,prior,identity,OCCUPATION if label else ARCHIVE,aliases,note,
                  f"Box {BOX}: {follow}",tuple(context),roles)
    out=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer="Before OSS: Box 545 evidence recheck")
    for doc in out["sources"]:
        doc["access_date"]=DATE
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        key=page,r
        count=CASES[key].counts if key in CASES else CARDS[key][1]
        a.update(query_text=f"{cases[r][0]}: printed filing and Army fields; exact and variant service, employer or chronology checks.",
                 query_variant_type="single_log_disposition_manual_revisit",
                 research_notes=f"Literal Army name band: {sum(count)} records, not identified people.",
                 rejection_reasons=cases[r][7])
    return out


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("End precedes start.")
    validate_baseline(db,archive)
    left,right=(page_bundle(db,n,started,completed) for n in (333,334))
    left["bundle_version"]="b1284-box545-v1"
    for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
        left[key].extend(right[key])
    return left


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
