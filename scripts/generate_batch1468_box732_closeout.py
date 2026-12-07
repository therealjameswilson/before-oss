"""Review Box 732; distinguish earlier assignments, medical practice and dated appointments."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, PAGE, DATE, P = 732, 440, "2026-12-07", "b1468-box732-"
OUT = ROOT / f"research/evidence-box732-closeout_batch-1468_{DATE}.json"
VERIFIED, CONFLICT = "verified_employer_found","conflicting_sources"
SPERABER = ("The full name, medical captain grade and French archival references connect this filing to Edmond Charles Speraber. "
            "The cited biography separates earlier military assignments, civilian practice and network work. "
            "The NANA appointment does not establish an OSS appointment.")
SPERLING = ("The rare name, Yale affiliation, dated excavation records and wartime Greek Desk memorandum support the match. "
            "The memorandum relates late April 1942 to Young's assumption of the desk; it names Sperling as a recruit "
            "but gives no exact personal appointment date. NARA dates formal OSS creation to June 1942.")
SPENCER = ("The two separately printed Deforest Spencer rows agree in name and protected field and already link to one "
           "profile. The current comparison missed; it does not provide an earlier unit or employer.")
HARRY = ("The protected field selects a reserve card whose source name is damaged and does not securely agree. "
         "The Met names an OSS veteran and gallery president, but the record does not identify which Harry G Sperling "
         "filing belongs to him. Neither affiliation is attributed.")
CARDS = {
    33:("050142","591","SPENCER FRANK C JR",175,"Foremen, manufacturing","frank-c-spencer"),
    34:("161043","101","SPENCER FRANK B",171,"Bookkeepers and cashiers, except bank cashiers","frank-b-spencer"),
    37:("130343","992","SPENCER JAMES A",304,"Student","james-a-spencer"),
    42:("280342","736","SPERLI JOSEPH",174,"Chauffeurs and drivers, bus, taxi, truck, and tractor","joseph-sperli"),
}
PADDED={36,44}
LITERAL={23:3,33:2,34:4,35:2,36:9,37:13,38:4,39:1,42:1,43:1}
RANKS={35:"Lt Cmdr",38:"Maj",40:"Capt",46:"Lt Col"}
VARIANTS={33:["Frank C Spencer Jr"],40:["Edmond Charles Speraber"],46:["Jerome W. Sperling"]}
EXTRA={23:("spence-navy","spence-nps"),29:("douglas",),40:("bpsgm","shd-officer","shd-network","master"),
       44:("met",),45:("met",),46:("troy","ascsa","ascsa-report","yale-obit","memo","nara-timeline")}

# Indexed name, prior status, identity, disposition, review outcome, next evidence.
ROWS={
    23:("John P Spence",ID,"probable",ID,"The Navy and NPS histories document a same-name OSS naval candidate, but the bare index name and three literal Army leads cannot establish that he is this filing.","Find a direct bridge between the naval record and the jacket before attaching the candidate's earlier work or service."),
    24:("Marion J Spence",ARCHIVE,U,ARCHIVE,"The printed initial and reported sources do not link a specific earlier job or posting.","Verify signed middle name and a dated work or duty record."),
    25:("Barbara Spencer",ARCHIVE,U,ARCHIVE,"Name-only candidates and nearby Spencer filings do not identify earlier work.","Find signed full name and independently dated work or service."),
    27:("Deforest Spencer",ARCHIVE,H,ARCHIVE,SPENCER,"Compare the original contents of both box pointers; retain both records."),
    28:("Dorothy M Spencer",ARCHIVE,U,ARCHIVE,"No specific dated earlier institution or employer was corroborated for the printed name.","Check signed full name and corroborate a period role."),
    29:("Douglas Spencer",ID,"ambiguous",ID,"The university-hosted assessor lead does not supply an independent signed or dated bridge to this filing.","Verify original identity and dated work before attributing the assessment role."),
    30:("F A Spencer",ARCHIVE,U,ID,"Only initials are printed. The nearby Floyd A and Frederick A filings do not resolve these initials or support a merge.","Check original signed full name, field and dated service or civilian reference."),
    31:("Floyd A Spencer",ARCHIVE,U,ARCHIVE,"Neither the initials-only Spencer nor a name-only candidate establishes earlier work for this filing.","Check period identity and a dated role without merging the initials-only filing."),
    32:("Francis G Spencer",ARCHIVE,U,ARCHIVE,"The index name and bounded comparison are insufficient to identify a dated earlier position.","Find signed middle name and verify a civilian or service appointment."),
    33:("Frank C Spencer",OCC,H,OCC,"The nonshared exact field and name distinguish the Frank C card among two literal leads. The card adds Jr and a manufacturing foremen category, not a company.","Find a signed employment reference and confirm the suffix in independent records."),
    34:("Frank B Spencer",OCC,H,OCC,"The nonshared field and matching name distinguish the card among four literal candidates. Its bookkeeping and cashier grouping names no employer.","Identify the workplace and first Army posting in separate dated sources."),
    35:("Frederick A Spencer",ARCHIVE,U,ID,"The grade and two literal name leads do not independently corroborate a branch, person, or earlier workplace.","Check the signed naval or other service record and match two independent markers."),
    36:("James D Spencer",ARCHIVE,U,ID,"The only field match is a padded comparison-only name agreement. Nine literal candidates and the lack of an independent corroborator prevent attribution of the earlier Army record.","Verify the exact original field and a second independent service or civilian identifier."),
    37:("James A Spencer",OCC,H,OCC,"The exact nonshared field and name identify the Army record among thirteen literal candidates. The student code names no school or employer.","Identify the institution and actual first posting rather than inferring either from the code."),
    38:("Joseph E Spencer",ARCHIVE,U,ID,"Four literal candidates and the printed Maj grade do not establish a specific earlier employer or appointment.","Check full signed middle name and two independent service or workplace markers."),
    39:("Alphonse G Spera",ARCHIVE,U,ID,"A single literal Army lead has not been linked by a second marker; no job or service is attributed.","Corroborate signed full name and a contemporary unit or employer."),
    40:("Edmond Speraber",VERIFIED,H,VERIFIED,SPERABER,"Check the dated French postings and whether the U.S. jacket documents any appointment distinct from NANA."),
    41:("Sam G Speranza",ARCHIVE,U,ARCHIVE,"No independent dated document links an earlier employer or service event to the printed Sam G filing.","Confirm any full-name variant and a source linking earlier work."),
    42:("Joseph Sperli",OCC,H,OCC,"The nonshared field and exact name identify a March 1942 intake and a broad driver grouping. That code names no employer or vehicle.","Check a signed workplace reference and dated first assignment."),
    43:("Anton E Sperling",ARCHIVE,U,ID,"The one literal Army candidate does not supply a second identifying marker or earlier employer.","Find the signed middle name and dated service or work."),
    44:("Harry G Sperling",ID,"ambiguous",ID,"The padded comparison missed. The Met's OSS veteran and gallery president cannot securely be assigned to this or the adjacent filing.","Compare original jackets and independently signed or dated gallery evidence."),
    45:("Harry G Sperling",CONFLICT,"conflicting",CONFLICT,HARRY,"Check the original name field and independently corroborated gallery or service records."),
    46:("Jerome Sperling",VERIFIED,H,VERIFIED,SPERLING,"Find a dated Yale departure or leave record and the exact first wartime appointment; retain April as desk context only."),
}


def verify(db,archive):
    rows=db.execute("""SELECT s.source_row_number,p.display_name,coalesce(s.rank_raw,''),
        coalesce(s.notes_raw,''),s.archive_location,s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,
        coalesce(s.serial_number_normalized,''),s.source_record_id,p.person_id FROM source_records s
        JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.box_number=? AND s.source_page=? ORDER BY 1""",(BOX,PAGE)).fetchall()
    assert [tuple(v)[:5] for v in rows]==[(r,v[0],RANKS.get(r,""),"","230/86/41/02") for r,v in ROWS.items()]
    assert db.execute("SELECT count(*) FROM source_records WHERE box_number=?",(BOX,)).fetchone()[0]==len(rows)
    ids,diag=plan(db,PAGE,PAGE,True)
    eligible={tuple(v[-2:]):v[0] for v in rows if tuple(v[-2:]) in diag}
    assert set(eligible.values())==set(CARDS)|{27,36,44,45}
    for key,r in eligible.items():
        assert not diag[key]["shared_identifier"]
        assert diag[key]["comparison_basis"]==("seven_digit_zero_padded_lead" if r in PADDED else "exact_eight_digit")
    got={}
    for a in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        if (r:=eligible.get((a.source_record_id,a.person_id))) is not None:
            assert r not in got
            got[r]=(a.alignment,a.card_layout)
            if r in CARDS:
                assert (a.entry_date_code,a.occupation_code,a.army_name)==CARDS[r][:3]
    assert got==({36:("name_agrees",ENTRY),45:("name_conflict",RES)}|{r:("name_agrees",ENTRY) for r in CARDS})
    counts={}
    for start in range(0,len(rows),12):
        probes={r:NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,z))))),v,True)
                for r,_,_,_,_,s,f,m,z,v,_,_ in rows[start:start+12]}
        counts.update({k:(len(h.leads),h.saturated) for k,h in scan_name_leads_bounded(archive,probes).items()
                       if h.leads or h.saturated})
    assert counts=={r:(n,False) for r,n in LITERAL.items()}


SOURCES = {
    "spence-navy":"onr-john-spence-b900","spence-nps":"nps-john-spence-b900",
    "douglas":"wku-douglas-spencer-b901","met":"met-harry-sperling-b901",
    "bpsgm":"bpsgm-speraber-biography-b901","shd-officer":"shd-officers-speraber-b901",
    "shd-network":"shd-network-agents-speraber-b901","master":"bpsgm-speraber-master-b901",
    "ascsa":"ascsa-sperling-yale-history-b901","ascsa-report":"ascsa-sperling-yale-report-b901",
    "yale-obit":"nyt-peter-sperling-obituary-b901","memo":"oss-greek-desk-sperling-b901",
}
ORG = {
    "army":ARMY_ID,"practice":"c529863c-94e8-572b-b9b1-a55d799300be",
    "yale":"918dedde-f9d1-5db1-8304-5c218a06b9b5",
    "ascsa":"29abce5d-fe96-5ed8-beb4-93560d4604cb",
    "french-army-med":"cbca6005-35d9-588a-a519-52c7527c8de4",
}


def docs(old):
    idx,army,tech,codes=official()
    out=[dict(index_doc(idx,P,PAGE,23,BOX),locator="Printed p. 440, rows 23–25 and 27–46; protected fields withheld"),
         dict(army,key=P+"army",locator="Box 732 protected-field and bounded literal comparisons; protected fields withheld"),
         dict(tech,key=P+"tech",locator="PDF images 44–46; original enlistment and reserve layouts")]
    out.extend(dict(codes,key=P+f"code{n}",stable_url=codes["stable_url"]+f"#page={n}",
                    locator=f"PDF image {n}; Army civilian classification") for n in (171,174,175,304))
    out.extend(dict(prior_item(old,"sources",key),key=P+k) for k,key in SOURCES.items())
    out.extend([
        source(P+"troy","https://classics.uc.edu/images/archives/troyfinding-aidweb.pdf#page=6",
               "Troy (Blegen) Excavation Records Finding-Aid",None,"University of Cincinnati, Department of Classics",None,
               "PDF images 6–7, excavation notebooks, including Sperling's 1933 and 1937 notebook records",B),
        source(P+"nara-timeline","https://www.archives.gov/research/military/ww2/oss/timeline",
               "Office of Strategic Services timeline",None,"National Archives and Records Administration",None,
               "COI created July 11, 1941; OSS established June 13, 1942",A),
    ])
    return out


def organizations(db):
    return [existing_org(db,P+k,oid) for k,oid in ORG.items()]+[
        dict(key=P+"249th",canonical_name="249e régiment d’infanterie",historical_name="249ème régiment d’infanterie",
             aliases=["249th Infantry Regiment (France)"],organization_type="French infantry regiment",
             sector="military",country="France",normalization_notes="The period unit named in the Speraber biography."),
        dict(key=P+"olympe",canonical_name="Hôpital d’Olympe (French military hospital)",
             historical_name="hôpital d’Olympe",organization_type="military hospital",sector="military",
             normalization_notes="Hospital named by the biography for the Army of the Orient posting. Exact site and legal jurisdiction not inferred."),
        dict(key=P+"troy-project",canonical_name="Troy excavation project (Blegen)",
             historical_name="Troy (Blegen) Excavation",organization_type="archaeological excavation project",
             sector="academia_and_research",parent_organization_id="999ca910-2376-5acc-a6dd-092ba19c2ab5",
             country="Turkey",normalization_notes="University of Cincinnati excavation project. Authorship of field records does not establish who paid Sperling."),
    ]


def roles(r):
    if r==40:
        return [
            result(None,None,"Physician in Ciboure","unknown","high",C,"Reported beginning of 1912; departure not dated",EARLY,
                   "The historical society places Speraber's civilian medical work in Ciboure in early 1912.",
                   "The source does not describe a hospital appointment or identify who employed him.",
                   ("bpsgm",),("shd-officer",),start="1912",location=("Ciboure",None,"France")),
            result("249th","249ème régiment d’infanterie","Mobilized in the French 249th Infantry Regiment","military_assignment","high",C,
                   "Start and end reported by month",EARLY,
                   "The biography places Speraber in the 249th Infantry Regiment from August 1914 to September 1916.",
                   "This is First World War service; it is separate from his 1939 mobilization and later OSS index appearance.",
                   ("bpsgm",),("shd-officer",),start="1914-08",end="1916-09"),
            result("olympe","hôpital d’Olympe","Chief physician, military hospital","military_assignment","high",C,
                   "Hospital posting dated by month",EARLY,
                   "The biography dates his chief physician assignment at the Olympe military hospital from July 1918 to January 1919.",
                   "This is a military medical assignment, not his later civilian practice.",
                   ("bpsgm",),("shd-officer",),start="1918-07",end="1919-01"),
            result("practice","cabinet médical à Saint-Jean-de-Luz","Physician in his own practice","self_employment","high",C,
                   "Opened after First World War service, before September 1939 mobilization; exact dates unknown",EARLY,
                   "The historical account places his own practice in Saint-Jean-de-Luz after returning from First World War service.",
                   "This is the documented civilian work before the 1939 mobilization, distinct from the practice he later resumed.",
                   ("bpsgm","master"),("shd-officer",),last=True,location=("Saint-Jean-de-Luz",None,"France")),
        ]
    if r==46:
        return [
            result("troy-project","Troy (Blegen) excavation","Archaeological fieldwork; excavation notebook author","professional_affiliation","high",B,
                   "Notebooks catalogued from 1933 through at least 1937; exact tenure unknown",EARLY,
                   "The University of Cincinnati finding aid identifies Sperling's dated notebooks from the 1930s Troy excavations.",
                   "The project records attest his fieldwork, not a payroll, employer contract, or exact dates of all attendance.",
                   ("troy",),start="1933",location=(None,None,"Turkey")),
            result("ascsa","American School of Classical Studies at Athens","Managing Committee member","professional_affiliation","high",B,
                   "Listed from 1941; committee tenure does not date Yale employment",EARLY,
                   "The ASCSA Managing Committee roster lists Jerome Sperling with Yale from 1941.",
                   "Committee membership is an institutional affiliation separate from Yale teaching and does not identify an ASCSA employment contract.",
                   ("ascsa","ascsa-report"),start="1941"),
            result("yale","Yale University","Teaching affiliation before wartime Greek Desk service","employment","medium",B,
                   "Inferred from documented sequence; Yale departure and personal appointment not dated","probable_immediate",
                   "Yale is the probable immediate predecessor, but neither a Yale departure date nor an effective OSS appointment is stated.",
                   "The memo dates Young's assumption of the desk, not Sperling's departure from Yale or first appointment.",
                   ("ascsa","yale-obit","memo"),("nara-timeline",),immediate=True,location=("New Haven","Connecticut","United States")),
        ]
    if r not in CARDS:
        return []
    when=historical_entry_date(CARDS[r][0])
    early=r in {33,42}
    return [result("army","U.S. Army","Army intake; first posting not established","military_assignment","high",A,
                   "Dated Army-card event only",EARLY if early else OPEN,f"The reviewed Army card dates intake to {when}.",
                   "The card dates intake before formal OSS, not a specific posting or pre-OSS intelligence assignment." if early else
                   "The card does not give a first duty station, activation order, or effective OSS appointment.",
                   ("army","tech"),start=when)]


def revise(b,old):
    def add(table,key,**changes):
        b[table].append(dict(prior_item(old,table,key),**changes))
    def links(*keys):
        return [dict(source_key=P+k) for k in keys]
    for r,(raw,_,_,n,label,name) in CARDS.items():
        when=historical_entry_date(raw)
        why=ROWS[r][4]
        timing=f"The {when} date is the Army-card event, not a dated civilian position, work interval, or OSS appointment."
        add("affiliations",f"{name}-occupation-b901",occupation=label,
            role_title="Student; institution not recorded" if r==37 else label,start_date=None,end_date=None,
            immediate_pre_oss=False,last_civilian_pre_service=False,pre_oss_temporal_basis=OPEN,
            research_notes=timing,date_precision=f"Army card dated {when}; civilian dates unknown")
        add("claims",f"occupation-{name}-b901",claim_text=f"The {when} Army record gives the civilian category {label.lower()}.",
            evidence_excerpt=None,evidence_paraphrase=f"The Army card and code list give {label.lower()}; no organization is named.",
            identity_match_assessment=why,match_notes=why,temporal_assessment=timing,sources=links("army",f"code{n}"))
    after=("The biography states that Speraber resumed practice after demobilization on 21 August 1940. "
           "It does not give the first day, cessation date, or a formal transition from practice to network work.")
    add("affiliations","edmond-speraber-medical-practice-b901",organization_key=P+"practice",
        role_title="Resumed own civilian medical practice",start_date=None,end_date=None,immediate_pre_oss=False,
        last_civilian_pre_service=False,pre_oss_temporal_basis=OPEN,
        date_precision="After August 1940 demobilization; exact dates unknown",research_notes=after)
    b["claims"]=[c for c in b["claims"] if c["key"] not in {P+"40-4-claim",P+"46-3-claim"}]
    add("claims","last-civilian-edmond-speraber-b901",affiliation_key=P+"40-4",
        claim_text="Speraber's own Saint-Jean-de-Luz practice is the last documented civilian employment before his September 1939 French Army mobilization.",
        evidence_excerpt=None,evidence_paraphrase="Speraber opened the practice after the First World War and was mobilized again in September 1939.",
        identity_match_assessment=SPERABER,match_notes=SPERABER,temporal_assessment="The pre-mobilization practice is distinguished from its later resumption.",
        sources=links("bpsgm","master","shd-officer"))
    add("claims","immediate-edmond-speraber-b901",claim_type="other_pre_oss_affiliation",
        claim_text="Speraber resumed his medical practice after demobilization, before the reported NANA network appointment. No immediate OSS predecessor is established.",
        evidence_excerpt=None,evidence_paraphrase=after,identity_match_assessment=SPERABER,match_notes=SPERABER,
        temporal_assessment="NANA responsibility and OSS appointment are not interchangeable; no date of leaving practice has been inferred.",
        sources=links("bpsgm","shd-network"))
    add("affiliations","edmond-speraber-french-army-b901",organization_key=P+"french-army-med",
        research_notes="This documented 1939–1940 mobilization is distinct from the earlier First World War military assignments.")
    timing=("The ASCSA committee roster lists Yale in 1941; a biographical source states that he taught there. "
            "The Greek Desk memo reports his recruitment without giving his personal start date or Yale departure.")
    add("affiliations","jerome-sperling-yale-b901",organization_key=P+"yale",start_date=None,end_date=None,
        immediate_pre_oss=False,pre_oss_temporal_basis=EARLY,
        date_precision="Yale association documented in 1941; exact hire and separation dates unknown",research_notes=timing)
    add("claims","last-civilian-jerome-sperling-yale-b901",
        claim_text="Yale is Jerome Sperling's last documented civilian employer; the exact end of his Yale appointment is unknown.",
        evidence_excerpt=None,evidence_paraphrase=timing,identity_match_assessment=SPERLING,match_notes=SPERLING,
        temporal_assessment=timing,sources=links("ascsa","ascsa-report","yale-obit","memo"))
    add("claims","immediate-jerome-sperling-yale-b901",affiliation_key=P+"46-3",
        claim_text="Yale is the probable immediate pre-OSS affiliation; the Greek Desk memo does not date Sperling's own appointment.",
        evidence_excerpt=None,evidence_paraphrase=SPERLING,identity_match_assessment=SPERLING,match_notes=SPERLING,
        temporal_assessment="Late April 1942 refers to Young and the desk, not necessarily to Sperling's appointment or an OSS date.",
        sources=links("ascsa","yale-obit","memo","nara-timeline"))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes start.")
    db.row_factory=sqlite3.Row
    verify(db,archive)
    old=[load_old(n) for n in ("evidence-page440-spanum-to-spence-review_batch-900_2026-10-25.json",
                              "evidence-page440-spence-to-sperling-review_batch-901_2026-10-25.json")]
    cases={r:(name,BOX,prior,2 if r==27 else 1,identity,status,VARIANTS.get(r),why,f"Box {BOX}: {follow}",
              ("army",*EXTRA.get(r,())),roles(r)) for r,(name,prior,identity,status,why,follow) in ROWS.items()}
    b=assemble(db,started,completed,docs(old),organizations(db),cases,prefix=P,
               reviewer="Before OSS: Box 732 documentary review and dated affiliations",page=PAGE,access_date=DATE)
    for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
        name,_,_,_,why,_=ROWS[r]
        a.update(query_variant_type="box732_documentary_review",
                 query_text=f'"{name}": printed filing, bounded protected-field and literal tests, and dated earlier work or service.',
                 rejection_reasons=why,
                 candidate_sources_rejected=max(0,LITERAL.get(r,0)-int(r in CARDS))+int(r==45))
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if priority:
            u["archival_review_priority"]=priority
    revise(b,old)
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+field,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
