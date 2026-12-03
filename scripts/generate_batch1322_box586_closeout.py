"""Recheck Box 586 and separate Parkin's documented posts from contested sequencing."""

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
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX, LOC = "2026-12-03", 586, "230/86/38/02"
OUT = ROOT / f"research/evidence-box586-closeout_batch-1322_{DATE}.json"
PRIOR = ROOT / "research/evidence-instructors-and-fieldcraft-pathways_batch-030_2026-07-29.json"
NPS = "https://www.nps.gov/articles/instructing-for-dangerous-missions.htm"
FRAT = "https://www.phikappapsiarchive.com/wp-content/uploads/2012/03/1957-58_vol78_no1-4.pdf#page=269"
GETTYS = "https://www.phikappapsi.com/wp-content/uploads/2019/06/1937-38_vol58_no1-4.pdf#page=274"
ROSTER = "https://www.phikappapsi.com/wp-content/uploads/2019/06/1941-42_vol62_no1-4.pdf#page=318"
U,H,CF,CS = "unresolved","high_confidence","conflicting","conflicting_sources"
PARKES, PARKIN = 35807,35808
CASES = {
    35742:("Frank B Parker","M/Sgt",U,
           "The candidate is reached only after adding a leading zero. Its September 1945 date does not establish a wartime predecessor or identify this filing.",
           "Obtain signed wartime personnel and Army records rather than assigning a comparison-only card.",()),
    35743:("Franklin P Parker","Cpl",H,
           "The exact nonshared Army card matches the name and dates April 1944 entry. Its printing/publishing category is broad and gives no publication, press or job title.",
           "Find a named printing or publishing employer and the first OSS orders.",()),
    35744:("Harold K Parker","2nd Lt",U,
           "The lieutenant's printed name and grade do not establish a bridge to the conflicting historical Parker candidates or to any specific earlier military unit.",
           "Request the officer's commission record, full name and transfer chronology.",()),
    35745:("Henry S Parker","Pfc",H,
           "The nonshared exact Army match dates July 1943 entry and records a paper-and-pulp manufacturing category, not a named mill or workplace.",
           "Identify the mill or other employer and the first Army-to-OSS posting.",()),
    35746:("Hilda B Parker","Caf-7",U,
           "CAF-7 and the indexed initial do not establish a named agency or earlier employer; other Hilda Parker records lack a service bridge.",
           "Obtain the original civilian appointment and signed work history.",()),
    35801:("James C Parker","Cpl",H,
           "The exact nonshared Army match dates September 1942 entry and lists the office machine operators group. It does not identify the machine, office or employer.",
           "Find a signed job history, first posting and dated OSS transfer.",()),
    35802:("Margie M Parker","Caf-7",U,
           "Margie as indexed is not necessarily Margaret. Directory and employment leads lack the signed name or wartime corroborators.",
           "Find the original appointment, full name and prior dated work.",()),
    35803:("Mary K Parker","Caf-4",U,
           "The name and CAF-4 grade do not resolve the multiple Mary Parker candidates. No dated job is attributed from a name alone.",
           "Find additional identity markers in the original civilian file and request the preceding workplace.",()),
    35804:("Morris M Parker",None,U,
           "The print has no grade or protected Army field. Candidate civilian and government records do not directly connect to the filed person.",
           "Find the signed full name, organizational context and predecessor dates.",()),
    35805:("Pierre E Parker","Pfc",H,
           "The exact nonshared Army record dates September 1943 entry. The residual professional group does not specify a profession, employer or university.",
           "Find the original profession and employer and the first Army/OSS orders.",()),
    35806:("William N Parker","Capt",U,
           "The padded comparison is empty; historical military and civilian namesakes lack a corroborated captain's identity or OSS reference.",
           "Obtain original officer number, full name and signed orders, then distinguish the candidates.",()),
    PARKES:("Lester Parkes",None,CF,
           "Pfc is printed in the middle-initial column; rank is blank. Two matching-name Army entries share the protected field with the separate Robert L Miller filing. Neither Army entry is assigned to Parkes or used to add a middle name.",
           "Review both signed files and the original card images before attributing either occupation or military chronology.",("miller",)),
    PARKIN:("Charles M Parkin Jr.","Lt Col",H,
           "NPS identifies the same engineer, instructor and OSS officer as the fraternity profile. The institutional and fraternity narratives differ on the sequence between Fort Belvoir, reported training in England and the first OSS role. The conflict concerns timing, not identity.",
           "Locate signed Fort Belvoir, England and COI/OSS transfer orders. Keep Fort Belvoir teaching and Penn State education separate from the unresolved immediate transition.",("nps","frat","gettys","frat-roster")),
    35809:("Samuel H Parkins","Maj",U,
           "Parkins is a separate spelling and filing from Parkin. The grade does not link this major to Parkin's earlier teaching or to another person with similar initials.",
           "Obtain signed full name, commission record and prior service; do not fold into Parkin.",()),
    35810:("Robert P Parkinson","Pfc",H,
           "The exact nonshared Army card records June 1942 reserve entry and a group for bakery-products production other than the separately named bakers. It does not identify an active-duty start, job title or bakery.",
           "Verify his signed employer, reserve activation, and first OSS transfer.",()),
    35811:("Winston U Parkman",None,U,
           "Winston U is legible with no grade or protected Army field. Similar names do not supply a military or employment bridge.",
           "Request the signed full name, affiliation and date of appointment.",()),
    35812:("Don L Parks","1st Lt",U,
           "Printed Don L is not necessarily Donald L. The padded Army comparison is empty and the lieutenant's earlier civilian or military identity is not established.",
           "Locate the first lieutenant's signed appointment and named predecessor.",()),
    35813:("Paul S Parlati","Pvt",U,
           "The exact protected Army comparison is empty. Same-name military and civilian leads cannot identify the private's earlier work.",
           "Check the signed enlistment and appointment records for period, branch and employer.",()),
}
M="name_agrees"
MATCHES = {
    35742: [(M,"200945","499","enlistment")],
    35743: [(M,"210444","449","enlistment")],
    35745: [(M,"020743","441","enlistment")],
    35801: [(M,"110942","125","enlistment")],
    35805: [(M,"020943","039","enlistment")],
    PARKES: [(M,"131142","992","enlisted_reserve_corps")]*2,
    35810: [(M,"270642","402","enlisted_reserve_corps")],
}
EMPTY,PADDED={35806,35812,35813},{35742,35806,35812}
OCCUPATIONS = {
    35743:("Printing and publishing occupations not elsewhere classified",173),
    35745:("Paper and pulp manufacturing occupations",173),
    35801:("Office machine operators",171),
    35805:("Professional occupations not elsewhere classified",171),
    35810:("Bakery-products production occupations not elsewhere classified",173),
}


def validate(db,archive):
    rows=list(db.execute("""SELECT source_page*100+source_row_number,rank_raw,archive_location,notes_raw,
                             middle_initial_raw FROM source_records WHERE box_number=?""",(BOX,)))
    if len(rows)!=18 or {r[0] for r in rows}!=CASES.keys() or any(r[1:4]!=(CASES[r[0]][1],LOC,None) for r in rows):
        raise ValueError("Recheck source coverage, grade or routing.")
    if next(r[4] for r in rows if r[0]==PARKES)!="Pfc":
        raise ValueError("Recheck Parkes's displaced grade.")
    peer=db.execute("""SELECT r.source_page,r.source_row_number,p.display_name
        FROM source_records r JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        WHERE r.serial_number_normalized=(SELECT serial_number_normalized FROM source_records
             WHERE source_page=358 AND source_row_number=7) AND r.source_page*100+r.source_row_number<>?""",(PARKES,)).fetchall()
    if len(peer)!=1 or peer[0][2]!="Robert L Miller":
        raise ValueError("Recheck shared protected field and separate filing.")
    items={r["page"]*100+r["row"]:r for r in compare(db,archive,357,358,True,True)["rows"]
           if r["page"]*100+r["row"] in CASES}
    if items.keys()!=MATCHES.keys()|EMPTY:
        raise ValueError("Recheck comparison eligibility.")
    for k,r in items.items():
        cards=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
               for m in r["matches"]]
        if cards!=MATCHES.get(k,[]) or r["shared_identifier"]!=(k==PARKES) or (
            r["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit")
        ):
            raise ValueError(f"Recheck Army comparison at {k}.")
    return peer[0][:2]


def findings(k):
    if k==PARKIN:
        return [
            result("lancaster","Lancaster (Pa.) High School","High school student","student","medium",C,
                   "Reported graduation in 1935; original school records not inspected","documented_prewar",
                   "The fraternity profile says Parkin graduated from Lancaster High School in 1935.",
                   "The named 1958 profile gives this year; independent enrollment and graduation records are unexamined.",
                   ("frat",),("nps",),end="1935",location=("Lancaster","Pennsylvania","United States")),
            result("gettysburg","Gettysburg College","Engineering student","student","high",C,
                   "Reported 1936 entry and 1938 transfer to Penn State; no Gettysburg degree claimed","documented_prewar",
                   "The 1958 alumni profile places Parkin at Gettysburg College from 1936 until transferring in 1938. The fraternity's contemporary Gettysburg chapter report mentions Parkin.",
                   "The contemporary report corroborates attendance context, not exact registration dates. Student status is not employment.",
                   ("frat",),("gettys","nps"),start="1936",end="1938",location=("Gettysburg","Pennsylvania","United States")),
        ]
    if k not in OCCUPATIONS:
        return []
    _,raw,code,layout=MATCHES[k][0]
    day=historical_entry_date(raw)
    title="Army Enlisted Reserve Corps entry" if layout=="enlisted_reserve_corps" else "U.S. Army enlistment"
    label,image=OCCUPATIONS[k]
    basis="temporal_relation_uncertain"
    return [
        result("army","U.S. Army",title,"military_assignment","medium",A,
               f"Recorded {day}; initial active duty, unit and transfer not established",basis,
               f"The exact name-matching Army card records {title.lower()} on {day}.",
               "This card does not identify the first active-duty unit or establish the date or direction of the OSS transfer.",
               ("army-data","tech"),("timeline",),start=day),
        result(None,None,label+" (Army civilian category)","unknown","medium",A,
               f"Category recorded {day}; work dates unknown",basis,
               f"The Army record carries civilian category {code}: {label.lower()}.",
               "The category does not identify an exact job title or employer and does not establish employment immediately before service.",
               ("army-data",f"code-{image}"),("tech",)),
    ]


def parkin_revisions(part,prefix,prior):
    # Keep both existing affiliation IDs; add the more specific dates and separate out the timing conflict.
    prior_sources={s["key"]:s for s in prior["sources"]}
    affiliations=[a for a in prior["affiliations"] if a["key"].startswith("charles-parkin-")]
    source_keys=set()
    for aff in affiliations:
        part["organizations"].append(next(o for o in prior["organizations"] if o["key"]==aff["organization_key"]))
        claim=next(c for c in prior["claims"] if c.get("affiliation_key")==aff["key"])
        source_keys.update(x["source_key"] for x in claim["sources"])
        if aff["relationship_type"]=="student":
            precision="Transfer reported in 1938; engineering degree in 1940"
            timing="The fraternity profile dates the transfer and degree; NPS confirms the engineering and ROTC background. This was study, not employment."
            prose="Parkin studied engineering and participated in ROTC at Penn State. The fraternity profile dates his arrival to 1938 and engineering degree to 1940."
            updated=dict(aff,start_date="1938",end_date="1940",date_precision=precision,research_notes=timing)
        else:
            precision="Reported Fort Belvoir arrival July 1940; NPS describes approximately one year teaching; exact teaching dates and next posting unsettled"
            timing="The Corps of Engineers School assignment is supported. The two narratives differ on the immediate predecessor to OSS, so the Fort Belvoir role is not counted as immediate."
            prose="The National Park Service records Parkin teaching at the Corps of Engineers School at Fort Belvoir. The alumni account dates his arrival there to July 1940."
            updated=dict(aff,start_date=None,end_date=None,date_precision=precision,research_notes=timing,
                         immediate_pre_oss=False,pre_oss_temporal_basis="documented_prewar",claim_confidence="high")
        part["affiliations"].append(updated)
        revision=dict(claim,claim_type="other_pre_oss_affiliation",claim_confidence="high",claim_text=prose,
                      evidence_paraphrase=prose,temporal_assessment=timing,
                      sources=claim["sources"]+[dict(source_key=prefix+"frat")])
        part["claims"].append(revision)
    part["sources"].extend(prior_sources[k] for k in sorted(source_keys))
    pid=affiliations[0]["person_id"]
    for k,quality,statement,assessment in (
        ("nps",A,"The National Park Service account links Parkin's Fort Belvoir teaching to his recruitment by Donovan's office.",
         "The account places the summons after Fort Belvoir; it does not establish whether a separate England posting intervened before the first OSS assignment."),
        ("frat",C,"The 1958 fraternity profile places a period of training in England in 1942 before Parkin returned to the United States and joined OSS.",
         "The year-level sequence lacks signed orders, and it is unclear how training dates relate to the summons and effective OSS assignment."),
    ):
        part["claims"].append(dict(key=prefix+"parkin-sequence-"+k,person_id=pid,claim_type="immediate_pre_oss_affiliation",
             claim_text=statement,evidence_paraphrase=statement,identity_match_assessment="Named officer and engineering/OSS context agree; the sequence is contested.",
             match_notes="The engineering background, named Fort Belvoir posting and later OSS teaching identify the younger Charles M. Parkin.",
             temporal_assessment=assessment,source_quality=quality,claim_confidence="conflicting",publication_status="conflicting",
             sources=[dict(source_key=prefix+k)]))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    miller_page,miller_row=validate(db,archive)
    prior=json.loads(PRIOR.read_text(encoding="utf-8"))
    idx,army,tech,codes=official()
    fields=("sources","organizations","affiliations","claims","person_updates","research_attempts")
    bundle=dict(bundle_version="b1322-box586-closeout-v1",reviewer="Before OSS: Box 586 documentary closeout",
                **{k:[] for k in fields})
    for page in (357,358):
        p=f"b1322-p{page}-"
        docs=[
            dict(index_doc(idx,p,page,42 if page==357 else 1,BOX),
                 locator=f"Printed p. {page}; Box 586; protected fields withheld"),
            dict(army,key=p+"army-data",locator="Pinned Army file; exact and comparison-only padded fields"),
            dict(tech,key=p+"tech",locator="Army card layout, dates and occupation categories"),
            source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,"Formal OSS dates",A),
            *[dict(codes,key=p+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
                   locator=f"Army occupation classification, PDF image {im}") for im in ((173,) if page==357 else (171,173))],
        ]
        orgs=[existing_org(db,p+"army",ARMY_ID)]
        if page==358:
            docs += [
                dict(index_doc(idx,p,miller_page,miller_row,BOX),key=p+"miller",
                     locator=f"Printed p. {miller_page}, row {miller_row}; separate Robert L Miller filing; protected field withheld",
                     archival_identifier="RG 226, Entry A1-224; separate Miller filing"),
                source(p+"nps",NPS,"Instructing for Dangerous Missions",None,"National Park Service",None,
                       "Cadre and Instructional Staff at Area B; Parkin education, Fort Belvoir and recruitment; notes 27–28",A),
                source(p+"frat",FRAT,"The Shield of Phi Kappa Psi: Charles M. Parkin Jr. profile",None,"Phi Kappa Psi",
                       "1958-05","Printed pp. 255–256; education and initial service paragraphs",C),
                source(p+"gettys",GETTYS,"The Shield of Phi Kappa Psi: Gettysburg College chapter report",
                       "Samuel A. Kirkpatrick","Phi Kappa Psi","1938","District II, Pennsylvania Epsilon; contemporary chapter context for Parkin",C),
                source(p+"frat-roster",ROSTER,"The Shield of Phi Kappa Psi: wartime service roster",None,"Phi Kappa Psi",
                       None,"Vol. 62, Pennsylvania Lambda section; lieutenant and engineer company entry; no OSS transfer date",C),
            ]
            for key,name,kind,city in (
                ("gettysburg","Gettysburg College","college","Gettysburg"),
                ("lancaster","Lancaster High School (Lancaster, Pennsylvania)","secondary school","Lancaster"),
            ):
                oid=db.execute("SELECT organization_id FROM organizations WHERE canonical_name=?",(name,)).fetchone()
                orgs.append(existing_org(db,p+key,oid[0]) if oid else dict(
                    key=p+key,canonical_name=name,organization_type=kind,sector="academia_and_research",city=city,
                    state_or_region="Pennsylvania",country="United States"))
        packed={}
        for k,(name,_,identity,match,follow,context) in CASES.items():
            if k//100!=page:
                continue
            old=CS if k==PARKES else "completed" if k==PARKIN else ARCHIVE
            status=CS if k==PARKIN else TEMPORAL if k in OCCUPATIONS else old
            packed[k%100]=(name,BOX,old,4 if k==PARKIN else 2,identity,status,None,match,
                           f"Box {BOX}, {LOC}: {follow}",
                           ("army-data",*context) if k in MATCHES or k in EMPTY else context,findings(k))
        part=assemble(db,started,completed,docs,orgs,packed,page=page,prefix=p,reviewer=bundle["reviewer"])
        for s in part["sources"]:
            s["access_date"]=DATE
        for attempt in part["research_attempts"]:
            k=page*100+int(attempt["key"].rsplit("-",1)[-1])
            name,_,_,match,_,_=CASES[k]
            attempt.update(query_variant_type="box586_closeout",research_notes=match,rejection_reasons=match,
                           query_text=f"{name}: original grade and routing; eligible Army field comparison; archival and cited institutional evidence as applicable.")
        for update in part["person_updates"]:
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(update["person_id"],)).fetchone()
            if priority in {"high","critical"}:
                update["archival_review_priority"]=priority
            if page==358 and update["identity_status"]==H and update["research_status"]==CS:
                update["archival_review_priority"]="high"
        if page==358:
            parkin_revisions(part,p,prior)
        for k in fields:
            bundle[k].extend(part[k])
    return bundle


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
