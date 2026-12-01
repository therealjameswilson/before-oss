"""Qualify an employment lead for the Lesout filing with the corroborated field."""
import argparse
from contextlib import closing
from datetime import datetime
from hashlib import file_digest
import json
from pathlib import Path
import re
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1183_page273_lepage import HISTORY

P = "b1184-p274-lesout-"
OUT = ROOT / "research/evidence-page274-lesout_batch-1184_2026-12-01.json"
REVIEWER = "Before OSS: two Lesout filings, protected match and qualified maritime employer"
REGISTER = "https://www.interment.net/data/bel/ardennes-american-cemetery/records-i-m.htm"
REGISTER_SHA = "c5a4d7dd5ea2f79332471ab9c81e179460e748da179d07520e0ae51d4366f5fb"
D = "D_correlative_or_secondary"


def verify_match(db,register):
    with register.open("rb") as f:
        if file_digest(f,"sha256").hexdigest()!=REGISTER_SHA:
            raise ValueError("Reinspect the published transcription before using it.")
    raw=register.read_text(encoding="utf-8",errors="replace")
    record,=list(re.finditer(r"LESOUT, Edmond",raw,re.I))
    entry=re.sub(r"<[^>]+>"," ",raw[record.start():record.start()+550].split("<b>",1)[0])
    if not re.search(r"2nd\s*Lt|2\s*LT|Second Lieutenant",entry,re.I) or "Office of Strategic Services" not in entry:
        raise ValueError("Recheck the name, grade and reported organization.")
    norm=lambda s: re.sub(r"\D","",(s or "").replace("O","0")).lstrip("0")
    id_value,={norm(s) for s in re.findall(r"(?<!\w)[O0]?[0-9]{6,9}(?!\d)",entry)}
    rows=db.execute("""
        SELECT s.source_row_number,s.rank_normalized,s.serial_number_normalized,p.person_id
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=274 AND s.box_number=447
        AND p.possible_duplicate_group='p274-edmond-lesout-b620' ORDER BY 1
    """).fetchall()
    if [(r,g,norm(v)==id_value) for r,g,v,_ in rows] != [
        (11,"2ND LT",False),(12,None,True)
    ] or len({p for *_,p in rows})!=2:
        raise ValueError("Recheck both original records without copying protected values.")


def build(db,register,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    verify_match(db,register)
    idx,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=274",
             archival_identifier="RG 226, Entry A1-224, Box 447",
             locator="Printed p. 274, rows 11–12, both Edmond Lesout; protected fields withheld"),
        source(P+"register",REGISTER,"Ardennes American Cemetery, Neupré, Belgium: Surnames I–M",None,"Interment.net",None,
               "Edmond Lesout entry: second lieutenant, Army and Office of Strategic Services; protected field checked privately",D),
        dict(source(P+"history",HISTORY,"Second Lieutenant Maurice Albert Lepage",None,
                    "Libre Résistance, bulletin of the former SOE Section F networks","2019",
                    "Bulletin 41, printed pp. 24–25: name, earlier French Line work and later wartime context for Edmond Lesout",C),
             archival_identifier="Libre Résistance, no. 41; biography of Lepage"),
    ]
    organization=dict(supplied_organization(db,"french-line","c79baffd-944c-586d-af00-dcf908762cc0",
                                "Compagnie Générale Transatlantique"),key=P+"french-line")
    cases={
        11:("Edmond Lesout",447,"not_started",0,"ambiguous","needs_identity_review",None,
            "The exact name and officer grade agree with the published historical references, but this original's protected field does not match the cemetery transcription. The other separately printed filing does match. The field types and any relationship between the files require original-file review.",
            "Box 447: compare both signed dossiers and the officer and enlistment fields. Do not transfer the coworker's statement to this record without independent corroboration.",
            ("register","history"),[]),
        12:("Edmond Lesout",447,"not_started",0,"high_confidence","needs_temporal_review",None,
            "The complete uncommon printed name and a protected field match the separate cemetery transcription that identifies Army and OSS affiliation. The biographical account also identifies Edmond Lesout as the lieutenant who served with Lepage. The neighboring original has a different field and is not merged.",
            "Box 447 and the French Line personnel records: establish the start, end, and work role, and compare the first military and OSS dates to that interval.",
            ("register",),[
                result("french-line","Compagnie Générale Transatlantique","Shipping company employment; exact role unstated",
                       "employment","medium",C,"Reported retrospectively; start, end and relation to OSS require checking",
                       "temporal_relation_uncertain",
                       "The archived biography of colleague Maurice Lepage reports that Edmond Lesout also worked for Compagnie Générale Transatlantique.",
                       "The reference does not date Lesout's tenure or identify his ship or job. Lepage's work as a cook is not transferable.",
                       ("history",),("register",),field="named",location=(None,None,"France")),
            ]),
    }
    b=assemble(db,started,completed,docs,[organization],cases,prefix=P,reviewer=REVIEWER,page=274)
    for a in b["research_attempts"]:
        a.update(query_text="Edmond Lesout: two Box 447 originals; French Line work, wartime lieutenant and separate cemetery transcription.",
                 rejection_reasons="Exact tenure and role are unstated. The two index entries are not merged and a colleague's job duties do not transfer.")
    for s in b["sources"]:
        s["access_date"]="2026-12-01"
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--register",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,args.register,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
