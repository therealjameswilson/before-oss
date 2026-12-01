"""Document Duncan Chaplin Lee's earlier law practice and separate 1942 roles."""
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

P = "b1180-p270-lee-"
OUT = ROOT / "research/evidence-page270-duncan-lee_batch-1180_2026-11-30.json"
FBI = "https://vault.fbi.gov/William%20J%20Donovan%20/William%20J%20Donovan%20Part%2003"
YALE = "https://ead-pdfs.library.yale.edu/5674.pdf#page=4"


def build(db, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx, *_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=270",
             archival_identifier="RG 226, Entry A1-224, Box 441",locator="Printed p. 270, row 27"),
        source(P+"fbi-personnel",FBI,"William J. Donovan FBI file, Part 3: War Department record summary",
               "Federal Bureau of Investigation","FBI Vault",None,
               "Paragraph summarizing War Department questionnaire and September 1939–July 1, 1942 private employment",A),
        source(P+"fbi-statement",FBI+"#page=21","William J. Donovan FBI file, Part 3: Duncan C. Lee statement summary",
               "Federal Bureau of Investigation","FBI Vault",None,
               "FBI summary of G-2 memorandum dated September 12, 1951 and Lee's June 21, 1951 statement; law firm and Russian War Relief",A),
        source(P+"yale",YALE,"Guide to the Duncan Chaplin Lee and John Lee Papers",None,
               "Yale University Library, Manuscripts and Archives",None,
               "PDF image 4, biographical history; 1939–42 private work and transition to wartime service",B),
        source(P+"court","https://www.nycourts.gov/courts/ad1/centennial/Bios/omcgivern2.shtml",
               "Justice Owen McGivern: biographical profile",None,"New York State Unified Court System",None,
               "Historical firm name in 1937 and a later name; does not establish employment of Lee",B),
        source(P+"peake","https://www.cia.gov/resources/csi/static/Intel-Officers-Bookshelf-58.2.pdf#page=12",
               "Intelligence Officer's Bookshelf: discussion of A Very Principled Boy",
               "Hayden Peake","CIA Center for the Study of Intelligence, Studies in Intelligence","2014-06",
               "Volume 58, no. 2, PDF image 12 under A Very Principled Boy; spring 1942 COI affiliation",C),
        source(P+"agency","https://www.archives.gov/research/guide-fed-records/groups/263.html#263.2",
               "Records of the Central Intelligence Agency, §263.2",None,"National Archives and Records Administration",None,
               "Historical note, June 13, 1942 division of Coordinator of Information functions; not an individual transfer roster",A),
    ]
    orgs = [
        dict(supplied_organization(db,"firm","4c180026-8a07-5d3a-807e-b7cd548ef418",
                                   "Donovan, Leisure, Newton and Lumbard"),key=P+"firm"),
        dict(supplied_organization(db,"coi","70915c6a-2d7e-51e7-b1c5-55de6a714851",
                                   "Office of the Coordinator of Information"),key=P+"coi"),
        dict(key=P+"rwr",canonical_name="Russian War Relief",historical_name="Russian War Relief",
             organization_type="wartime relief organization",sector="labor_nonprofit_and_religion",country="United States",
             normalization_notes="The U.S. relief organization in Lee's statement. Distinct from his employing law firm."),
    ]
    cases = {
        27: ("Duncan C Lee",441,"not_started",0,"confirmed","verified_employer_found",["Duncan Chaplin Lee"],
            "The initialized name in an official FBI file links the War Department questionnaire, Donovan reference and OSS duties. Yale identifies the same personal papers, full name, legal career and wartime appointment. The court history corroborates the period firm spelling but is not evidence for this individual's employment.",
            "Box 441: inspect the effective COI, OSS and commissioning paperwork to reconcile the spring 1942 and July 1 dates and any concurrent duties. Request signed occupational history for the employment record, if available.",
            ("court",),[
                result("firm","Donovan, Leisure, Newton, and Lumbard","Attorney","employment","confirmed",A,
                       "War Department employment summary gives September 1939–July 1, 1942","strongly_date_bounded",
                       "War Department records summarized by the FBI date Lee’s New York law-firm employment from September 1939 to July 1, 1942.",
                       "Last documented civilian employer before wartime commissioned service. The official employment summary and Lee's own retrospective statement use Lumbard. Yale uses Irvine, and the CIA review uses Lombard. The period form is preferred; the surviving dates do not settle whether early government work overlapped private employment.",
                       ("fbi-personnel","fbi-statement"),("yale","court","peake"),start="1939-09",end="1942-07-01",
                       location=("New York","New York","United States"),last=True,field="named"),
                result("rwr","Russian War Relief","Part-time general counsel and national board member","professional_affiliation","high",A,
                       "September 1941 through June 1942, according to Lee's statement","temporal_relation_uncertain",
                       "Lee reported acting as general counsel and a national board member of Russian War Relief through an arrangement with his law firm.",
                       "The part-time role began before OSS through an arrangement with the firm. The precise June separation day and any overlap with first OSS duty are unknown. No separate salary or employment contract is stated.",
                       ("fbi-statement",),("fbi-personnel",),start="1941-09",end="1942-06",location=(None,None,"United States")),
                result("coi","office of the coordinator of information","Government staff appointment (possible immediate predecessor)",
                       "government_assignment","medium",C,"Spring 1942 in the CIA review; individual order not inspected","probable_immediate",
                       "A CIA historical book review places Lee in the Office of the Coordinator of Information in spring 1942, before his OSS work.",
                       "The Yale guide describes the move from law practice to the newly created OSS without separately identifying COI. The War Department employment summary runs to July 1. These chronologies may reflect overlap or retrospective agency naming; they do not establish the exact appointment or transfer date.",
                       ("peake",),("agency","fbi-personnel","yale"),immediate=True,location=("Washington","District of Columbia","United States")),
            ]),
    }
    b = assemble(db,started,completed,docs,orgs,cases,prefix=P,page=270,
                 reviewer="Before OSS: contemporaneous firm nomenclature, wartime employment chronology, and bounded uncertainty")
    a, = b["research_attempts"]
    a.update(query_text="Duncan C. Lee / Duncan Chaplin Lee; OSS index, Yale manuscript guides, FBI employment and signed-statement summaries, period law firm and relief work, and COI chronology.",
             rejection_reasons="Do not replace the period Lumbard name with the later Irvine form; no salary is shown for Russian War Relief and a spring COI appointment remains qualified.",
             research_notes=a["research_notes"]+f" Inspected the FBI file ({FBI}), the Yale guide ({YALE}), the state court's firm chronology, and the CIA historical review.")
    return b


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
