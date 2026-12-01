"""Keep a documented oil lead separate from attribution to either index original."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1166_page256_documentary import assemble

P="b1192-p282-loofbourow-"
OUT=ROOT/"research/evidence-page282-loofbourow_batch-1192_2026-12-01.json"


def build(db, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    originals=db.execute("""
        SELECT s.source_row_number,p.person_id,p.display_name,s.box_number,
               COALESCE(length(s.serial_number_normalized),0), p.research_status
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        WHERE s.source_page=282 AND p.possible_duplicate_group='p282-frederick-loofbourrow-loofburrow-b621'
        ORDER BY 1
    """).fetchall()
    if [r[:1]+r[2:] for r in originals]!=[
        (30,"Frederick Loofbourrow",461,0,"not_started"),
        (32,"Frederick Loofburrow",461,0,"not_started"),
    ] or len({r[1] for r in originals})!=2:
        raise ValueError("Recheck the two unnumbered Fredericks without changing their source links.")
    idx,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=282",
             archival_identifier="RG 226, Entry A1-224, Box 461",locator="Printed p. 282, rows 30 and 32; two original spellings"),
        source(P+"iwg","https://www.archives.gov/iwg/reports/june-2000.html","Previously Classified OSS Records",
               "Nazi War Criminal Records Interagency Working Group","National Archives and Records Administration","2000-06-26",
               "Switzerland section identifies Frederick R. Loofbourow in contemporaneous OSS-related records",A),
        source(P+"swiss","https://www.sem.admin.ch/dam/sem/de/data/publiservice/service/forschung/2003-prominente-fluechtlinge-im-schweizer-exil-dfi.pdf.download.pdf/2003-prominente-fluechtlinge-im-schweizer-exil-dfi.pdf#page=53",
               "Prominente Flüchtlinge im Schweizer Exil","Swiss migration authorities","Swiss State Secretariat for Migration digital copy","2003",
               "PDF image 53, note 159; Frederick R., Board of Economic Warfare dispatch and Zürich consulate work",B),
        source(P+"petersen","https://www.psupress.org/books/titles/0-271-01485-7.html",
               "From Hitler’s Doorstep: The Wartime Intelligence Reports of Allen Dulles, 1942–1945",
               "Neal H. Petersen, editor","Penn State University Press","1996",
               "Bibliographic pointer to p. 625 for prewar Standard Oil of New Jersey; the full page was not inspected",C),
        source(P+"kamber","https://peterkamber.de/index.php/de/silone","Ignazio Silone","Peter Kamber","Author’s research archive",None,
               "Commentary citing and reproducing Petersen p. 625 on Standard Oil of New Jersey and the later federal posting; not independent corroboration of Petersen",C),
        source(P+"utah","https://www.uen.org/utah_history_encyclopedia/l/LOOFBOUROW_FREDERICK.shtml",
               "Loofbourow, Frederick","Utah History Encyclopedia","Utah Education Network",None,
               "Identifies Frederick Charles Loofbourow as a different candidate; the judge’s career is not transferred",B),
    ]
    shared=("The published archival record names Frederick R. Loofbourow. The Swiss study dates his Board of Economic Warfare dispatch to 1942. "
            "Peter Kamber reproduces an editorial note from Neal Petersen citing prewar Standard Oil of New Jersey work. "
            "That oil lead and the federal assignment belong to the fully initialized historical candidate, not independently to either unnumbered index spelling. "
            "Kamber's reproduction is not independent corroboration of Petersen and the Utah judge Frederick Charles is a distinct namesake.")
    cases={
        30: ("Frederick Loofbourrow",461,"not_started",0,"ambiguous","needs_identity_review",None,
             "This original spells the surname Loofbourrow. "+shared,
             "Box 461, row 30: verify the signed spelling and full R. from this original; compare the separately filed row 32, then confirm the Page 625 employment note and seek dated corporate records before publication.",
             ("iwg","swiss","petersen","kamber","utah"),[]),
        32: ("Frederick Loofburrow",461,"not_started",0,"ambiguous","needs_identity_review",None,
             "This original spells the surname Loofburrow. "+shared,
             "Box 461, row 32: check the original spelling, full middle name and exact federal start date separately from row 30. Do not assign the oil lead or merge originals without signed corroboration.",
             ("iwg","swiss","petersen","kamber","utah"),[]),
    }
    b=assemble(db,started,completed,docs,[],cases,prefix=P,page=282,
               reviewer="Before OSS: American, Swiss and publishing references; preserve both original names")
    for d in b["sources"]:
        d["access_date"]="2026-12-01"
    for u in b["person_updates"]:
        u["archival_review_priority"]="high"
    for a in b["research_attempts"]:
        a["rejection_reasons"]=("No signed initial, service field or matching personnel record uniquely links either index filing to "
                                "the fully initialized historical candidate; no employer claim adopted.")
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    a=parser.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,a.started,a.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
