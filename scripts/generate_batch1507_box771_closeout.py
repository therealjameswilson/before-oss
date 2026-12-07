"""Review Box 771's diplomatic chronology and overlapping Army cards."""

import argparse
from contextlib import closing
from datetime import datetime
from pathlib import Path
import json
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

BOX, PAGE, LOCATION, DATE, P = 771, 464, "230/86/42/01", "2026-12-07", "b1507-box771-"
OUT = ROOT / f"research/evidence-box771-closeout_batch-1507_{DATE}.json"
OLD = (
    "evidence-page464-marcelen-j-tezak-to-milton-theaman-review_batch-947_2026-10-28.json",
    "evidence-page464-costas-a-theodorou-to-corcoran-thom-review_batch-948_2026-10-28.json",
)
AMB, CON, CF, TIME, VERIFIED = "ambiguous", "conflicting", "conflicting_sources", "needs_temporal_review", "verified_employer_found"
PIN = {
    17:("name_agrees","1943-03-13","433",ENTRY),20:("name_agrees","1942-08-05","402",RES),
    22:("name_agrees","1942-01-12","688",ENTRY),24:("name_agrees","1942-11-06","227",ENTRY),
    26:("name_agrees","1942-10-08","001",ENTRY),27:("name_agrees","1944-03-20","475",ENTRY),
    31:("name_agrees","1940-01-11","400",ENTRY),
}
HITS = {12:4,19:1,21:4,22:4,23:1,24:1,26:1,27:1,30:1,31:1,32:1}
OCCS = {
    17:("frank-a-thayer-row17",947,"Skilled general woodworking occupations, not elsewhere classified"),
    20:("william-f-thayer-row20",947,"Skilled occupations in bakery production, not elsewhere classified"),
    24:("costas-a-theodorou",948,"Waiters and waitresses, except private family"),
    26:("terry-theodorou",948,"Accountants and auditors"),
    27:("adrien-w-theriault",948,"Machinists"),
}
CHARLES = ("The State Department directory and a June 1942 telegram document the Kabul posting. "
           "The December 1943 Winant telegram and editorial note identify Thayer as a diplomat in London, "
           "so Kabul was not his latest documented diplomatic post. Two 1944 sources document Army service, "
           "but the first OSS appointment and intervening military posting have not been dated.")
WILLIAM = ("The protected field selects both a concordant William A Thayer card and a different-name card on "
           "consecutive dates. Shared field and concordant name cannot select a career safely while the second "
           "card remains unexplained and another OSS filing bears the same name. The prior occupation is withheld.")
SOTIRIS = ("The May 1944 board report places Army entry in October 1942 and OSS assignment in October 1943. "
           "It describes earlier civilian work as a lawyer and contractor and identifies him as an Athens graduate. "
           "It names no civilian employer, legal practice or contractor and does not date the degree.")
THEAMAN = ("The OSS staff roster corroborates Milton Theaman, M.S., and his wartime rank, but does not name "
           "his university or earlier employer. A literal Army hit is not an independent bridge to this filing. "
           "Later professional work does not establish a pre-OSS job.")


def army_note(row):
    date = PIN[row][1]
    action = "reserve accession, not activation," if PIN[row][3]==RES else "Army accession"
    return (f"The concordant Army card dates {action} to {date} and lists the civilian category "
            f"{OCCS[row][2]}. It supplies neither an employer nor a civilian end date or OSS transfer.")


ROWS = {
    12:("Robert E Tharp",U,ARCHIVE,U,ID,"The padded comparison missed, and four literal Army leads do not distinguish this filing.","Check the original field and obtain two independent identifiers."),
    13:("William G Tharp",U,ARCHIVE,U,ARCHIVE,"No corroborated work or appointment; keep separate from other Tharp filings.","Locate the signed name and dated personnel history."),
    14:("Kathryn L Tharpe",U,ARCHIVE,U,ARCHIVE,"Variants in other historical records do not bridge both given name and initial to this filing.","Do not change Tharpe to Tharp without a signed record; find her earlier occupation."),
    15:("Herbert S Thatcher",U,ARCHIVE,U,ARCHIVE,"No corroborated earlier employer for this initialized filing.","Seek the full middle name and a dated employment statement."),
    16:("Charles W Thayer",H,TIME,H,TIME,CHARLES,"Review Truman Library diaries box 7, correspondence boxes 1 and 4 and the OSS folder for first military and OSS orders."),
    17:("Frank A Thayer",H,OCC,H,OCC,None,"Identify the woodworking establishment and role."),
    18:("Guy V Thayer",U,ARCHIVE,U,ARCHIVE,"No consistent historical record links earlier work to this index name.","Locate a complete signed name and dated work or military history."),
    19:("John O Thayer",U,ARCHIVE,U,ID,"A literal hit without protected-field concordance or an independent corroborating source cannot establish identity.","Read the original field and seek a signed corroborating name and date."),
    20:("William F Thayer",H,OCC,H,OCC,None,"Identify the bakery or other food manufacturer and the date of Army activation."),
    21:("William A Thayer",AMB,ID,AMB,ID,"Four literal Army leads and the separate same-name OSS filing do not distinguish this row.","Compare independent signed identifications and chronology for rows 21 and 22."),
    22:("William A Thayer",H,OCC,CON,CF,WILLIAM,"Resolve the two Army cards and the two signed OSS folders; assign no occupation by the one concordant card alone."),
    23:("Milton Theaman",H,ARCHIVE,H,ARCHIVE,THEAMAN,"Find a dated training or appointment record and the original signed application."),
    24:("Costas A Theodorou",H,OCC,H,OCC,None,"Identify the employer, duties and first posting without borrowing Sotiris’s career."),
    25:("Sotiris Theodorou",H,VERIFIED,H,OCC,SOTIRIS,"Find a named law office or contractor and identify degree and civilian work dates."),
    26:("Terry Theodorou",H,OCC,H,OCC,None,"Identify the accounting workplace and actual role, not a presumed firm."),
    27:("Adrien W Theriault",H,OCC,H,OCC,None,"Identify the machinist’s employing establishment and dated work."),
    28:("William A Theurer",U,ARCHIVE,U,ARCHIVE,"No independently matched workplace or wartime predecessor identified.","Verify the full initialized name and employment or service chronology."),
    29:("Ann Thibault",U,ARCHIVE,U,ARCHIVE,"Uncorroborated later or variant names are not proof of this filing or a wartime occupation.","Identify the signed name and dated civilian work or assignment."),
    30:("John H Thibault",U,ARCHIVE,U,ID,"One literal Army lead does not establish identity when no accepted independent bridge links it.","Find corroborating signature and dates."),
    31:("Joseph R Thibault",U,ARCHIVE,U,ID,"One padded comparison agrees on name. Its literal result is the same record, not independent corroboration.","Verify the field type and obtain a signed bridge before attributing the occupation."),
    32:("Raymond G Thibault",U,ARCHIVE,U,ID,"The padded comparison missed and one literal lead does not uniquely establish the filing.","Check signed middle name and original field; do not use a different middle initial."),
}


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old = [load_old(f) for f in OLD]
    idx, army, tech, codes = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=464",archival_identifier="RG 226, Entry A1-224, Box 771",
             locator="Printed p. 464, rows 12–32; visually checked."),
        dict(army,key=P+"army",locator="Box 771 exact and padded comparisons and bounded literal leads."),
        dict(tech,key=P+"tech",locator="PDF images 44–46; accession and civilian-category fields."),
        dict(codes,key=P+"codes",locator="Historical civilian categories, not names of employers."),
        source(P+"kabul","https://history.state.gov/historicaldocuments/frus1942v04/d48",
               "The Chargé in Afghanistan (Thayer) to the Secretary of State","Charles W. Thayer",
               "Department of State, Office of the Historian","1942-06-17","FRUS 1942, vol. IV, document 48.",A),
        source(P+"london","https://history.state.gov/historicaldocuments/frus1943v01/d720",
               "The Ambassador in the United Kingdom (Winant) to the Secretary of State","John G. Winant",
               "Department of State, Office of the Historian","1943-12-15",
               "FRUS 1943, vol. I, document 720, editorial note 27: Thayer’s embassy and consular posts.",A),
        source(P+"fsj","https://afsa.org/sites/default/files/fsj-1944-12-december_0.pdf#page=42",
               "American Foreign Service Journal, December 1944",None,"American Foreign Service Association","1944-12",
               "Roll of personnel in service, Thayer, Charles W.: Army.",C),
        source(P+"truman","https://www.trumanlibrary.gov/library/personal-papers/charles-w-thayer-papers",
               "Charles W. Thayer Papers, finding aid","Dennis E. Bilger","Harry S. Truman Presidential Library",
               "1980","Boxes 1, 4 and 7; finding aid provides retrieval pointers, not dates of tenure.",B),
        dict(source(P+"cadet","https://www.trumanlibrary.gov/photograph-records/2008-943",
               "Charles W. Thayer Portrait as Cadet",None,"Harry S. Truman Presidential Library",None,
               "Description: West Point graduate, 1933.",B),archival_identifier="2008-943"),
        source(P+"congress","https://www.govinfo.gov/content/pkg/GPO-CRECB-1933-pt5-v77/pdf/GPO-CRECB-1933-pt5-v77-11.pdf#page=56",
               "Congressional Record, Senate, June 7, 1933","United States Senate","GovInfo","1933-06-07",
               "Printed p. 5192; full name in list of cadets scheduled to graduate June 13.",A),
    ]
    for key,orig in (("state","state-history-thayer-b947"),("frus44","frus-thayer-b947"),
                     ("roster","assessment-staff-theaman-b947"),("board","hoover-oss-board-mediterranean-b948")):
        doc = dict(prior_item(old,"sources",orig),key=P+key)
        if key=="board":
            doc.update(stable_url=doc["stable_url"]+"#page=59",
                       locator="PDF image 59 (printed p. 60), Sotiris Theodorou; earlier work, school and Army-to-OSS sequence.")
        docs.append(doc)
    orgs = [prior_item(old,"organizations",key) for key in ("department-of-state-b947","us-army-existing-b948","university-athens-existing-b948")]
    for key,label in (("army-org","United States Army"),("academy","United States Military Academy")):
        oid, = db.execute("SELECT organization_id FROM organizations WHERE canonical_name=? ORDER BY organization_id LIMIT 1",(label,)).fetchone()
        orgs.append(existing_org(db,P+key,oid))
    orgs.append(dict(prior_item(old,"organizations","department-of-state-b947"),key=P+"state-org"))
    refs = {16:("state","kabul","london","frus44","fsj","congress","cadet","truman"),23:("roster",),25:("board",)}
    cases = {}
    for r,(name,_,before,identity,status,note,follow) in ROWS.items():
        roles = []
        if r in OCCS:
            date = PIN[r][1]
            role = "Army reserve accession; activation unknown" if PIN[r][3] == RES else "Army accession; first posting unknown"
            roles.append(result("army-org","U.S. Army",role,"military_assignment","medium",A,
                "Military accession only, not a civilian end date or OSS transfer",OPEN,
                f"The Army card dates accession to {date}.",army_note(r),("army","tech"),start=date))
        if r==16:
            roles.extend([
                result("state-org","American Embassy in the United Kingdom","Third secretary of embassy and vice consul",
                       "government_assignment","high",A,
                       "Documented in December 1943; appointment, departure and initial OSS dates unknown",OPEN,
                       "The December 1943 Winant telegram and editorial note identify Thayer in this London post.",
                       CHARLES,("london",),("frus44","fsj","truman"),location=("London",None,"United Kingdom")),
                result("academy","West Point","Cadet; graduate, class of 1933","student","high",A,
                       "1933 graduation corroborated; the Senate roster lists scheduled, not actual, graduation day",EARLY,
                       "The named cadet appears in the Senate record; the Truman Library confirms graduation in 1933.",
                       "This is training and education, not a civilian employer.",("congress","cadet"),end="1933",
                       location=("West Point","New York","United States")),
            ])
        cases[r] = (name,BOX,before,1,identity,status,["Charles Wheeler Thayer"] if r==16 else None,
                    note or army_note(r),"Box 771: "+follow,("army",)+refs.get(r,())+(("tech","codes") if r in PIN else ()),roles)
    b = assemble(db,started,completed,docs,orgs,cases,prefix=P,page=PAGE,access_date=DATE,
                 reviewer="Before OSS: Box 771 diplomatic chronology, OSS board and Army comparison")

    def amend(table,key,**values):
        b[table].append(dict(prior_item(old,table,key),**values))

    def recite(key,note,timing,*support,context=(),**values):
        amend("claims",key,evidence_excerpt=None,evidence_paraphrase=note,match_notes=note,
              identity_match_assessment=note,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+[
                  dict(source_key=P+k,support_type="context_only") for k in context],**values)

    def keys(name,batch):
        id_key = f"identity-{name}-army-b{batch}" if batch==947 else f"identity-{name}-b{batch}"
        occ_key = f"occupation-{name}-army-b{batch}" if batch==947 else f"occupation-{name}-b{batch}"
        return id_key,occ_key,f"{name}-occupation-b{batch}"

    for r,(slug,batch,label) in OCCS.items():
        id_key,occ_key,aff = keys(slug,batch)
        note = army_note(r)
        amend("affiliations",aff,relationship_type="unknown",role_title=label,start_date=None,end_date=None,
              pre_oss_temporal_basis=OPEN,date_precision="Occupation category reported at accession; civilian tenure unknown.",
              research_notes=note)
        recite(id_key,note,"The dated card records accession, not entry into OSS.","index","army",context=("tech",))
        recite(occ_key,note,"The card does not date the civilian occupation interval.","army","codes",context=("tech",),claim_text=note)
    id_key,occ_key,aff = keys("william-a-thayer-row22",947)
    amend("affiliations",aff,identity_confidence=CON,claim_confidence="low",publication_status="withheld_low_confidence",
          start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,research_notes=WILLIAM)
    recite(occ_key,WILLIAM,"Neither card safely dates prior work for the indexed filing.","army",context=("tech",),
           claim_text=WILLIAM,claim_confidence="low",publication_status="withheld_low_confidence")
    recite(id_key,WILLIAM,"No Army accession attested for this disputed identity.","index","army",
           claim_text=WILLIAM,claim_confidence="conflicting",publication_status="conflicting")
    amend("affiliations","charles-thayer-state-b947",role_title="Chargé d’affaires ad interim in Afghanistan",
          city="Kabul",country="Afghanistan",start_date="1942-06-06",end_date="1942-07-02",
          immediate_pre_oss=False,pre_oss_temporal_basis=EARLY,publication_status="published",
          date_precision="Official posting dates; no date of overall Foreign Service separation established.",research_notes=CHARLES)
    recite("immediate-charles-thayer-state-b947",CHARLES,"Kabul is a documented earlier assignment, not a verified immediate transfer.",
           "state","kabul",context=("london","frus44","fsj"),claim_type="other_pre_oss_affiliation",
           claim_text="Charles Wheeler Thayer served as chargé d’affaires ad interim in Afghanistan from June 6 to July 2, 1942.",
           publication_status="published")
    recite("identity-charles-wheeler-thayer-b947",CHARLES,"The London and Army evidence postdate Kabul without establishing an OSS transfer date.",
           "index","state","london","frus44",context=("fsj","truman"))
    recite("identity-milton-theaman-b947",THEAMAN,"The rank and graduate degree appear in the OSS staff roster, not a pre-OSS work source.",
           "index","roster")
    amend("affiliations","sotiris-theodorou-army-b948",role_title="Army service before OSS assignment",end_date=None,
          date_precision="Army entry October 1942 and OSS assignment October 1943; the report does not establish Army discharge.",
          research_notes=SOTIRIS)
    amend("affiliations","sotiris-theodorou-civilian-occupation-b948",relationship_type="unknown",
          role_title="Lawyer and contractor",last_civilian_pre_service=False,end_date=None,pre_oss_temporal_basis=EARLY,
          date_precision="Described as civilian work preceding Army service; exact dates and order of the roles unknown.",
          country=None,research_notes=SOTIRIS)
    amend("affiliations","sotiris-theodorou-athens-b948",role_title="University graduate",pre_oss_temporal_basis=OPEN,
          date_precision="Graduation reported by May 1944; enrollment and degree dates not given.",research_notes=SOTIRIS)
    recite("identity-sotiris-theodorou-b948",SOTIRIS,"The report establishes the assignment sequence; no graduation or civilian end date.",
           "index","board")
    recite("immediate-sotiris-theodorou-army-b948",SOTIRIS,"Army entry and subsequent assignment are month-dated; no Army discharge asserted.","board")
    recite("civilian-sotiris-theodorou-b948",SOTIRIS,"Earlier civilian work is documented, but its order and employer are unknown.",
           "board",claim_type="occupation",claim_text="Before Army service, Sotiris Theodorou did legal and contracting work; no employer is named.")
    recite("student-sotiris-theodorou-athens-b948",SOTIRIS,"A graduate by the report date; exact relation to first OSS assignment undated.","board")
    for r,u,a in zip(ROWS,b["person_updates"],b["research_attempts"],strict=True):
        name,_,_,_,status,note,_ = ROWS[r]
        priority, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"] = "high" if r in {16,21,22,23,25,31} else priority
        a.update(query_text=f'"{name}": Box 771 p. 464/{r}; index, bounded Army comparison and cited sources.',
            query_variant_type="box771_documentary_review",rejection_reasons=note or army_note(r),
            candidate_sources_rejected=int(status in {ID,CF} and r in HITS))
    verify_cohort(db,archive,box=BOX,location=LOCATION,
        printed={(PAGE,r):PrintedRow(row[0],row[1]) for r,row in ROWS.items()},
        pinned={(PAGE,r):v for r,v in PIN.items()},literal={(PAGE,r):n for r,n in HITS.items()},
        additional_cards={(PAGE,22):(("name_conflict","1942-01-13","415",ENTRY),)},
        padded_misses=frozenset({(PAGE,12),(PAGE,32)}),padded_matches=frozenset({(PAGE,31)}))
    EvidenceBundle.model_validate(b)
    return b


if __name__=="__main__":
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
