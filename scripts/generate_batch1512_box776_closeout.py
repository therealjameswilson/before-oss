"""Review Box 776: institutional employment, accession evidence and unresolved transfers."""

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
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, PAGE, LOCATION, DATE, P = 776, 467, "230/86/42/01", "2026-12-07", "b1512-box776-"
OUT = ROOT / f"research/evidence-box776-closeout_batch-1512_{DATE}.json"
OLD = (
    "evidence-page467-william-j-thompson-to-ronald-h-thornley-review_batch-953_2026-10-28.json",
    "evidence-page467-george-thornton-to-walter-h-thurn-review_batch-954_2026-10-28.json",
)
CON, CF, TEMP, PRE = "conflicting", "conflicting_sources", "needs_temporal_review", "documented_prewar_employer_found"
PIN = {
    9:("name_conflict","1942-09-18","992",RES),
    12:("name_agrees","1943-04-15","001",ENTRY),
    21:("name_agrees","1943-07-10","118",ENTRY),
    22:("name_agrees","1942-02-27","650",ENTRY),
    24:("name_agrees","1942-12-10","992",ENTRY),
    25:("name_agrees","1945-02-16","091",ENTRY),
    26:("name_agrees","1943-10-05","003",ENTRY),
    30:("name_agrees","1942-11-21","661",ENTRY),
    31:("name_agrees","1942-09-21","732",ENTRY),
    32:("name_agrees","1941-03-11","678",ENTRY),
    36:("name_agrees","1942-12-03","732",ENTRY),
    37:("name_agrees","1942-12-16","306",ENTRY),
}
OCCS = {
    12:"Accountants and auditors",
    21:"General industry clerks",
    22:"Paint and varnish producing occupations",
    24:"Student",
    25:"Purchasing agents and buyers, not elsewhere classified",
    26:"Architects",
    30:"Occupations in manufacture of boots and shoes",
    31:"Construction occupations, not elsewhere classified",
    32:"Machine shop and related occupations",
    36:"Construction occupations, not elsewhere classified",
    37:"General farmers",
}
HITS = {9:4,10:5,11:3,12:2,17:1,20:2,22:2,24:7,25:6,26:2,30:3,31:1,32:1,36:2,37:1}
JAMES = (
    "The protected field selects an Army reserve record whose available name field reads HOM O, not James C Thomson. "
    "Neither the reserve date nor the student category transfers to the index person. The spelling Thomson "
    "is not corrected to Thompson and none of the four literal leads identifies the filing."
)
GORDON = (
    "The Coast Guard Historian's Office lists Gordon P Thorigal as Coast Guard Reserve during documented service "
    "in early 1945. The reproduced unit roster and NARA service-file listing support the identity. "
    "The unit's deployment period is not his personal first or last day of service. The Reserve is the probable "
    "predecessor at branch level, but no cited individual order establishes his immediate previous posting or transfer date."
)
REGINALD = (
    "The Naval Academy register documents resignation as a midshipman in 1937. A February 1944 record "
    "in the Nicol Smith papers names Reginald Thorlin as a first lieutenant; the Army history independently "
    "links him with OSS. These facts support the named wartime person, but do not resolve the protected "
    "field disagreement with later Army orders or establish his first commission, prior employer or transfer date."
)
ETHEL = (
    "The 1921 Wisconsin regents minutes, 1941 Columbia annual report and June 1944 OSS report inventory "
    "agree on Ethel M Thornbury's identity and academic field. The Wisconsin record shows a paid English "
    "assistantship for 1921–22, separate from the later Wisconsin professorship and Barnard appointment. "
    "A retrospective Barnard table records resignation in 1943 without giving the date or reason. "
    "Neither source establishes a direct move from Barnard to OSS."
)

# Display name, identity, prior and revised status, finding, next documentary check.
ROWS = {
    9:("James C Thomson",CON,CF,CF,JAMES,"Check the original signed record before reconciling the names or assigning education."),
    10:("John S Thomson",U,ARCHIVE,ID,"Five literal leads do not identify the initialized filing.","Find the signed full name and two corroborating wartime details."),
    11:("Robert D Thomson",U,ARCHIVE,ID,"Three literal leads do not identify this short-field filing.","Verify the original field type and signature rather than padding it into an Army record."),
    12:("Stanley J Thomson",H,OCC,OCC,None,"Find the actual accounting role and earlier employer."),
    13:("Conrad J Thoren",U,ARCHIVE,ARCHIVE,"No corroborated prior employment or posting under the printed spelling.","Check the signed name and earliest personnel appointment."),
    14:("Gordon P Thorigal",H,"completed",TEMP,GORDON,"Use the Coast Guard PEP file to locate reserve activation and individual orders immediately before OSS."),
    15:("Reginald Thorlin",H,ARCHIVE,TEMP,REGINALD,"Find the 1937–44 career interval and dated assignment orders; resolve the disputed protected field."),
    16:("Betsy A Thorn",U,ARCHIVE,ARCHIVE,"No independent record supplies the first signed appointment or earlier job.","Find the original signed name and occupation history."),
    17:("Edwin W Thorn",U,ARCHIVE,ID,"The single literal lead does not independently connect to this filing.","Check the written signature, field type and early work or assignment."),
    18:("Elmers Thornburg",U,ARCHIVE,ARCHIVE,"No corroborated source links Elmers to an earlier organization.","Keep Elmers as printed; check whether the original signature shows a different spelling."),
    19:("Ethel M Thornbury",H,PRE,PRE,ETHEL,"Seek Barnard resignation and leave papers, 1941–43 changes of title, and a dated OSS appointment."),
    20:("George O Thorne",U,ARCHIVE,ID,"Two literal candidates do not select this filing or a prior employer.","Check middle name and two corroborators, keeping other George Thorne and Thornton records separate."),
    21:("Sevia B Thorne",H,OCC,OCC,None,"Check a dated clerk appointment or staff directory using the documented Jr suffix."),
    22:("Stewart Thorne",H,OCC,OCC,None,"Find the paint or varnish company without inferring a role from the industry code."),
    23:("Ronald H Thornley",U,ARCHIVE,ARCHIVE,"No independently verified posting or employer.","Check the signed original and exact wartime branch; do not assume U.S. or British service."),
    24:("George Thornton",H,OCC,OCC,None,"Find a school record and the previous posting; do not combine with George D Thornton."),
    25:("George D Thornton",H,OCC,OCC,None,"Find the buying organization and verify the relationship of the February 1945 accession to OSS."),
    26:("Homer A Thornton",H,OCC,OCC,None,"Find a contemporary professional directory, project credit or employer; the card does not name a firm."),
    27:("J R Thornton",U,ARCHIVE,ARCHIVE,"Initials alone do not meet the matching threshold.","Expand both initials from a signed source before checking prior employment."),
    28:("Steve W Thornton",U,ARCHIVE,ARCHIVE,"Steve/Stephen variants do not establish the indexed identity.","Verify the full signed name, service and appointment."),
    29:("Claude G Thorpe",U,ARCHIVE,ARCHIVE,"No corroborated earlier posting or work identified.","Check whether the original spells out the middle name and first job."),
    30:("George H Thorpe",H,OCC,OCC,None,"Find the boot or shoe employer; keep Thornton and Thorpe candidates separate."),
    31:("Wilbur Thorpe",H,OCC,OCC,None,"Find a contemporary employer or trade record; the card supplies only a broad construction category."),
    32:("Arthur C Thorsen",H,OCC,OCC,None,"Check a dated machine-shop employer or trade directory without assuming the nature of the work."),
    33:("Randell A Thorsen",U,ARCHIVE,ARCHIVE,"Randell/Randall variants do not establish a wartime match.","Verify the spelling in the signed first appointment."),
    34:("Kent D Thorup",U,ARCHIVE,ARCHIVE,"No pre-OSS role tied independently to the printed name.","Verify the signed full name before expanding surname variants."),
    35:("Martin C Thraikill",U,ARCHIVE,ARCHIVE,"The printed spelling does not independently resolve to a Thrailkill variant.","Find the original signed name and earlier assignment."),
    36:("Donald S Thrall",H,OCC,OCC,None,"Find a specific construction employer or verified self-employment."),
    37:("Rastus W Thrasher",H,OCC,OCC,None,"Seek a contemporary farm schedule or work record. A later employer mentioned in an obituary cannot be backdated."),
    38:("John E Throwbridge",U,ARCHIVE,ARCHIVE,"No evidence equates the printed Throwbridge spelling with any Trowbridge candidate.","Check the original signed name and dates."),
}


def army_note(row):
    _, date, _, _ = PIN[row]
    extra = {
        21: " The exact Army record adds Jr; the printed index spelling is unchanged.",
        24: " The exact Army card has middle initial C; it is not the separate George D Thornton filing.",
    }.get(row, "")
    return (
        f"The nonshared protected field and compatible name identify the Army card, which dates accession to {date} "
        f"and records the civilian category {OCCS[row]}. The card gives no named employer, actual civilian dates "
        f"or OSS transfer date.{extra}"
    )


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old = [load_old(f) for f in OLD]
    idx, army, tech, codes = official()
    previous_sources = {
        "columbia":"columbia-annual-report-b953", "entry214":"nara-entry214-b953",
        "army-history":"usasoc-oss-influence-b953", "academy":"usna-register-b953",
        "later-orders":"army-general-orders-b953", "cg-awards":"uscg-valor-b953",
        "cg-roster":"guardian-spies-b953",
    }
    docs = [
        dict(idx, key=P+"index", stable_url=idx["stable_url"]+"#page=467",
             archival_identifier="RG 226, Entry A1-224, Box 776",
             locator="Printed p. 467 rows 9–38; visually checked."),
        dict(army, key=P+"army", locator="Box 776 exact and bounded literal comparisons; protected fields withheld."),
        dict(tech, key=P+"tech", locator="PDF images 44–46; enlisted/reserve card layouts and accession-date and occupation fields."),
        dict(codes, key=P+"codes", locator="Historical civilian categories; no named employers or dates of employment."),
        *(dict(prior_item(old, "sources", k), key=P+n) for n,k in previous_sources.items()),
        dict(source(P+"regents", "https://asset.library.wisc.edu/1711.dl/23EULXWFQYX769C/E/file-cd64e.pdf?dl=#page=6",
             "Minutes of the Executive Committee of the Board of Regents, September 30, 1921",
             "University of Wisconsin Board of Regents", "University of Wisconsin–Madison Libraries",
             "1921-09-30", "Printed p. 5, PDF image 6, item 11; adopted action concerning Ethel M. Thornbury, assistant in English.",
             A), archival_identifier="UW–Madison Digital Collections, 1711.dl/23EULXWFQYX769C"),
        source(P+"barnard-table", "https://blogs.cuit.columbia.edu/ram31/appendices/appendices-index-page/faculty-appendix/barnard-faculty-1940-1964/",
             "Barnard Faculty, 1940–1964", None, "Barnard 125 / Columbia University", None,
             "Row ID 130, English; start teaching 1940, left teaching 1943, resigned. Retrospective compilation.", B),
        dict(source(P+"smith", "https://digitalcollections.hoover.org/internal/media/dispatcher/334454/full#page=28",
             "Nicol Smith papers: wartime chronology, February 1944 entry", None,
             "Hoover Institution Library & Archives", "1944-02", "PDF image 28; first lieutenant Reginald Thorlin named.",
             A), archival_identifier="Nicol Smith papers; Hoover digital media 334454"),
        source(P+"pep", "https://www.archives.gov/files/st-louis/pdf/pep-weblist-pdf-update-4-2026.pdf#page=30",
             "Persons of Exceptional Prominence, April 2026 list", "National Personnel Records Center",
             "National Archives and Records Administration", "2026-04", "PDF image 30; Gordon P Thorigal, Coast Guard.", A),
    ]
    org_ids = {
        "army":db.execute(
            "SELECT organization_id FROM organizations WHERE canonical_name='United States Army' ORDER BY organization_id LIMIT 1",
        ).fetchone()[0],
        "uw":"4a1a13c4-1aee-5ab1-ac44-16b7a037b7d4",
        "barnard":"2fccdad1-6dea-523a-9ba5-4a9c954dda43",
        "cg":"37a8f326-bc36-5bb7-9c9c-078500d96f92",
        "usna":"d1e7fccc-f680-5645-91ad-76f8cc53be0b",
    }
    orgs = [existing_org(db, P+k, oid) for k,oid in org_ids.items()]
    contexts = {
        14:("cg-awards","cg-roster","pep"),
        15:("army-history","academy","smith","later-orders"),
        19:("regents","columbia","entry214","barnard-table"),
    }
    variants = {19:["Ethel Margaret Thornbury"],21:["Sevia B Thorne Jr"],24:["George C Thornton"]}
    cases = {}
    for row,(name,identity,before,status,match,follow) in ROWS.items():
        roles = []
        refs = ("army",) + contexts.get(row, ())
        if row in OCCS:
            date = PIN[row][1]
            match = army_note(row)
            refs += ("tech","codes")
            roles.append(result("army", "U.S. Army", "Army accession; first posting unknown",
                "military_assignment", "medium", A, "Date of accession only; first assignment and OSS date undetermined", OPEN,
                f"The concordant Army card records accession on {date}.", match, ("army","tech"), start=date))
        if row == 9:
            refs += ("tech",)
        if row == 19:
            roles.append(result("uw", "University of Wisconsin", "Assistant in English", "employment", "high", A,
                "1921–22 academic year documented; first hire and departure dates not established", EARLY,
                "The Wisconsin regents recorded Ethel M Thornbury as a paid English assistant for 1921–22.",
                "The adopted personnel action covers the academic year, not necessarily the full duration of the appointment.",
                ("regents",), ("columbia","entry214"), start="1921", end="1922", location=("Madison","Wisconsin","United States")))
        cases[row] = (name,BOX,before,1,identity,status,variants.get(row),match,f"Box 776: {follow}",refs,roles)
    b = assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=PAGE,
                 reviewer="Before OSS: Box 776 institutional employment and Army accession review")

    def amend(table, key, **values):
        b[table].append(dict(prior_item(old,table,key), **values))

    def recite(key, match, sequence, support, context=(), **values):
        amend("claims",key,evidence_excerpt=None,evidence_paraphrase=match,match_notes=match,
              identity_match_assessment=match,temporal_assessment=sequence,
              sources=[dict(source_key=P+k) for k in support]+[
                  dict(source_key=P+k,support_type="context_only") for k in context], **values)

    for row, label in OCCS.items():
        group = 953 if row < 24 else 954
        aff_key = f"army-occupation-row{row}-b953" if group == 953 else f"army-category-row{row}-b954"
        claim_key = f"occupation-row{row}-army-b953" if group == 953 else f"category-row{row}-army-b954"
        note = army_note(row)
        amend("affiliations",aff_key,role_title=label,relationship_type="student" if row == 24 else "unknown",
              start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,
              date_precision="Civilian category on accession; dates of work or enrollment not established.",research_notes=note)
        recite(claim_key,note,"The Army date does not establish the end of civilian work or enrollment.",
               ("army","codes"),("tech",),claim_text=note)
        recite(f"identity-row{row}-army-b{group}",note,"The card documents Army accession, not the OSS transfer.",
               ("index","army"),("tech",))

    for key, org, note in (("ethel-thornbury-wisconsin-b953","uw",ETHEL),
                           ("ethel-thornbury-barnard-b953","barnard",ETHEL),
                           ("reginald-thorlin-usna-b953","usna",REGINALD)):
        amend("affiliations",key,organization_key=P+org,research_notes=note)
    recite("identity-ethel-thornbury-b953",ETHEL,"June 1944 dates documented OSS work, not the first day of service.",
           ("index","columbia","entry214"),("regents","barnard-table"))
    recite("employment-ethel-wisconsin-b953",ETHEL,"The 1941 report documents the title then; continuous tenure from 1921 is not established.",
           ("columbia",),("regents","entry214"))
    recite("employment-ethel-barnard-b953",ETHEL,
           "The 1940–41 visiting appointment is documented; the later faculty table records 1943 resignation but not a move to OSS.",
           ("columbia","barnard-table"),("entry214",),
           claim_text="Thornbury held a visiting English appointment at Barnard in 1940–41; a retrospective faculty table records resignation in 1943.")
    recite("identity-reginald-thorlin-b953",REGINALD,
           "The dated rank does not establish his first commission or the immediate pathway to OSS.",
           ("index","army-history","smith"),("academy","later-orders"))
    recite("student-reginald-thorlin-usna-b953",REGINALD,
           "The register dates his 1937 resignation; being listed with the class of 1940 does not imply graduation.",
           ("academy",),("army-history","smith"))

    amend("affiliations","gordon-thorigal-uscgr-b953",organization_key=P+"cg",
          role_title="Coast Guard reservist; probable predecessor at branch level",start_date=None,end_date=None,
          date_precision="Service with OSS documented; individual Coast Guard posting and transfer dates unknown.",
          pre_oss_temporal_basis="probable_immediate",claim_confidence="medium",
          publication_status="publish_qualified",research_notes=GORDON)
    recite("identity-gordon-thorigal-b953",GORDON,"The January–February 1945 award period establishes concurrent service, not accession.",
           ("index","pep","cg-awards"),("cg-roster",))
    recite("military-gordon-thorigal-uscgr-b953",GORDON,"No cited record dates his individual appointment or preceding station.",
           ("cg-awards","cg-roster"),("pep",),claim_confidence="medium",publication_status="publish_qualified",
           claim_text="The Coast Guard Reserve is Gordon P Thorigal's probable military predecessor to OSS; the prior station and transfer date are not known.")

    for row,u,a in zip(ROWS,b["person_updates"],b["research_attempts"],strict=True):
        name,_,_,_,match,_ = ROWS[row]
        priority, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",
                              (u["person_id"],)).fetchone()
        u["archival_review_priority"] = "high" if row in {9,14,15,19,25,27} else priority
        a.update(query_text=f'"{name}": Box 776 p. 467/{row}; index, Army comparisons, and targeted institutional or wartime evidence.',
                 query_variant_type="box776_documentary_review",rejection_reasons=match or army_note(row),
                 candidate_sources_rejected=int(row == 9))
        if row == 9:
            b["claims"].append(dict(
                key=P+"james-c-thomson-army-name-conflict",person_id=u["person_id"],claim_type="identity",
                claim_text="James C Thomson's printed name conflicts with the available Army card name field.",
                evidence_paraphrase=JAMES,match_notes=JAMES,identity_match_assessment=JAMES,
                temporal_assessment="The conflicting card does not establish an accession, school or employer for this filing.",
                source_quality=A,claim_confidence="conflicting",publication_status="conflicting",
                sources=[dict(source_key=P+k) for k in ("index","army","tech")]))
    verify_cohort(db,archive,box=BOX,location=LOCATION,
        printed={(PAGE,row):PrintedRow(slot[0],slot[1]) for row,slot in ROWS.items()},
        pinned={(PAGE,row):fact for row,fact in PIN.items()},literal={(PAGE,row):n for row,n in HITS.items()},
        spelling_checks={(PAGE,9):("HOM","O"),(PAGE,21):("THORNE","SEVIA","B","JR"),
                         (PAGE,24):("THORNTON","GEORGE","C")})
    EvidenceBundle.model_validate(b)
    return b


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-archive",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data = build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
