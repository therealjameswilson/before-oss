"""Review Box 769's earlier study, work, and separately filed namesakes."""
import argparse
from collections import Counter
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
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, PAGE, DATE, P = 769, 463, "2026-12-07", "b1505-box769-"
OUT = ROOT / f"research/evidence-box769-closeout_batch-1505_{DATE}.json"
OLD = (
    "evidence-page463-kenneth-s-templeton-to-william-b-terrell-review_batch-945_2026-10-28.json",
    "evidence-page463-henry-w-terrett-to-erika-teutsch-review_batch-946_2026-10-28.json",
)
AMB, CON, CF, PROB, DOC, DONE = ("ambiguous","conflicting","conflicting_sources","probable",
    "documented_prewar_employer_found","completed")
ED = ("The Truman Library gives Tenenbaum's 1942 Yale degree and 1942–47 Army Air Forces service. "
      "Holtfrerich places OSS employment in June 1942 and identifies earlier school and Yale student activities. "
      "The Army date range does not distinguish Army accession from later service or prove a specific military predecessor.")
HEL = ("The FBI-held retrospective material uses Helen B. Tenney for OSS-era work. Haynes and Klehr describe "
       "employment at Short Wave Research in 1942 before later OSS work. The Tenny/Tenney index bridge remains "
       "probable; firm work is a reported predecessor for the candidate, not dated tenure or defined duties.")
TEP = ("The nonshared protected-field Army card agrees with row 11. The 1938 BLS preface explicitly names "
       "Teper as ILGWU research director, and Cornell documents the founding directorship. A 1947 union list "
       "confirms the later role, not unbroken tenure. A scholarly study independently links the named union "
       "researcher to OSS. None of this independently selects row 12 or dates departure for military service.")
TEP2 = ("Padding the protected field did not link row 12 to the Army card. The single literal lead and "
        "unusual same name do not justify assigning row 11's corroborated career to the second filing.")
ETHEL = ("The Minnesota appointment and 1939–40 budget document a named clerk-stenographer. The 1940–41 "
         "budget index also includes the name but does not independently establish her exact title and work end. "
         "No direct transfer document identifies the indexed person; the candidate remains probable.")
TERRETT = ("The protected-field Army card disagrees on middle initial. The discrepancy does not authorize a "
           "former workplace, occupation or accession date for Henry W Terrett.")
PIN = {
    11:("name_agrees","1943-10-21","039",ENTRY),14:("name_agrees","1943-04-10","513",ENTRY),
    19:("name_agrees","1943-03-09","688",ENTRY),23:("name_agrees","1942-09-22","031",ENTRY),
    24:("middle_disagreement","1942-10-26","163",ENTRY),26:("name_agrees","1943-12-08","024",ENTRY),
    27:("name_agrees","1944-01-18","992",ENTRY),
}
HITS = {11:1,12:1,13:1,14:1,15:1,19:1,20:1,23:3,26:1,27:12}
OCCS = {
    11:("lazare-teper-army-b945","lazare-teper-occupation-b945","Professional occupations, not elsewhere classified"),
    14:("gabriel-r-terek-army-b945","gabriel-r-terek-occupation-b945","Manufacture of miscellaneous products"),
    19:("anneilo-a-terracciano-army-b945","anneilo-a-terracciano-occupation-b945","Mechanical treatment of metals, not elsewhere classified"),
    23:("william-b-terrell-army-b945","william-b-terrell-occupation-b945","Secondary school teachers and principals"),
    26:("rocco-e-terrone-army-b946","rocco-e-terrone-occupation-b946","Musicians and teachers of music"),
    27:("james-r-terry-army-b946","james-r-terry-occupation-b946","Student"),
}

def occupation_note(r):
    return (f"The exact concordant Army card dates accession to {PIN[r][1]} and records {OCCS[r][2]}. "
            "This supplies no employer, school, civilian job dates or OSS transfer.")

ROWS = {
    3:("Edward A Tenenbaum",H,OCC,H,DONE,ED,"Find original Yale graduation and Army/OSS appointment orders; no civilian employer inferred."),
    4:("Gerritt J TenHoor",U,ARCHIVE,U,ARCHIVE,"Keep the index's TenHoor form; no independently matched earlier work.","Obtain complete signed name and work statement."),
    5:("Calvin Tenne",U,ARCHIVE,U,ARCHIVE,"No corroborated prior work or signed variant for this filing.","Find personnel history and dated work."),
    6:("George E Tenny",U,ARCHIVE,U,ARCHIVE,"No independent prior employer; nearby Tenny and Tenney references are separate.","Find signed full name and prior appointment history."),
    7:("Helen B Tenny",PROB,DOC,PROB,DOC,HEL,"Verify Tenny/Tenney with original signatures and obtain a dated Short Wave Research employment record."),
    8:("Lloyd S Tenny",U,ARCHIVE,U,ARCHIVE,"No independently linked earlier role; do not use adjacent Tenny careers.","Verify full name and former workplace evidence."),
    9:("William W Tennyson",U,ARCHIVE,U,ARCHIVE,"No supported prior affiliation for the initialized filing.","Seek signed name and employment or military records."),
    10:("Bertha H Teper",U,ARCHIVE,U,ARCHIVE,"No corroborated career; a shared surname is not a link to Lazare.","Inspect the original signed file and named prior work."),
    11:("Lazare Teper",H,DOC,H,DOC,TEP,"Use Cornell 5780/105 box 3 folder 28 and original OSS records to date leave and actual first posting."),
    12:("Lazare Teper",AMB,ID,AMB,ID,TEP2,"Verify the original protected field and separately signed evidence before linking either filing."),
    13:("Douglas Tepper",U,ARCHIVE,U,ID,"One literal Army lead does not independently connect this unnumbered filing.","Check signed full name and two corroborating details."),
    14:("Gabriel R Terek",H,OCC,H,OCC,occupation_note(14),"Find the actual manufacturer and duties."),
    15:("Ethel M Terhaar",PROB,DOC,PROB,DOC,ETHEL,"Find an original appointment signature or individually dated OSS bridge."),
    16:("Frank J Terhorst",U,ARCHIVE,U,ID,"The padded miss does not independently identify career or service.","Check protected-field type and signed name."),
    17:("Virginia H Terhune",U,ARCHIVE,U,ARCHIVE,"No verified prior employer for the indexed initialized name.","Verify complete name and first appointment."),
    18:("Dorothy N Terney",U,ARCHIVE,U,ARCHIVE,"No supported earlier work; preserve Terney instead of silently changing it.","Find signed prior employment statement."),
    19:("Anneilo A Terracciano",H,OCC,H,OCC,occupation_note(19),"Verify the original first-name spelling and actual metals shop."),
    20:("Edwin M Terrell",U,ARCHIVE,U,ID,"One literal Army match does not identify this unnumbered filing.","Require an independent signed, dated identity bridge."),
    21:("Virgil E Terrell",U,ARCHIVE,U,ARCHIVE,"No corroborated pre-OSS workplace.","Seek original signed prior work and military papers."),
    22:("Walter L Terrell",U,ARCHIVE,U,ID,"The padded comparison missed; similarity to Walter L Terrill does not establish duplication.","Inspect both separately signed files, protected field and dates."),
    23:("William B Terrell",H,OCC,H,OCC,occupation_note(23),"Name the school, its employing authority and the exact role."),
    24:("Henry W Terrett",CON,CF,CON,CF,TERRETT,"Resolve the middle-initial disagreement using original signed documents."),
    25:("Walter L Terrill",AMB,ID,AMB,ID,"No independent bridge to nearby Walter L Terrell; keep both persons unresolved separately.","Compare signed names and actual dated work."),
    26:("Rocco E Terrone",H,OCC,H,OCC,occupation_note(26),"Find a dated musical role, school or employer."),
    27:("James R Terry",H,OCC,H,OCC,occupation_note(27),"Identify actual school and any employment without selecting a namesake from the literal leads."),
}


def verify(db, archive):
    rows = db.execute("""
        SELECT s.source_page,s.source_row_number,s.display_name,coalesce(s.rank_raw,''),coalesce(s.notes_raw,''),
               s.archive_location,p.identity_status,s.source_record_id,p.person_id,s.last_name,s.first_name,
               s.middle_name_or_initial,s.suffix,coalesce(s.serial_number_normalized,'')
        FROM source_records s JOIN person_source_links USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.box_number=? ORDER BY 1,2
    """,(BOX,)).fetchall()
    if len({x[8] for x in rows}) != 25 or [x[:7] for x in rows] != [
        (PAGE,r,v[0],"","","230/86/41/07",v[1]) for r,v in ROWS.items()
    ]:
        raise ValueError("Box 769 original print or prior linkage changed.")
    pos = {x[7:9]:x[1] for x in rows}
    all_plans, info = plan(db,PAGE,PAGE,True)
    scoped = {pos[k]:v for k,v in info.items() if k in pos}
    plans = {k:[v for v in vals if (v.source_record_id,v.person_id) in pos] for k,vals in all_plans.items()}
    padded = {12,16,22}
    if set(scoped) != set(PIN)|padded or any(
        v["shared_identifier"] or v["comparison_basis"] != (
            "seven_digit_zero_padded_lead" if k in padded else "exact_eight_digit") for k,v in scoped.items()
    ):
        raise ValueError("Box 769 protected-field plan changed.")
    cards = _verified_scan(archive,{k:v for k,v in plans.items() if v},ARMY_BULK_SHA256)[0]
    if Counter((pos[c.source_record_id,c.person_id],c.alignment,historical_entry_date(c.entry_date_code),
                c.occupation_code,c.card_layout) for c in cards) != Counter((r,*v) for r,v in PIN.items()):
        raise ValueError("Box 769 pinned Army results changed.")
    literal = {}
    for off in range(0,len(rows),24):
        literal.update(scan_name_leads_bounded(archive,{
            x[1]:NameProbe(tuple(_tokens(" ".join(filter(None,x[9:13])))),x[13],True) for x in rows[off:off+24]
        }))
    if any(v.saturated for v in literal.values()) or {r:len(v.leads) for r,v in literal.items() if v.leads} != HITS:
        raise ValueError("Box 769 literal comparison counts changed.")


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old = [load_old(f) for f in OLD]
    idx, army, tech, codes = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=463",
             archival_identifier="RG 226, Entry A1-224, Box 769",locator="Printed p. 463 rows 3–27; visually checked."),
        dict(army,key=P+"army",locator="Box 769 exact and padded comparisons, plus bounded literal leads."),
        dict(tech,key=P+"tech",locator="PDF images 44–46; accession dates and civilian-category fields."),
        dict(codes,key=P+"codes",locator="Historical categories 024, 031, 039, 513, 688 and 992; categories do not name employers."),
    ]
    for k,orig,anchor in (
        ("truman","truman-library-tenenbaum-b945",None),("cambridge","cambridge-tenenbaum-excerpt-b945",2),
        ("review","hsozkult-tenenbaum-review-b945",None),("fbi","fbi-donovan-tenney-b945",71),
        ("venona","yale-venona-tenney-b945",None),("umn38","umn-regents-1938-terhaar-b945",2),
        ("umn39","umn-regents-1939-terhaar-b945",21),
    ):
        d = dict(prior_item(old,"sources",orig),key=P+k)
        if anchor:
            d["stable_url"] += f"#page={anchor}"
        if k=="fbi":
            d["locator"] = "PDF image 71, printed p. 15; Tenney spelling and retrospective OSS role, not a civilian personnel record."
        docs.append(d)
    docs.extend([
        source(P+"cambridge3","https://doi.org/10.1017/9781009492829.003",
            "Edward A. Tenenbaum’s Family Roots, Adolescence, and Military Experience until 1946",
            "Carl-Ludwig Holtfrerich","Cambridge University Press","2024",
            "Public chapter summary; Stuyvesant, Ecolint, Yale Political Union and 1942 Yale thesis publication.",C),
        source(P+"cornell","https://rmc.library.cornell.edu/EAD/htmldocs/KCL05780-078.html","Guide to the ILGWU Research Department Reports",
            "Kheel Center, Cornell University","Cornell University Library",None,
            "Historical note; founding directorship from 1937 and education.",B),
        dict(source(P+"teper-papers","https://rmc.library.cornell.edu/EAD/htmldocs/KCL05780-105.html","Guide to the ILGWU Research Department Records",
            "Kheel Center, Cornell University","Cornell University Library",None,
            "Box 3, folder 28; 1937–43 correspondence series, not examined item by item.",B),archival_identifier="5780/105 b. 3 f. 28"),
        source(P+"bls38","https://www.govinfo.gov/content/pkg/SERIALSET-10376_00_00-005-0060-0000/pdf/SERIALSET-10376_00_00-005-0060-0000.pdf#page=8",
            "Bureau of Labor Statistics garment-industry report, November 1938 preface","Isador Lubin",
            "U.S. Bureau of Labor Statistics / GovInfo","1938-11","PDF image 8, printed p. viii; Teper is identified as ILGWU research director.",A),
        source(P+"bls47","https://fraser.stlouisfed.org/files/docs/publications/bls/bls_0901_1947.pdf#page=31",
            "Directory of Labor Unions in the United States, 1947","U.S. Bureau of Labor Statistics","FRASER, Federal Reserve Bank of St. Louis",
            "1947","PDF image 31, printed p. 29; lists Teper as research director after wartime service.",A),
        source(P+"jhu","https://jscholarship.library.jhu.edu/bitstream/handle/1774.2/33373/50_423.pdf?sequence=1#page=15",
            "Johns Hopkins University Circular, College of Arts and Sciences, 1931","Johns Hopkins University","Johns Hopkins University Libraries",
            "1931","PDF images 14–15, student assistants heading and political economy roster; prior qualifications.",A),
        source(P+"teper-study","https://scholarworks.indianapolis.iu.edu/bitstreams/aa20f6b1-f74e-4739-a96e-6b19e1c81578/download#page=53",
            "Academic study of the OSS Labor Branch",None,"Indiana University ScholarWorks",None,
            "PDF image 53, printed p. 48; names the same union researcher in OSS in 1944.",C),
        source(P+"umn40","https://conservancy.umn.edu/server/api/core/bitstreams/fceba47f-3d89-49a9-83d5-dedeb80c0122/content#page=31",
            "University of Minnesota budget for fiscal year 1940–41","University of Minnesota","University of Minnesota Digital Conservancy",
            "1940–1941","PDF image 31, name register; not a new appointed title or individual separation date.",A),
    ])
    orgs = [prior_item(old,"organizations",k) for k in (
        "yale-university-b945","army-air-forces-b945","ilgwu-b945","short-wave-research-b945","university-minnesota-b945")]
    oid, = db.execute("SELECT organization_id FROM organizations WHERE canonical_name='United States Army' ORDER BY organization_id LIMIT 1").fetchone()
    orgs.append(existing_org(db,P+"army-org",oid))
    for key,name,kind,sector,city,region,country in (
        ("stuy","Stuyvesant High School","high school","academia_and_research","New York","New York","United States"),
        ("ecolint","International School of Geneva","school","academia_and_research","Geneva",None,"Switzerland"),
        ("ypu","Yale Political Union","student organization","academia_and_research","New Haven","Connecticut","United States"),
        ("jhu-org","Johns Hopkins University","university","academia_and_research","Baltimore","Maryland","United States"),
        ("paris","University of Paris","university","academia_and_research","Paris",None,"France"),
    ):
        found = db.execute("SELECT organization_id FROM organizations WHERE canonical_name=? ORDER BY organization_id LIMIT 1",(name,)).fetchone()
        orgs.append(existing_org(db,P+key,found[0]) if found else dict(key=P+key,canonical_name=name,historical_name=name,
            organization_type=kind,sector=sector,city=city,state_or_region=region,country=country,
            normalization_notes="Historical education or student organization; not a paid employer by inference."))
    refs = {3:("truman","cambridge","cambridge3","review"),7:("fbi","venona"),
            11:("cornell","teper-papers","bls38","bls47","jhu","teper-study"),12:("cornell","teper-study"),15:("umn38","umn39","umn40")}
    cases = {}
    for r,(name,_,before,identity,status,note,follow) in ROWS.items():
        roles = []
        if r in OCCS:
            roles.append(result("army-org","U.S. Army","Army accession; first posting unknown","military_assignment","medium",A,
                "Army accession only, not OSS transfer or the date of a civilian job",OPEN,
                f"The concordant Army card dates accession to {PIN[r][1]}.",note,("army","tech"),start=PIN[r][1]))
        variants = None
        if r==3:
            variants = ["Edward Adam Tenenbaum"]
            for key,label,role,kind,timing,claim in (
                ("stuy","Stuyvesant High School","High school student and graduate","student","Before Geneva and Yale; exact attendance dates not used",
                 "Holtfrerich documents Tenenbaum's earlier graduation from Stuyvesant High School."),
                ("ecolint","Ecolint","Student","student","After Stuyvesant and before Yale; exact attendance dates not used",
                 "Holtfrerich documents attendance at Ecolint in Geneva before Yale."),
                ("ypu","Yale Political Union","Student participant","professional_affiliation","During Yale undergraduate study; no individual appointment dates",
                 "Holtfrerich describes Tenenbaum's extracurricular participation in the Yale Political Union."),
            ):
                roles.append(result(key,label,role,kind,"high",C,timing,EARLY,claim,
                    "This is education or student activity, not an employing organization.",("cambridge3",),("truman",)))
        if r==11:
            roles.extend([
                result("jhu-org","Johns Hopkins University","Student assistant in political economy","professional_affiliation","high",A,
                    "Listed for academic year 1931–32; pay and individual appointment dates not given",EARLY,
                    "The university circular names Teper under political economy student assistants for 1931–32.",
                    "The roster is not proof of compensation or a paid professorship.",("jhu",),("cornell",)),
                result("jhu-org","Johns Hopkins University","Graduate study; A.M. in 1930, later doctorate","student","high",A,
                    "1930 A.M. is reported; exact date of the doctorate is not established here",EARLY,
                    "The 1931 circular records a Johns Hopkins A.M. in 1930; Cornell reports the doctorate.",
                    "Graduate study is separate from the student assistant listing.",("jhu","cornell")),
                result("paris","University of Paris","Earlier study and qualification","student","high",A,
                    "1926 qualification recorded by Johns Hopkins; enrollment dates unstated",EARLY,
                    "The 1931 circular identifies Teper's prior University of Paris qualification in 1926.",
                    "No named campus, payroll appointment or degree equivalence is inferred.",("jhu","cornell")),
            ])
        context = ("army",)+refs.get(r,())+(("tech","codes") if r in PIN else ())
        cases[r] = (name,BOX,before,1,identity,status,variants,note,"Box 769: "+follow,context,roles)
    b = assemble(db,started,completed,docs,orgs,cases,prefix=P,page=PAGE,access_date=DATE,
                 reviewer="Before OSS: Box 769 dated union and university appointments and Army comparison")

    def amend(table,key,**values):
        b[table].append(dict(prior_item(old,table,key),**values))

    def recite(key,note,timing,*support,context=(),**values):
        amend("claims",key,evidence_excerpt=None,evidence_paraphrase=note,match_notes=note,
            identity_match_assessment=note,temporal_assessment=timing,
            sources=[dict(source_key=P+k) for k in support]+[
                dict(source_key=P+k,support_type="context_only") for k in context],**values)

    for r,(key,aff,label) in OCCS.items():
        who,batch = aff.split("-occupation-b")
        amend("affiliations",aff,relationship_type="student" if r==27 else "unknown",
              role_title=label,start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,
              date_precision="Category reported at Army accession; not a dated employment or enrollment interval.",
              research_notes=occupation_note(r))
        recite(f"occupation-{who}-army-b{batch}",occupation_note(r),"The card dates military accession only.",
               "army","codes",context=("tech",),claim_text=occupation_note(r))
        recite("identity-"+key,occupation_note(r),"The compared date is accession, not an OSS transition.",
               "index","army",context=("tech",))
    recite("identity-henry-terrett-conflict-b946",TERRETT,"No earlier occupation or date passed from the other card.",
           "index","army",context=("tech",))
    amend("affiliations","edward-tenenbaum-yale-student-b945",pre_oss_temporal_basis=EARLY,
          date_precision="1942 B.A. in finding aid; individual degree day and immediate wartime sequence unstated.",research_notes=ED)
    recite("prewar-edward-tenenbaum-yale-b945",ED,"Educational affiliation before wartime career; exact timing of final transition unproved.",
           "truman","cambridge3",context=("cambridge",),claim_text="Edward Tenenbaum earned his B.A. from Yale in 1942.")
    amend("affiliations","edward-tenenbaum-army-air-forces-b945",
          date_precision="Finding aid reports 1942–47 service; overlaps OSS. First Army assignment and order dates unestablished.",
          research_notes=ED)
    recite("wartime-edward-tenenbaum-army-air-forces-b945",ED,"The broad service span does not establish a posting before the first OSS date.",
           "truman","cambridge",context=("review","cambridge3"))
    amend("affiliations","helen-tenney-short-wave-research-b945",role_title="Staff work reported; individual duties not verified",
          occupation=None,start_date=None,end_date=None,pre_oss_temporal_basis="probable_immediate",last_civilian_pre_service=False,
          date_precision="Reported work and later OSS role in 1942; exact departure and transfer unestablished.",research_notes=HEL)
    recite("immediate-helen-tenney-short-wave-b945",HEL,"Reported 1942 predecessor role; no official hire, contract or transfer date.",
           "venona",context=("fbi",),claim_text="For the probable Helen B. Tenney candidate, Short Wave Research is a reported predecessor to OSS in 1942.")
    recite("identity-helen-tenney-b945",HEL,"The OSS-era initials agree across spelling variants; no signed file link is established.",
           "index","fbi",context=("venona",))
    amend("affiliations","lazare-teper-ilgwu-b945",end_date=None,
          date_precision="Founded department in 1937; documented in 1938 and again in 1947; wartime interruption not bounded.",research_notes=TEP)
    recite("prewar-lazare-teper-ilgwu-b945",TEP,"The 1938 appointment is corroborated; the later record does not show uninterrupted tenure.",
           "bls38","cornell",context=("bls47","teper-papers","teper-study"))
    amend("affiliations","ethel-terhaar-university-minnesota-b945",end_date=None,
          date_precision="1937 appointment and 1939–40 budget title; a 1940–41 index listing is not an end date.",research_notes=ETHEL)
    recite("prewar-ethel-terhaar-minnesota-b945",ETHEL,"Several institutional observations, no dated OSS appointment or last civilian job.",
           "umn38","umn39",context=("umn40",))
    for r,u,a in zip(ROWS,b["person_updates"],b["research_attempts"],strict=True):
        name,_,_,_,status,note,_=ROWS[r]
        priority, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"] = "high" if r in {7,11,12,15,24} else priority
        a.update(query_text=f'"{name}": Box 769 p. 463/{r}; original index, bounded Army comparison and cited sources.',
            query_variant_type="box769_documentary_review",rejection_reasons=note,candidate_sources_rejected=int(status in {ID,CF}))
    EvidenceBundle.model_validate(b)
    verify(db,archive)
    return b


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-archive",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    a=parser.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data=build(db,a.army_archive,a.started,a.completed)
    a.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
