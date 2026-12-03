"""Record Box 599 documentary and Army-card findings without collapsing namesakes."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import historical_entry_date
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX, LOC = "2026-12-03", 599, "230/86/38/04"
OUT = ROOT / f"research/evidence-box599-closeout_batch-1335_{DATE}.json"
U, H, PR, CF, AM = "unresolved", "high_confidence", "probable", "conflicting", "ambiguous"
ID = "needs_identity_review"
FRED, SPLIT, JSPA, CHESTER, CHESTER2, JSOA = 36516, 36518, 36533, 36539, 36540, 36545
KENNETH, MARVIN, NORMAN = 36603, 36604, 36606

# Assessments are bounded to the accessible documents and don't imply that a jacket was opened.
CASES = {
    FRED:("Fred W Peters",None,H,"This ungraded row and the Box 598 CSP(X) row already share a person link and a protected reference. Exact name and Navy lead searches do not date earlier duty.",
          "Compare the paired jackets for a signed occupational history and dated service. Keep both rows."),
    SPLIT:("H Frede Peters",None,U,"The printed first-name field is H and the middle field is Frede. Accessible results do not justify expanding either field or linking a namesake's work.",
            "Recover the signed full name and earliest appointment from the original papers."),
    36525:("Le Moyne Peters","CAF-4",U,"The Le Moyne and LeMoyne searches did not connect a dated work history to the CAF-4 filing.",
           "Locate the original civilian appointment and preceding employment; do not infer duties from the grade."),
    36526:("Stephen Peters","M/Sgt",U,"The exact Army comparison is empty. The master-sergeant grade does not establish the relevant unit or civilian career.",
           "Find signed service papers, branch and pre-service work."),
    36527:("Virginia D Peters","CAF-3",U,"The D and CAF-3 text are printed. Earlier-work and government name results supplied no corroborating wartime link.",
           "Find the wartime civilian appointment and signed earlier employer history."),
    36528:("Charles R Petersen",None,U,"The padded seven-digit comparison is empty. Common-name military results do not establish the identity, branch or military chronology.",
           "Read the signed jacket for branch, first wartime assignment and earlier employment."),
    36529:("Elmer A Petersen",None,U,"The padded seven-digit comparison is empty. Exact and variant name leads lack a credible link to this filing.",
           "Locate complete identity and pre-appointment employment in the jacket."),
    36530:("Emil Petersen",None,U,"The exact Army comparison is empty. Same-name wartime leads do not identify the indexed person; nationality is not inferred from surname.",
           "Verify identity and nationality only if documented, then trace earlier work."),
    36531:("Glenn R Petersen",None,H,"The exact nonshared Army card dates August 1942 reserve entry and the electricians group, not a specific electrical trade or workplace.",
           "Identify the employer and distinguish reserve entry, activation and first OSS date."),
    36532:("Henry Petersen",None,H,"The exact nonshared Army card dates September 1942 reserve entry. The mechanics and repairmen residual group does not identify a trade or company.",
           "Identify the employer and obtain the subsequent activation and assignment orders."),
    JSPA:("John A Petersen","1st Sgt",PR,"The exact Army name is John A Petersen, but the reference is shared with John A Peterson. The card is withheld from both careers pending review.",
           "Compare both Box 599 jackets with the original service papers and signed spellings."),
    36534:("John H Petersen","T/5",H,"The exact nonshared card dates November 1943 Army entry and a transport-driver category, not a particular vehicle or employer.",
           "Look for the company or employing arrangement and establish first OSS assignment."),
    36535:("Robert W Petersen",None,U,"Common-name work and military leads did not supply an independent OSS identity bridge.",
           "Find further signed identifiers and a dated pre-service or civilian work history."),
    36536:("Ross T Petersen","Cpl",H,"The exact nonshared card dates July 1942 Army entry and the hotel and restaurant managers group. Neither a hotel nor a restaurant is named. The Box 600 Ross T Peterson CAF-6 filing has no matching protected reference and remains separate.",
           "Find the establishment, location and exact role; confirm when he entered OSS and compare the signed Box 600 filing only if a bridge appears."),
    36537:("Ann B Peterson",None,U,"The B separates some namesakes but does not corroborate the found civilian work leads.",
           "Locate the full name, date of appointment and prior workplace."),
    36538:("Charlotta Peterson",None,U,"Also 120 is printed but not expanded. Searches do not establish earlier employment or a documented nationality.",
           "Resolve the archival cross-reference and compare the original signed papers."),
    CHESTER:("Chester E Peterson","Pfc",CF,"The protected reference matches the separate Andrew D Pedersen filing and an Army card for that name. The ungraded Chester E Peterson row has a different reference.",
             "Compare both Chester jackets with the Andrew D Pedersen jacket; leave the Army card out of this career."),
    CHESTER2:("Chester E Peterson",None,AM,"The two identical names have different protected references, and the other filing prints Pfc. No matched biography establishes that they are one person.",
              "Find signed identifiers in both jackets; do not copy a grade, service history or job across them."),
    36541:("Edward R Peterson",None,U,"Earlier work, wartime service and exact-name leads do not distinguish a reliable match for this common name and middle initial.",
           "Check the jacket for signed full name, birth cohort if needed and earlier duties."),
    36542:("Edwin I Peterson","T/4",U,"The exact Army comparison is empty; no independent result verifies a T/4 assignment or prior employer.",
           "Find signed Army orders and the earlier job; do not treat the grade as an occupation."),
    36543:("Elizabeth K Peterson",None,U,"Earlier civilian work leads lack a second corroborating identifier for the person in this filing.",
           "Find her signed wartime appointment and documented preceding job."),
    36544:("Harold E Peterson","T/Sgt",U,"The exact Army comparison is empty, and same-name sergeant leads do not independently identify this record.",
           "Find original branch, unit and pre-service workplace."),
    JSOA:("John A Peterson","1st Sgt",CF,"The same protected field is printed under Petersen, the spelling on the Army card. Its occupational code and entry date are withheld from this profile.",
          "Compare the two Box 599 jackets and signed Army record before resolving spelling or earlier work."),
    36546:("John R Peterson","Maj",U,"The grade and common name did not distinguish a named officer's branch or wartime career in accessible records.",
           "Obtain signed posting orders and pre-service work history."),
    36601:("Josephine S Peterson",None,U,"The middle initial and common name do not substantiate any earlier employer in the sources consulted.",
           "Find a signed full name, formal wartime appointment and prior work."),
    36602:("Kathleen J Peterson",None,U,"Earlier-work and exact-name leads do not corroborate an identity or civilian job for this filing.",
           "Check the original appointment and signed previous employment."),
    KENNETH:("Kenneth N Peterson",None,H,"The exact nonshared Army card dates December 1940 entry, before the COI was formed. It records the general farm hands category but not a farm, title or employer.",
             "Find his prior farm or operator and trace the unit and eventual OSS order."),
    MARVIN:("Marvin K Peterson",None,H,"The exact nonshared card dates September 1942 Enlisted Reserve Corps entry and the dairy-products processing category. No dairy employer or active-duty date is named.",
            "Find the actual dairy, civilian job and subsequent reserve activation and first duty."),
    NORMAN:("Norman E Peterson","T/5",H,"The exact Army card dates November 20, 1945 after formal OSS dissolution. It cannot independently establish an earlier Army assignment or prior civilian work.",
            "Locate earlier service or appointment papers and clarify this late entry without projecting its occupation backward."),
}
M, E, R = "name_agrees", "enlistment", "enlisted_reserve_corps"
NOTES = {36538:"Also 120"}
MATCHES = {
    36531:(M,"210842","497",R),36532:(M,"110942","583",R),
    JSPA:(M,"151040","105",E),36534:(M,"121143","736",E),36536:(M,"100742","071",E),
    CHESTER:("name_conflict","270743","992",E),JSOA:("name_conflict","151040","105",E),
    KENNETH:(M,"231240","316",E),MARVIN:(M,"240942","606",R),NORMAN:(M,"201145","060",E),
}
PADDED = {FRED,36528,36529}
EMPTY = PADDED | {36526,36530,36542,36544}
IDENTITY_REVIEW = {JSPA,JSOA,CHESTER,CHESTER2}
SHARED = {JSPA,JSOA,CHESTER}
OCCUPATIONS = {
    36531:("Electricians",174),36532:("Mechanics and repairmen, not elsewhere classified",175),
    36534:("Chauffeurs and drivers of buses, taxis, trucks and tractors",174),
    36536:("Hotel and restaurant managers",171),KENNETH:("General farm hands",172),
    MARVIN:("Dairy-products processing occupations",173),
}
ATTEMPTS = {FRED:2,SPLIT:1,36528:5}
NEIGHBORS = {
    FRED:(365,17,598,"Fred W Peters",1),JSPA:(365,45,599,"John A Peterson",0),
    JSOA:(365,33,599,"John A Petersen",0),CHESTER:(362,6,593,"Andrew D Pedersen",0),
}


def validate(db,archive):
    rows={100*p+r:(rank,loc,note) for p,r,rank,loc,note in db.execute(
        "SELECT source_page,source_row_number,rank_raw,archive_location,notes_raw FROM source_records WHERE box_number=?",(BOX,))}
    if rows!={k:(data[1],LOC,NOTES.get(k)) for k,data in CASES.items()}:
        raise ValueError("Recheck printed Box 599 filings, rank, routing or notes.")
    pairs={}
    for p,r,p2,r2,b,n,same in db.execute("""SELECT a.source_page,a.source_row_number,b.source_page,b.source_row_number,
            b.box_number,p.display_name,l.person_id=x.person_id FROM source_records a
            JOIN person_source_links x ON x.source_record_id=a.source_record_id
            JOIN source_records b ON b.serial_number_normalized=a.serial_number_normalized
                AND b.source_record_id<>a.source_record_id
            JOIN person_source_links l ON l.source_record_id=b.source_record_id
            JOIN person_entities p ON p.person_id=l.person_id
            WHERE a.box_number=? AND length(a.serial_number_normalized)>3""",(BOX,)):
        pairs.setdefault(100*p+r,[]).append((p2,r2,b,n,same))
    if pairs!={k:[v] for k,v in NEIGHBORS.items()}:
        raise ValueError("Recheck protected references, filing links and twin routes.")
    if db.execute("""SELECT first_name_raw,middle_initial_raw FROM source_records
                     WHERE source_page=365 AND source_row_number=18""").fetchone()!=("H","Frede"):
        raise ValueError("Recheck literal Fred/Frede source fields.")
    if db.execute("""SELECT length(x.serial_number_normalized)>0,length(y.serial_number_normalized)>0,
                            x.serial_number_normalized<>y.serial_number_normalized,l.person_id<>m.person_id
                     FROM source_records x JOIN person_source_links l ON l.source_record_id=x.source_record_id
                     CROSS JOIN source_records y JOIN person_source_links m ON m.source_record_id=y.source_record_id
                     WHERE x.source_page=365 AND x.source_row_number=39 AND y.source_page=365 AND y.source_row_number=40
                     """).fetchone()!=(1,1,1,1):
        raise ValueError("Recheck the separately numbered Chester E. Peterson filings.")
    if db.execute("""SELECT s.box_number,p.display_name,s.rank_raw,
                            coalesce(length(s.serial_number_normalized),0),x.person_id<>l.person_id
                     FROM source_records a JOIN person_source_links x ON x.source_record_id=a.source_record_id
                     JOIN source_records s ON s.source_page=366 AND s.source_row_number=7
                     JOIN person_source_links l ON l.source_record_id=s.source_record_id JOIN person_entities p ON p.person_id=l.person_id
                     WHERE a.source_page=365 AND a.source_row_number=36
                     """).fetchone()!=(600,"Ross T Peterson","CAF-6",0,1):
        raise ValueError("Recheck the separate Box 600 Ross T. Peterson filing.")
    items={100*r["page"]+r["row"]:r for r in compare(db,archive,365,366,True,True)["rows"]
           if 100*r["page"]+r["row"] in CASES}
    if items.keys()!=MATCHES.keys()|EMPTY:
        raise ValueError("Recheck Box 599 Army card eligibility.")
    for k,r in items.items():
        cards=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
               for m in r["matches"]]
        if cards!=([MATCHES[k]] if k in MATCHES else []) or r["shared_identifier"]!=(k in SHARED) or (
            r["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit")
        ):
            raise ValueError(f"Recheck Army card comparison at {k}.")


def findings(k):
    if k not in OCCUPATIONS:
        return []
    _,raw,code,layout=MATCHES[k]
    day=historical_entry_date(raw)
    known=k==KENNETH
    basis="documented_prewar" if known else "temporal_relation_uncertain"
    label,page=OCCUPATIONS[k]
    role="Enlisted Reserve Corps entry" if layout==R else "U.S. Army enlistment"
    timing=("Reserve entry is documented. Neither activation nor first OSS dates follow from it." if layout==R else
            "Army entry predates COI and formal OSS. This is not evidence of an immediate transfer or a dated first unit." if known else
            "Army entry is dated; first OSS duty and prior unit are not fixed.")
    return [
        result("army","U.S. Army",role,"military_assignment","high" if known else "medium",A,
               f"Army record dated {day}; first duty and transfer not established",basis,
               f"The exact name-matching Army card dates {role} to {day}.",timing,
               ("army-data","tech"),("timeline",),start=day),
        result(None,None,label+" (Army civilian category)","unknown","medium",A,
               f"Category recorded {day}; civilian job dates unknown",basis,
               f"The Army card records civilian category {code}: {label.lower()}.",
               "The group identifies no employer and does not prove the exact title, worksite or final civilian job.",
               ("army-data",f"code-{page}"),("tech",)),
    ]


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate(db,archive)
    idx,army,tech,codes=official()
    bundle={k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    for page in (365,366):
        p=f"b1335-p{page}-"
        docs=[
            dict(index_doc(idx,p,page,16 if page==365 else 1,BOX),
                 locator=("Printed p. 365, rows 16, 18, 25–46" if page==365 else "Printed p. 366, rows 1–4 and 6")
                         +"; protected fields withheld"),
            dict(army,key=p+"army-data",locator="Army exact-field and comparison-only padded review; protected fields withheld"),
            dict(tech,key=p+"tech",locator="Army enlistment and reserve record layouts and civilian occupation fields"),
            source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
                   "COI, formal OSS establishment and dissolution",A),
            *[dict(codes,key=p+f"code-{image}",stable_url=codes["stable_url"]+f"#page={image}",
                   locator=f"Army occupation classification, PDF image {image}")
              for image in sorted({label[1] for k,label in OCCUPATIONS.items() if k//100==page})],
        ]
        cases={}
        for k,(name,_,identity,match,follow) in CASES.items():
            if k//100!=page:
                continue
            context=[]
            if k in MATCHES or k in EMPTY:
                context.append("army-data")
            if k==NORMAN:
                context.append("timeline")
            if k==36536:
                context.append("ross-other")
                docs.append(dict(index_doc(idx,p,366,7,600),key=p+"ross-other"))
            if k in NEIGHBORS:
                p2,r2,b,*_=NEIGHBORS[k]
                key=f"linked-{r2}"
                context.append(key)
                docs.append(dict(index_doc(idx,p,p2,r2,b),key=p+key))
            old=ID if k in IDENTITY_REVIEW else ARCHIVE
            cases[k%100]=(name,BOX,old,ATTEMPTS.get(k,3),identity,
                          TEMPORAL if k in OCCUPATIONS and k!=KENNETH else old,None,
                          match,f"Box {BOX}, {LOC}: {follow}",context,findings(k))
        part=assemble(db,started,completed,docs,[existing_org(db,p+"army",ARMY_ID)],cases,page=page,prefix=p,
                      reviewer="Before OSS: Box 599 documentary review")
        for d in part["sources"]:
            d["access_date"]=DATE
        for attempt in part["research_attempts"]:
            k=page*100+int(attempt["key"].rsplit("-",1)[-1])
            name,_,_,match,_=CASES[k]
            attempt.update(query_variant_type="box599_documentary_review",research_notes=match,rejection_reasons=match,
                           query_text=f"{name}: printed index and prior research; eligible Army comparison and earlier-work evidence.")
        for update in part["person_updates"]:
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",
                                 (update["person_id"],)).fetchone()
            update["archival_review_priority"]=priority
        for key in bundle:
            bundle[key].extend(part[key])
    return dict(bundle_version="b1335-box599-closeout-v1",reviewer="Before OSS: Box 599 documentary review",**bundle)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        payload=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(payload)
    OUT.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
