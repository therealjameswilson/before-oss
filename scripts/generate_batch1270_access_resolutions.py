"""Revisit two source-access dispositions without assuming either OSS transfer."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

DATE = "2026-12-01"
OUT = ROOT / f"research/evidence-access-resolutions_batch-1270_{DATE}.json"
VERSION = "b1270-access-resolutions-v1"
BLOCKED = "blocked_by_source_access"
NSA = "https://www.nsa.gov/portals/75/documents/news-features/declassified-documents/friedman-documents/correspondence/FOLDER_367/41732269077150.pdf"
HOOVER = "https://digitalcollections.hoover.org/objects/73283/oss-board-of-officers-cairo-report"
TIMELINE = "https://www.archives.gov/research/military/ww2/oss/timeline"
CREAVEN = "95cf3e41-ddb2-589b-9a9d-c65a545a0008"
WALKER = "5c303c26-d46d-5481-bdac-f9cbcc737083"


def check_baseline(db, archive):
    cohort = set(db.execute("SELECT person_id,identity_status FROM person_entities WHERE research_status=?", (BLOCKED,)))
    if cohort != {(CREAVEN,"confirmed"),(WALKER,"unresolved")}:
        raise ValueError("Recheck the two initial source-access dispositions.")
    record, = [r for r in compare(db,archive,98,98,False,True)["rows"] if r["row"] == 4]
    row, = record["matches"]
    if (record["person_id"],record["comparison_basis"],record["shared_identifier"],row["name_alignment"],
            row["army_entry_date_code"],row["civilian_occupation_code"],row["private_card_context"]["layout"]) != (
            CREAVEN,"exact_eight_digit",False,"name_agrees","170241","525","enlistment"):
        raise ValueError("The independently accepted Creaven comparison changed.")
    matching = db.execute("""
        WITH fields AS (
            SELECT s.source_page,s.source_row_number,l.person_id,
              replace(replace(upper(trim(s.serial_number_raw)), '-', ''), ' ', '') AS printed
            FROM source_records s JOIN person_source_links l USING(source_record_id)
        ), target AS (
            SELECT printed FROM fields WHERE source_page=488 AND source_row_number=31 AND person_id=?
                AND length(printed)=6 AND printed NOT GLOB '*[^0-9]*'
        )
        SELECT f.source_page,f.source_row_number,f.person_id
        FROM fields f CROSS JOIN target t
        WHERE f.printed IN (t.printed,'0'||t.printed,'O'||t.printed)
        """,(WALKER,)).fetchall()
    if matching != [(488,31,WALKER)]:
        raise ValueError("The printed officer digits no longer have a unique index destination.")


def index_doc(idx, prefix, page, row, box):
    return dict(idx,key=prefix+"index",stable_url=idx["stable_url"]+f"#page={page}",
                archival_identifier=f"RG 226, Entry A1-224, Box {box}",
                locator=f"Printed p. {page}, row {row}; Box {box}; protected field withheld")


def creaven(db, started, completed):
    p = "b1270-p98-access-"
    idx,army,tech,_ = official()
    docs = [
        index_doc(idx,p,98,4,153),
        dict(army,key=p+"army",locator="Exact name and nonshared protected field; February 17, 1941; regular enlistment layout"),
        dict(tech,key=p+"tech",locator="Images 44–46; regular enlistment card layout; date and civilian occupation fields"),
        source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives and Records Administration",None,
               "July 11, 1941, establishment of COI; June 13, 1942, creation of OSS",A),
        dict(source(p+"hoover",HOOVER,"OSS board of officers Cairo report","Office of Strategic Services","Hoover Institution Library & Archives",
                    "1944-05","Hoover ID 69085.159, item description and access notice only; report not inspected",A),
             archival_identifier="Hoover ID 69085.159",document_number="69085.159",
             rights_notes="Reading-room-only. Item description inspected; no content from the transcript was used as evidence."),
    ]
    branch = dict(supplied_organization(db,"army","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),key=p+"army")
    timing = ("February 17, 1941 is the date of the located Army entry record. It precedes the formal establishment of COI and OSS. "
              "It does not establish the first enlistment, an initial unit, an uninterrupted assignment or the direct transfer to OSS.")
    finding = result("army","U.S. Army","Army enlisted service (unit not established)","military_assignment",
                     "high",A,"Army entry record dated February 17, 1941; prior service and unit unknown","documented_prewar",
                     "A regular Army entry record places Robert D. Creaven in enlisted service by February 17, 1941.",
                     timing,("army",),("index","tech","timeline"),start="1941-02-17")
    identity = ("The printed full name and nonshared exact field agree with the Army entry record; identity remains confirmed. "
                "The later restricted interview still requires reading-room review and was not used.")
    next_step = ("Box 153 and Hoover item 69085.159: compare signed enlistment, unit and transfer documents, reconcile what date the "
                 "interview uses, and look for the named employer behind the earlier carpenter category. No remote interview access was obtained.")
    part = assemble(db,started,completed,docs,[branch],{4:("Robert D Creaven",153,BLOCKED,3,"confirmed","requires_archival_review",
                    None,identity,next_step,("hoover",),[finding])},page=98,prefix=p)
    part["research_attempts"][0].update(
        query_text="Robert D. Creaven: direct official bulk Army entry and layouts, NARA COI/OSS dates, Hoover item-access check; exact- and variant-name military, employment and newspaper discovery.",
        query_variant_type="source_access_followup",
        rejection_reasons="The Hoover finding aid still restricts the transcript to on-site access; search-indexed text did not establish a transfer date. No second public copy or named civilian employer was identified.",
        research_notes="The exact nonshared name and field establish a dated enlisted Army entry independent of the inaccessible transcript. The earlier civilian occupation claim and the withheld Hoover lead are unchanged.",
    )
    return part


def walker(db, started, completed):
    p = "b1270-p488-access-"
    idx,*_ = official()
    docs = [
        index_doc(idx,p,488,31,813),
        dict(source(p+"cv",NSA+"#page=4","Robert Newton Walker: professional and military experience statement","Robert Newton Walker",
                    "National Security Agency, William F. Friedman Collection","1951-12",
                    "A69841, PDF image 4, dated career statement; education and professional/military experience sections",A),
             archival_identifier="NSA A69841",document_number="A69841"),
        dict(source(p+"letter",NSA+"#page=14","Robert N. Walker to William F. Friedman","Robert N. Walker",
                    "National Security Agency, William F. Friedman Collection","1951-03-19",
                    "A69841, PDF image 14, closing signature block and officer reference (withheld)",A),
             archival_identifier="NSA A69841",document_number="A69841"),
        source(p+"nsa-list","https://www.nsa.gov/Helpful-Links/NSA-FOIA/Declassification-Transparency-Initiatives/Historical-Releases/Friedman-Documents/Correspondence/",
               "William F. Friedman Documents: Correspondence",None,"National Security Agency",None,
               "Folder 367; declassified item A69841 and official PDF link",A),
        source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives and Records Administration",None,
               "June 13, 1942, creation of OSS; COI is a distinct predecessor",A),
        source(p+"wilson-archive","https://www.wilson.edu/hankey-center-and-archives","The Hankey Center and Archives",
               "Wilson College","Wilson College",None,"Wilson College archival program and Billboard newspaper collection; follow-up only",A),
    ]
    orgs = [
        dict(supplied_organization(db,"uva","f3baa7be-ba28-5bc2-b57d-0681447132d4","University of Virginia"),key=p+"uva"),
        dict(key=p+"johnstown",canonical_name="Johnstown High School",historical_name="Johnstown High School",
             organization_type="public high school",sector="academia_and_research",city="Johnstown",state_or_region="Pennsylvania",
             country="United States",normalization_notes="Historical school named in the 1951 career statement; not a school district or a later successor school."),
        dict(key=p+"wilson",canonical_name="Wilson College",historical_name="Wilson College",
             organization_type="college",sector="academia_and_research",city="Chambersburg",state_or_region="Pennsylvania",
             country="United States",normalization_notes="Wilson College in Pennsylvania, not the similarly named institutions elsewhere."),
        dict(key=p+"mid",canonical_name="U.S. Army Military Intelligence Division",historical_name="Military Intelligence Division",
             organization_type="Army staff division",sector="military",country="United States",
             parent_organization_id="28a26f92-78af-5a1a-9c09-a843eb5975b4",
             normalization_notes="Army organization as named in Walker’s career statement; not the Office of Strategic Services or a modern successor."),
    ]
    refs = ("index","letter")
    findings = [
        result("johnstown","Johnstown High School","Government teacher","employment","high",A,
               "Career statement gives 1933–1937; exact dates unknown","documented_prewar",
               "Walker listed teaching government at Johnstown High School from 1933 to 1937.",
               "The appointment was before the documented 1941 Army staff period. The record names the school, not a separate payroll authority.",
               ("cv",),refs,start="1933",end="1937",location=("Johnstown","Pennsylvania","United States"),field="named"),
        result("uva","University of Virginia","Research fellow","professional_affiliation","high",A,
               "Career statement gives 1937–1939; exact dates unknown","documented_prewar",
               "Walker listed a University of Virginia research fellowship from 1937 to 1939.",
               "The source identifies a fellowship and separately records a doctorate. It does not establish a salary, employment contract, or that one was a condition of the other.",
               ("cv",),refs,start="1937",end="1939",location=("Charlottesville","Virginia","United States")),
        result("wilson","Wilson College","Assistant professor","employment","high",A,
               "Career statement gives 1939–1941; exact dates unknown","documented_prewar",
               "Walker listed his Wilson College assistant professorship from 1939 to 1941, followed by Army military intelligence staff work.",
               "Wilson College is the last civilian employer reported before the documented 1941 Army assignment. The statement does not date Walker’s initial OSS assignment or possible prior reserve service.",
               ("cv",),refs,start="1939",end="1941",last=True,location=("Chambersburg","Pennsylvania","United States"),field="named"),
        result("mid","U.S. Army Military Intelligence Division","Military intelligence staff officer","military_assignment","high",A,
               "Career statement gives 1941–1945; exact assignment dates unknown","documented_prewar",
               "Walker reported Army Military Intelligence Division staff service beginning in 1941 and continuing during the war.",
               "The reported beginning precedes OSS’s formal establishment, but the stated interval overlaps OSS’s existence. No separate or immediate transfer, first OSS assignment, or duty location is shown.",
               ("cv",),refs+("timeline",),start="1941",end="1945"),
    ]
    identity = ("The December 1951 statement expands the printed middle initial and repeats the exact six digits of the indexed officer reference "
                "with an administrative prefix. An independently signed March 1951 letter in the same file repeats the same reference. "
                "The six-digit reference is nonshared in the index after officer-prefix comparison. Neither document independently names an initial OSS posting.")
    next_step = ("Box 813: verify OSS notice or orders, dates and relationship to Military Intelligence Division. Check Wilson College faculty rosters "
                 "for subjects and exact separation. The original personnel jacket has not been inspected.")
    part = assemble(db,started,completed,docs,orgs,{31:("Robert N Walker",813,BLOCKED,1,"high_confidence","verified_employer_found",
                    ["Robert Newton Walker"],identity,next_step,("nsa-list","wilson-archive"),findings)},page=488,prefix=p)
    part["research_attempts"][0].update(
        query_text="Robert N. Walker / Robert Newton Walker: NSA public declassified dossier A69841 images 4 and 14, printed reference uniqueness, historical Wilson College and official or institutional chronology searches.",
        query_variant_type="source_access_followup",
        rejection_reasons="No independently readable contemporary Wilson College appointment record or OSS entry date was identified. Unrelated namesakes, undocumented rank promotion dates, and postwar appointments were not used.",
        research_notes="Inspected the text of the official 14-page PDF, not search-result snippets. The direct browser/download routes could not render the scan. The officer-reference digits agree on two PDF pages and the printed index. No full references, addresses or phone numbers were copied into the evidence.",
    )
    return part


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Follow-up completion cannot precede the start.")
    check_baseline(db,archive)
    fields = ("sources","organizations","affiliations","claims","person_updates","research_attempts")
    parts = [creaven(db,started,completed),walker(db,started,completed)]
    for part in parts:
        for document in part["sources"]:
            document["access_date"] = DATE
    return dict(bundle_version=VERSION,reviewer="Before OSS: direct-document and exact-reference follow-up",
                **{field:[item for part in parts for item in part[field]] for field in fields})


if __name__ == "__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        payload=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(payload)
    OUT.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
