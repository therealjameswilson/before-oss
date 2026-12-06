"""Audit Box 704 without conflating civilian intake codes, employers, or OSS dates."""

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
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, POSS, U, VER, load_old
from scripts.generate_batch1435_box699_closeout import PRE

BOX, PAGE, DATE = 704, 424, "2026-12-06"
P = "b1440-box704-p424-"
OUT = ROOT / f"research/evidence-box704-closeout_batch-1440_{DATE}.json"
IRVING = ("The exact indexed name appears in the OSS subject-file inventory. The corporate profile and wartime account "
          "identify Irving H. Sherman, his New York and Berlin work, and Donovan's recruitment. They do not give the effective date "
          "or distinguish an initial predecessor assignment from entry into the formal OSS.")
VICTOR = ("The full initialized name appears in the 1934 State Department selection announcement and the Bullitt papers. "
          "Both independently support diplomatic context for this candidate, but neither independently links him to the indexed OSS file.")
FLORENCE = ("The exact initialized name in the contemporary Shanghai faculty listing and the distinctive expanded name in "
            "Wesleyan's appointment notice suggest the same educator. The correspondence and professional records contextualize "
            "her career, but no independent OSS appointment or file linkage was found.")
SUZANNE = ("The visually checked Tharp memorandum of November 2, 1945 records the exact distinctive name Suzanne Shestople "
           "under Field Photographic. The OSS liquidation context gives an independent service link, not a civilian job or evidence "
           "of the date she first joined the branch.")

# The card stores a grouping. It does not identify an employer, a campus, or an actual military job.
CARDS = {
    7:("120443","992",304,"Students (school not identified)","student"),
    19:("270744","992",304,"Students (school not identified)","student"),
    22:("010542","920",174,"Occupations in production of petroleum","unknown"),
    23:("300343","736",174,"Chauffeurs and drivers, bus, taxi, truck, and tractor","unknown"),
    24:("070743","992",304,"Students (school not identified)","student"),
    25:("051042","101",171,"Bookkeepers and cashiers, except bank cashiers","unknown"),
    26:("050543","123",171,"Messengers, errand boys, and office boys and girls","unknown"),
}
LITERALS = {4:8,6:1,7:1,8:7,9:10,13:1,14:14,19:4,22:1,23:1,24:4,25:2,26:3,28:3,29:7}
RANKS = {13:"CAPT",24:"PFC",28:"SGT"}
ROWS = {
    4:("Arthur Sherman",3,U,ID,"The padded protected-field lead missed and eight literal Army leads cannot link this filing to a civilian career.","Verify the original field and distinguish the signed application from same-name Army histories."),
    5:("Carlton A Sherman",1,U,ARCHIVE,"No exact eligible protected field or bounded literal candidate resolves the filing.","Read the signed full name, job history and orders; do not borrow a Sherman namesake."),
    6:("David H Sherman",1,U,ID,"One literal Army lead without an independent wartime identifier cannot establish identity.","Compare full name, branch and initial orders with the personnel file."),
    7:("Eugene Sherman",1,H,TEMPORAL,"An exact unshared field dates Army intake; its student category names no school. The similarly named journalist is not independently tied to this filing.","Check the school and OSS start date before assigning any pre-OSS role."),
    8:("George H Sherman",1,U,ID,"Seven literal Army hits do not establish which same-name applicant matches the printed row.","Require the signed name, a second corroborating identifier and transfer chronology."),
    9:("Irving Sherman",1,H,VER,IRVING,"Obtain the effective appointment or transfer date; identify the particular DuPont subsidiary, not just the parent."),
    10:("Mabel H Sherman",1,U,ARCHIVE,"The initialized index filing lacks a corroborated match to a dated civilian appointment.","Inspect the signed job history and use the expanded middle name for institutional searches."),
    11:("Miriam R Sherman",1,U,ARCHIVE,"No independently matched dated occupation or employer resolves the printed name.","Look for the signed first and middle names, previous workplace and appointment date."),
    12:("Philip H Sherman",1,U,ID,"The eligible exact comparison missed. The absence of an Army finding does not identify a private employer or rule out service.","Verify the original protected field and issuing system; obtain an employment statement."),
    13:("Richard T Sherman",1,U,ID,"The index's captain grade and a literal Army result do not independently establish one civilian identity.","Seek the commission, full name and original duty routing before attaching a career."),
    14:("William Sherman",1,U,ID,"Fourteen literal Army hits for the uninitialized name provide no unique bridge to the filing.","Check the original signature and at least two independent identifiers before attaching any occupation."),
    15:("Victor F Sheronas",1,POSS,PRE,VICTOR,"Request the initial State Department assignment and Box 704 file; verify exact title, signed name, transfer and last civilian role."),
    16:("Alfred Sherrard",1,U,ARCHIVE,"The unnumbered filing does not independently corroborate an earlier employer or given-name variant.","Seek signed variant spellings, assignment and prior employment forms."),
    17:("Florence J Sherriff",1,POSS,PRE,FLORENCE,"Verify the signed OSS hiring or consultancy record and date before sequencing Wesleyan against her OSS work."),
    18:("David D Sherrill",1,U,ARCHIVE,"The initialized name does not establish a match to independently dated prior employment.","Check the full signed name, prior workplace and initial appointment date."),
    19:("James R Sherrill",1,H,TEMPORAL,"One of four literal hits is selected by an exact unshared field. The July 1944 student classification names no campus and does not date OSS service.","Compare attendance, active service and first OSS orders."),
    20:("Lucy Sherrill",1,U,ARCHIVE,"No independent record links the uninitialized indexed name to a prior workplace.","Find an expanded signed name and career statement before attaching a namesake."),
    21:("Margaret S Sherrill",1,U,ARCHIVE,"The index does not provide an independent bridge to a named occupation, institution or employer.","Verify complete name, initial position and civilian history in the personnel file."),
    22:("Bowden Sherrod",1,H,OCC,"The exact unshared field and complete name establish Army intake on May 1, 1942. The civilian petroleum-production group names no company, trade or well.","Find a pre-May 1942 directory, job statement or payroll at the correctly matched workplace; verify any COI or later OSS assignment."),
    23:("Byron P Sherry",1,H,TEMPORAL,"An exact match dates Army intake; the broad driver classification identifies neither a carrier nor a military specialty.","Identify the actual vehicle work, employer and initial military assignment."),
    24:("John Sherry",1,H,TEMPORAL,"The exact field selects one of four literal Army leads. The student category names no school and the printed PFC does not date an OSS transfer.","Check the campus, dated Army posting and effective orders."),
    25:("David A Sherwood",3,H,TEMPORAL,"The exact field selects one Army card and bookkeeping and cashier category. It is a different record from the David H Sherwood card.","Find the employer and actual position; do not substitute a bank or a Sherwood namesake."),
    26:("David H Sherwood",1,H,TEMPORAL,"A different exact unshared field selects a May 1943 messenger and office-work category; this is not David A Sherwood's card.","Check the actual office or employer, underlying assignment and transfer sequence."),
    27:("Henrietta H Sherwood",1,U,ARCHIVE,"The indexed name cannot yet be connected to signed wartime duties or a specific prior workplace.","Obtain the career statement and identify the employing institution and dates."),
    28:("William F Sherwood",1,U,ID,"The printed SGT and Br. Army note identify a British Army context only. Three literal U.S. Army leads do not establish identity.","Find a British service dossier and dated unit or secondment; do not infer citizenship or confuse him with William H Sherwood."),
    29:("William H Sherwood",1,U,ID,"Seven literal U.S. Army leads are uncorroborated. The British Army note belongs to the other initialized Sherwood.","Verify the signed military or civilian career and distinctive secondary identifiers."),
    30:("Suzanne Shestople",1,H,ARCHIVE,SUZANNE,"Request Box 704 for her signed application, date of entry and civilian work history; find the original NARA identifier for the digitized memorandum."),
    31:("Gertrude M Sheva",1,U,ARCHIVE,"No reliable exact identity or dated earlier work was corroborated; resembling surnames are not corrections.","Check the handwritten spelling and original employment history."),
}

def verify(db, archive):
    raw=db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),
        archive_location,last_name,first_name,middle_name_or_initial,suffix,coalesce(serial_number_normalized,'')
        FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(row)[:6] for row in raw]==[
        (PAGE,r,row[0],RANKS.get(r,""),"Br. Army" if r==28 else "","230/86/40/05") for r,row in ROWS.items()]
    ids,diag=plan(db,PAGE,PAGE,True)
    selected={key:v["row"] for key,v in diag.items() if v["row"] in ROWS}
    assert set(selected.values())==CARDS.keys() | {4,12}
    assert all(not diag[k]["shared_identifier"] and diag[k]["comparison_basis"]==
               ("seven_digit_zero_padded_lead" if r==4 else "exact_eight_digit") for k,r in selected.items())
    seen={}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        r=selected.get((card.source_record_id,card.person_id))
        if r:
            assert r not in seen and card.alignment=="name_agrees"
            seen[r]=(card.entry_date_code,card.occupation_code,card.card_layout)
    assert seen=={r:(value[0],value[1],ENTRY) for r,value in CARDS.items()}
    counts={}
    for i in range(0,len(raw),12):
        probes={str(r):NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
                for _,r,_,_,_,_,s,f,m,x,v in raw[i:i+12]}
        for k,hits in scan_name_leads_bounded(archive,probes).items():
            assert not hits.saturated
            if hits.leads:
                counts[int(k)]=len(hits.leads)
    assert counts==LITERALS


def roles(r):
    if r in CARDS:
        date,_,page,label,kind=CARDS[r]
        day=historical_entry_date(date)
        basis=EARLY if r==22 else OPEN
        caveat=("Intake predates the formal OSS, but an individual predecessor or reporting order was not located."
                if r==22 else "The card date does not independently establish precedence to this person's first OSS assignment.")
        return [
            result("army","U.S. Army","Army intake; first posting not established","military_assignment","high",A,
                   "Dated Army card event",basis,f"The exact official Army match dates intake to {day}.",
                   caveat+" A subsequent unit or transfer is not established.",("army","tech"),start=day),
            result(None,None,label,kind,"medium",A,"Civilian grouping at Army intake",basis,
                   f"The official codebook translates the Army card's civilian group as {label}.",
                   caveat+" The grouping does not name an employer, school or military specialty.",("army",f"code{page}")),
        ]
    if r==9:
        return [
            result(None,None,"Employee at an unidentified DuPont subsidiary","employment","medium",B,
                   "After Cornell graduation in 1922 and before joining A. G. Becker in 1926",EARLY,
                   "The employer history reports work at an unnamed DuPont subsidiary before Sherman joined A. G. Becker.",
                   "The subsidiary's name and job title are unverified. The DuPont parent is not substituted for the employing entity.",
                   ("becker",),("war","entry210"),field="unnamed"),
            result("cornell","Cornell University","Student; 1922 graduate","student","high",B,
                   "1922 graduation; start unknown",EARLY,
                   "The corporate biography identifies Sherman as a Cornell graduate in 1922.",
                   "This is education, not Cornell employment.",("becker",),end="1922",location=("Ithaca","New York","United States")),
        ]
    if r==17:
        return [
            result("rockford","Rockford College","Teacher","employment","medium",B,
                   "Reported 14 years teaching before leaving for China; exact appointment years unverified",EARLY,
                   "Wesleyan's 1944 faculty notice reports that Florence Janson Sherriff taught for fourteen years at Rockford College before going to China.",
                   "The contemporary journal notice under Florence P. Jensen is a corroborating lead; the OSS identity and exact years remain open.",
                   ("wesleyan",),("apsr",),field="named",location=("Rockford","Illinois","United States")),
            result("wesleyan-org","Wesleyan College","Assistant professor of English","employment","medium",B,
                   "February 1944 appointment; relationship to individual OSS chronology not established",OPEN,
                   "The February 1944 Wesleyan faculty notice describes her new assistant professorship in English.",
                   "This is a dated job for the probable educator match. It is not established to precede or coincide with her OSS work.",
                   ("wesleyan",),field="named",start="1944-02",location=("Macon","Georgia","United States")),
            result(None,"Committee on Mental Hygiene (Shanghai)","Elected secretary","professional_affiliation","medium",C,
                   "Election reported on June 29, 1938",EARLY,
                   "Historical research citing the contemporary Shanghai Medical News records Florence J. Sherriff's election as secretary.",
                   "This is a committee office, not a salary or employer. The referenced contemporary item requires separate inspection.",
                   ("shanghai-committee",),("witness","wesleyan"),start="1938-06-29",location=("Shanghai",None,"Republic of China")),
        ]
    return []


def docs(old):
    idx,army,tech,code=official()
    docs=[dict(index_doc(idx,P,PAGE,4,BOX),locator="Printed p. 424, rows 4–31; location 230/86/40/05"),
          dict(army,key=P+"army",locator="Box 704; seven exact name agreements, with protected fields withheld"),
          dict(tech,key=P+"tech",locator="PDF images 44–46; dated Army intake and civilian classification")]
    for page in (171,174,304):
        docs.append(dict(code,key=P+f"code{page}",stable_url=code["stable_url"]+f"#page={page}",
                         locator=f"PDF image {page}; "+("amended Students grouping" if page==304 else "civilian occupation table")))
    prior={s["key"]:s for s in old["sources"]}
    for key,k in (("becker","agbecker-bio-irving-sherman"),("war","agbecker-war-irving-sherman"),
                  ("entry210","nara-entry210-irving-sherman"),("eugene","time-eugene-sherman-1986"),
                  ("afsa","afsa-victor-sheronas-1934")):
        docs.append(dict(prior[k],key=P+key))
    for k,url,t,a,pub,date,loc,q in (
        ("wesleyan","https://archives.wesleyancollege.edu/files/original/caf1d9084c6143c3402acfbe4609593d.pdf#page=5",
         "Wesleyan faculty appointments and background","Wesleyan College","Wesleyan College Archives","1944-02",
         "PDF image 5; Rockford College, the Shanghai teaching appointments and appointment at Wesleyan",B),
        ("witness","https://digitalarchives.episcopalarchives.org/the_witness/pdf/1943_Watermarked/Witness_19431216.pdf#page=5",
         "The Witness, December 16, 1943",None,"Archives of the Episcopal Church","1943-12-16",
         "PDF image 5; St. John's University report lists Florence J. Sherriff among the teachers",C),
        ("apsr","https://www.cambridge.org/core/services/aop-cambridge-core/content/view/C708A8A5E10960C9D3677185A2803FE5/S0003055400026320a.pdf/div-class-title-personal-and-miscellaneous-div.pdf#page=2",
         "Personal and Miscellaneous: News and Notes",None,"American Political Science Review","1934-08",
         "Printed p. 685; Rockford professorship resignation notice under Florence P. Jensen; spelling and identity context only",C),
        ("shanghai-committee","https://wrap.warwick.ac.uk/id/eprint/143621/1/WRAP_Theses_Ma_2019.pdf#page=160",
         "Remoulding the Chinese Mind: Mental Hygiene Promotion in Republican Shanghai","Jinping Ma","University of Warwick","2019",
         "Printed p. 143, PDF image 160; June 29, 1938 election, citing Shanghai Medical News 4 (1938), p. 46",C),
        ("bullitt","https://ead-pdfs.library.yale.edu/4435.pdf#page=50",
         "William C. Bullitt papers: correspondence inventory","Yale University Library",
         "Beinecke Rare Book and Manuscript Library",None,"MS 112, Box 77, Folder 1975; 1934–42 date span, not period in a posting",B),
        ("fraser","https://fraser.stlouisfed.org/title/commercial-financial-chronicle-1339/march-3-1934-517141/fulltext",
         "Commercial and Financial Chronicle: Moscow selection announcement",None,"Commercial and Financial Chronicle / FRASER","1934-03-03",
         "March 3 issue; search in full text for Victor F. Sheronas; same State Department announcement as AFSA",C),
        ("tharp","https://wartimearchive.com/document/oss-liquidation-files-oss-liquidation-material-misc",
         "Memorandum on personnel dispatched overseas in October 1945","W. G. Tharp","OSS liquidation files / The Wartime Archive",
         "1945-11-02","Item OSS Liquidation Material – Misc; displayed PDF image 5, original manuscript image inspected; Name and Branch columns",A),
        ("coi","https://www.archives.gov/research/guide-fed-records/groups/226.html",
         "Guide to Federal Records: Records of the Office of Strategic Services","National Archives","National Archives",None,
         "RG 226 §§226.1 and 226.2; predecessor chronology and formal OSS establishment",A),
    ):
        docs.append(source(P+k,url,t,a,pub,date,loc,q))
    return docs


def organizations(db):
    out=[existing_org(db,k,oid) for k,oid in (
        (P+"army",ARMY_ID),(P+"cornell","e1357e85-f9f9-5409-b56d-a75b4c3326fa"),
        (P+"rockford","1ae7b571-4efb-5e41-9596-1376ff334d41"),
        ("ag-becker-b868","154f2687-b429-50fe-8230-2e2ef7533f84"),
        ("us-embassy-moscow-b868","45ccae2a-67ff-52f7-9719-8740a552117b"),
        ("st-johns-shanghai-b868","e200062c-721c-5e8f-9e98-88e4b9d66a09"))]
    out.append(dict(key=P+"wesleyan-org",canonical_name="Wesleyan College",historical_name="Wesleyan College",
                    organization_type="college",sector="academia_and_research",city="Macon",state_or_region="Georgia",
                    country="United States",normalization_notes="Macon, Georgia institution named in its contemporary bulletin; not Wesleyan University."))
    return out


def revise(part,old):
    def add(kind,key,**edits):
        item,=(x for x in old[kind] if x["key"]==key)
        part[kind].append(dict(item,**edits))
    def links(*ids,context=()):
        return [dict(source_key=P+k) for k in ids]+[dict(source_key=P+k,support_type="context_only") for k in context]
    add("affiliations","irving-sherman-agbecker-b868",
        role_title="Sales and corporate finance; elected vice president in 1935",end_date=None,
        immediate_pre_oss=False,pre_oss_temporal_basis=EARLY,
        date_precision="Joined in 1926; vice president from 1935; exact wartime departure date not established",
        research_notes="The company describes initial sales work, assignment to Berlin, and vice presidency from 1935. It identifies "
                       "Becker as the last documented civilian employer. Exact entry into formal OSS is not established.")
    add("affiliations","victor-sheronas-moscow-embassy-b868",
        date_precision="Selected in February 1934; arrival, title and subsequent transfer not established",
        research_notes="The State Department announcement lists the candidate under other personnel. The Bullitt correspondence "
                       "confirms additional documentary context, not when Sheronas held the post or his link to the OSS filing.")
    add("affiliations","florence-sherriff-stjohns-b868",
        date_precision="Included in two retrospective wartime descriptions of Shanghai teaching; exact years unverified",
        research_notes="The December 1943 Church periodical and the 1944 Wesleyan faculty notice independently identify the Shanghai role. "
                       "Neither gives a hire date or establishes the personal OSS chronology.")
    add("claims","identity-irving-sherman-b868",
        identity_match_assessment=IRVING, match_notes=IRVING,sources=links("index","entry210","becker","war"))
    add("claims","immediate-irving-sherman-b868",publication_status="needs_review",claim_confidence="low",
        claim_text="A direct transfer from A. G. Becker & Co. into the formal OSS has not been demonstrated.",
        evidence_paraphrase="The firm's history reports recruitment by Donovan while the wartime organization was being formed.",
        identity_match_assessment=IRVING,temporal_assessment="The account supplies no appointment date or effective agency.",
        match_notes="Retain Becker as the last documented civilian employer, without declaring a direct formal OSS transition.",
        sources=links("war","becker",context=("coi","entry210")))
    add("claims","last-civilian-irving-sherman-b868",
        claim_text="A. G. Becker & Co. is Irving H. Sherman's last documented civilian employer before wartime intelligence work.",
        evidence_paraphrase="The firm describes his employment from 1926 and election as a vice president in 1935, followed by wartime recruitment.",
        identity_match_assessment=IRVING,temporal_assessment="The firm was his last documented civilian employer; exact separation date and personal service orders not located.",
        sources=links("becker","war",context=("entry210","coi")))
    add("claims","identity-victor-f-sheronas-b868",identity_match_assessment=VICTOR,match_notes=VICTOR,
        sources=links("index","afsa",context=("fraser","bullitt")))
    add("claims","prewar-victor-sheronas-moscow-b868",identity_match_assessment=VICTOR,match_notes=VICTOR,
        temporal_assessment="Selection in February 1934 is dated. Correspondence in 1934–42 is not a term of service in Moscow.",
        sources=links("afsa",context=("bullitt","fraser")))
    add("claims","identity-florence-j-sherriff-b868",identity_match_assessment=FLORENCE,match_notes=FLORENCE,
        sources=links("index","wesleyan","witness"))
    add("claims","prewar-florence-sherriff-stjohns-b868",identity_match_assessment=FLORENCE,match_notes=FLORENCE,
        temporal_assessment="The Wesleyan teaching history and 1943 Church report identify the earlier Shanghai role; the latter is not the hire date.",
        sources=links("wesleyan","witness"))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes its start.")
    db.row_factory=sqlite3.Row
    verify(db,archive)
    old=load_old("evidence-page424-sheridan-sherry-review_batch-868_2026-10-17.json")
    contexts={7:("eugene",),9:("war","becker","entry210","coi"),15:("afsa","fraser","bullitt"),
              17:("wesleyan","witness","apsr","shanghai-committee"),22:("coi",),30:("tharp",)}
    variants={9:["Irving H. Sherman"],17:["Florence Janson Sherriff"]}
    cases={r:(name,BOX,{9:VER,15:PRE,17:PRE}.get(r,ARCHIVE),n,identity,status,variants.get(r),why,
              f"Box {BOX}: {follow}",(*contexts.get(r,()),"army"),roles(r))
           for r,(name,n,identity,status,why,follow) in ROWS.items()}
    b=assemble(db,started,completed,docs(old),organizations(db),cases,prefix=P,
               reviewer="Before OSS: Box 704 documentary review",page=PAGE,access_date=DATE)
    for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
        name,_,identity,_,why,_=ROWS[r]
        a.update(query_variant_type="box704_documentary_review",
                 query_text=f"{name}: printed filing, exact eligible fields, bounded literal Army probes, and dated earlier-role sources.",
                 rejection_reasons=why,candidate_sources_rejected=int(identity==U and r in LITERALS))
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if priority:
            u["archival_review_priority"]=priority
        if r==22:
            a["query_text"]+=(" Targeted exact-name searches with petroleum, oil, Oklahoma and Texas; Oklahoma newspaper and directory leads."
                              " No connected named employer was located.")
        if r==30:
            b["claims"].append(dict(key=P+"identity-shestople",person_id=u["person_id"],claim_type="identity",
                claim_text="The exact indexed name Suzanne Shestople appears in the November 1945 liquidation memorandum.",
                evidence_paraphrase="Tharp's memorandum lists Suzanne Shestople in the Field Photographic branch column.",
                identity_match_assessment=SUZANNE,match_notes=SUZANNE,
                temporal_assessment="The November memo concerns October 1945; this is identity context, not pre-OSS employment.",
                source_quality=A,claim_confidence="high",publication_status="published",
                sources=[dict(source_key=P+k) for k in ("index","tharp")]))
    revise(b,old)
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+name,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
