"""Save page 259 primary-source findings; preserve the contradictory board chronology."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1169-p259-open-"
OUT = ROOT / "research/evidence-page259-opening_batch-1169_2026-11-30.json"


def build(db, comparison, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    if (comparison["payload_sha256"],comparison["source_records_scanned"]) != (ARMY_BULK_SHA256,ARMY_BULK_RECORDS):
        raise ValueError("Use the verified, pinned Army comparison.")
    row, = [r for r in comparison["rows"] if r["page"]==259 and r["row"]==30]
    hit, = row["matches"]
    if (row["comparison_basis"],hit["name_alignment"],hit["army_entry_date_code"]) != ("exact_eight_digit","name_agrees","230443"):
        raise ValueError("Recheck the protected comparison and 1943 Army entry.")
    idx, army, *_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=259",
             archival_identifier="RG 226, Entry A1-224, Boxes 420–422",locator="Printed p. 259, rows 30 and 37; protected fields withheld"),
        dict(army,key=P+"army",locator="Pinned April 1943 Army entry, exact field and aligned name; protected fields withheld"),
        dict(source(P+"board","https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=57",
                    "OSS board proceedings, May 1944","Office of Strategic Services","Hoover Institution Library & Archives","1944-05",
                    "PDF image 57, section LXI; individual’s civilian occupations and internally inconsistent assignment chronology",A),
             archival_identifier="Hoover digital media item 331573"),
        dict(source(P+"cia-background","https://www.cia.gov/readingroom/docs/OS%20-%20KRONTHAL%2C%20JAMES%20SPEY%5B15771687%5D.pdf#page=7",
                    "CIA summary of James Speyer Kronthal’s prewar personal history","Central Intelligence Agency","CIA FOIA Electronic Reading Room",None,
                    "PDF image 7, paragraph labeled PHS; financial analyst, company liquidation and art-history teaching",A),
             archival_identifier="CIA release document C06619070"),
        dict(source(P+"cia-employment","https://www.cia.gov/readingroom/docs/OS%20-%20JAMES%20SPEYER%20KRONTHA%5B15780977%5D.pdf#page=1",
                    "CIA summary of James Speyer Kronthal’s government employment","Central Intelligence Agency","CIA FOIA Electronic Reading Room",None,
                    "PDF image 1, employment history, civilian appointment beginning April 1942 and subsequent Army captaincy; image 3, paragraph 2, banking employer",A),
             archival_identifier="CIA release document C06619119"),
        source(P+"nara-coi","https://text-message.blogs.archives.gov/2021/08/24/the-creation-of-the-office-of-strategic-services-oss/",
               "The Creation of the Office of Strategic Services (OSS)",None,"National Archives, The Text Message","2021-08-24",
               "History of COI and establishment of OSS in June 1942; institutional context, not individual employment evidence",B),
    ]
    orgs = [dict(supplied_organization(db,k,oid,n),key=P+k) for k,oid,n in (
        ("army","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),
        ("harvard","424dc6b1-0792-5994-8f9f-9e8feb5b2b78","Harvard University"),
        ("radcliffe","8b718239-988a-55f0-a231-decd01eb0642","Radcliffe College"),
        ("coi","70915c6a-2d7e-51e7-b1c5-55de6a714851","Office of the Coordinator of Information"),
    )]
    orgs.append(dict(key=P+"speyer",canonical_name="Speyer & Co.",historical_name="Speyer & Company",
                     organization_type="banking firm",sector="finance_and_banking",city="New York",state_or_region="New York",
                     country="United States",normalization_notes="U.S. banking firm named in the CIA personal-history summary; not a successor institution or a similarly named European partnership."))
    cases = {
        30: ("Alexander S Krivokapich",421,"not_started",0,"confirmed","conflicting_sources",[],
             "The contemporary board record identifies Staff Sergeant Alexander S. Krivokapich by full indexed name. The protected exact-field comparison independently corroborates the aligned name and Army entry in April 1943. The board typed an earlier OSS assignment date despite stating the later Army entry.",
             "Box 421: seek signed assignment orders and dated civilian work papers to identify the firms, establish the correct OSS reporting date, and determine any intervening role.",
             ("army",),[
            result(None,None,"Architect","employment","confirmed",A,"Earlier civilian life; exact work dates not stated","documented_prewar",
                   "The OSS board’s individual entry says that Krivokapich had worked as an architect in civilian life.",
                   "The account gives an occupation before service, not a named practice, employer, exact dates or proof that this was his last civilian role.",
                   ("board",),field="unnamed"),
            result(None,None,"Coffee plant operator","employment","confirmed",A,"Earlier civilian life; exact work dates not stated","documented_prewar",
                   "The OSS board’s individual entry also reports that Krivokapich had worked as a coffee plant operator in civilian life.",
                   "This is the source's occupational wording. No firm, location, duties or sequence between his two reported occupations is established.",
                   ("board",),field="unnamed"),
            result("army","Army","Entered Army; first OSS assignment date disputed","military_assignment","conflicting",A,
                   "Army entry April 1943; board's recorded OSS assignment date is inconsistent","temporal_relation_uncertain",
                   "The board gives April 1943 Army entry but records October 1942 as his OSS assignment. The enlistment entry agrees on April 1943, not an OSS date.",
                   "The source places the listed OSS assignment before the stated Army entry. Neither date is silently replaced, and an immediate predecessor cannot be asserted until orders are examined.",
                   ("board","army")),
        ]),
        37: ("James S Kronthal",422,"not_started",0,"high_confidence","documented_prewar_employer_found",["James Speyer Kronthal"],
             "Two official CIA records agree on the complete name, the early banking chronology, wartime government affiliation and the captain grade indexed by NARA. The April 1942 shorthand 'OSS' is clarified by the employment summary's COI/OSS civilian entry before the dated Army captaincy.",
             "Box 422: verify teaching appointment type, dates, pay arrangements, any intervening employer, and continuity on the COI-to-OSS transition.",
             ("nara-coi",),[
            result("speyer","Speyer & Company","Financial analyst","employment","confirmed",A,
                   "October 1934 to company liquidation in 1938; end month not stated","documented_prewar",
                   "The CIA’s summary of Kronthal’s personal history identifies Speyer & Company as his employer and records his work as a financial analyst from October 1934 until 1938.",
                   "The finance job predates his documented art-history teaching and government appointment. It is not marked as his final employer.",
                   ("cia-background","cia-employment"),start="1934-10",end="1938",location=("New York","New York","United States"),field="named"),
            result("harvard","Harvard","Art-history teaching","professional_affiliation","high",A,
                   "After 1938 and before the April 1942 government start; exact terms not stated","documented_prewar",
                   "The CIA personal-history summary reports that Kronthal taught art history at Harvard after leaving the banking firm.",
                   "The summary describes teaching, not an appointment letter, pay record, term dates or exclusivity. Preserve the institutional affiliation without assuming who paid him or when he stopped.",
                   ("cia-background",),("cia-employment","nara-coi"),location=("Cambridge","Massachusetts","United States")),
            result("radcliffe","Radcliffe","Art-history teaching","professional_affiliation","high",A,
                   "After 1938 and before the April 1942 government start; exact terms not stated","documented_prewar",
                   "The CIA personal-history summary also reports that Kronthal taught art history at Radcliffe.",
                   "This is distinct from Harvard teaching; the summary does not establish when or on whose payroll he taught.",
                   ("cia-background",),("cia-employment",),location=("Cambridge","Massachusetts","United States")),
            result("coi","Coordinator of Information (COI)/OSS","Civilian employee","government_assignment","medium",A,
                   "Combined COI/OSS employment entry begins 7 April 1942; exact individual OSS transition not stated","probable_immediate",
                   "Kronthal’s employment history records a combined COI/OSS civilian appointment beginning on 7 April 1942, before the OSS existed.",
                   "The official employment summary spans both institutions and does not break out a personal transfer date. COI is the best-supported immediately preceding agency, not a new civilian employer or a dated OSS appointment on 7 April.",
                   ("cia-employment",),("nara-coi",),start="1942-04-07",immediate=True),
        ]),
    }
    b = assemble(db, started, completed, docs, orgs, cases, prefix=P, page=259,
                 reviewer="Before OSS: dated banking work, teaching, occupations and conflicting wartime orders")
    for item in [*b["claims"],*b["affiliations"]]:
        if item["claim_confidence"]=="conflicting":
            item["publication_status"]="conflicting"
    return b


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--database",type=Path,required=True)
    p.add_argument("--comparison",type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(a.comparison.read_text()),a.started,a.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
