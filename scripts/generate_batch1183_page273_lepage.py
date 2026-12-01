"""Resolve one Maurice A. Lepage filing from a verified archival history."""
import argparse
from contextlib import closing
from datetime import datetime
from hashlib import file_digest
import json
from pathlib import Path
import re
import sqlite3
import subprocess

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1183-p273-lepage-"
OUT = ROOT / "research/evidence-page273-lepage_batch-1183_2026-12-01.json"
REVIEWER = "Before OSS: independently checked officer-field match and work-to-service chronology"
HISTORY = "https://www.libreresistance.com/wp-content/uploads/2019/03/Bulletin-N%C2%B041-V8b-BD.pdf#page=24"
HISTORY_SHA = "b013f93b89ab681fdab5180e1d3412d8d5cffe9eb0e43c1dd88d72327f53cbba"


def prove_identity(db, history):
    with history.open("rb") as f:
        if file_digest(f,"sha256").hexdigest()!=HISTORY_SHA:
            raise ValueError("Reinspect the cited issue before comparing protected fields.")
    pages=subprocess.check_output(["pdftotext","-f","24","-l","25","-layout",str(history),"-"],text=True)
    def number(value):
        return re.sub(r"\D","",(value or "").replace("O","0")).lstrip("0")
    fields=[]
    for pat in (r"serial no\.\s+([\d -]+)",r"serial number of\s+([O0\d -]+)"):
        match=re.search(pat,pages,re.I)
        if not match or len(number(match[1]))<6:
            raise ValueError("The cited text does not contain both expected field types.")
        fields.append(number(match[1]))
    results=db.execute("""
        SELECT s.source_row_number,s.rank_normalized,s.serial_number_normalized,p.person_id
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=273
        AND s.box_number=446 AND p.possible_duplicate_group='p273-maurice-a-lepage-b620'
        ORDER BY s.source_row_number
    """).fetchall()
    assessment=[(r,rank,tuple(bool(number(s)) and number(s)==x for x in fields)) for r,rank,s,p in results]
    if assessment!=[(36,None,(False,False)),(37,"2ND LT",(False,True))] or len({r[3] for r in results})!=2:
        raise ValueError("Recheck the signed filings; no historical claim imported.")


def build(db,history,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    prove_identity(db,history)
    idx,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=273",
             archival_identifier="RG 226, Entry A1-224, Box 446",
             locator="Printed p. 273, rows 36–37; two separate Maurice A. Lepage entries"),
        dict(source(P+"history",HISTORY,"Second Lieutenant Maurice Albert Lepage",None,
                    "Libre Résistance, bulletin of the former SOE Section F networks","2019",
                    "Bulletin 41, pp. 24–26; French Line employment, French Army, U.S. Army and dated OSS transfer. Source cites the underlying OSS and SOE files.",C),
             archival_identifier="Libre Résistance, no. 41; underlying SOE file cited as TNA HS 9/914/7"),
    ]
    organizations=[
        dict(supplied_organization(db,"french-army","f61aed47-47ad-5e11-82be-3835d1bc4365","French Army"),key=P+"french-army"),
        dict(key=P+"french-line",canonical_name="Compagnie Générale Transatlantique",
             historical_name="Compagnie Générale Transatlantique",aliases=["French Line"],
             organization_type="transatlantic shipping company",sector="business_and_industry",country="France",
             normalization_notes="Name of the historical employer as cited. Normandie is the ship and not a separate employer."),
        dict(key=P+"398th",canonical_name="398th Infantry Regiment, U.S. Army",historical_name="398th Infantry Regiment",
             organization_type="U.S. Army infantry regiment",sector="military",country="United States",
             normalization_notes="Specifically the headquarters posting, within the 100th Infantry Division, described by Libre Résistance."),
    ]
    evidence=("Libre Résistance cites this man's OSS and SOE dossiers and specifies the whole name Maurice Albert "
              "Lepage, an officer date and grade, and the protected commission field. The printed middle and "
              "grade agree, and the commission field matches only the second original Box 446 entry. The separate "
              "row 36 lacks corroboration and does not receive the history.")
    cases={37:("Maurice A Lepage",446,"needs_identity_review",1,"high_confidence",
        "documented_prewar_employer_found",["Maurice Albert Lepage"],evidence,
        "Box 446 and TNA HS 9/914/7: compare original work declaration and transfer orders. Obtain exact shipping employment and service dates; do not merge the other Maurice A. Lepage filing.",
        (),[
            result("french-line","Compagnie Générale Transatlantique","Cook, including aboard Normandie",
                "employment","high",C,"Two years before the move to the United States; exact employment dates unstated","documented_prewar",
                "The archival biography describes two of Lepage's years as a cook with Compagnie Générale Transatlantique, including work aboard Normandie.",
                "The period is earlier than OSS, but not dated well enough to designate the last civilian employer before wartime service or after the move to the United States.",
                ("history",),field="named",location=(None,None,"France")),
            result("french-army","French Army","Military service in France","military_assignment","high",C,
                "National service 1930–32; separately in active service 1939–40","documented_prewar",
                "The biography documents French national service from 1930 to 1932 and separately dates his wartime French Army service to 1939–40.",
                "The two periods are noncontinuous; no regiment or intervening posting is named.",
                ("history",),location=(None,None,"France")),
            result("398th","headquarters of 398th Infantry Regiment","Army headquarters posting before OSS transfer",
                "military_assignment","high",C,"After December 1942 induction; OSS transfer dated May 24, 1943","strongly_date_bounded",
                "The archival biography places Lepage at 398th Infantry headquarters after induction and gives May 24, 1943, as his transfer to OSS.",
                "It dates induction and OSS transfer, rather than the exact first day at the regiment. No intervening role is reported.",
                ("history",),end="1943-05-24",immediate=True,location=(None,"South Carolina","United States")),
        ])}
    bundle=assemble(db,started,completed,docs,organizations,cases,prefix=P,reviewer=REVIEWER,page=273)
    a,=bundle["research_attempts"]
    a.update(query_text="Maurice A./Albert Lepage: Box 446 distinct filings, published archival biography, officer field, French Line and immediate U.S. Army posting.",
             rejection_reasons="The other original filing remains unresolved. Neither a shipboard work credit nor a later service role is used to infer a last civilian employer.")
    for s in bundle["sources"]:
        s["access_date"]="2026-12-01"
    return bundle


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--history",type=Path,required=True,help="Public 2019 issue; matched fields are never emitted.")
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.history,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
