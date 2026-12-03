"""Recheck Box 591 and preserve conflicting dates for Miles Pavlovich."""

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

DATE, BOX, LOC = "2026-12-03", 591, "230/86/38/03"
OUT = ROOT / f"research/evidence-box591-closeout_batch-1327_{DATE}.json"
PRIOR = ROOT / "research/evidence-page360-paul-pawley-review_batch-740_2026-10-04.json"
U, H, CONF, CF = "unresolved", "high_confidence", "confirmed", "conflicting"
CS, OCC, EMP = "conflicting_sources", "occupation_only_found", "documented_prewar_employer_found"
MILES, PAVIA, WILLARD = (360, 43), (360, 38), (361, 1)
PAYE = "https://museedelaresistanceenligne.org/media583-Tombes-des-28-patriotes-fusillA"
MATCH_MILES = (
    "The indexed name and protected Army reference agree with the OSS Board report and the Army entry record. "
    "The sources give different entry dates, not different identities."
)
CASES = {
    (360,37):("Charles Paveloi","M/Sgt",CONF,
              "The CIA order confirms the name, protected reference and grade during OSS service; it does not give the previous assignment. The padded Army check was empty.",
              "Find earlier unit and first transfer papers.",("cia",)),
    PAVIA:("Vincent Pavia","Cpl",H,
           "The exact Army card dates May 1942 entry and records a broad personal-service group. The OSS roster places the same named corporal in later wartime OSS service; it supplies no earlier unit.",
           "Find the actual shop or work arrangement and first OSS transfer orders.",("oss-history",)),
    (360,39):("George Pavik","S/Sgt",H,
              "The exact Army card dates September 1942 entry and lists the broad warehousing and materials handling group, not a specific job or employer.",
              "Find the actual workplace and first OSS orders.",()),
    (360,40):("Joseph Pavlacka",None,H,
              "The exact Army card dates October 1942 entry and a residual mechanics and repair group. The index gives no rank. The card gives no branch of repair or employer.",
              "Find the civilian work history and initial assignment chronology.",()),
    (360,41):("Daniel Pavletich",None,H,
              "The Cairo Board interview names the civilian Daniel Pavletich and records work as a merchant-ship radio operator before OSS. No ship or employer is identified in the interview.",
              "Find earlier ship articles, radio logs or personnel papers that name the shipping line.",("cairo",)),
    (360,42):("Olga Pavlova",None,U,
              "Olga Pavlova is printed without grade or other identifying details; same-name candidates cannot be linked to this filing.",
              "Find signed original spelling, language and prior employment particulars.",()),
    MILES:("Miles Pavlovich","T/Sgt",CONF,MATCH_MILES,
           "Find the original enlistment and any additional service papers accounting for the 1938 and 1941 entries; obtain first OSS orders and earlier work history.",
           ("caserta",)),
    (360,44):("Virginia H Pavlovsky",None,U,
              "The printed H is clear; namesakes and alternate spellings lack a corroborated wartime bridge.",
              "Find signed name, original appointment and prior office.",()),
    (360,45):("Vincent E Pawlak",None,U,
              "The exact Army comparison was empty. Other same-surname records supply no reliable earlier job or service linkage.",
              "Find signed appointment, identifiers and earlier service or employment.",()),
    (360,46):("Eugene D Pawley",None,H,
              "The CNAC association history and existing corroboration support the prior qualified airline affiliation. They do not establish an exact job title, ending date or direct transition to OSS.",
              "Look for a dated original CNAC appointment or roster specific to Eugene D. Pawley and the associated first OSS orders.",("cnac",)),
    WILLARD:("Willard E Paxton","Cpl",H,
             "The exact Army card gives March 1941 entry and a general salespersons group, not a named store or company.",
             "Find the signed civilian work history and earlier Army orders.",()),
    (361,2):("Oliver H Paxton III","Pvt",CF,
             "The index prints Paxton, III while the exact-field Army candidate reads Paxson. The spelling difference remains unbridged; the candidate's prior work and entry date are not attributed.",
             "Compare signed original papers and Army card before accepting either spelling or chronology.",()),
    (361,3):("Francisque Paye","S/Lt",U,
             "The index prints S/Lt and French. A Resistance museum records a same-name railway worker in Valence, but the museum entry does not establish the indexed grade or an OSS link.",
             "Find a French service or mission file that independently links the railway worker to this indexed officer; withhold the candidate workplace until then.",("paye-lead",)),
    (361,4):("George A Payne","Capt",U,
             "The name and captain's grade do not distinguish the military and civilian namesakes.",
             "Find the signed commission, branch and prior assignment.",()),
    (361,5):("June W Payne",None,U,
             "The printed W and absence of grade leave the same-name records uncorroborated.",
             "Find the signed name and appointment and request the preceding employment history.",()),
    (361,6):("Valentine Payne","Capt",U,
             "The padded Army comparison was empty. The captain's branch and previous army or civilian work are not established.",
             "Request the original commission, branch and first transfer orders.",()),
    (361,7):("Virginia A Payne","Caf-4",U,
             "CAF-4 and the A initial do not identify an earlier office. Other Virginia Payne records have no wartime bridge.",
             "Locate the signed civilian appointment and previous employer.",()),
    (361,8):("Henry M Paynter","Maj",U,
             "The MIT engineer's same name is not evidence that he was this wartime major. No corroborated service linkage was found.",
             "Find a signed commission and first OSS orders before attributing any engineering affiliation.",()),
    (361,9):("Jane Payson","P-3",U,
             "The P-3 grade does not supply a profession or previous institutional employer. Namesakes lack a dated bridge.",
             "Find the signed appointment and dated job history.",()),
    (361,10):("* Pcheny",None,U,
              "The index gives an asterisk and notes that the first name is missing. Pcheny is retained as printed.",
              "Review the full signed name, source-language spelling and earlier affiliation in the jacket.",()),
    (361,11):("Natica Peabody",None,U,
              "The uncommon name produced a biographical lead but no independently linked wartime appointment or prior role.",
              "Find full signed name and earlier employment in the personnel papers; do not expand the indexed name without a bridge.",()),
    (361,12):("Clarence E Peacock","Cpl",H,
              "The exact Army card dates May 1943 entry. Its 999 code does not give a specific civilian occupation or employer.",
              "Identify the actual civilian position and first duty orders.",()),
    (361,13):("Bryant O Pearce","Caf-9",U,
              "The exact printed name and CAF-9 grade do not establish a previous government office or employer.",
              "Review the signed appointment form and previous work history.",()),
    (361,14):("Charles A Pearce","Pfc",H,
              "The exact card dates January 1944 entry and places civilian work in the authors, editors and reporters group. It gives no publication or specific role.",
              "Find a named press or other employer and dated original OSS orders.",()),
    (361,15):("Dorois C Pearce",None,U,
              "The original has Dorois, not Doris. Other spellings are search leads, not accepted identity variants.",
              "Check the signed name, first appointment and civilian work samples or references.",()),
}
NOTES = {(361,3):"French", (361,10):"no first n"}
M = "name_agrees"
MATCHES = {
    PAVIA:(M,"060542","232","enlistment"), (360,39):(M,"230942","788","enlistment"),
    (360,40):(M,"271042","783","enlistment"), MILES:(M,"150341","508","enlistment"),
    WILLARD:(M,"030341","175","enlistment"), (361,2):("name_conflict","241142","227","enlistment"),
    (361,12):(M,"190543","999","enlistment"), (361,14):(M,"190144","006","enlistment"),
}
EMPTY, PADDED = {(360,37), (360,45), (361,6)}, {(360,37), (361,6)}
OCCUPATIONS = {
    PAVIA:("Barbers, beauticians and manicurists",172),
    (360,39):("Warehousing, storekeeping, handling, loading, unloading and related occupations",175),
    (360,40):("Mechanics and repairmen not elsewhere classified",175),
    WILLARD:("Salespersons",171),
    (361,14):("Authors, editors and reporters",170),
}
OLD = {(360,41):OCC, MILES:"completed", (360,46):EMP, (361,2):CS}
NEW = {**OLD, **dict.fromkeys(((360,39),(360,40),(361,12),(361,14)),TEMPORAL),
       MILES:CS, PAVIA:TEMPORAL, WILLARD:TEMPORAL}
TIMING = ("The Army card records March 15, 1941 while the wartime Board report gives March 15, 1938. "
          "Neither source explains the difference. The Board report dates OSS assignment to June 1943; "
          "the specific Army unit immediately before OSS remains unverified.")


def validate(db,archive):
    rows=list(db.execute("""SELECT source_page,source_row_number,rank_raw,archive_location,notes_raw
                            FROM source_records WHERE box_number=?""",(BOX,)))
    if len(rows)!=25 or {r[:2] for r in rows}!=CASES.keys() or any(
        r[2:]!=(CASES[r[:2]][1],LOC,NOTES.get(r[:2])) for r in rows
    ):
        raise ValueError("Recheck Box 591 coverage, grade, notes or routing.")
    items={(r["page"],r["row"]):r for r in compare(db,archive,360,361,True,True)["rows"]
           if (r["page"],r["row"]) in CASES}
    if items.keys()!=MATCHES.keys()|EMPTY:
        raise ValueError("Recheck Box 591 comparison eligibility.")
    for k,r in items.items():
        cards=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
               for m in r["matches"]]
        if cards!=([MATCHES[k]] if k in MATCHES else []) or r["shared_identifier"] or (
            r["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit")
        ):
            raise ValueError(f"Recheck Army comparison at row {k}.")


def findings(k):
    if k not in OCCUPATIONS and k!=(361,12):
        return []
    _,raw,code,_=MATCHES[k]
    day=historical_entry_date(raw)
    prior=k in (PAVIA,WILLARD)
    basis="documented_prewar" if prior else "temporal_relation_uncertain"
    roles=[result("army","U.S. Army","U.S. Army enlistment","military_assignment",
                  "high" if prior else "medium",A,
                  f"Recorded {day}; first unit and transfer date not established",basis,
                  f"The exact name-matching Army card dates entry to {day}.",
                  "Army entry does not identify the predecessor unit or show an immediate transfer to OSS.",
                  ("army-data","tech"),("oss-history",) if k==PAVIA else ("timeline",),start=day)]
    if k in OCCUPATIONS:
        label,img=OCCUPATIONS[k]
        roles.append(result(None,None,label+" (Army civilian category)","unknown","medium",A,
                    f"Recorded {day}; dates of civilian work unknown",basis,
                    f"The Army card records civilian category {code}: {label.lower()}.",
                    "The category does not identify exact duties, a workplace or the last civilian employer.",
                    ("army-data",f"code-{img}"),("tech",)))
    return roles


def revise_miles(part,prior,p):
    job=next(a for a in prior["affiliations"] if a["key"]=="miles-pavlovich-army-b740")
    claim=next(c for c in prior["claims"] if c.get("affiliation_key")==job["key"])
    stmt=("Miles Pavlovich served in the U.S. Army before his June 1943 OSS assignment. "
          "The exact Army entry date is disputed.")
    part["affiliations"].append(dict(job,organization_key=p+"army",role_title="U.S. Army service",
        immediate_pre_oss=False,pre_oss_temporal_basis="documented_prewar",start_date=None,end_date=None,
        date_precision="Army entry year disputed; June 1943 OSS assignment is a separate event",research_notes=TIMING))
    part["claims"].append(dict(claim,claim_type="other_pre_oss_affiliation",claim_text=stmt,evidence_excerpt=None,
        evidence_paraphrase=stmt,temporal_assessment=TIMING,identity_match_assessment=MATCH_MILES,match_notes=MATCH_MILES,
        sources=[dict(source_key=p+k) for k in ("index","army-data","caserta")]))
    for key,statement in (
        ("caserta","The wartime OSS Board report gives March 15, 1938 as his Army entry date."),
        ("army-data","The matching Army card gives March 15, 1941 as its recorded enlistment date."),
    ):
        part["claims"].append(dict(key=p+"pavlovich-entry-"+key,person_id=job["person_id"],
            claim_type="other_pre_oss_affiliation",claim_text=statement,evidence_paraphrase=statement,
            identity_match_assessment=MATCH_MILES,match_notes=MATCH_MILES,temporal_assessment=TIMING,
            source_quality=A,claim_confidence="conflicting",publication_status="conflicting",
            sources=[dict(source_key=p+key)]))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate(db,archive)
    prior=json.loads(PRIOR.read_text(encoding="utf-8"))
    prior_docs={s["key"]:s for s in prior["sources"]}
    idx,army,tech,codes=official()
    out=dict(bundle_version="b1327-box591-closeout-v1",reviewer="Before OSS: Box 591 documentary review",
             sources=[],organizations=[],affiliations=[],claims=[],person_updates=[],research_attempts=[])
    for page,start,end in ((360,37,46),(361,1,15)):
        p=f"b1327-p{page}-"
        docs=[
            dict(index_doc(idx,p,page,start,BOX),
                 locator=f"Printed p. {page}, rows {start}–{end}; protected fields withheld"),
            dict(army,key=p+"army-data",locator="Pinned Army file; exact and comparison-only padded fields"),
            dict(tech,key=p+"tech",locator="Army card layout, recorded dates and occupation field"),
            source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
                   "Formal OSS dates",A),
            *[dict(codes,key=p+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
                   locator=f"Army occupation classification, PDF image {im}")
              for im in ((172,175) if page==360 else (170,171))],
        ]
        if page==360:
            docs.extend(dict(prior_docs[old],key=p+k) for k,old in (
                ("caserta","hoover-caserta-board-b740"),("cairo","hoover-cairo-board-b740"),
                ("cia","cia-paveloi-b740"),("oss-history","secrets-war-b740"),("cnac","cnac-wings-b740"),
            ))
        else:
            docs.append(source(p+"paye-lead",PAYE,"Tombes des 28 patriotes fusillés",None,
                "Musée de la Résistance en ligne",None,"Biographical note for Francisque Paye; unlinked candidate only",C))
        cases={}
        for k,(name,_,identity,match,follow,context) in CASES.items():
            if k[0]!=page:
                continue
            cases[k[1]]=(name,BOX,OLD.get(k,ARCHIVE),4 if k==(361,14) else 2,identity,NEW.get(k,ARCHIVE),
                None,match,f"Box {BOX}, {LOC}: {follow}",
                ("army-data",*context) if k in MATCHES or k in EMPTY else context,findings(k))
        part=assemble(db,started,completed,docs,[existing_org(db,p+"army",ARMY_ID)],cases,
                      prefix=p,page=page,reviewer=out["reviewer"])
        for s in part["sources"]:
            s["access_date"]=DATE
        if page==360:
            revise_miles(part,prior,p)
        for attempt in part["research_attempts"]:
            k=page,int(attempt["key"].rsplit("-",1)[-1])
            name,_,_,match,_,_=CASES[k]
            attempt.update(query_variant_type="box591_documentary_review",research_notes=match,rejection_reasons=match,
                query_text=f"{name}: compare the original index, eligible Army field and relevant earlier-work, institutional and military records.")
        for update in part["person_updates"]:
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(update["person_id"],)).fetchone()
            update["archival_review_priority"]="high" if update["research_status"]==CS and priority=="low" else priority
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
