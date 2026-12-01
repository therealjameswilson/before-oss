"""Record Maccarone's documented industrial work without inferring mine or mill names."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P="b1197-p287-maccarone-"
OUT=ROOT/"research/evidence-page287-maccarone_batch-1197_2026-12-01.json"


def build(db,comparison,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS):
        raise ValueError("Use the pinned Army comparison.")
    row,=[r for r in comparison["rows"] if (r["page"],r["row"])==(287,35)]
    hit,=row["matches"]
    name,=db.execute("""SELECT json_extract(evidence_json,'$.army_name') FROM candidate_matches
        WHERE person_id=? AND json_extract(evidence_json,'$.source_record_id')=?
        AND json_extract(evidence_json,'$.bulk_record_ordinal')=?""",
        (row["person_id"],row["source_record_id"],hit["record_ordinal"])).fetchone()
    if (row["comparison_basis"],row["shared_identifier"],hit["name_alignment"],hit["army_entry_date_code"],
        hit["private_card_context"]["birth_year_code"],name)!=("exact_eight_digit",False,"name_agrees","300642","20","MACCARONE ACHILLE"):
        raise ValueError("Recheck the historic Army match, literal spelling and date.")
    index,army,*_=official()
    docs=[
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=287",
             archival_identifier="RG 226, Entry A1-224, Box 470",locator="Printed p. 287, row 35; Achille Maccarone, SGT"),
        dict(army,key=P+"army",locator="Army entry, 30 June 1942. Protected fields withheld; no employer named."),
        source(P+"post","https://www.washingtonpost.com/archive/local/2002/11/14/obituaries/f841aa4a-5d56-4367-938b-180fd0432cc9/",
               "Obituaries: Achille ‘Mac’ Maccarone",None,"The Washington Post","2002-11-14",
               "Career paragraph; coal mines and steel mills near Washington, Pennsylvania before 1942 Army entry, and subsequent OSS assignment",C),
    ]
    cases={35:("Achille Maccarone",470,"not_started",0,"high_confidence","occupation_only_found",None,
            "The exact nonshared Army field and the distinctive full name agree with the OSS index. The contemporary Army record's 1942 entry and birth year are consistent with the retrospective obituary, which explicitly identifies wartime OSS service. The source quotes no company or payroll record.",
            "Box 470 and local industrial records: obtain mine and mill names, plants, dates and last position, and the first Army-to-OSS order. Do not infer an employer from the Pennsylvania location or use his later tavern business.",(),[
                result(None,None,"Coal mine and steel mill work; specific jobs unknown","employment","high",C,
                       "After arrival in the United States in 1937 and before Army entry in June 1942","documented_prewar",
                       "The Washington Post records that Maccarone worked in coal mines and steel mills near Washington, Pennsylvania, before joining the Army in 1942.",
                       "Last documented civilian work before service. The sources do not establish which mine or mill came last, the names of the employers, or a direct transfer from industry to OSS.",
                       ("post",),("army","index"),field="unnamed",last=True,location=(None,"Pennsylvania","United States")),
            ])}
    bundle=assemble(db,started,completed,docs,[],cases,prefix=P,page=287,
                    reviewer="Before OSS: corroborated 1942 induction and earlier unnamed Pennsylvania industrial work")
    for document in bundle["sources"]:
        document["access_date"]="2026-12-01"
    return bundle


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison"):
        p.add_argument("--"+flag,type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,json.loads(a.comparison.read_text()),a.started,a.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
