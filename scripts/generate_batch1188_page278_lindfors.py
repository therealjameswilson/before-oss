"""Verify a Berkeley student lead without joining the two Lindfors filings."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1188-p278-lindfors-"
OUT = ROOT / "research/evidence-page278-lindfors_batch-1188_2026-12-01.json"


def build(db, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pair = db.execute("""
        SELECT s.source_row_number,l.person_id FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        WHERE s.source_page=278 AND p.possible_duplicate_group='p278-pertti-j-c-lindfors-b620'
        ORDER BY 1
    """).fetchall()
    if len({r[1] for r in pair}) != 2 or [r[0] for r in pair] != [14,15]:
        raise ValueError("Recheck the two original Lindfors records.")
    match_rows = db.execute("""
        SELECT s.source_row_number,c.match_assessment
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN candidate_matches c USING(person_id)
        WHERE s.source_page=278 AND s.source_row_number IN (14,15)
        AND json_extract(c.evidence_json,'$.source_record_id')=s.source_record_id
        AND json_extract(c.evidence_json,'$.name_alignment')='name_agrees'
    """).fetchall()
    if match_rows != [(15,"plausible")]:
        raise ValueError("Readjudicate the exact-field identity before adding education.")
    idx,army,*_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=278",
             archival_identifier="RG 226, Entry A1-224, Box 454",locator="Printed p. 278/14–15; separate originals"),
        dict(army,key=P+"army",locator="December 1942 Reserve card aligns with p. 278/15 only; no school named on the card"),
        source(P+"finlandia","https://finlandiafoundation.org/wp-content/uploads/2023/06/FFN-SPRING-2023-FINNISH-LINE_pdf.pdf#page=20",
               "The Lindfors Legacy",None,"Finlandia Foundation National, The Finnish Line","2023",
               "Printed p. 20, paragraph on Berkeley studies interrupted by WWII service; scholarship name corroborates initials",B),
    ]
    orgs = [dict(supplied_organization(db,"berkeley","dd5d0a44-0368-5e91-a5d3-074de36840ed",
                                     "University of California, Berkeley"),key=P+"berkeley")]
    cases = {
        14: ("Pertti J. C. Lindfors",454,"not_started",0,"ambiguous","needs_identity_review",None,
             "The foundation biography names a distinctive initialized person, but the dated Reserve comparison supports only the separate ungraded row 15. No signed evidence ties the second lieutenant's original to that record or to a named school.",
             "Box 454: compare the two signed service records and commission chronology; do not assume a military promotion or copy education across the filings.",
             ("army","finlandia"),[]),
        15: ("Pertti J. C. Lindfors",454,"needs_identity_review",1,"probable","needs_identity_review",None,
             "The Foundation identifies Pertti J. C. Lindfors as a Berkeley student before wartime service. This is compatible with the sole exact field comparison for this ungraded filing and the separate student card; the identity of the second lieutenant filing is not established.",
             "Box 454: verify enrollment dates, first OSS appointment and any record linking the two separately printed names. The 1950s career is not read backward.",
             ("army",),[
                 result("berkeley","Cal Berkeley","Undergraduate student","student","medium",B,
                        "Reported before WWII service; Reserve card December 1942, enrollment dates unverified","documented_prewar",
                        "The Finlandia Foundation records that Lindfors began college at Berkeley before wartime service interrupted his studies.",
                        "The Army category supports student status but does not name the school. Education is not a civilian employer.",
                        ("finlandia",),("army","index"),location=("Berkeley","California","United States")),
             ]),
    }
    b = assemble(db,started,completed,docs,orgs,cases,prefix=P,
                 reviewer="Before OSS: dated college and Army Reserve evidence, separate Lindfors dossiers",page=278)
    for s in b["sources"]:
        s["access_date"] = "2026-12-01"
    for a in b["research_attempts"]:
        a["research_notes"] += " Reviewed context: " + docs[-1]["stable_url"] + "."
    return b


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--database",type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    args = p.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b = build(db,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
