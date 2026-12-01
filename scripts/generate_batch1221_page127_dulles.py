"""Resolve the misspelled Dulles entry through an independent exact box citation."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1221-p127-dulles-"
DATE = "2026-12-01"
OUT = ROOT / "research/evidence-page127-dulles_batch-1221_2026-12-01.json"


def build(db, started, completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review timestamps must be ordered.")
    original, = db.execute("""SELECT s.last_name_raw,s.first_name_raw,s.middle_initial_raw,s.rank_raw,
      s.box_number,p.research_status,p.research_attempt_number,
      (SELECT count(*) FROM claims c WHERE c.person_id=p.person_id)
      FROM source_records s JOIN person_source_links USING(source_record_id)
      JOIN person_entities p USING(person_id) WHERE s.source_page=127 AND s.source_row_number=5""").fetchall()
    if original!=("Dullles","Allen","W",None,203,"needs_identity_review",2,0):
        raise ValueError("Recheck the printed surname, grade, box, and previous review.")
    idx,*_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=127",
             archival_identifier="RG 226, Entry A1-224, Box 203",locator="Printed p. 127, row 5, Dullles with three l characters, verified against original"),
        dict(source(P+"box","https://www.bpb.de/themen/deutschlandarchiv/211519/dokumentation-zu-einer-moeglichen-spionagetaetigkeit-von-franz-josef-strauss-fuer-das-office-of-strategic-services-oss/",
                    "Dokumentation: Zu einer möglichen Spionagetätigkeit von Franz Josef Strauß für das Office of Strategic Services (OSS)",
                    "Enrico Brissa","Deutschland Archiv / Bundeszentrale für politische Bildung","2015-09-05",
                    "Two notes explicitly cite Allen W. Dulles's award file in NARA RG 226, Entry 224, Box 203",B),
             archival_identifier="RG 226, Entry 224, Box 203; Allen W. Dulles award file, cited by Brissa"),
        source(P+"coi","https://www.archives.gov/publications/prologue/2002/spring/fritz-kolbe-1",
               "A Time to Act: The Beginning of the Fritz Kolbe Story, 1900–1943","Greg Bradsher",
               "Prologue / National Archives","2002","Spring issue, Dulles recruitment paragraph and note 87; dates opening of COI's New York office to January 1942",B),
        source(P+"transition","https://www.archives.gov/research/guide-fed-records/groups/226.html",
               "Records of the Office of Strategic Services: Guide to Federal Records",None,
               "National Archives",None,"Sections 226.1 and 226.2: remaining COI units redesignated OSS June 13, 1942",A),
        dict(source(P+"cia","https://www.cia.gov/readingroom/docs/CIA-RDP57-00384R000100150018-8.pdf#page=2",
                    "Allen W. Dulles: CIA appointment release and biographical note", "Central Intelligence Agency",
                    "CIA Freedom of Information Act Electronic Reading Room","1951-08-23",
                    "PDF image 2: departure from diplomatic service to join Sullivan and Cromwell in 1926; earlier English teaching and diplomatic work",A),
             archival_identifier="CIA-RDP57-00384R000100150018-8"),
        source(P+"frus","https://history.state.gov/historicaldocuments/frus1923v02/d723",
               "The Chief of the Division of Near Eastern Affairs, Department of State (Dulles) to the Under Secretary of State (Phillips)",
               "Allen W. Dulles","Office of the Historian, U.S. Department of State","1922-09-19",
               "FRUS 1923, volume II, document 723; confirms Dulles’s position in September 1922",A),
        dict(source(P+"bio","https://www.cia.gov/readingroom/docs/CIA-RDP99-00418R000100170003-1.pdf#page=1",
                    "Allen Welsh Dulles: biographical note","Central Intelligence Agency",
                    "CIA Freedom of Information Act Electronic Reading Room",None,
                    "PDF images 1–2: early English teaching, diplomatic service from 1916 to 1926, Sullivan and Cromwell beginning 1926, subsequent OSS service",A),
             archival_identifier="CIA-RDP99-00418R000100170003-1"),
    ]
    orgs=[dict(supplied_organization(db,k,oid,n),key=P+k) for k,oid,n in (
        ("coi-org","7717ee63-f94b-59b6-a06e-5b0f44350338","Coordinator of Information"),
        ("firm","db1ec179-5bfe-5bfc-a710-1f3cec66e7c4","Sullivan & Cromwell"),
        ("state","4d2fbb5f-218d-5445-b7b3-4c2fd22f0286","United States Department of State"),
    )]
    cases={5:("Allen W Dullles",203,"needs_identity_review",2,"high_confidence","verified_employer_found",
        ["Allen W. Dulles","Allen Welsh Dulles"],
        "The index prints Allen W. Dullles in RG 226, Entry 224, Box 203. Brissa independently cites the named Allen W. Dulles award file in that exact series and box. The CIA and National Archives independently match the initialized name, career and wartime OSS assignment. The printed triple-l spelling is retained; the physical file itself was not inspected.",
        "Box 203: inspect original award and appointment papers for precise COI entry, OSS reassignment and law-firm leave dates, and identify the earlier teaching institution from a dated record.",
        ("box",),[
            result("coi-org","Coordinator of Information","Head of the New York office, Coordinator of Information",
                   "government_assignment","high",B,
                   "New York office opening January 1942; relevant COI units redesignated OSS June 13, 1942",
                   "strongly_date_bounded",
                   "The National Archives history places Dulles at the opening of the New York COI office in January 1942. The RG 226 guide dates the redesignation of the non-OWI units as OSS to June 13.",
                   "This is the last documented institutional affiliation before OSS. The January date refers to the office opening, not an exact personal appointment date. No intervening assignment is documented.",
                   ("coi","transition"),("index","box","cia"),immediate=True,location=("New York","New York","United States")),
            result("firm","Sullivan and Cromwell","Attorney","employment","high",A,
                   "Joined in 1926; pre-COI attorney role corroborated; exact leave date not documented",
                   "strongly_date_bounded",
                   "The CIA appointment release identifies Sullivan and Cromwell as the New York firm Dulles joined in 1926. The National Archives history identifies him as a New York attorney at recruitment for COI.",
                   "This is the last documented private-sector job before the intervening COI assignment. Neither source establishes a precise end date or formal resignation.",
                   ("cia","coi"),("index","box","bio"),start="1926",last=True,field="named",location=("New York","New York","United States")),
            result("state","Department of State","Diplomatic officer; later Chief of the Division of Near Eastern Affairs",
                   "government_assignment","high",A,"Diplomatic service 1916–1926; division chief supported in 1922",
                   "documented_prewar",
                   "The CIA chronology describes Dulles’s diplomatic service until 1926. His September 1922 memorandum identifies him as Chief of the Division of Near Eastern Affairs.",
                   "Earlier public service, separate from the later private law position and the wartime COI assignment.",
                   ("cia","frus","bio"),("box",),start="1916",end="1926"),
            result(None,None,"English teacher; institution not established","unknown","high",A,
                   "Between undergraduate study and graduate degree in 1916; exact term unverified","documented_prewar",
                   "The CIA records that Dulles taught English for a year in Allahabad before joining the diplomatic service.",
                   "No school or employing institution is identified in the reviewed sources; do not infer a named employer.",
                   ("cia","bio"),("box",),location=("Allahabad",None,"India")),
    ])}
    b=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=127,
               reviewer="Before OSS: exact archival box corroboration and documentary chronology")
    for d in b["sources"]:
        d["access_date"]=DATE
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
