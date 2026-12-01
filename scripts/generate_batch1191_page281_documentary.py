"""Adjudicate two biographies beyond their saved library discovery attempts."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1191-p281-doc-"
OUT = ROOT / "research/evidence-page281-documentary_batch-1191_2026-12-01.json"
PRINCETON = "https://www.princeton.edu/~ferguson/Old_files/colls1.htm.back"
LOFTFIELD = "https://econtent.unm.edu/digital/api/collection/nmhhc/id/18/download"


def build(db, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    priors = db.execute("""
        SELECT s.source_row_number,a.source_adapter,a.outcome,a.sources_reviewed
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN research_attempts a USING(person_id)
        WHERE s.source_page=281 AND s.source_row_number IN (2,21)
        ORDER BY 1,a.attempt_number
    """).fetchall()
    if priors != [(2,"loc","candidate_found",0),(21,"loc","no_result",0)]:
        raise ValueError("Reconcile any intervening reviews rather than replacing their outcomes.")
    idx, *_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=281",
             archival_identifier="RG 226, Entry A1-224, Box 459",locator="Printed p. 281, rows 2 and 21"),
        dict(source(P+"princeton",PRINCETON,"Master List of Finding Aids: William W. Lockwood Papers",
                    "Princeton University Library","Princeton University Library",None,
                    "William Wirt Lockwood entry: American Council research secretary 1935–40 and executive secretary 1941–43",B),
             archival_identifier="Seeley G. Mudd Manuscript Library, MC086"),
        source(P+"hawaii","https://manoa.hawaii.edu/library/wp-content/uploads/2022/02/IPR_SectE_Final.pdf#page=74",
               "Institute of Pacific Relations Correspondence Files: Significant Names",
               "University of Hawaiʻi at Mānoa Library","University of Hawaiʻi at Mānoa Library",None,
               "PDF image 74, folders E-34/20–25: Council correspondence with Lockwood, 1941–42",B),
        source(P+"shield","https://www.phikappapsiarchive.com/wp-content/uploads/2012/03/1979-80_vol100_no1-3.pdf#page=29",
               "The Shield: In Memoriam, William W. Lockwood","Phi Kappa Psi","Phi Kappa Psi archive","1980-02",
               "Printed p. 29: executive secretary, 1943–45 Army OSS chronology and major rank",C),
        source(P+"oral",LOFTFIELD+"#page=5","Interview with Robert B. Loftfield, Ph.D.","Robert B. Loftfield; Jake Spidle, interviewer",
               "University of New Mexico Libraries, New Mexico Health Historical Collection","1984-07-20",
               "PDF images 5–7, transcript pp. 1–3: Harvard study, early factory work, and OSS-associated research before the 1944 draft",B),
        source(P+"unm","https://hsc.unm.edu/medicine/alumni-giving/memorials/remembrances/memorialprofiles/loftfield.html",
               "Robert B. Loftfield, PhD","University of New Mexico School of Medicine","University of New Mexico",None,
               "Institutional biography confirms full initialized name and undergraduate and doctoral work at Harvard",B),
    ]
    orgs = [
        dict(supplied_organization(db,"harvard","45ddf347-21c6-59f5-a8ae-517418adf941","Harvard University"),key=P+"harvard"),
        dict(key=P+"american-ipr",canonical_name="American Council of the Institute of Pacific Relations",
             historical_name="American Council of the IPR",organization_type="research organization",
             sector="academia_and_research",country="United States",
             parent_organization_id="b7b7e9f6-50fa-56a8-8fad-a6eec01b7cac",
             normalization_notes="Use the U.S. national council named by the Princeton finding aid, not the international parent as employer."),
    ]
    cases = {
        2: (
            "William W Lockwood",459,"in_progress",1,"high_confidence","documented_prewar_employer_found",["William Wirt Lockwood"],
            "Princeton's papers identify the complete name and both Council roles. The Phi Kappa Psi memorial independently matches the original major rank and identifies his 1943–45 Army OSS service. The correspondence inventory independently corroborates his U.S. Council work.",
            "Box 459: compare signed Council departure and Army or OSS appointment dates. Both executive secretary and Army service are dated in 1943; do not assume no overlap or intervening duty.",
            (),[
                result("american-ipr","American Council of the IPR","Research secretary","employment","high",B,
                       "1935–1940 in the Princeton collection entry","documented_prewar",
                       "Princeton's collection guide records William Wirt Lockwood as research secretary of the American Council from 1935 to 1940.",
                       "This is an earlier civilian role at the U.S. council, distinct from later executive secretary service.",
                       ("princeton",),("index","shield"),start="1935",end="1940",field="named"),
                result("american-ipr","American Council of the IPR","Executive secretary","employment","high",B,
                       "1941–1943 in the Princeton guide; Army OSS service is also dated from 1943","documented_prewar",
                       "Princeton's collection guide names Lockwood as executive secretary of the American Council from 1941 to 1943.",
                       "Dated Council correspondence and the memorial corroborate the independently established role. Exact 1943 transition dates are absent, so this is not presented as immediate or as the last civilian employment.",
                       ("princeton","hawaii"),("shield","index"),start="1941",end="1943",field="named"),
            ],
        ),
        21: (
            "Robert B Loftfield",459,"in_progress",1,"high_confidence","occupation_only_found",None,
            "A first-person interview uses the distinctive complete initialized name and explicitly recounts Army and OSS service, consistent with the indexed corporal. The university biography independently corroborates Harvard education.",
            "Box 459: find a signed or contemporary employment record naming the summer factory and separately date OSS-related civilian research and formal Army assignment. Do not treat industry interviews or later research appointments as civilian employers.",
            (),[
                result("harvard","Harvard","Chemistry student","student","high",B,
                       "Undergraduate and early graduate work before his 1944 draft; degree completed after service",
                       "documented_prewar",
                       "The oral history and university biography identify Harvard undergraduate and graduate study, with coursework already under way before his formal wartime assignment.",
                       "The interview describes research associated with OSS before the draft. It does not give the exact first OSS date, prove university employment, or establish the immediate pre-OSS status.",
                       ("oral","unm"),("index",),location=("Cambridge","Massachusetts","United States")),
                result(None,None,"Summer factory worker","employment","high",B,
                       "Earlier summers, recalled while discussing the decision to pursue graduate school; years not stated",
                       "documented_prewar",
                       "Loftfield recalls working summers in a factory before choosing to continue his education.",
                       "The factory is unnamed. He describes interviewing with chemical companies, not working for them; no named corporation, exact job duties, or last civilian employer is inferred.",
                       ("oral",),("index",),field="unnamed"),
            ],
        ),
    }
    bundle = assemble(db,started,completed,docs,orgs,cases,prefix=P,page=281,
                      reviewer="Before OSS: individual bibliographic and oral-history adjudication beyond automated discovery")
    for doc in bundle["sources"]:
        doc["access_date"] = "2026-12-01"
    return bundle


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
