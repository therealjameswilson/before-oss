"""Inspect the last three first-inspection gaps without erasing Box 497 conflicts."""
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
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

PAGE, DATE, P = 303, "2026-12-01", "b1264-p303-first-"
OUT = ROOT / "research/evidence-page303-first-inspection_batch-1264_2026-12-01.json"
CONFLICT, IDENTITY = "conflicting_sources", "needs_identity_review"
WITNESS46 = "https://digitalarchives.episcopalarchives.org/the_witness/pdf/1946_Watermarked/Witness_19460516.pdf#page=14"
WITNESS49 = "https://digitalarchives.episcopalarchives.org/the_witness/pdf/1949_Watermarked/Witness_19490120.pdf#page=23"
WITNESS02 = "https://digitalarchives.episcopalarchives.org/the_witness/pdf/2002_Watermarked/Witness_20020501.pdf#page=3"


def documents():
    idx, army, tech, _ = official()
    docs = [dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=303",
                 archival_identifier="RG 226, Entry A1-224, Box 497",locator="Printed p. 303, rows 27, 28, 39; protected fields withheld"),
            dict(army,key=P+"army",locator="Pinned exact-field comparisons; two McCabe originals share a field, McCammon middle conflicts"),
            dict(tech,key=P+"tech",locator="Name spacing and reserve-entry layout; no employment adopted from a disputed return")]
    for k,url,title,creator,date,where in (
        ("witness46",WITNESS46,"The Witness: report on Ward McCabe's letter to Congress",None,"1946-05-16",
         "Image 14, Cambridge dateline: prewar FBI service and wartime intelligence in China; imprecise expansion of the OSS name"),
        ("witness49",WITNESS49,"Backfire: letter by Ward McCabe","Ward McCabe","1949-01-20",
         "Image 23, signed letter: reported FBI tenure and separate overseas wartime service"),
        ("witness02",WITNESS02,"Justice, not revenge: letter by Ward McCabe","Ward McCabe","2002-05",
         "Image 3, opening of signed letter: identifies 1936 as the year he started FBI work"),
    ):
        docs.append(source(P+k,url,title,creator,"The Witness; The Archives of the Episcopal Church",date,where,C))
    return docs


def build(db,comparison,context,started,completed):
    pin=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started) or (
       comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
       context["payload_sha256"],context["army_records_audited"])!=pin:
        raise ValueError("Recheck timestamp and pinned Army comparison.")
    pending=select_gaps(db,limit=8)
    targets={27,28,39}
    if pending["people_matching"]!=3 or {(p["page"],p["row_in_page"]) for p in pending["people"]}!={(PAGE,r) for r in targets}:
        raise ValueError("Recheck the last three first-inspection gaps.")
    if context["matches_by_printed_row"]!={str(r):[] for r in targets}:
        raise ValueError("Recheck literal unbroken surname forms; split Army spelling is reviewed separately.")
    expected={
        27:(True,"substantive_name_difference","160143","137","enlistment"),
        28:(True,"spacing_or_punctuation_only","160143","137","enlistment"),
        39:(False,"substantive_name_difference","011042","992","enlisted_reserve_corps"),
    }
    found, ordinals = {}, {}
    for row in comparison["rows"]:
        r=row["row"]
        if row["page"]!=PAGE or r not in targets:
            continue
        hit,=row["matches"]
        if row["comparison_basis"]!="exact_eight_digit" or hit["name_alignment"]!="name_conflict":
            raise ValueError(f"Recheck the exact field at {PAGE}/{r}.")
        found[r]=(row["shared_identifier"],hit["name_conflict_class"],hit["army_entry_date_code"],
                  hit["civilian_occupation_code"],hit["private_card_context"]["layout"])
        ordinals[r]=hit["record_ordinal"]
        existing=db.execute("""SELECT COUNT(*) FROM candidate_matches
            WHERE person_id=? AND candidate_type='identity' AND match_assessment='conflicting'
            AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=?""",
            (row["person_id"],row["source_record_id"],hit["record_ordinal"])).fetchone()[0]
        if existing!=1:
            raise ValueError(f"Preserve the existing conflict audit at {PAGE}/{r}.")
    if found!=expected or ordinals[27]!=ordinals[28] or ordinals[39]==ordinals[27]:
        raise ValueError("Recheck the repeated and conflicting original identifiers.")
    cases={
        27:("Ward McCabe",497,CONFLICT,1,"high_confidence",CONFLICT,None,
            "The 1946 report independently connects the distinctive name to wartime intelligence in China and earlier FBI work; it renders the agency name imprecisely. McCabe's signed letters corroborate the FBI association and give 1936 as the starting year. The separate shared-field Army card has a different name. The documented career is linked by name and wartime context only; the shared field conflict is explicitly retained.",
            "Box 497: inspect both signed McCabe jackets and obtain any FBI service and OSS transfer records. The FBI work is not automatically the immediate pre-OSS post.",
            ("army","tech","witness46","witness49","witness02"),[
                result("fbi","FBI","FBI employee (exact position not established)","employment","high",C,
                       "Reported starting in 1936; departure and transfer dates unverified","documented_prewar",
                       "Ward McCabe recalled entering FBI employment in 1936. A May 1946 report also identifies him as having worked for the FBI before his wartime service.",
                       "The 1949 letter describes roughly seven years of FBI work but does not fix the departure date, job title or immediate path into OSS. The testimony is independent of the disputed shared index field and does not resolve it.",
                       ("witness46","witness49","witness02"),field="named",start="1936"),
            ]),
        28:("William W McCabe",497,CONFLICT,1,"conflicting",CONFLICT,None,
            "The shared exact field retrieves the January 1943 Army card with matching given name and W. once the surname spacing is reconciled. The same field is printed for Ward McCabe, whose independently documented career is not transferred here. The Army card by itself cannot establish which signed original owns the field or name a prior employer.",
            "Box 497: compare both signed jackets, dated T 5 grade and independently documented service or locality before assigning the Army work category.",
            ("army","tech"),[]),
        39:("Curtis B McCammon",497,IDENTITY,1,"conflicting",IDENTITY,None,
            "The October 1942 reserve card from the exact field gives P., not the printed B. The unbroken-surname name search found neither as a literal result. Later same-name leads using P. do not correct the OSS original or establish an earlier civilian role. No school or student status is assigned.",
            "Box 497: compare the legible original B., full signed middle name and field against the Army reserve original, and seek an independently dated civilian record.",
            ("army","tech"),[]),
    }
    orgs=[dict(supplied_organization(db,"fbi","e88a4c18-5e0d-58aa-9ed4-787529fac74f","Federal Bureau of Investigation"),key=P+"fbi")]
    b=assemble(db,started,completed,documents(),orgs,cases,prefix=P,
               reviewer="Before OSS: last first inspections, McCabe and Box 497 field conflicts",page=PAGE)
    for d in b["sources"]:
        d["access_date"]=DATE
    for a,u in zip(b["research_attempts"],b["person_updates"],strict=True):
        row=int(a["key"].rsplit("-",1)[1])
        a["query_text"]=cases[row][0]+": exact and literal Army comparison, original OSS filing, and historical career follow-up where cited."
        a["rejection_reasons"]="Field repetition or middle-initial disagreement left open; no contested Army employment category transferred."
        u["archival_review_priority"]="critical" if row in (27,28) else "high"
    return b


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","context"):
        cli.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        cli.add_argument("--"+flag,required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(args.comparison.read_text()),json.loads(args.context.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
