"""Recheck Box 596 schooling, military chronology and separate Perkins filings."""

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
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX, LOC = "2026-12-03", 596, "230/86/38/04"
OUT = ROOT / f"research/evidence-box596-closeout_batch-1332_{DATE}.json"
PRIOR = (
    ROOT / "research/evidence-page363-percic-perkins-review_batch-746_2026-10-05.json",
    ROOT / "research/evidence-page364-perkins-perry-review_batch-747_2026-10-11.json",
)
U,H,PR = "unresolved","high_confidence","probable"
ID = "needs_identity_review"
MAHLON, PERLEY = (363,44),(364,6)
PERLEY_MATCH = (
    "The nearly exact name in the communications memo and its Dartmouth contact context align with "
    "the institutional memorial for Henry Gabriel Perley. The memo was dated after OSS dissolution "
    "and requests contact and an interview; it does not document a completed wartime transfer."
)
CASES = {
    (363,38):("Constantine G Peristianis","T/Sgt",PR,
        "The exact protected field points to the abbreviated Army name C G Peristianis. The surname and initials agree but the expansion and individual service chronology are not independently confirmed.",
        "Obtain the signed full name and earlier duty and work history before using the candidate card.",()),
    (363,39):("David N Perkins","Sgt",H,
        "The exact Army card records Reserve Corps entry in October 1942 and a retail managers group. It does not name a store or active-duty date. Extract fr is preserved.",
        "Find signed reserve activation and originating folder plus named civilian employer.",()),
    (363,40):("Edward R Perkins","2d Lt",U,
        "The padded Army comparison is empty. The lieutenant's name and grade do not resolve other wartime records.",
        "Check the signed commission, branch and initial posting.",()),
    (363,41):("Georgia H Perkins","CAF-4",U,
        "The exact printed name and civilian grade do not connect to a corroborated earlier government or civilian workplace.",
        "Request the original civilian appointment and preceding employment.",()),
    (363,42):("John D Perkins","T/3",PR,
        "An exact-field Army candidate instead has middle initial H. The index has D and a different protected reference from the neighboring naval-grade filing.",
        "Check the signed Army entry and printed D; do not transfer either candidate chronology or merge the two rows.",("john-army","john-navy")),
    (363,43):("John D Perkins","RM2c",U,
        "RM2c is printed in a distinct filing with a different protected reference. A padded Army candidate disagrees on name and does not validate this naval identity.",
        "Locate the naval muster or signed appointment. Keep the nearby technician-grade candidate separate.",("john-army","john-navy")),
    MAHLON:("Mahlon F Perkins","Capt",H,
        "The rare exact core name, captain grade, 1942 Army enlistment chronology and official Army history of the later OSS service identify Mahlon Fay Perkins Jr. The empty padded check does not refute the earlier match.",
        "Seek the original October 1942 correspondence and Army posting records. The sales-catalog transcription is only a lead, not evidence for an Atlantic City assignment.",
        ("mahlon-obit","mahlon-service")),
    (363,45):("Nancy M Perkins",None,U,
        "The M is printed without grade. Named civilian candidates lack a wartime linkage.",
        "Get the signed full name and early work history.",()),
    (363,46):("Robert W Perkins",None,U,
        "The W initial alone does not distinguish wartime same-name candidates or an earlier employer.",
        "Find the signed name, grade if any, appointment and prior job history.",()),
    (364,1):("Roy Perkins","Cpl",H,
        "The exact Army card dates February 1943 and a laboratory technicians and assistants group. It supplies no laboratory, occupation specialty or employer.",
        "Look for original Army and laboratory employment records.",()),
    (364,2):("Willie B Perkins","1st Sgt",U,
        "The padded Army candidate is comparison-only and dates to November 1945, after formal OSS dissolution. No predecessor job or assignment is inferred.",
        "Find the original signed wartime enlistment and preceding role.",("timeline",)),
    (364,3):("John Perkovich","Pfc",U,
        "The exact Army comparison is empty. Similar names and alternate spellings lack independent wartime corroboration.",
        "Obtain signed service papers and first OSS appointment.",()),
    (364,4):("Finis H Perky","Pfc",H,
        "The exact Army card dates April 1942 entry and a general farm-hands category, not a named farm or employing arrangement.",
        "Find the actual civilian workplace and first service assignment.",()),
    (364,5):("Abraham I Perl",None,H,
        "The exact record dates August 1942 Enlisted Reserve Corps entry and a salespersons category. It does not date activation or identify a company.",
        "Check the reserve activation, first OSS orders and actual sales employer.",()),
    PERLEY:("Henry G Perley",None,H,PERLEY_MATCH,
        "Find wartime Army Air Forces posting records and determine how the later Communications Division contact relates to his indexed file.",
        ("perley-dartmouth","perley-memo","timeline")),
    (364,7):("Joshua Perlmutter","Cpl",H,
        "The exact Army card records December 1942 entry and the electricians group. It neither names a company nor places him in a particular electrical trade.",
        "Find prior workplace and initial posting orders.",()),
    (364,8):("Walter S Perlmutter","T/5",H,
        "The exact Army card dates December 1940 entry and a vehicle-manufacturing group, not a particular automaker or plant. It is a separate filing from Joshua.",
        "Find the vehicle manufacturer, worksite and earliest assignments.",()),
    (364,9):("Albino J Perna","S/Sgt",U,
        "The exact Army comparison is empty; there is no verified bridge to a civilian job or the nearby John Perna file.",
        "Request original enlistment and earlier assignment and employer.",()),
    (364,10):("John Perna",None,H,
        "Extract fr is printed; the exact Army card dates October 1942 and the carpenters group, not an employer or specific construction site.",
        "Find the parent folder, named construction employer and dated transfer orders.",()),
    (364,11):("Nicholas L Pernice","M/Sgt",H,
        "The exact Army record dates June 1942 and a residual managers and officials group, not a named employing institution.",
        "Find original appointment and actual civilian employer and duties.",()),
    (364,12):("Herbert J Pero",None,U,
        "Alias Ro is all that is printed. The name and truncated note do not justify expanding the alias or assigning any earlier work.",
        "Find the complete alias and signed personnel record.",()),
    (364,13):("Greta Perreau de La","CAF-4",U,
        "The surname field prints Perreau de La. French and English variants are leads only; the civilian grade does not establish an employer or nationality.",
        "Check the original surname order, country if stated and prior civilian workplace.",()),
    (364,14):("Michael S Perri",None,U,
        "The S and spelling Perri are printed. Comparable wartime names do not identify this record or a former job.",
        "Find the signed name, first appointment and prior work.",()),
    (364,15):("Doyle C Perrigin",None,H,
        "The exact Army card is dated October 31, 1945, after OSS dissolution. Its occupational code does not prove an earlier job. Also in B is an incomplete note, not a merge instruction.",
        "Resolve the routing note and find actual wartime enlistment or civilian evidence.",("timeline",)),
    (364,16):("Anita C Perrin",None,U,
        "The C initial and blank grade do not link other Anita Perrin records to this person or to an earlier employer.",
        "Find signed appointment, full name and preceding work.",()),
}
NOTES={(363,39):"Extract fr",(364,10):"Extract fr",(364,12):"Alias Ro",(364,15):"Also in B"}
M = "name_agrees"
RESERVE = "enlisted_reserve_corps"
MATCHES = {
    (363,38):("name_conflict","301042","227","enlistment"),(363,39):(M,"051042","072",RESERVE),
    (363,42):("middle_disagreement","120942","056","enlistment"),
    (363,43):("name_conflict","080942","683","enlistment"),
    (364,1):(M,"090243","050","enlistment"),(364,2):(M,"231145","000","enlistment"),
    (364,4):(M,"080442","316","enlistment"),(364,5):(M,"140842","175",RESERVE),
    (364,7):(M,"311242","497","enlistment"),(364,8):(M,"031240","502","enlistment"),
    (364,10):(M,"201042","525","enlistment"),(364,11):(M,"030642","097","enlistment"),
    (364,15):(M,"311045","499","enlistment"),
}
EMPTY,PADDED={(363,40),MAHLON,(364,3),(364,9)},{(363,40),(363,43),MAHLON,(364,2)}
OCCUPATIONS = {
    (363,39):("Retail managers",171),(364,1):("Laboratory technicians and assistants",171),
    (364,4):("General farm hands",172),(364,5):("Salespersons",171),(364,7):("Electricians",174),
    (364,8):("Occupations in manufacture of automobiles not elsewhere classified",174),
    (364,10):("Carpenters",174),(364,11):("Managers and officials not elsewhere classified",171),
}
OLD=dict.fromkeys(((363,38),(363,42),(363,43)),ID)
NEW={**OLD,**dict.fromkeys(OCCUPATIONS,TEMPORAL),MAHLON:TEMPORAL,PERLEY:TEMPORAL}


def validate(db,archive):
    rows=list(db.execute("""SELECT source_page,source_row_number,rank_raw,archive_location,notes_raw
                            FROM source_records WHERE box_number=?""",(BOX,)))
    if len(rows)!=25 or {r[:2] for r in rows}!=CASES.keys() or any(
        r[2:]!=(CASES[r[:2]][1],LOC,NOTES.get(r[:2])) for r in rows
    ):
        raise ValueError("Recheck Box 596 coverage, grade, notes or routing.")
    both=db.execute("""SELECT r.serial_number_normalized,l.person_id FROM source_records r
                        JOIN person_source_links l USING(source_record_id)
                        WHERE r.source_page=363 AND r.source_row_number IN (42,43)""").fetchall()
    if len(both)!=2 or any(not r[0] for r in both) or any(both[0][i]==both[1][i] for i in (0,1)):
        raise ValueError("Recheck the two John D Perkins filings.")
    items={(r["page"],r["row"]):r for r in compare(db,archive,363,364,True,True)["rows"]
           if (r["page"],r["row"]) in CASES}
    if items.keys()!=MATCHES.keys()|EMPTY:
        raise ValueError("Recheck Box 596 Army comparison eligibility.")
    for k,r in items.items():
        cards=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
               for m in r["matches"]]
        if cards!=([MATCHES[k]] if k in MATCHES else []) or r["shared_identifier"] or (
            r["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit")
        ):
            raise ValueError(f"Recheck Army comparison at row {k}.")


def findings(k):
    if k==MAHLON:
        return [
            result("harvard","Harvard College","Undergraduate student","student","high",C,
                "Graduated in 1940; enrollment date not established","documented_prewar",
                "The biographical account records Perkins graduating from Harvard College in 1940 before enrolling in the New York School of Social Work.",
                "Evidence of schooling, not employment or an exact entry date.",("mahlon-obit",),(),end="1940",
                location=("Cambridge","Massachusetts","United States")),
            result("army","U.S. Army","Army service before documented OSS duty","military_assignment","high",C,
                "Army enlistment reported in July 1942; precise posting and transfer dates unknown","documented_prewar",
                "Perkins enlisted in the U.S. Army in July 1942 and later served with OSS in China.",
                "The contemporary letter lead needs verification. No specific pre-OSS unit or first OSS date is established.",
                ("mahlon-obit","mahlon-service"),(),start="1942-07"),
        ]
    if k==PERLEY:
        return [result("aaf","U.S. Army Air Force","Radio operator and instructor (reported)","military_assignment","medium",B,
            "Wartime service reported without exact dates","temporal_relation_uncertain",
            "The Dartmouth memorial identifies wartime service as a radio operator and instructor in the Army Air Forces.",
            "The later contact request does not establish when he entered OSS or that the reported radio instruction immediately preceded it.",
            ("perley-dartmouth",),("perley-memo",))]
    if k not in OCCUPATIONS:
        return []
    _,raw,code,layout=MATCHES[k]
    day=historical_entry_date(raw)
    label,img=OCCUPATIONS[k]
    prior=k==(364,8)
    basis="documented_prewar" if prior else "temporal_relation_uncertain"
    title="Enlisted Reserve Corps entry" if layout==RESERVE else "U.S. Army enlistment"
    timing=("Recorded reserve entry does not establish activation or the date of first OSS assignment." if layout==RESERVE
            else "The exact Army card does not identify a predecessor unit or an OSS transfer date.")
    return [
        result("army","U.S. Army",title,"military_assignment","high" if prior else "medium",A,
               f"Recorded {day}; predecessor assignment not established",basis,
               f"The exact name-matching Army record dates {title} to {day}.",timing,
               ("army-data","tech"),("timeline",),start=day),
        result(None,None,label+" (Army civilian category)","unknown","medium",A,
               f"Recorded {day}; civilian work dates unknown",basis,
               f"The Army card gives civilian category {code}: {label.lower()}.",
               "This is not an exact job title, employing institution or last civilian employer.",
               ("army-data",f"code-{img}"),("tech",)),
    ]


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate(db,archive)
    prior=[json.loads(path.read_text(encoding="utf-8")) for path in PRIOR]
    prev={s["key"]:s for b in prior for s in b["sources"]}
    idx,army,tech,codes=official()
    out=dict(bundle_version="b1332-box596-closeout-v1",reviewer="Before OSS: Box 596 documentary review",
             sources=[],organizations=[],affiliations=[],claims=[],person_updates=[],research_attempts=[])
    for page,start,end in ((363,38,46),(364,1,16)):
        p=f"b1332-p{page}-"
        docs=[
            dict(index_doc(idx,p,page,start,BOX),locator=f"Printed p. {page}, rows {start}–{end}; protected fields withheld"),
            dict(army,key=p+"army-data",locator="Pinned Army data; exact and comparison-only padded fields"),
            dict(tech,key=p+"tech",locator="Army card layout, including Reserve Corps and ordinary entry"),
            source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
                   "COI establishment, formal OSS dates and dissolution",A),
            *[dict(codes,key=p+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
                   locator=f"Army occupation classification, PDF image {im}") for im in ((171,) if page==363 else (171,172,174))],
        ]
        orgs=[existing_org(db,p+"army",ARMY_ID)]
        if page==363:
            docs.extend((dict(prev["stamford-perkins-b746"],key=p+"mahlon-obit"),
                         dict(prev["dvids-magpie-b746"],key=p+"mahlon-service"),
                         dict(index_doc(idx,p,363,42,BOX),key=p+"john-army"),
                         dict(index_doc(idx,p,363,43,BOX),key=p+"john-navy")))
            orgs.append(existing_org(db,p+"harvard","4b0261ed-1fe7-58cf-bbf3-c521c0b84164"))
        else:
            docs.extend((dict(prev["dartmouth-perley-obituary-b747"],key=p+"perley-dartmouth"),
                         dict(prev["nara-perley-loose-documents-b747"],key=p+"perley-memo",
                              stable_url=prev["nara-perley-loose-documents-b747"]["stable_url"]+"#page=75",
                              locator="PDF image 75, August 1946 Communications Division request; contact details withheld")))
            orgs.append(existing_org(db,p+"aaf","75a3a185-5c26-548b-8be6-9bcdf51bc4eb"))
        cases={}
        for k,(name,_,identity,match,follow,context) in CASES.items():
            if k[0]!=page:
                continue
            cases[k[1]]=(name,BOX,OLD.get(k,ARCHIVE),4 if k==(364,5) else 2,
                         identity,NEW.get(k,ARCHIVE),None,match,f"Box {BOX}, {LOC}: {follow}",
                         ("army-data",*context) if k in MATCHES or k in EMPTY else context,findings(k))
        part=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer=out["reviewer"])
        for d in part["sources"]:
            d["access_date"]=DATE
        if page==364:
            claim=next(c for c in prior[1]["claims"] if c["key"]=="identity-henry-g-perley-b747")
            part["claims"].append(dict(claim,identity_match_assessment=PERLEY_MATCH,match_notes=PERLEY_MATCH,
                evidence_excerpt=None,evidence_paraphrase=PERLEY_MATCH,
                temporal_assessment="The contact request does not document a completed wartime recruitment or the immediate predecessor to OSS.",
                sources=[dict(source_key=p+"perley-dartmouth"),dict(source_key=p+"perley-memo",support_type="context_only")]))
        for attempt in part["research_attempts"]:
            k=page,int(attempt["key"].rsplit("-",1)[-1])
            name,_,_,match,_,_=CASES[k]
            attempt.update(query_variant_type="box596_documentary_review",research_notes=match,rejection_reasons=match,
                query_text=f"{name}: verify original index and eligible Army fields; check relevant wartime, employment or institutional sources.")
        for update in part["person_updates"]:
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",
                                 (update["person_id"],)).fetchone()
            update["archival_review_priority"]=priority
        for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
            out[key].extend(part[key])
    return out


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
