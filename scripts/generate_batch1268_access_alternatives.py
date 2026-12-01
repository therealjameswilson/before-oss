"""Recorded Army occupations and a census schedule as alternatives to failed searches."""
import argparse
from contextlib import closing
from datetime import datetime
from pathlib import Path
import json
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import historical_entry_date
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

DATE = "2026-12-01"
OLD = "no_reliable_result_after_protocol"
REVIEW = "requires_archival_review"
OCC = "occupation_only_found"
OUT = ROOT / f"research/evidence-access-alternatives_batch-1268_{DATE}.json"
TIMELINE = "https://www.archives.gov/research/military/ww2/oss/timeline"
CENSUS = "https://nara-1940-census.s3.amazonaws.com/population-schedules/mn/yellow-medicine-county/ed/87-15/m-t0627-01971-00293.jpg"
INSTRUCTIONS = "https://www.archives.gov/files/research/census/1940/instructions-to-enumerators.pdf#page=16"
COUNTY = "https://www.co.ym.mn.gov/vertical/Sites/%7B9E2CF57F-0FF6-475F-BE0E-E5C421454DDB%7D/uploads/Vets_Name_Revised.pdf#page=1"
ROSTER = "https://ossog.info/norway/norso_02.html"
FOUNDING = "1942-06-13"
ARMY, RESERVE = "enlistment", "enlisted_reserve_corps"
NORDANG = (344,27)

CODEBOOK = {
    "048": (171,"Drafting"),
    "061": (171,"Radio operation"),
    "105": (171,"General office clerical work"),
    "138": (171,"Stock clerical work"),
    "175": (171,"Sales"),
    "221": (172,"Bartending"),
    "227": (172,"Waiting tables outside private households"),
    "306": (172,"General farming"),
    "316": (172,"General farm labor"),
    "446": (173,"Lithography"),
    "498": (174,"Radio or phonograph manufacturing (combined category)"),
    "685": (174,"Welding or flame cutting (combined category)"),
    "693": (174,"Metal-product fabrication, not elsewhere classified"),
    "724": (174,"Brick or stone masonry or tile setting (combined category)"),
    "992": (304,"Student (Army civilian category)"),
}
CASES = {
    (330,4):("Alfred J Morin",538,3,"120243","221",ARMY),
    (339,23):("James G Nelligan",554,5,"020742","175",ARMY),
    (340,36):("Arthur J Neu Jr.",557,3,"191142","446",ARMY),
    (341,4):("Charles H New",557,3,"050842","061",RESERVE),
    (341,35):("Howard T Newsom",558,3,"160442","316",ARMY),
    (341,45):("Blake H Nicholas",559,4,"180143","138",ARMY),
    (341,46):("Christo Nicholas",559,4,"090343","685",ARMY),
    (342,26):("Guy H Nicholson",560,2,"101042","498",RESERVE),
    (343,1):("Carl A Nielsen",560,3,"290742","227",ARMY),
    (343,41):("Alessandro Nocella",562,4,"070743","724",ARMY),
    (344,2):("Joe P Nogay",562,5,"290441","999",ARMY),
    (345,23):("Charles J Novak",564,4,"180343","999",ARMY),
    (345,40):("Benjamin B Null",565,3,"160940","306",ARMY),
    (346,24):("Donald W Obenshain",566,4,"020643","992",ARMY),
    (346,32):("Herbert J Obrien",566,3,"160141","105",ARMY),
    (347,6):("Daniel J Oconnell",567,4,"241042","693",RESERVE),
    (348,21):("Edward C Ohara",570,4,"141142","993",ARMY),
    (349,9):("Arthur R Oldrey",571,4,"200242","048",ARMY),
}


def army_case(db, locator, item):
    name,box,prior,raw,code,layout=CASES[locator]
    hit,=item["matches"]
    if item["shared_identifier"] or item["comparison_basis"]!="exact_eight_digit" or (
        hit["name_alignment"], hit["army_entry_date_code"], hit["civilian_occupation_code"],
        hit["private_card_context"]["layout"]
    ) != ("name_agrees",raw,code,layout):
        raise ValueError(f"Recheck the printed field and physical Army layout at {locator}.")
    accepted = db.execute("""
        SELECT 1 FROM candidate_matches m JOIN person_entities p USING(person_id)
        WHERE m.person_id=? AND m.candidate_type='identity' AND m.match_assessment='accepted'
        AND p.identity_status='high_confidence'
        AND json_extract(m.evidence_json,'$.source_record_id')=?
        AND json_extract(m.evidence_json,'$.bulk_record_ordinal')=?
        AND json_extract(m.evidence_json,'$.private_identifier_agreement')=1
        AND json_extract(m.evidence_json,'$.identifier_shared_by_multiple_index_people')=0
    """,(item["person_id"],item["source_record_id"],hit["record_ordinal"])).fetchall()
    if len(accepted)!=1:
        raise ValueError(f"Preserve the existing identity decision at {locator}.")
    day=historical_entry_date(raw)
    bounded=day<FOUNDING
    card="Army Reserve entry" if layout==RESERVE else "Army entry"
    timing=f"The {card} is dated {day}. "+(
        "That predates the creation of OSS, but does not exclude COI involvement. " if bounded
        else "No initial OSS date is documented; the card does not establish that the category preceded OSS. ")
    records=[]
    rejection="The remaining numeric value is not used to assign a civilian occupation or unemployment status."
    if code in CODEBOOK:
        _,role=CODEBOOK[code]
        rejection=("The category does not establish a school, degree or enrollment dates." if code=="992"
                   else "The category does not name an employer, exact duties or work dates.")
        if name=="Howard T Newsom":
            rejection+=" It does not establish work for an oil company, and postwar oil-tool evidence is not used."
        records.append(result(None,None,role,"student" if code=="992" else "unknown",
                              "high" if bounded else "medium",A,
                              f"Recorded at {card}, {day}; actual duration unknown",
                              "documented_prewar" if bounded else "temporal_relation_uncertain",
                              f"The {card} dated {day} records the civilian category of {role.lower()}.",
                              timing+rejection,("army","codes"),("tech",*(("timeline",) if bounded else ()))))
    if bounded:
        records.append(result("armybranch","U.S. Army","Army enlisted service (first unit not established)",
                              "military_assignment","high",A,
                              f"Recorded entry, {day}; prior or intervening assignments unknown","documented_prewar",
                              f"The Army record documents entry into enlisted service on {day}.",
                              timing+"No initial Army unit or uninterrupted transfer into OSS is established.",
                              ("army",),("tech","timeline"),start=day))
    identity="The printed full name and a nonshared exact field agree with the separate Army record. Neither a rank nor a web namesake is used alone."
    follow=f"Box {box}: request the signed work history and initial assignments or transfer orders. "
    follow+=("Find an institution and term in a separate dated enrollment record." if code=="992"
             else "Seek the employer's exact name, duties and dates in a separate document.")
    return (name,box,OLD,prior,"high_confidence",OCC if code in CODEBOOK else REVIEW,None,identity,
            follow,("army","tech"),records),rejection


def nordang_docs(prefix):
    return [
        source(prefix+"census",CENSUS,"1940 United States Census, population schedule","United States Bureau of the Census",
               "National Archives and Records Administration open census data","1940-04",
               "Minnesota Falls Township, Yellow Medicine County, Minnesota, ED 87-15, sheet 5A, line 14; T627 roll 1971, digital frame 293",A),
        source(prefix+"instructions",INSTRUCTIONS,"1940 Census: Instructions to Enumerators","United States Bureau of the Census",
               "National Archives and Records Administration","1940","Paragraph 86: class of worker PW",A),
        source(prefix+"county",COUNTY,"Yellow Medicine County veterans memorial names","Yellow Medicine County",
               "Yellow Medicine County, Minnesota",None,"Stone 1, Albert Nordang, World War II. Locality context only.",C),
        source(prefix+"roster",ROSTER,"Norwegian OSS Operational Group personnel roster",None,"OSS Operational Groups historical site",
               None,"Albert Nordang in the personnel list; wartime corroboration only",C),
    ]


def nordang_case():
    note=("The census and county memorial identify the same unusual full name in Yellow Medicine County; "
          "the roster and OSS index both name Albert Nordang. No service reference independently connects the census worker to the OSS filing.")
    role=result(None,None,"Carpenter in building construction","employment","medium",A,
                "Recorded in April 1940; job dates unknown","documented_prewar",
                "The matching Albert Nordang entry records carpentry in the building trade as a private employee.",
                "The census records work before OSS existed. PW indicates private wage or salary work, but not an employer name, how long the job lasted, or the OSS transfer.",
                ("census","instructions"),("county","roster","timeline"),field="unnamed",
                location=("Minnesota Falls Township","Minnesota","United States"))
    return ("Albert Nordang",563,OLD,4,"high_confidence",OCC,None,note,
            "Box 563: verify the signed pre-service locality, first posting and building employer. The separate Army file search did not recover the indexed field.",
            ("army",),[role])


def build(db, army_zip, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Follow-up completion cannot precede the start.")
    targets=CASES.keys() | {NORDANG}
    audit=audit_dispositions(db,limit=500)
    active={(r["source_page"],r["source_row_number"]) for r in audit["people"] if r["has_access_failure"]}
    if len(active)!=32 or not targets<=active:
        raise ValueError("Recheck the 32 active source-failure cases.")
    comparisons=[*compare(db,army_zip,330,348,False,True)["rows"],
                 *compare(db,army_zip,349,349,False,True)["rows"]]
    found={(r["page"],r["row"]):r for r in comparisons if (r["page"],r["row"]) in targets}
    if found.keys()!=targets or found[NORDANG]["matches"]:
        raise ValueError("Reinspect the exact-field returns and Nordang's separate Army gap.")
    idx,army,tech,codes=official()
    branch=supplied_organization(db,"armybranch","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army")
    parts=[]
    for page in sorted({p for p,r in targets}):
        p=f"b1268-p{page}-access-"
        notes={}
        cases={}
        for locator in sorted(l for l in CASES if l[0]==page):
            cases[locator[1]],notes[locator[1]]=army_case(db,locator,found[locator])
        if page==NORDANG[0]:
            cases[NORDANG[1]]=nordang_case()
            notes[NORDANG[1]]="The census employer is unnamed and the identity link is probable, not confirmed."
        boxes=", ".join(map(str,sorted({c[1] for c in cases.values()})))
        docs=[
            dict(idx,key=p+"index",stable_url=idx["stable_url"]+f"#page={page}",
                 archival_identifier=f"RG 226, Entry A1-224, boxes {boxes}",
                 locator=f"Printed page {page}; protected fields withheld"),
            dict(army,key=p+"army",locator="Pinned exact-field comparisons and card dates; no service number reproduced"),
            dict(tech,key=p+"tech",locator="Images 44–46; enlistment and separate Enlisted Reserve Corps layouts"),
            dict(codes,key=p+"codes",locator="Civilian Occupations, Code No. 30; individual citations give the exact codebook image"),
            source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,
                   "National Archives and Records Administration",None,"Creation of OSS on June 13, 1942; predecessor COI context",A),
            *(nordang_docs(p) if page==NORDANG[0] else []),
        ]
        needs_army=any(f["org"]=="armybranch" for c in cases.values() for f in c[-1])
        b=assemble(db,started,completed,docs,[dict(branch,key=p+"armybranch")] if needs_army else [],
                   cases,prefix=p,page=page,reviewer="Before OSS: accessible alternatives to failed source requests")
        for a in b["research_attempts"]:
            row=int(a["key"].rsplit("-",1)[1])
            scope=("1940 original census, enumerator instructions, county memorial and wartime roster"
                   if (page,row)==NORDANG else "dated exact-field Army record, card layout, and historical civilian code table")
            a.update(query_text=f"{cases[row][0]}: {scope}.",query_variant_type="source_access_alternative_document_review",
                     rejection_reasons=notes[row],research_notes=f"Inspected {scope}. Previously failed requests remain access failures; they are not negative evidence.")
        for affiliation in b["affiliations"]:
            if affiliation["role_title"]=="Carpenter in building construction":
                affiliation["identity_confidence"]="probable"
        for claim in b["claims"]:
            for link in claim["sources"]:
                if link["source_key"]==p+"codes":
                    row=int(claim["affiliation_key"].removeprefix(p).split("-")[0])
                    code=CASES[page,row][4]
                    link["locator_override"]=f"PDF image {CODEBOOK[code][0]}, category {code[0]}-{code[1:]}"
        for doc in b["sources"]:
            doc["access_date"]=DATE
        parts.append(b)
    fields=("sources","organizations","affiliations","claims","person_updates","research_attempts")
    return dict(bundle_version="b1268-access-alternatives-v1",reviewer="Before OSS: accessible alternatives review",
                **{field:[x for part in parts for x in part[field]] for field in fields})


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--database",type=Path,required=True)
    p.add_argument("--army-zip",type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    args=p.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
