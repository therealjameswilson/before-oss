"""Record two earlier careers without carrying a postwar employer backward."""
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
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1210-p122-opening-"
OUT = ROOT / "research/evidence-page122-opening_batch-1210_2026-12-01.json"


def build(db, started, completed):
    if datetime.fromisoformat(started) > datetime.fromisoformat(completed):
        raise ValueError("Review end must follow its start.")
    for row in (19, 34):
        prior = db.execute("""SELECT a.source_adapter,a.outcome,a.sources_reviewed FROM source_records s
            JOIN person_source_links USING(source_record_id) JOIN research_attempts a USING(person_id)
            WHERE s.source_page=122 AND s.source_row_number=?""", (row,)).fetchall()
        if prior != [("loc","no_result",0)]:
            raise ValueError(f"Recheck discovery history at page 122 row {row}.")
    index, *_ = official()
    docs = [
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=122",
             archival_identifier="RG 226, Entry A1-224, Boxes 194–195",locator="Printed p. 122, rows 19 and 34; protected fields withheld"),
        source(P+"annual","https://www.nlrb.gov/sites/default/files/attachments/pages/node-131/nlrb1940.pdf#page=17",
               "Fifth Annual Report of the National Labor Relations Board", "National Labor Relations Board", "U.S. Government Printing Office",
               "1940", "Printed p. 10 / PDF image 17, Region 13 Chicago staff entry: attorney and acting director", A),
        source(P+"history","https://www.nlrb.gov/sites/default/files/attachments/pages/node-82/judgesdivisionhistory.pdf#page=52",
               "A History of the National Labor Relations Board Judges Division", None, "National Labor Relations Board", "2004",
               "PDF image 52, fiscal 1940 context and citation to the original Region 13 staff listing", A),
        source(P+"lynch","https://scholarworks.indianapolis.iu.edu/server/api/core/bitstreams/aa20f6b1-f74e-4739-a96e-6b19e1c81578/content#page=50",
               "The Labor Branch of the Office of Strategic Services: An Academic Study from a Public History Perspective", "Doria Marie Lynch",
               "Indiana University, Department of History", "2007-08", "PDF image 50: identifies Isaiah Sol Dorfman as Labor Branch staff, citing the OSS/London War Diary", C),
        source(P+"gladwyne","https://collections.lowermerionhistory.org/home/full-text/contents/gladwyne/", "Gladwyne", None, "Lower Merion Historical Society",
               None,"Dorrance paragraphs following the estate photograph: named schools, 1941 graduation and Army entry before OSS", B),
        source(P+"inquirer","https://www.inquirer.com/philly/business/a-dynasty-divided-the-dorrance-legacy-of-control-20180807.html",
               "From the Archives: The Dorrance legacy of control at Campbell’s", "Jennifer Lin, Carol Horner, and Terry Bivens", "The Philadelphia Inquirer", "1991-03-18",
               "Republished August 7, 2018. Wartime chronology: Army induction, Signal Corps at Camp Crowder, and later OSS", C),
    ]
    organizations = [dict(supplied_organization(db,key,oid,name),key=P+key) for key,oid,name in (
        ("nlrb","ff44a1b8-3794-5839-bf93-0471ce4d5578","National Labor Relations Board"),
        ("princeton","ad6bb38c-850a-50e4-b092-d33163c93875","Princeton University"),
        ("signal","37fe0e48-9745-5a0a-8e04-6be9bc7c5c91","United States Army Signal Corps"),
    )]
    cases = {
        19:("Isaiah S Dorfman",194,"in_progress",1,"high_confidence","documented_prewar_employer_found",["Isaiah Sol Dorfman"],
            "The uncommon initialized name in Box 194 and the contemporary federal report agree. A separately sourced academic study identifies Isaiah Sol Dorfman as OSS Labor Branch staff and cites the war diary. The signed personnel file has not been examined.",
            "Box 194: find the first OSS appointment and the end of the NLRB job; compare any later wartime legal assignment or concurrent teaching before classifying the immediate predecessor.",(),[
            result("nlrb","National Labor Relations Board","Region 13 attorney and acting director","employment","high",A,
                   "Listed in the annual report for the fiscal year ending June 30, 1940; duration unknown","documented_prewar",
                   "The National Labor Relations Board’s 1940 annual report lists Isaiah S. Dorfman as the attorney and acting director of its Chicago region.",
                   "This is a dated official staff entry before OSS formation. It does not establish the dates of his acting directorship, last civilian job or first OSS duty.",
                   ("annual",),("index","history","lynch"),field="named",location=("Chicago","Illinois","United States")),
        ]),
        34:("John T Dorrance",195,"in_progress",1,"high_confidence","occupation_only_found",["John T. Dorrance Jr.","Jack Dorrance"],
            "Independent accounts distinguish the Princeton-educated wartime OSS member called Jack from the earlier company founder who died in 1930. The printed index omits Junior; no accession or grade is inferred.",
            "Box 195: check signed appointment and Signal Corps orders for the last duty immediately preceding OSS. The reported later Campbell career is not earlier employment.",(),[
            result("princeton","Princeton University","Student; 1941 graduating class","student","high",B,"Graduation reported in 1941; enrollment dates unknown","documented_prewar",
                   "The historical society reports that John T. Dorrance graduated from Princeton in 1941 before entering the Army.",
                   "The student affiliation is earlier than OSS formation. Neither the historical society nor the newspaper describes the school as his employer.",
                   ("gladwyne","inquirer"),("index",),location=("Princeton","New Jersey","United States")),
            result("signal","Signal Corps","Army Signal Corps officer at Camp Crowder","military_assignment","high",C,
                   "After July 1941 Army induction and before later OSS service; exact posting dates unknown","documented_prewar",
                   "The Philadelphia Inquirer’s career account places Dorrance at Camp Crowder with the Army Signal Corps before his later OSS service in China.",
                   "The account establishes the broad sequence but does not rule out an intervening assignment or establish a direct transfer. This is military service, not an earlier Campbell Soup job.",
                   ("inquirer",),("index","gladwyne"),location=("Neosho","Missouri","United States")),
        ]),
    }
    bundle = assemble(db,started,completed,docs,organizations,cases,prefix=P,page=122,
                      reviewer="Before OSS: contemporary federal roster and independent career chronology")
    for doc in bundle["sources"]:
        doc["access_date"] = "2026-12-01"
    return bundle


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
