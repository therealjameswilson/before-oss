"""Review Box 686 without letting common names or overlapping work imply transfers."""

import argparse
from contextlib import closing
import csv
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle, _stable_id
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
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES

DATE, BOX, P = "2026-12-06", 686, "b1422-box686-"
OUT = ROOT / f"research/evidence-box686-closeout_batch-1422_{DATE}.json"
DECISIONS = ROOT / f"research/box686-review-decisions_batch-1422_{DATE}.csv"
REVIEWER = "Before OSS: Box 686 documentary review"
H, U = "high_confidence", "unresolved"
ID, OCC, VER = "needs_identity_review", "occupation_only_found", "verified_employer_found"
EARLIER = "documented_prewar_employer_found"
ELWOOD_ID = "451428e2-970f-5f01-8d8d-2ef2fc1b4519"
SCHOEMER = ("The printed name on the Fordham Law Review masthead, the Hamilton class account and the "
            "OSS appointment record connect the lawyer to this filing. The 1939 firm relationship is documented, "
            "but no source dates a wartime leave, payroll change or direct transfer.")
SCHOLTZ = ("The 1935 and 1936 trade directories list H. F. Scholtz as the manager of International Engineering in Bangkok. "
           "A memoir by a contemporary identifies Herman F. Scholtz, his earlier railway contract work, the company he founded, "
           "and internment and repatriation before OSS. Neither account dates the exact appointment or the end of ownership.")
RICHARD = ("The unique full Army field matches the initialized name and July 1942 intake. The obituary identifies World War II "
           "Quartermaster Corps service and separate OSS duty, not the dates of a transfer or the order of assignments within the corps. "
           "His Sears career and business degree are postwar.")
SUPERSEDED = "last-civilian-john-schoemer-townley-b848"

# Name, rank, prior status/count, identity, disposition, citations, variants, assessment, next step.
ROWS = {
    (412,17):("Elwood L Schexnayder","SGT",ARCHIVE,6,H,ARCHIVE,("other-index","elwood"),None,
        "Both original filings remain linked. The retrospective obituary describes OSS work and explicitly places Shell Oil after wartime service.",
        "Compare both signed jackets for earlier civilian work. Keep Shell Oil out of the pre-OSS employer list."),
    (413,46):("Joseph W Schneider","PFC",ARCHIVE,1,H,OCC,(),["Joseph W. Schneider Jr."],
        "The nonshared full field selects an initialized Army name with Jr., a March 1941 entry and the construction/maintenance painters category. The five literal unsuffixed leads do not supply this chronology.",
        "Find signed suffix and prewar painting employer; do not infer the shop or first unit."),
    (414,1):("Louis Schneider","",ARCHIVE,2,U,ID,(),None,
        "Nine literal Army candidates and no full field leave the unnumbered name unresolved.",
        "Find the signed full name, historical locality and an independently dated posting."),
    (414,2):("William E Schneider","",ARCHIVE,2,U,ID,(),None,
        "Twenty-one literal Army candidates lack a link to this filing. The initialized name does not establish any intake date or employer.",
        "Verify the signed wartime appointment and a second independent identifier before attribution."),
    (414,3):("Horace J Schnelzer","T 4",ARCHIVE,2,H,TEMPORAL,(),None,
        "The exact Army field selects April 1943 entry and a civilian group combining chauffeurs and several kinds of drivers. Neither names a carrier or unit.",
        "Find the named civilian operation and dated first military duty."),
    (414,4):("Herbert W Schnetzky","MAJ",ARCHIVE,2,U,ID,(),None,
        "A shorter field miss, one literal Army lead and a same-name Artillery candidate-school roster do not establish the major's identity.",
        "Compare the signed commission with the school record and locate an independent matching date or number."),
    (414,5):("Solomon Schneyer","T 4",ARCHIVE,2,H,TEMPORAL,("temple",),None,
        "The nonshared Army field selects the November 1942 intake with a file clerks category, not the other literal card. "
        "The earlier 1941 Temple yearbook remains a qualified student observation and does not establish a degree, practice or employer.",
        "Verify the earlier student link against a signed history and find the file-clerk employer; do not assume a chiropody practice."),
    (414,6):("Walter O Schnyder","PVT",ARCHIVE,2,H,OCC,(),None,
        "The entire field and initialized name match April 1941 intake and a group combining hotel and restaurant managers. It does not identify either exact job or business.",
        "Locate a dated hotel or restaurant directory with an independent identity bridge and find the first duty orders."),
    (414,7):("Thomas D Schocken","5P 3C",ARCHIVE,2,H,TEMPORAL,("schocken1","schocken2","bilbao","joch"),None,
        "The earlier planning and architectural collaborations are documented separately from OSS office records. The padded Army lead misses and does not reinterpret the printed 5P 3C grade.",
        "Find the original naval appointment and dates of the earlier studio or planning contracts; do not assume payroll from collaboration."),
    (414,8):("Eddie W Schodt","",ARCHIVE,2,H,TEMPORAL,("colorado","schodt"),["Eddie William Schodt"],
        "The university history dates the master's degree in 1940 and describes OSS work in 1942 before subsequent Army duty. "
        "No job in the 1940–42 gap follows from student status, farm upbringing or later federal service.",
        "Find a named work record covering 1940–42 and verify the first federal appointment."),
    (414,9):("Eugene Schoemann","PVT",ARCHIVE,2,U,ARCHIVE,(),None,
        "The exact field and literal Army check miss. No verified posting links other Schoemann work records to this private.",
        "Find the signed service field and independent evidence for an earlier workplace."),
    (414,10):("John R Schoemer","",VER,2,H,EARLIER,("hamilton","fordham","schoemer-oss"),["John R. Schoemer Jr."],SCHOEMER,
        "Find the unnamed law library and check firm leave, payroll, and the dated OSS transition. Do not attach the older hardware consultant's prior career."),
    (414,11):("Herbert V Schoen","1ST LT",ARCHIVE,2,U,ID,(),None,
        "The reduced field comparison misses and one literal Army card cannot establish the commissioned officer's identity.",
        "Verify signed commission, branch and personally matched posting before using namesakes."),
    (414,12):("Robert J Schoen","",ARCHIVE,2,H,OCC,(),None,
        "The initialized name and nonshared field date February 1942 Army intake and a category combining barbers, beauticians and manicurists.",
        "Identify the actual trade and named workplace. The intake code does not distinguish either."),
    (414,13):("John F Schoenack","2ND LT",ARCHIVE,2,U,ID,(),None,
        "A short-field miss leaves one literal lead and a Coast Artillery transcription unbridged to the indexed second lieutenant.",
        "Verify full signed name, commission and branch before attributing either source."),
    (414,14):("Jerry Schoenbaum","PVT",ARCHIVE,2,H,TEMPORAL,(),None,
        "The exact field and literal name identify September 1942 Enlisted Reserve Corps intake and a shipping and receiving clerks category.",
        "Find the carrier or business and activation date. A reserve entry is not a posting."),
    (414,15):("Richard T Schoenberger","T 5",ARCHIVE,2,H,TEMPORAL,("richard",),None,RICHARD,
        "Request Quartermaster and OSS orders, and identify the earlier office from a named document. Sears remains postwar."),
    (414,16):("Marion R Schoenfeld","CAF-4",ARCHIVE,2,U,ARCHIVE,(),None,
        "The unnumbered CAF-4 identity lacks an independently matched department or signed appointment.",
        "Find the signed civilian appointment and earlier work; no alternate spelling is established."),
    (414,17):("Milton C Schoenheim","T 5",ARCHIVE,2,H,TEMPORAL,(),None,
        "The exact match dates July 1943 intake and the residual mechanics and repairmen group. It does not name a company or skilled specialty.",
        "Locate named earlier shop and first service assignment."),
    (414,18):("Elmer H Schoening","",ARCHIVE,2,U,ARCHIVE,(),None,
        "The unnumbered name and no matching bounded Army card do not establish which namesake is indexed.",
        "Find signed appointment, historical locality and corroborating employment chronology."),
    (414,19):("William A Schoepper","S/SGT",ARCHIVE,2,H,ARCHIVE,("timeline",),None,
        "The exact card is dated October 25, 1945, after OSS dissolved. Its occupational field and entry date are not evidence of his earlier history.",
        "Find the first wartime enlistment and earlier civilian work; the later card is identity context only."),
    (414,20):("Ralph A Schoff","",ARCHIVE,2,U,ARCHIVE,(),None,
        "The unnumbered common name produced no bounded literal Army match and no corroborated wartime identity.",
        "Find signed full name, jurisdiction and dated work. Do not choose a plausible namesake."),
    (414,21):("Donald R Schofield","PVT",ARCHIVE,4,H,TEMPORAL,(),None,
        "Exact name and full field choose the March 1944 Army card, not the other literal card or an unlinked Navy namesake. No usable civilian category is recovered.",
        "Locate the earlier employer and first wartime duty without combining the Navy candidate."),
    (414,22):("George Schofield","CPL",ARCHIVE,2,H,OCC,(),None,
        "The nonshared full field selects one of three literal leads: February 1942 Army entry and an accountants and auditors category.",
        "Find the named accountancy practice or civilian employer and the first dated military posting."),
    (414,23):("LA Vonne L Schofield","CAF-5",ARCHIVE,2,U,ARCHIVE,(),None,
        "There is no bridge to a named federal office; the unusual printed spacing and capitalization stay recoverable.",
        "Find a signed name and civilian office without turning search spellings into corrections."),
    (414,24):("Norman B Schofield","PFC",ARCHIVE,1,H,TEMPORAL,(),None,
        "The exact initialized Army card supplies May 1943 entry and a general farm-hands category without a named farm.",
        "Verify the employer and dated OSS duty. Do not infer an owner or self-employment."),
    (414,25):("Thurman R Scholl","T 4",ARCHIVE,1,U,ARCHIVE,(),None,
        "The exact Army field and literal check miss; earlier work and unit remain unresolved.",
        "Inspect the signed service and employment statements before assigning namesakes."),
    (414,26):("Dewayne F Scholtz","PFC",ARCHIVE,1,H,OCC,(),None,
        "The nonshared field and name date May 1942 Army entry and a combined musicians and teachers of music category. This is not an orchestra or classroom appointment.",
        "Find the exact civilian music role and employer; do not link the neighboring Herman Scholtz."),
    (414,27):("Herman F Scholtz","MAJ",VER,1,H,VER,("thai","iec","dir1935","dir1936"),None,SCHOLTZ,
        "Find the original railway contract, corporate formation and repatriation dates, and signed OSS order. Do not use a modern successor as the historical employer."),
}

CARDS = {
    (413,46):("name_agrees","060341","727",ENTRY),
    (414,3):("name_agrees","060443","736",ENTRY),(414,5):("name_agrees","161142","117",ENTRY),
    (414,6):("name_agrees","040441","071",ENTRY),(414,12):("name_agrees","040242","232",ENTRY),
    (414,14):("name_agrees","110942","134",RES),(414,15):("name_agrees","130742","105",ENTRY),
    (414,17):("name_agrees","160743","783",ENTRY),(414,19):("name_agrees","251045","365",ENTRY),
    (414,21):("name_agrees","310344","992",ENTRY),(414,22):("name_agrees","200242","001",ENTRY),
    (414,24):("name_agrees","050543","316",ENTRY),(414,26):("name_agrees","040542","024",ENTRY),
}
FULL_MISSES={(412,17),(414,9),(414,25)}
SHORT_MISSES={(414,4),(414,7),(414,11),(414,13)}
LITERAL={(413,46):5,**{(414,r):n for r,n in {1:9,2:21,3:1,4:1,5:2,6:1,11:1,12:1,13:1,14:1,15:1,
                                                   17:1,19:1,21:2,22:3,24:1,26:1}.items()}}
CODES = {
    (413,46):(174,"Painters, construction and maintenance"),
    (414,3):(174,"Chauffeurs and drivers: bus, taxi, truck, and tractor"),
    (414,5):(171,"File clerks"),(414,6):(171,"Hotel and restaurant managers"),
    (414,12):(172,"Barbers, beauticians, and manicurists"),(414,14):(171,"Shipping and receiving clerks"),
    (414,15):(171,"Clerks, general office"),(414,17):(175,"Mechanics and repairmen, not elsewhere classified"),
    (414,22):(170,"Accountants and auditors"),(414,24):(172,"Farm hands, general farms"),
    (414,26):(171,"Musicians and teachers of music"),
}


def verify(db,archive):
    found=db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),
      coalesce(notes_raw,''),archive_location FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert found==[(*pos,*entry[:2],"","230/86/40/02") for pos,entry in ROWS.items()]
    aliases=db.execute("""SELECT r.source_row_number,r.box_number,r.display_name,l.person_id FROM source_records r
      JOIN person_source_links l USING(source_record_id) WHERE r.source_page=412 AND r.source_row_number IN (16,17) ORDER BY 1""").fetchall()
    assert aliases==[(16,682,"Elwood L Schexmayder",ELWOOD_ID),(17,686,"Elwood L Schexnayder",ELWOOD_ID)]
    ids,review=plan(db,412,414,True)
    selected={k:(v["page"],v["row"]) for k,v in review.items() if (v["page"],v["row"]) in ROWS}
    assert set(selected.values())==set(CARDS)|FULL_MISSES|SHORT_MISSES
    assert all(not review[k]["shared_identifier"] and review[k]["comparison_basis"]==
               ("seven_digit_zero_padded_lead" if pos in SHORT_MISSES else "exact_eight_digit")
               for k,pos in selected.items())
    checked={}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        if pos:=selected.get((card.source_record_id,card.person_id)):
            assert pos not in checked
            checked[pos]=(card.alignment,card.entry_date_code,card.occupation_code,card.card_layout)
            if pos==(413,46):
                assert tuple(_tokens(card.army_name))==("SCHNEIDER","JOSEPH","W","JR")
    assert checked==CARDS
    raw=db.execute("""SELECT source_page,source_row_number,last_name,first_name,middle_name_or_initial,suffix,
      coalesce(serial_number_normalized,'') FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    probes={}
    for offset in range(0,len(raw),14):
        probes.update(scan_name_leads_bounded(archive,{f"{p}:{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
             for p,r,s,f,m,x,v in raw[offset:offset+14]}))
    assert not any(v.saturated for v in probes.values())
    assert {tuple(map(int,k.split(":"))):len(v.leads) for k,v in probes.items() if v.leads}==LITERAL
    assert all(a.digit_differences!=0 for a in probes["413:46"].leads)
    for (page,row),(_,date,_,_) in CARDS.items():
        if page==414:
            hit,=(a for a in probes[f"{page}:{row}"].leads if a.digit_differences==0)
            assert hit.entry_code==date


def bibliography(p,page,b844,b848,b849):
    idx,army,tech,code=official()
    docs=[dict(index_doc(idx,p,page,min(r for pg,r in ROWS if pg==page),BOX),
               locator=f"Printed p. {page}, {'row 17' if page==412 else 'row 46' if page==413 else 'rows 1–27'}; Box 686 at 230/86/40/02"),
          dict(army,key=p+"army",locator="Box 686 exact protected-field and bounded literal-name comparisons"),
          dict(tech,key=p+"tech",locator="Enlistment and reserve-card layout, date and civilian occupational code")]
    def old(new,key,bundle):
        prior,=(s for s in bundle["sources"] if s["key"]==key)
        docs.append(dict(prior,key=p+new))
    if page==412:
        docs.append(dict(index_doc(idx,p,412,16,682),key=p+"other-index",locator="Printed p. 412, row 16; separate Box 682 filing of the same person"))
        old("elwood","advocate-schexnayder-b844",b844)
    if page==414:
        for new,key in (
             ("temple","tempodian-schneyer-b848"),("schocken1","cia-schocken-field-reports-b848"),
             ("schocken2","cia-schocken-labor-b848"),("bilbao","bilbao-segurola-b848"),("joch","joch-schocken-b848"),
             ("colorado","colorado-schodt-b848"),("schodt","legacy-schodt-b848"),
             ("schoemer-oss","cia-schoemer-personnel-b848"),("hamilton","hamilton-schoemer-b848"),
             ("richard","legacy-schoenberger-b848")):
            old(new,key,b848)
        old("thai","pridi-scholtz-b849",b849)
        old("iec","iec-history-b849",b849)
        docs.extend([
            source(p+"fordham","https://fordhamlawreview.org/wp-content/uploads/2011/07/Volume_07.pdf#page=2",
                   "Fordham Law Review, volume 7 editorial mastheads","Student editors","Fordham Law Review","1938",
                   "May and November issues, PDF images 2–3; associate decisions editor",B),
            source(p+"dir1935","https://www.histsyn.com/1980/01/directoryandchronicle1935part059.html",
                   "Directory and Chronicle, 1935",None,"Hongkong Daily Press directory; Hong Kong In Texts transcription","1935",
                   "Part 059, alphabetical listing H. F. Scholtz; manager, International Engineering Co., Bangkok",C),
            source(p+"dir1936","https://www.histsyn.com/1980/01/directoryandchronicle1936part058.html",
                   "Directory and Chronicle, 1936",None,"Hongkong Daily Press directory; Hong Kong In Texts transcription","1936",
                   "Part 058, alphabetical listing H. F. Scholtz; manager, International Engineering Co., Inc., Bangkok",C),
            source(p+"timeline","https://www.archives.gov/research/military/ww2/oss/timeline","Office of Strategic Services: Timeline",
                   "National Archives","National Archives and Records Administration",None,"Dissolution effective October 1, 1945",A),
        ])
    for pg in sorted({n for pos,(n,_) in CODES.items() if pos[0]==page}):
        labels=", ".join(t for pos,(n,t) in CODES.items() if pos[0]==page and n==pg)
        docs.append(dict(code,key=p+f"code{pg}",stable_url=code["stable_url"]+f"#page={pg}",locator=f"PDF image {pg}: {labels}"))
    return docs


def columns(p,page,db):
    orgs=[existing_org(db,p+"army",ARMY_ID)]
    if page==414:
        for key,value in (
            (p+"fordham","ede404e6-ee75-5850-b5c9-d958c1dc39d4"),
            ("townley-updike-b848","407a8e51-9660-518e-b518-2a6a6c110538"),
            ("quartermaster-corps-b848","66963819-ea87-5a6c-9410-638d7d46882c"),
            ("international-engineering-b849","6b4938a1-f4d1-5dbd-a4dc-81cac25707eb"),
        ):
            orgs.append(existing_org(db,key,value))
        orgs.append(dict(key=p+"lehighton",canonical_name="Lehighton High School",historical_name="Lehighton High School",
             organization_type="secondary school",sector="academia_and_research",city="Lehighton",state_or_region="Pennsylvania",
             country="United States",normalization_notes="The obituary uses the abbreviated school name Lehighton H.S."))
    return orgs


def roles(page,row):
    pos=page,row
    if pos==(414,10):
        return [
            result(None,None,"Law librarian","employment","high",B,"After Hamilton graduation in 1935; while at law school",EARLY,
                "The Hamilton class account identifies daytime law-library work while Schoemer attended law school at night.",
                "It does not identify the library, the employer, or the exact dates. His enrollment does not make Fordham the employer.",
                ("hamilton",),("fordham",),field="unnamed"),
            result("fordham","Fordham Law School","Law student; associate decisions editor of Fordham Law Review","student","high",B,
                "Student editorial mastheads dated May and November 1938",EARLY,
                "The original Fordham Law Review mastheads name Schoemer as associate decisions editor in 1938.",
                "The mastheads distinguish this student role from the editor-in-chief and from separate daytime paid work.",
                ("fordham","hamilton"),start="1938",location=("New York","New York","United States")),
        ]
    if pos==(414,27):
        return [
            result(None,None,"Railway construction contractor","professional_affiliation","high",B,
                "Arrived for the Aranyaprathet railway work in 1923; contract dates not supplied",EARLY,
                "Phra Phisan Sukhumvit recalls Scholtz coming to Thailand in 1923 for the Aranyaprathet railway project.",
                "The railway project is not named as an employer. The memoir's narrative order does not fix a legal company formation date.",
                ("thai",),("dir1935","dir1936"),start="1923",location=(None,None,"Thailand")),
            result(None,None,"Civilian internee, later repatriated","unknown","high",B,
                "After the Japanese entry into Thailand in December 1941; release and return dates not established",EARLY,
                "The memoir records Scholtz's civilian internment, return to the United States, and subsequent OSS service.",
                "Internment and repatriation were intervening circumstances, not a named employer or a dated immediate assignment.",
                ("thai",),start="1941-12",location=("Bangkok",None,"Thailand")),
        ]
    if pos not in CARDS or pos==(414,19):
        return []
    _, date_code, _, layout=CARDS[pos]
    day=historical_entry_date(date_code)
    basis=EARLY if pos in {(413,46),(414,6),(414,12),(414,22),(414,26)} else OPEN
    reserve=layout==RES
    records=[result("army","U.S. Army Enlisted Reserve Corps" if reserve else "U.S. Army",
        "Enlisted Reserve Corps intake" if reserve else "Army intake; first posting not established",
        "military_assignment","high",A,"Intake date; first duty and OSS transfer not dated",basis,
        f"The reviewed Army card dates {'Enlisted Reserve Corps' if reserve else 'Army'} intake to {day}.",
        "A reserve entry does not date activation." if reserve else "Army intake does not date the first posting or transfer.",
        ("army","tech"),start=day)]
    if pos in CODES:
        pg,label=CODES[pos]
        records.append(result(None,None,label,"unknown","medium",A,"Civilian category on the intake card",basis,
          f"The Army record gives the civilian category {label}.",
          "The group does not identify an employer, exact job or final civilian position.",("army",f"code{pg}")))
    if pos==(414,15):
        records.append(result("lehighton","Lehighton H.S.","High-school student; graduated in 1938","student","medium",C,
          "Retrospective graduation year; no named earlier work",EARLY,
          "Schoenberger's obituary reports his 1938 Lehighton High School graduation.",
          "No civilian job is established by school attendance. His business school and Sears employment were later and are not counted.",
          ("richard",),end="1938",location=("Lehighton","Pennsylvania","United States")))
    return records


def refine(part,p,b848,b849):
    cases=(
        (b848,"john-schoemer-townley-b848","immediate-john-schoemer-townley-b848",
         dict(immediate_pre_oss=False,last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,
              date_precision="Firm association began in 1939; wartime leave and continuity of duties unknown"),
         "other_pre_oss_affiliation","John R. Schoemer Jr. began his association with Townley & Updike in 1939.",
         "The Hamilton class account dates the long-running law-firm association from 1939.",
         SCHOEMER,"The September 1944 OSS appointment is dated independently. Neither source establishes uninterrupted duties or an immediate transfer.",
         ("hamilton",),("fordham","schoemer-oss")),
        (b848,"richard-schoenberger-quartermaster-b848","pathway-richard-schoenberger-quartermaster-b848",
         dict(role_title="Quartermaster Corps serviceman",immediate_pre_oss=False,pre_oss_temporal_basis=OPEN,
              date_precision="World War II; service and OSS orders not individually dated"),
         "other_pre_oss_affiliation","Richard T. Schoenberger served with the Army Quartermaster Corps during World War II.",
         "His obituary separately reports Quartermaster Corps service and OSS duty in California.",
         RICHARD,"The July 1942 Army card does not name a first unit. The obituary does not date the immediate military predecessor.",
         ("richard",),("army",)),
        (b849,"herman-scholtz-iec-b849","last-civilian-herman-scholtz-b849",
         dict(role_title="Founder and manager",occupation="railway engineer and company manager",end_date=None,
              date_precision="Listed as manager in 1935 and 1936; business interrupted by wartime internment; ownership dates unknown"),
         "last_civilian_pre_service","Herman F. Scholtz founded and managed International Engineering Company, his last documented civilian business before internment and OSS service.",
         "The memoir identifies the founder and wartime interval; contemporary directories list H. F. Scholtz as manager in Bangkok in 1935 and 1936.",
         SCHOLTZ,"Internment and repatriation intervened. The memoir and company history are not used to give a single legal founding or ownership-end date.",
         ("thai","dir1935","dir1936"),("iec",)),
    )
    for old,a_key,c_key,changes,kind,statement,paraphrase,identity,timing,support,context in cases:
        affiliation,=(d for d in old["affiliations"] if d["key"]==a_key)
        claim,=(d for d in old["claims"] if d["key"]==c_key)
        part["affiliations"].append(dict(affiliation,**changes,research_notes=timing))
        part["claims"].append(dict(claim,claim_type=kind,claim_text=statement,evidence_paraphrase=paraphrase,
            identity_match_assessment=identity,match_notes=identity,temporal_assessment=timing,
            sources=[dict(source_key=p+k) for k in support]+[dict(source_key=p+k,support_type="context_only") for k in context]))


def build(db,archive,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    files=("page412-scheiber-schiffauer-review_batch-844","page414-schneider-schofield-review_batch-848",
           "page414-schofield-schreckengost-review_batch-849")
    b844,b848,b849=[json.loads((ROOT/f"research/evidence-{s}_2026-10-16.json").read_text(encoding="utf-8")) for s in files]
    out=dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[],organizations=[],affiliations=[],claims=[],person_updates=[],research_attempts=[])
    for page in (412,413,414):
        p=P+f"p{page}-"
        cases={r:(n,BOX,prior,count,ident,status,variants,match,f"Box {BOX}: {step}",("army",*refs),roles(pg,r))
               for (pg,r),(n,_,prior,count,ident,status,refs,variants,match,step) in ROWS.items() if pg==page}
        docs=bibliography(p,page,b844,b848,b849)
        part=assemble(db,started,completed,docs,columns(p,page,db),cases,
                      prefix=p,reviewer=REVIEWER,page=page,access_date=DATE)
        previously_reviewed=("elwood","temple","schocken1","schocken2","bilbao","joch","schoemer-oss","iec")
        prior_dates={x["key"]:x["access_date"] for x in docs if x["key"] in {p+k for k in previously_reviewed}}
        for d in part["sources"]:
            if d["key"] in prior_dates:
                d["access_date"]=prior_dates[d["key"]]
        if page==414:
            refine(part,p,b848,b849)
        for r,u,a in zip(cases,part["person_updates"],part["research_attempts"],strict=True):
            n,_,_,_,ident,_,_,_,match,_=ROWS[(page,r)]
            a.update(query_variant_type="box686_documentary_review",
                     query_text=f"{n}: printed filing, eligible Army comparison and literal name review; dated earlier work or duty.",
                     rejection_reasons=match,
                     candidate_sources_rejected=int(ident==U or (page,r) in {(412,17),(413,46),(414,10),(414,15),(414,19),(414,21)}))
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"]=priority
        for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
            out[k].extend(part[k])
    return out


def review_rows():
    return [("claim",_stable_id("claim",SUPERSEDED),"rejected",
             "The firm is a documented earlier employer, but the continuing association does not establish the final civilian work or a direct transfer.",
             REVIEWER,"batch-1422-v1")]


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument(f"--{key}",type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as handle:
        writer=csv.writer(handle,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(review_rows())
