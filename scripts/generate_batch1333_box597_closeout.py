"""Review Box 597, including qualified earlier work for Francis Perry."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_ARCHIVE_SHA256, ARMY_BULK_MEMBER, _card_context, _field,
    _file_sha256, _tokens, historical_entry_date,
)
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX, PAGE, LOC, P = "2026-12-03", 597, 364, "230/86/38/04", "b1333-p364-"
OUT = ROOT / f"research/evidence-box597-closeout_batch-1333_{DATE}.json"
PRIOR = (
    ROOT / "research/evidence-page364-perkins-perry-review_batch-747_2026-10-11.json",
    ROOT / "research/evidence-page364-perry-persky-review_batch-748_2026-10-11.json",
)
U,H,CF = "unresolved","high_confidence","conflicting"
CS,OCC = "conflicting_sources","occupation_only_found"
D = "D_correlative_or_secondary"
FRANCIS,HAROLD,HART = 23,24,25
FRANCIS_NPS = "https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm"
VIENNA = "https://gedenkbuch.univie.ac.at/en/page/105/person/franz-pollak"
HART_MEMOIR = "https://www.grazian-archive.com/autobiography/student/STUS12.htm"
HART_HOUSING = "https://sah-archipedia.org/buildings/IL-01-031-0066"
FRANCIS_MATCH = (
    "ABMC and NPS identify the indexed OSS lieutenant. The Army card found by name agrees with the "
    "memorial's exact May 1941 entry day and knit-goods occupation. The enlistment "
    "record is not an exact match to the later officer reference. The reported original name has not "
    "been independently linked to a particular university file."
)
CASES = {
    17:("Vincenzo J Perruccio",None,H,
        "The exact Army card dates November 1942 entry and the athletes, sports instructors and sports officials group. It supplies no named employer; a later used-car record does not establish prewar work.",
        "Find the actual sports affiliation or employer and first OSS orders.",()),
    18:("Anne R Perry","CAF-5",U,
        "British is a literal index note. Other Anne Perry records do not establish the CAF-5 employee's wartime identity or previous job.",
        "Check the original appointment, full name and meaning of the British note.",()),
    19:("Charles R Perry","Sgt",U,
        "R and sergeant distinguish this row from the Charles S Perry major entry. The common-name leads are not corroborated.",
        "Find signed enlistment and last civilian workplace without substituting the major's record.",("charles-r","charles-s")),
    20:("Charles S Perry","Maj",U,
        "S, major, and Also 053 are printed. The index note does not identify another signed filing or prove linkage to the sergeant.",
        "Find the referenced file and signed officer records before adopting an earlier posting or civilian career.",("charles-r","charles-s")),
    21:("Dolly Perry",None,U,
        "There is no middle initial or grade. Dolly is retained rather than replaced with an unverified forename.",
        "Find the signed original name, appointment and earlier work.",()),
    22:("Erma G Perry",None,U,
        "The printed G and absence of a grade do not corroborate wartime namesakes or establish a preceding employer.",
        "Get the signed appointment and work history.",()),
    FRANCIS:("Francis Perry","1st Lt",H,FRANCIS_MATCH,
        "Find the named New York workplaces, signed original name and officer-to-enlisted reference linkage. Check the Vienna student lead before attributing school attendance.",("francis-abmc","francis-nps","francis-memorial","vienna-lead","francis-army")),
    HAROLD:("Harold C or Perry","Pvt",H,
        "The literal middle field is C or. The exact Army record dates Reserve Corps entry in December 1942 and photographic-process occupations, not a specific photographer's job.",
        "Find the signed middle-name field, reserve activation and named workplace.",()),
    HART:("Hart Perry","1st Lt",H,
        "The Chicago academic records and Austrian OSS publication support the identity. A former classmate describes a prewar civic committee; the dated Park Forest housing work is postwar.",
        "Seek dated civilian work before induction and first Army-to-OSS orders. The civic participation is not evidence of a paid appointment.",
        ("hart-doew","hart-class","hart-memoir","hart-housing")),
    26:("Homer L Perry","Pvt",CF,
        "The exact-field Army comparison gives a substantively different name. The Army date and earlier job are not attributed to Homer Perry.",
        "Compare the signed jacket and original Army card before accepting the identifier or chronology.",()),
    27:("James B Perry","S/Sgt",CF,
        "Remove is an original note, not permission to delete a row. The same protected reference is used for the separate James B Peery sergeant filing, while the Army card uses Peery.",
        "Inspect both boxes and a signed contemporary cross-reference before merging or attributing the candidate service or job.",("peery",)),
    28:("James E Perry","CPC-3",U,
        "CPC-3 and E are preserved. Other James Perry records lack independently linked civilian duties or earlier employment.",
        "Find signed appointment and prior work history.",()),
    29:("John S Perry","1st Lt",H,
        "The exact Army record dates September 1942 Enlisted Reserve Corps entry and an insurance-sales group, not active-duty start, a carrier or the date of commission.",
        "Check the signed activation and commissioning dates and named civilian insurer.",()),
    30:("John T Perry","1st/2nd",U,
        "The rank field prints 1st/2nd. The padded Army comparison is empty; do not resolve the ambiguous grade by adopting a military namesake.",
        "Locate original commission, service branch and dated earlier posting.",()),
    31:("Josephine V Perry","CAF-4",U,
        "The V and CAF-4 are printed. Other civilian records do not independently link an earlier employer to the indexed woman.",
        "Find the signed full name, appointment and preceding employment.",()),
    32:("Lizzie Perry","CPC-2",U,
        "Lizzie and CPC-2 are printed. Lizzie is not necessarily Elizabeth, and the grade does not identify an earlier employer.",
        "Find original full name, duties and earlier work history.",()),
    33:("Manuel S Perry",None,H,
        "An exact Army record dates January 1946, after formal OSS dissolution. Its occupation and entry date do not establish work or military service before OSS.",
        "Locate actual wartime orders and earlier employment evidence.",("timeline",)),
    34:("Margaret Perry",None,U,
        "The index supplies no grade or middle initial. Same-name leads do not support an earlier role for this person.",
        "Get a signed name and wartime appointment before attributing any work history.",()),
    35:("Phillip P Perry",None,H,
        "The exact Army card dates January 1943 entry and stock-clerk work, not a particular store or warehouse.",
        "Find the named employer, first Army unit and OSS appointment dates.",()),
}
NOTES={18:"British",20:"Also 053",FRANCIS:"French",27:"Remove"}
M,R="name_agrees","enlisted_reserve_corps"
MATCHES={
    17:(M,"271142","057","enlistment"),HAROLD:(M,"151242","786",R),
    26:("name_conflict","240344","475","enlistment"),27:("name_conflict","190242","736","enlistment"),
    29:(M,"230942","157",R),33:(M,"170146","060","enlistment"),35:(M,"160143","138","enlistment"),
}
EMPTY=PADDED={FRANCIS,HART,30}
OCCUPATIONS={
    17:("Athletes, sports instructors and sports officials",171),
    HAROLD:("Photographic process occupations",175),
    29:("Insurance salespersons",171),35:("Stock clerks",171),
}
OLD={FRANCIS:OCC,26:CS,27:CS}
NEW={**OLD,**dict.fromkeys(OCCUPATIONS,TEMPORAL),HART:TEMPORAL}


def francis_candidate(archive):
    """Check the uniquely matching historical name/date/occupation lead, not an officer number."""
    with archive.open("rb") as handle:
        if _file_sha256(handle)!=ARMY_BULK_ARCHIVE_SHA256:
            raise ValueError("Recheck the official Army archive checksum.")
    eligible=[]
    with ZipFile(archive) as zf,zf.open(ARMY_BULK_MEMBER) as rows:
        for card in rows:
            if not card[8:13]==b"PERRY" or _field(card,41,47)!="090541":
                continue
            if _tokens(_field(card,8,32))!=["PERRY","FRANCIS"]:
                continue
            layout,nativity,birth,occupation=_card_context(card)
            eligible.append((layout,nativity,birth,occupation))
    if eligible!=[("enlistment","N2","18","414")]:
        raise ValueError("Recheck the name-and-date Francis Perry lead.")


def validate(db,archive):
    rows=list(db.execute("""SELECT source_page,source_row_number,rank_raw,archive_location,notes_raw
                            FROM source_records WHERE box_number=?""",(BOX,)))
    if len(rows)!=19 or {r[1] for r in rows}!=CASES.keys() or any(
        (r[0],*r[2:])!=(PAGE,CASES[r[1]][1],LOC,NOTES.get(r[1])) for r in rows
    ):
        raise ValueError("Recheck Box 597 coverage, grade, notes or routing.")
    twin=db.execute("""SELECT o.source_page,o.source_row_number,o.box_number,p.display_name
                       FROM source_records r JOIN source_records o ON o.serial_number_normalized=r.serial_number_normalized
                           AND o.source_record_id<>r.source_record_id
                       JOIN person_source_links l ON l.source_record_id=o.source_record_id
                       JOIN person_entities p USING(person_id) WHERE r.source_page=364 AND r.source_row_number=27""").fetchall()
    if twin!=[(362,17,593,"James B Peery")]:
        raise ValueError("Recheck the Perry/Peery shared reference.")
    items={r["row"]:r for r in compare(db,archive,PAGE,PAGE,True,True)["rows"] if r["row"] in CASES}
    if items.keys()!=MATCHES.keys()|EMPTY:
        raise ValueError("Recheck Box 597 Army comparison eligibility.")
    for k,r in items.items():
        cards=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
               for m in r["matches"]]
        if cards!=([MATCHES[k]] if k in MATCHES else []) or r["shared_identifier"]!=(k==27) or (
            r["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit")
        ):
            raise ValueError(f"Recheck Army comparison at row {k}.")
    francis_candidate(archive)


def findings(k):
    if k==FRANCIS:
        return [
            result("army","U.S. Army","Army enlistment before documented OSS service","military_assignment","high",A,
                "May 9, 1941 recorded; intermediate duty and first OSS orders not established","documented_prewar",
                "Francis Perry's reported Army entry on May 9, 1941 agrees with a matching name-and-date Army card.",
                "The day, name and civilian occupation align with the memorial profile. No exact officer-to-enlisted reference or earlier posting is yet established.",
                ("francis-army","francis-memorial"),("francis-abmc","francis-nps"),start="1941-05-09"),
            result(None,None,"Knitting occupations (Army civilian category)","unknown","medium",A,
                "Recorded at May 1941 enlistment; job dates unknown","documented_prewar",
                "The name-and-date Army card reports the knitters category, consistent with recorded civilian knit-goods work.",
                "Neither the card nor the memorial names the knitwear company. The code does not establish an exact job title.",
                ("francis-army","code-173"),("francis-memorial",),location=("New York","New York","United States")),
            result(None,None,"Hat-factory clerk (reported)","employment","medium",D,
                "Before later knitwear work and May 1941 Army entry; exact dates unknown","documented_prewar",
                "The memorial profile reports earlier clerical employment in a New York hat factory before the move to knitwear.",
                "The account does not name the factory or provide payroll or job dates.",("francis-memorial",),
                ("francis-army",),location=("New York","New York","United States"),field="unnamed"),
            result(None,None,"Journalist in Austria (reported)","unknown","medium",D,
                "Before reported relocation to the United States; exact years unknown","documented_prewar",
                "The memorial profile describes earlier journalism in Austria.",
                "The occupation is reported, but no newspaper, employing institution or job dates are identified.",
                ("francis-memorial",),("francis-nps",),location=(None,None,"Austria")),
        ]
    if k==HART:
        return [result(None,"Committee to Aid America by Aiding the Allies","Chicago civic committee participant (reported)",
            "professional_affiliation","medium",C,
            "Circa 1940 in a retrospective classmate account; exact dates not established","documented_prewar",
            "A former University of Chicago classmate describes Hart Perry participating in a local committee supporting aid to the Allies.",
            "The account places the civic involvement around 1940, but does not establish a paid position or formal title.",
            ("hart-memoir",),("hart-class",),location=("Chicago","Illinois","United States"))]
    if k not in OCCUPATIONS:
        return []
    _,raw,code,layout=MATCHES[k]
    day=historical_entry_date(raw)
    label,img=OCCUPATIONS[k]
    title="Enlisted Reserve Corps entry" if layout==R else "U.S. Army enlistment"
    timing=("The reserve card does not date activation, commissioning or OSS appointment." if layout==R
            else "The card records Army entry, not the first OSS assignment.")
    return [
        result("army","U.S. Army",title,"military_assignment","medium",A,
            f"Recorded {day}; first duty and transfer date not established","temporal_relation_uncertain",
            f"The exact name-matching Army card dates {title} to {day}.",timing,
            ("army-data","tech"),("timeline",),start=day),
        result(None,None,label+" (Army civilian category)","unknown","medium",A,
            f"Recorded {day}; dates of civilian work unknown","temporal_relation_uncertain",
            f"The Army card records civilian category {code}: {label.lower()}.",
            "The group does not identify the job title, a named employer or final civilian work.",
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
    docs=[
        dict(index_doc(idx,P,PAGE,17,BOX),locator="Printed p. 364, rows 17–35; protected fields withheld"),
        dict(army,key=P+"army-data",locator="Pinned Army file; exact and comparison-only padded fields"),
        dict(army,key=P+"francis-army",locator="Name/date/occupation lead, May 9, 1941; non-exact officer reference, protected field withheld"),
        dict(tech,key=P+"tech",locator="Army card layout, regular and reserve entry, and occupational codes"),
        source(P+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
               "COI and formal OSS dates and dissolution",A),
        *[dict(codes,key=P+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
               locator=f"Army occupation classification, PDF image {im}") for im in (171,173,175)],
        *[dict(prev[old],key=P+k) for k,old in (
            ("francis-abmc","abmc-francis-perry-b747"),("francis-memorial","us-war-memorials-francis-perry-b747"),
            ("hart-doew","doew-hart-perry-b748"),("hart-class","uchicago-class-news-hart-perry-b748"))],
        source(P+"francis-nps",FRANCIS_NPS,"OSS in Action: The Mediterranean and European Theaters",None,
            "National Park Service",None,"Paragraph on the former Austrian, Lieutenant Francis Perry of Brooklyn",A),
        source(P+"vienna-lead",VIENNA,"Memorial Book: Franz Pollak",None,"University of Vienna",None,
            "Matching age and reported original name; enrolled student record is a lead only",B),
        source(P+"hart-memoir",HART_MEMOIR,"The Student: 12. Political Science","Alfred de Grazia","Grazian Archive",None,
            "Autobiographical recollection of the Chicago committee in the passage about 1940",C),
        source(P+"hart-housing",HART_HOUSING,"Park Forest",None,"Society of Architectural Historians",None,
            "Background on postwar housing, not evidence of work before OSS",C),
        *[dict(index_doc(idx,P,page,row,box),key=P+k) for page,row,box,k in (
            (364,19,597,"charles-r"),(364,20,597,"charles-s"),(362,17,593,"peery"))],
    ]
    orgs=[existing_org(db,P+"army",ARMY_ID)]
    cases={}
    for k,(name,_,identity,match,follow,context) in CASES.items():
        cases[k]=(name,BOX,OLD.get(k,ARCHIVE),2 if k<=23 else 4,identity,NEW.get(k,ARCHIVE),
                  None,match,f"Box {BOX}, {LOC}: {follow}",
                  ("army-data",*context) if k in MATCHES or k in EMPTY else context,findings(k))
    part=assemble(db,started,completed,docs,orgs,cases,page=PAGE,prefix=P,reviewer="Before OSS: Box 597 documentary review")
    part["bundle_version"]="b1333-box597-closeout-v1"
    for d in part["sources"]:
        d["access_date"]=DATE
    # Add the primary card to the existing knit-goods claim, rather than display it twice.
    occupation=next(c for c in part["claims"] if c["key"]==P+"23-2-claim")
    old=next(c for c in prior[0]["claims"] if c["key"]=="occupation-francis-perry-knit-goods-b747")
    occupation.update(key=old["key"],claim_type="occupation")
    for attempt in part["research_attempts"]:
        k=int(attempt["key"].rsplit("-",1)[-1])
        name,_,_,match,_,_=CASES[k]
        attempt.update(query_variant_type="box597_documentary_review",research_notes=match,rejection_reasons=match,
                       query_text=f"{name}: review original index, eligible Army field and relevant earlier-work, institutional and wartime evidence.")
    for update in part["person_updates"]:
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",
                             (update["person_id"],)).fetchone()
        update["archival_review_priority"]=priority
    return part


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
