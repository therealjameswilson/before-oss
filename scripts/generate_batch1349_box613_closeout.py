"""Box 613: separate the Portolos records and date Army and civilian evidence."""
from __future__ import annotations

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _verified_scan
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, PAGE, BOX, LOCATION = "2026-12-05", 374, 613, "230/86/38/06"
PREFIX = "b1349-box613-374-"
OUT = ROOT / f"research/evidence-box613-closeout_batch-1349_{DATE}.json"
U, H, CONF, X, PR = "unresolved","high_confidence","confirmed","conflicting","probable"
CON, ID = "conflicting_sources","needs_identity_review"
EARLY, UNCERTAIN = "documented_prewar","temporal_relation_uncertain"
ENTRY, RESERVE = "enlistment","enlisted_reserve_corps"
PORTO, GEORGIOS, WILLIAM, POSELEY = 17,19,20,23
ARMY = {
    14: ("251142","1942-11-25","525","Carpenters",174,RESERVE,"PORTER PAUL R"),
    16: ("150742","1942-07-15","226","Cooks, except private family",172,ENTRY,"PORTNER FLOYD C"),
    PORTO: ("030241","1941-02-03","126","Paymasters, payroll clerks and timekeepers",171,ENTRY,"PORTO GEORGE J"),
    GEORGIOS: ("121042","1942-10-12","226","Cooks, except private family",172,ENTRY,"PORTOLOSTGEORGIOS P"),
    WILLIAM: ("121042","1942-10-12","071","Hotel and restaurant managers",171,ENTRY,"PORTOLOS BILL S"),
    21: ("090343","1943-03-09","227","Waiters and waitresses, except private family",172,ENTRY,"PORTOULAS GEORGE A"),
    22: ("090443","1943-04-09","170","Sales clerks",171,RESERVE,"PORYZEES ALEXANDER C"),
}
SHORT_NO_HIT = {10,12,15}
CONFLICTS = {11:"PORZER LEE",24:"POSEY NORMAN M"}
HIST_KEY = "87th-1945"
UNRESOLVED_87TH = (
    "The regiment history places Bill Portolos in Company C in April 1945, after the 1944 OSS service documented "
    "for the same variant. No source dates an earlier Company C assignment or proves it preceded his OSS entry."
)
PROBES = {
    10:'"Hubert H Porter" "Office of Strategic Services" wartime; "Hubert H Porter" military 1944 OR 1943 commissioned',
    11:'"Lee Porter" "Office of Strategic Services" 1942 1943; "Lee Porzer" Army WWII',
    12:'"Lester W Porter" "Office of Strategic Services"',
    13:'"Mary H Porter" "Office of Strategic Services" 1942 occupation; "Mary H Porter" OSS secretary 1943 1944 site:cia.gov OR site:archives.gov',
    14:'"Paul R Porter" "Office of Strategic Services" Army 1941 occupation; "Paul R Porter" 1940 1941 1942 metal OR manufacturing',
    15:'"Phil R Porter" "Office of Strategic Services"; "Phil R Porter" military 1943 OR 1944 prewar',
    16:'"Floyd C Portner" OSS prewar work; "Floyd C Portner" "cook" 1930 OR 1940; "Floyd C Portner" "PORTNER" 1904 full name WWII Maryland grave VA',
    PORTO:'"George J Porto" "Office of Strategic Services" prewar work; "George J Porto" "payroll" 1940',
    18:'"Joseph A Porto" "Office of Strategic Services"',
    GEORGIOS:'"Georgios P Portolos" OSS before war work Greek; "Georgios Portolos" cook 1913 1942',
    WILLIAM:'"William Portolos" OSS Camp Hale before war work; "Bill Portolos" OSS 1944 Greece "1945" Army 87th; "William Portolos" "restaurant" OR "hotel" 1938 1940 1942',
    21:'"George A Portoulas" "Office of Strategic Services"; "George Portoulas" 122nd WWII "Camp Carson" Greek Battalion',
    22:'"Alexander C Poryzees" OSS prewar occupation; "Alexander Poryzees" "Greek Battalion" roster U.S. Army 122nd',
    POSELEY:'"James A Poseley" OSS WWII prewar job; "James A Poseley" North Dakota aircraft Pacific WWII',
    24:'"Monan M Posey" OSS Army WWII; "Monan Posey" OR "Norman M Posey" "OSS" biography',
}
CASES = {
    10:("Hubert H Porter",U,ARCHIVE,
        "The padded-field Army comparison gives no hit. Exact-name officer searches did not identify an OSS appointment and earlier job together.",
        "Compare the original reference and full name against an individual service or civilian appointment.",("army-data",)),
    11:("Lee Porter",X,CON,
        "An exact protected field gives Lee Porzer in the Army data. The alternate spelling is unsupported by an individual OSS record or a second identifier; the earlier conflict is retained.",
        "Compare the original card and both names in the jacket. Do not import the candidate's prior work or dates.",("army-data",)),
    12:("Lester W Porter",U,ARCHIVE,
        "The shortened field produces no Army comparison match. Same-name results do not jointly establish the middle initial and wartime assignment.",
        "Recover the original field, grade, and dated first assignment before attributing other records.",("army-data",)),
    13:("Mary H Porter",U,ARCHIVE,
        "The unnumbered civilian-era index name has no independently linked wartime appointment. The exact-name search does not establish a previous employer.",
        "Read the signed personnel form for a fuller name, work dates, and an independent period corroborator.",()),
    14:("Paul R Porter",H,TEMPORAL,
        "The exact name and protected field support November 1942 Enlisted Reserve Corps entry and a carpentry category. Exact-name search results did not identify the employer or prove that a public-official namesake was this person.",
        "Verify activation, the first OSS date, and any named carpentry employer or self-employment.",()),
    15:("Phil R Porter",U,ARCHIVE,
        "The padded field produces no Army comparison match. No evidence makes this row and the neighboring Paul R Porter row the same person.",
        "Use the signed records to check Phil, Philip and Phillip variants without borrowing the other Porter's career.",("army-data",)),
    16:("Floyd C Portner",H,TEMPORAL,
        "The exact linked July 1942 Army card gives the cooks outside private households category. Period-name and local-history leads did not identify a corroborated employer.",
        "Find the named kitchen or employer and the personal OSS start; avoid inferring a military cook role from a civilian code.",()),
    PORTO:("George J Porto",H,TEMPORAL,
        "An exact protected Army record dates enlistment to February 1941, before OSS existed. The payroll and timekeeping group does not specify which job or employer.",
        "Find the first posting, signed OSS transfer and the named civilian workplace; keep the similar Porto filing separate.",()),
    18:("Joseph A Porto",U,ARCHIVE,
        "The unnumbered name and search candidates are not an independent identification. Nearby George J Porto has a different name and a separately matched Army card.",
        "Identify the full name and dated appointment from the original jacket before investigating a specific employer.",()),
    GEORGIOS:("Georgios P Portolos",CONF,TEMPORAL,
        "The prior audited OSS roster and index link the exact individual by protected field. The same nonshared field and fused Army surname/given-name sequence identify the October 1942 card's cooks category. The second Portolos is a distinct person.",
        "Recover original Army image, first posting and transfer order; verify a named civilian kitchen. Do not silently correct the Army transcription.",("elia-oss-roster-b768","greek-group")),
    WILLIAM:("William Portolos",CONF,TEMPORAL,
        "The previously verified official roster uses Bill for the indexed William on the same protected field. His Army bulk card also says Bill but includes an additional initial. The 1945 unit account dates Company C after a documented 1944 OSS posting; it cannot establish pre-OSS service in that unit.",
        "Seek the original card, verify the additional initial, and find the transfer order and the named hotel or restaurant. Keep Company C out of the pre-OSS chronology.",("elia-oss-roster-b768","greek-group",HIST_KEY,"denver-10th-mountain-b768")),
    21:("George A Portoulas",H,TEMPORAL,
        "The exact card supports the March 1943 date and the waiters outside private households category. It does not explain Also 058, establish service in the 122nd Battalion, or name a workplace.",
        "Read the full cross-reference, first posting order and civilian employment record; distinguish Portoulas from the Portolos filings.",()),
    22:("Alexander C Poryzees",CONF,TEMPORAL,
        "The exact card gives an April 1943 reserve entry and sales clerks category; the previously reviewed OSS roster confirms individual identity. Group recruitment history alone does not establish his reserve activation or pre-OSS regiment.",
        "Locate the release to active duty, full transfer documentation and a named civilian shop or employer.",("elia-oss-roster-b768",)),
    POSELEY:("James A Poseley",PR,ID,
        "North Dakota's official exact-name entry records April 1943 Army entry in Fargo and notes a Pacific posting. Its separate Army reference and service details do not link this unnumbered OSS filing or explain Also 365; the plausible lead stays qualified.",
        "Find Box 613's alternate reference and first posting, then compare the same person on more than a name.",("poseley-nd",)),
    24:("Monan M Posey",X,CON,
        "The same protected field gives Norman M Posey in Army data. A similar given name and the indexed sergeant rank are insufficient to resolve the conflict.",
        "Read the original index source and Army image, compare commissions or transfer documents, and retain the printed spelling.",("army-data",)),
}


def check_scope(db,archive):
    rows=db.execute("SELECT source_row_number FROM source_records WHERE box_number=? AND source_page=? ORDER BY 1",(BOX,PAGE))
    if [r for r, in rows]!=list(range(10,25)) or set(CASES)!=set(PROBES):
        raise ValueError("Box 613 index scope changed.")
    indexed, review=plan(db,PAGE,PAGE,True)
    people={r: v for r,v in review.items() if v["row"] in CASES}
    if {v["row"] for v in people.values()}!=set(ARMY)|SHORT_NO_HIT|set(CONFLICTS):
        raise ValueError("Box 613 candidate membership changed.")
    for v in people.values():
        expected="seven_digit_zero_padded_lead" if v["row"] in SHORT_NO_HIT else "exact_eight_digit"
        if (v["comparison_basis"],v["shared_identifier"])!=(expected,False):
            raise ValueError(f"Changed protected-field basis at row {v['row']}.")
    idx={f:[v for v in vs if (v.source_record_id,v.person_id) in people]
         for f,vs in indexed.items() if any((v.source_record_id,v.person_id) in people for v in vs)}
    matches,*_=_verified_scan(archive,idx,ARMY_BULK_SHA256)
    seen={}
    for m in matches:
        row=people[m.source_record_id,m.person_id]["row"]
        if row in seen:
            raise ValueError(f"Multiple Army cards at row {row}.")
        seen[row]=m
    if set(seen)!=set(ARMY)|set(CONFLICTS):
        raise ValueError("Box 613 matching cards changed.")
    for row,m in seen.items():
        if row in CONFLICTS:
            if (m.alignment,m.army_name)!=("name_conflict",CONFLICTS[row]):
                raise ValueError(f"Recheck name conflict at row {row}.")
            continue
        raw,_,code,_,_,layout,name=ARMY[row]
        alignment="name_conflict" if row in (GEORGIOS,WILLIAM) else "name_agrees"
        if (m.alignment,m.entry_date_code,m.occupation_code,m.card_layout,m.army_name)!=(alignment,raw,code,layout,name):
            raise ValueError(f"Box 613 reviewed card changed at row {row}.")


def roles(row):
    if row not in ARMY:
        return []
    _,day,code,label,image,layout,_=ARMY[row]
    basis=EARLY if row==PORTO else UNCERTAIN
    title="Enlisted Reserve Corps entry" if layout==RESERVE else "U.S. Army enlistment"
    note=("Reserve entry is not activation or a dated OSS posting." if layout==RESERVE else
          "The card supplies Army entry, not the first unit or an individual OSS transfer date.")
    extra=("elia-oss-roster-b768",) if row in (GEORGIOS,WILLIAM,22) else ()
    card_note={
        GEORGIOS:"The prior documented OSS identity bridge corroborates the unusual name with a fused Army field.",
        WILLIAM:"The protected field and confirmed Bill variant match; the additional Army initial is unresolved.",
    }.get(row)
    return [
        result("army","U.S. Army",title,"military_assignment","high" if row==PORTO else "medium",A,
               "day",basis,f"The linked Army card records {title} on {day}.",
               " ".join(x for x in (note,card_note) if x),("army-data","tech"),extra,start=day),
        result(None,None,label+" (Army civilian category)","unknown","medium",A,"unknown",basis,
               f"The linked Army card gives civilian category {code}: {label}.",
               "The field does not name an employer, prove a specific position or show how long it was held.",
               ("army-data",f"code-{image}"),("tech",*extra)),
    ]


def reclassify_87th(bundle,old,db):
    """Retain the existing cited affiliation in private review, not in pre-OSS exports."""
    a=next(x for x in old["affiliations"] if x["key"]=="william-portolos-10th-mountain-b768")
    assert db.execute("SELECT count(*) FROM affiliations WHERE person_id=? AND role_title='unit member'",(a["person_id"],)).fetchone()[0]==1
    bundle["affiliations"].append(dict(a,organization_key=PREFIX+"army",country="Italy",
        date_precision="Attested April 1945; beginning and end of posting are not established",
        publication_status="needs_review",research_notes=UNRESOLVED_87TH))
    old_claim=next(x for x in old["claims"] if x["key"]=="assignment-william-portolos-b768")
    bundle["claims"].append(dict(old_claim,
        claim_text="The 87th Mountain Infantry history identifies Bill Portolos in Company C in Italy in April 1945.",
        evidence_excerpt=None,evidence_paraphrase="The original unit history and the Denver roster agree on Company C; only the history dates that service.",
        publication_status="needs_review",temporal_assessment=UNRESOLVED_87TH,
        sources=[dict(source_key=PREFIX+HIST_KEY),dict(source_key=PREFIX+"greek-group",support_type="context_only"),
                 *[r for r in old_claim["sources"] if r["source_key"]=="denver-10th-mountain-b768"],
                 dict(source_key="elia-oss-roster-b768",support_type="context_only")]))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes research.")
    db.execute("PRAGMA temp_store=MEMORY")
    check_scope(db,archive)
    idx,army,tech,codes=official()
    older=json.loads((ROOT/"research/evidence-page374-porfiris-posey-review_batch-768_2026-10-13.json").read_text(encoding="utf-8"))
    archived=[d for d in older["sources"] if d["key"] in {"elia-oss-roster-b768","denver-10th-mountain-b768"}]
    docs=[
        dict(index_doc(idx,PREFIX,PAGE,10,BOX),locator="Printed p. 374, rows 10–24; protected fields withheld"),
        dict(army,key=PREFIX+"army-data",locator="Box 613 protected-field comparison and verified Army card occupation field"),
        dict(tech,key=PREFIX+"tech",locator="Army entry, reserve layout and civilian-classification fields"),
        *[dict(codes,key=PREFIX+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
               locator=f"Physical codebook image {img}") for img in (171,172,174)],
        source(PREFIX+HIST_KEY,"https://10thmtndivdesc.org/wp-content/uploads/2024/01/87thhistory.pdf#page=102",
               "1945 History of the 87th Mountain Infantry, Italy, 3 January 1945 – 14 August 1945",
               "87th Mountain Infantry Regiment","10th Mountain Division Descendants (digital copy)",None,
               "Printed p. 95, Company C; April 1945 service in Italy, not a pre-OSS transfer order",A),
        source(PREFIX+"greek-group","https://www.anamniseis.net/dodekanisioi-sto-elliniko-tagma-tis-amerikis-kai-sto-office-of-strategic-services/",
               "Δωδεκανήσιοι στο Ελληνικό Τάγμα της Αμερικής και στο Office of Strategic Services",
               "Manolis Kassotis","Anamniseis",None,"Group VI listing (July 1944) names Bill and Georgiios P. separately; secondary chronology only",C),
        source(PREFIX+"poseley-nd","https://www.veterans.nd.gov/sites/www/files/documents/resource/P.pdf#page=54",
               "North Dakota military service roster, surnames P","State of North Dakota","North Dakota Department of Veterans Affairs",None,
               "PDF image 54, James A. Poseley; plausible exact-name candidate, no OSS identifier bridge",A),
        *[dict(d,key=PREFIX+d["key"]) for d in archived],
    ]
    records={}
    for row,(name,identity,status,assessment,follow,ctx) in CASES.items():
        old_status=CON if row in CONFLICTS else ARCHIVE
        records[row]=(name,BOX,old_status,5 if row==22 else 3,identity,status,None,assessment,
                      f"Box {BOX}, {LOCATION}: {follow}",ctx,roles(row))
    bundle=assemble(db,started,completed,docs,[existing_org(db,PREFIX+"army",ARMY_ID)],records,
                    page=PAGE,prefix=PREFIX,reviewer="Before OSS: Box 613 documentary review")
    for d in bundle["sources"]:
        d["access_date"]=next((r["access_date"] for r in archived if PREFIX+r["key"]==d["key"]),DATE)
    for attempt in bundle["research_attempts"]:
        row=int(attempt["key"].rsplit("-",1)[-1])
        attempt.update(query_text=PROBES[row],query_variant_type="box613_documentary_review",
                       research_notes=CASES[row][3],rejection_reasons=CASES[row][3])
    for update in bundle["person_updates"]:
        update["archival_review_priority"],update["manual_review_required"]=db.execute(
            "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",
            (update["person_id"],)).fetchone()
    reclassify_87th(bundle,older,db)
    bundle["sources"].extend(archived)
    return bundle


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
