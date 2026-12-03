"""Validate Box 590 and separate Paulson's farm work and Pava's appointments."""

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

DATE, BOX, PAGE, LOC, P = "2026-12-03", 590, 360, "230/86/38/03", "b1326-p360-"
OUT = ROOT / f"research/evidence-box590-closeout_batch-1326_{DATE}.json"
PRIOR = ROOT / "research/evidence-page360-paul-pawley-review_batch-740_2026-10-04.json"
PAULSON, PAVA, PAUS = 27,35,34
U,H,CONF = "unresolved","high_confidence","confirmed"
RADIO="https://news.prairiepublic.org/podcast/dakota-datebook/2024-07-01/july-1-alf-paulson-of-crosby"
ND="https://www.veterans.nd.gov/sites/www/files/documents/resource/P.pdf#page=11"
TRUSTEES="https://ecommons.cornell.edu/bitstream/1813/23401/1/Trustees_1941_42.pdf#page=56"
STATION="https://ecommons.cornell.edu/bitstream/1813/34906/1/CUA_v34_1942_43_01.pdf#page=77"
MATCH_ALF=("The North Dakota veterans register agrees on Alf H. Paulson's exact protected reference "
           "and Army entry date. Prairie Public describes the same named soldier and December "
           "1942 entry, but gives a different birth year; its civilian narrative remains qualified.")
CASES={
    12:("Elizabeth K Patton","Caf-5",U,"CAF-5 and K are printed. Other Elizabeth Patton records lack a wartime bridge.",
        "Find the signed appointment and dated prior work.",()),
    13:("John B Patton","S/SGT",H,"The exact Army card records February 1942 and a residual managers and officials category, not an employer or first OSS appointment.",
        "Find the actual workplace and first duty orders.",()),
    14:("Mattie C Patton","Caf-2",U,"The CAF-2 grade and name do not identify an earlier employer or agency.",
        "Request the signed appointment and work history.",()),
    15:("Raymond E Patton","2nd Lt",U,"The padded comparison is empty. The E initial and officer grade differ from the adjacent Raymond A filing.",
        "Locate signed commission and preceding assignment; keep the filings separate.",("raymond-a",)),
    16:("Raymond A Patton","T-5",U,"A padded comparison reaches a name-agreeing Army card. It is a comparison-only candidate, not a verified linkage or earlier occupation.",
        "Check the signed reference and enlistment for the T-5; do not transfer the candidate date to either Raymond.",("raymond-e",)),
    17:("Elizabeth Paul",None,U,"Neither middle initial nor grade is printed. There is no signed bridge to Elizabeth M Paul or a prior workplace.",
        "Request the full signed name and dated work history; do not merge.",("elizabeth-m",)),
    18:("Elizabeth M Paul",None,U,"The M initial is printed in this separate filing. No employer or cross-reference connects it to Elizabeth Paul.",
        "Compare signed appointment and previous office records.",("elizabeth",)),
    19:("J G Paul","P-3",U,"The two printed initials and P-3 grade do not support expansion to a full name or known job.",
        "Find the signed full name and prior office.",()),
    20:("Miriam U Paul","Caf-5",U,"The U initial and grade are preserved; other Miriam Paul results lack a corroborated wartime marker.",
        "Find signed appointment, full name and earlier organization.",()),
    21:("Oscar H Paul","T/Sgt",U,"No eligible Army comparison or independently linked wartime record identifies an earlier unit.",
        "Find original enlistment, earlier duty and work history.",()),
    22:("Richard I Paul",None,U,"The printed I is retained. Professional namesakes lack an independent OSS linkage.",
        "Request the signed name, first appointment and civilian chronology.",()),
    23:("Robert W Paul",None,U,"There is no grade or eligible Army field. The British film pioneer and other namesakes have no corroborated bridge.",
        "Obtain signed full name and dates before assigning an employer.",()),
    24:("Victoria A Paul","Caf-6",U,"CAF-6 gives no predecessor department. Same-name civilian records remain unlinked.",
        "Find signed appointment and dated prior workplace.",()),
    25:("John Paulick",None,U,"Paulick is printed; other spellings are leads without independent wartime evidence.",
        "Verify the signed name, branch and predecessor dates.",()),
    26:("Joseph K Paull","1st Lt",U,"This Paull filing is separate from nearby Paul rows; there is no independent bridge to an earlier unit or employer.",
        "Obtain signed commission and predecessor orders.",()),
    PAULSON:("Alf H Paulson","T/Sgt",CONF,MATCH_ALF,
             "Find dated farm and first OSS records. Do not assign a specific predecessor unit from an initials-only roster.",("nd","radio")),
    28:("Evelyn D Paulson","Caf-5",U,"A shared surname and civilian grade establish neither a kinship nor a previous workplace.",
        "Locate signed appointment and documented previous employer.",()),
    29:("June M Paulson",None,U,"There is no rank or eligible Army comparison. Other namesakes lack a wartime link.",
        "Find the signed full name and dated prior work.",()),
    30:("Albert Pauly","Lt",U,"The bare Lt grade establishes no branch or nationality. The Belgian and Luxembourg namesakes lack an OSS bridge.",
        "Find signed commission, earliest service and work history.",()),
    31:("Walter F Pauly Jr.","2nd Lt",U,"Jr. is printed with the given name. The padded Army comparison is empty; no senior or junior's earlier role is adopted.",
        "Get the signed officer and predecessor papers.",()),
    32:("Leo Paur","Pvt",H,"The exact Army match dates January 1942 and a sales-clerks group, not a particular retailer.",
        "Find employer and initial unit or COI/OSS dates.",()),
    33:("Harold A Paus","T-5",U,"The exact Army comparison is empty; no same-surname candidate supplies an earlier job or unit.",
        "Find enlistment, full name and first transfer orders.",()),
    PAUS:("O Paus","Maj",U,"Norwegian sources identify Ole Otto Paus as an officer with wartime London duty, but do not bridge him to this initial-only filing. The 1949 brigade role does not establish OSS service.",
          "Find a contemporary cross-reference before expanding O or transferring the Norwegian officer's career.",("paus-local","paus-brigade")),
    PAVA:("Arthur A Pava","Pfc",H,"Cornell records date two distinct appointments at the same station. The exact Army card dates November 1942 entry, not the end of his civilian employment or acceptance into OSS.",
          "Find the exact employment end and transfer order; do not treat an appointment replaced before its term as confirmed duties.",("trustees","station")),
    36:("Angelo J Pavan","Pvt",H,"The exact Army match dates March 1943 and shipping and receiving clerks. It establishes no employer or first duty post.",
        "Find the actual workplace and initial Army/OSS orders.",()),
}
M="name_agrees"
MATCHES={
    13:(M,"270242","097","enlistment"),16:(M,"280340","000","enlistment"),
    PAULSON:(M,"071242","335","enlistment"),32:(M,"160142","170","enlistment"),
    PAVA:(M,"121142","992","enlistment"),36:(M,"090343","134","enlistment"),
}
EMPTY,PADDED={15,31,33},{15,16,31}
OCCUPATIONS={
    13:("Managers and officials not elsewhere classified",171),PAULSON:("Farm mechanics",172),
    32:("Sales clerks",171),36:("Shipping and receiving clerks",171),
}


def validate(db,archive):
    rows=list(db.execute("""SELECT source_page,source_row_number,rank_raw,archive_location,notes_raw
                            FROM source_records WHERE box_number=?""",(BOX,)))
    if len(rows)!=25 or {r[1] for r in rows}!=CASES.keys() or any(
        (r[0],*r[2:])!=(PAGE,CASES[r[1]][1],LOC,None) for r in rows
    ):
        raise ValueError("Recheck Box 590 coverage, grade, notes or routing.")
    for first,last in ((15,16),(17,18)):
        n=db.execute("""SELECT count(DISTINCT l.person_id)
                        FROM source_records r JOIN person_source_links l USING(source_record_id)
                        WHERE r.source_page=? AND r.source_row_number IN (?,?)""",(PAGE,first,last)).fetchone()[0]
        if n!=2:
            raise ValueError("Recheck separate filings.")
    items={r["row"]:r for r in compare(db,archive,PAGE,PAGE,True,True)["rows"] if r["row"] in CASES}
    if items.keys()!=MATCHES.keys()|EMPTY:
        raise ValueError("Recheck comparison eligibility.")
    for k,r in items.items():
        cards=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
               for m in r["matches"]]
        if cards!=([MATCHES[k]] if k in MATCHES else []) or r["shared_identifier"] or (
            r["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit")
        ):
            raise ValueError(f"Recheck Army comparison at row {k}.")
    ctx=items[PAULSON]["matches"][0]["private_card_context"]
    if (ctx["birth_year_code"],ctx["nativity_code"])!=("12","77"):
        raise ValueError("Recheck the birth-year discrepancy and birthplace context.")


def findings(k):
    if k==PAVA:
        return [result("pava-station","New York State Agricultural Experiment Station at Geneva",
                       "Part-time Investigator in Entomology","employment","high",A,
                       "Effective July 1, 1941; authorized for five months; actual work end unknown","documented_prewar",
                       "Cornell trustees approved Pava's five-month part-time appointment as an investigator in entomology at the Geneva station, effective July 1, 1941.",
                       "The authorization gives a start and planned term, not a signed final workday. The replaced seed-investigation appointment does not prove he performed that work.",
                       ("trustees",),("station",),start="1941-07-01",location=("Geneva","New York","United States"),field="named")]
    if k not in OCCUPATIONS:
        return []
    _,raw,code,_=MATCHES[k]
    day=historical_entry_date(raw)
    label,img=OCCUPATIONS[k]
    prior=k==PAULSON
    basis="documented_prewar" if prior else "temporal_relation_uncertain"
    roles=[
        result("army","U.S. Army","U.S. Army enlistment","military_assignment","high" if prior else "medium",A,
               f"Recorded {day}; first unit and transfer date not established",basis,
               (f"The matching Army card and North Dakota veterans register record entry on {day}; Prairie Public describes his later OSS service."
                if prior else f"The exact name-matching Army card dates entry to {day}."),
               "Army entry does not establish the specific predecessor unit, subsequent posting dates or an immediate transfer to OSS.",
               ("army-data","nd") if prior else ("army-data","tech"),("radio",) if prior else ("timeline",),start=day),
        result(None,None,label+" (Army civilian category)","unknown","medium",A,
               f"Recorded {day}; dates of civilian work unknown",basis,
               f"The Army record gives civilian category {code}: {label.lower()}.",
               "The category does not identify the exact duties, workplace or a final civilian employer.",
               ("army-data",f"code-{img}"),("tech",)),
    ]
    if prior:
        roles.append(result(None,None,"Worked on family farm (reported)","unknown","medium",C,
            "Reported before December 1942 Army entry; precise farm-work dates unverified","documented_prewar",
            "Prairie Public describes Paulson working on a family farm in Divide County before Army service.",
            "The month and year of Army entry agree, but the broadcast gives a different birth year. The farm-mechanics category does not prove the farm, his specific duties, ownership or paid employment.",
            ("radio",),("army-data","nd","code-172"),location=(None,"North Dakota","United States")))
    return roles


def revise_prior(part,prior):
    ps=next(c for c in prior["claims"] if c["key"]=="identity-alf-h-paulson-b740")
    part["claims"].append(dict(ps,
        claim_text="The original Army card and North Dakota veterans register confirm the indexed Alf H. Paulson.",
        evidence_excerpt=None,evidence_paraphrase="The name, protected reference and December 1942 date agree.",
        identity_match_assessment=MATCH_ALF,match_notes=MATCH_ALF,claim_confidence="confirmed",
        temporal_assessment="Army entry is dated; an exact preceding unit and OSS transfer date are not established.",
        sources=[dict(source_key=P+k) for k in ("index","army-data","nd")]))
    job=next(a for a in prior["affiliations"] if a["key"]=="arthur-pava-cornell-employment-b740")
    claim=next(c for c in prior["claims"] if c.get("affiliation_key")==job["key"])
    stmt=("The Geneva station's annual report names Pava as temporary Assistant in Research in Entomology, "
          "effective May 15, 1942. This is his latest documented civilian employment before Army entry.")
    timing=("The annual report gives the appointment's effective date, not his last workday. Earlier part-time work "
            "at the same station is separately recorded. This does not establish a direct transfer from the station to OSS.")
    part["affiliations"].append(dict(job,organization_key=P+"pava-station",
        role_title="Temporary Assistant in Research (Entomology)",start_date="1942-05-15",
        date_precision="Effective date of the temporary appointment; employment end unknown",research_notes=timing))
    part["claims"].append(dict(claim,claim_text=stmt,evidence_paraphrase=stmt,temporal_assessment=timing,
        sources=[dict(source_key=P+"station"),dict(source_key=P+"pava-obit",support_type="context_only"),
                 dict(source_key=P+"army-data",support_type="context_only")]))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate(db,archive)
    prior=json.loads(PRIOR.read_text(encoding="utf-8"))
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,P,PAGE,12,BOX),locator="Printed p. 360, rows 12–36; protected fields withheld"),
        dict(army,key=P+"army-data",locator="Pinned Army file; exact and comparison-only padded fields"),
        dict(tech,key=P+"tech",locator="Army card layout, nativity, dates and occupation groups"),
        source(P+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,"Formal OSS dates",A),
        *[dict(codes,key=P+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
               locator=f"Army occupation classification, PDF image {im}") for im in (171,172)],
        source(P+"nd",ND,"North Dakota military service register: Alf H. Paulson",None,
               "North Dakota Department of Veterans Affairs",None,"PDF image 11; service reference checked, not reproduced",A),
        source(P+"radio",RADIO,"July 1: Alf Paulson of Crosby",None,"Prairie Public / Dakota Datebook","2024-07-01",
               "Transcript on farm work and Army entry; birth year disagrees with the military records",C),
        source(P+"trustees",TRUSTEES,"Cornell trustees minutes, 1941–42","Cornell University Board of Trustees",
               "Cornell University Library","1941","PDF image 56; July 1941 Geneva station appointment",A),
        source(P+"station",STATION,"New York State Agricultural Experiment Station annual report",None,
               "Cornell University Library","1942","PDF image 77, Staff Changes, Appointments; Pava's May 15 entry",A),
        dict(next(s for s in prior["sources"] if s["key"]=="pava-obituary-b740"),key=P+"pava-obit"),
        source(P+"paus-local","https://lokalhistoriewiki.no/wiki/Ole_Paus_(1910%E2%80%932003)",
               "Ole Paus (1910–2003)",None,"Lokalhistoriewiki / National Library of Norway",None,
               "Military biography of Ole Otto Paus; lead only; no OSS linkage",C),
        source(P+"paus-brigade","https://tysklandsbrigaden.no/Publikasjonar/Brigadebok/Brigade501.html",
               "Brigade 501 history",None,"Tysklandsbrigaden historical site",None,
               "1949 staff paragraph naming Major Ole Paus; later service only",C),
        *[dict(index_doc(idx,P,PAGE,r,BOX),key=P+k) for r,k in ((15,"raymond-e"),(16,"raymond-a"),(17,"elizabeth"),(18,"elizabeth-m"))],
    ]
    station_id,=db.execute("""SELECT a.organization_id FROM affiliations a
                              JOIN person_source_links l USING(person_id) JOIN source_records r USING(source_record_id)
                              WHERE r.source_page=? AND r.source_row_number=? AND a.last_civilian_pre_service=1
                              AND a.organization_name_as_found='New York State Agricultural Experiment Station at Geneva'""",
                           (PAGE,PAVA)).fetchone()
    orgs=[existing_org(db,P+"army",ARMY_ID),existing_org(db,P+"pava-station",station_id)]
    packed={}
    for k,(name,_,identity,match,follow,context) in CASES.items():
        old="verified_employer_found" if k==PAVA else ARCHIVE
        status="occupation_only_found" if k==PAULSON else TEMPORAL if k in OCCUPATIONS else old
        packed[k]=(name,BOX,old,4 if k==PAULSON else 2,identity,status,None,match,f"Box {BOX}, {LOC}: {follow}",
                   ("army-data",*context) if k in MATCHES or k in EMPTY else context,findings(k))
    part=assemble(db,started,completed,docs,orgs,packed,page=PAGE,prefix=P,reviewer="Before OSS: Box 590 documentary closeout")
    part["bundle_version"]="b1326-box590-closeout-v1"
    for s in part["sources"]:
        old=next((d for d in prior["sources"] if d["stable_url"]==s["stable_url"]),None)
        s["access_date"]=old["access_date"] if old else DATE
    revise_prior(part,prior)
    for attempt in part["research_attempts"]:
        k=int(attempt["key"].rsplit("-",1)[-1])
        name,_,_,match,_,_=CASES[k]
        attempt.update(query_variant_type="box590_closeout",research_notes=match,rejection_reasons=match,
                       query_text=f"{name}: original grade and routing; eligible Army field; cited archival and institutional evidence as applicable.")
    for update in part["person_updates"]:
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(update["person_id"],)).fetchone()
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
