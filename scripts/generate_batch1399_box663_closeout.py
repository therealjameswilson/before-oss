"""Review both printed portions of Box 663 against documentary and Army evidence."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle, _stable_id
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import A, B, EARLY, ENTRY, OPEN, RES

DATE, BOX, P = "2026-12-05", 663, "b1399-box663-"
OUT = ROOT / f"research/evidence-box663-closeout_batch-1399_{DATE}.json"
REVIEWER = "Before OSS: Box 663 documentary review"
U,H,F,PR,ID,X,DOCUMENTED,FOUND = (
    "unresolved","high_confidence","confirmed","probable","needs_identity_review",
    "conflicting_sources","documented_prewar_employer_found","verified_employer_found",
)
SIDNEY, EGAN, JAMES, WALTER, PAUL, SAYMOUR = ((401,r) for r in (36,37,40,42,43,46))
MAURICE, LARS, MARCELLO, DOROTHY, LELAND, THEODORE, ROUSSES, GEORGE, KOSTAS, PETER, JOHN, ROBERT = (
    (402,r) for r in (1,2,3,4,5,9,10,11,12,14,15,16)
)
CARDS = {
    WALTER:("060443","039",ENTRY,"09","N1",171,"Professional occupations, not elsewhere classified"),
    PAUL:("220643","137",ENTRY,"24","23",171,"Stenographer or typist category"),
    LARS:("070942","948",ENTRY,"15","M4",178,"Sailors and deckhands, except U.S. Navy"),
    MARCELLO:("140942","992",RES,"21","23",304,"Student category; school unknown"),
}
MISMATCHES = {
    SIDNEY:("280643","992",ENTRY,"25","23"),
    EGAN:("291242","819",ENTRY,"15","N2"),
    SAYMOUR:("180641","137",ENTRY,"17","22"),
    ROUSSES:("010644","068",ENTRY,"19","34"),
    GEORGE:("300343","480",ENTRY,"22","N9"),
    KOSTAS:("300343","480",ENTRY,"24","N9"),
    PETER:("080243","118",ENTRY,"16","62"),
}
MISSES = {MAURICE,JOHN}
GROUP_PEERS = {SAYMOUR:(384,43,"Seymour A Rattenberg"),MAURICE:(389,10,"Maurice H Rettersmann")}
ROUNDS_MATCH = ("Official Army history and the Foreign Service Journal name Leland L. Rounds at Oran "
                "and in the 1942 Allied liaison sequence. A University of Edinburgh dissertation "
                "explicitly identifies the same officer as an earlier French-service volunteer flyer; "
                "a contemporary newspaper and the Air Force Academy finding aid corroborate that link.")
THEODORE_MATCH = ("Naval lieutenant grade, name and original OSS context agree with the National Gallery, "
                  "Metropolitan Museum archives and National Archives accounts of Theodore D. Rousseau Jr. "
                  "The documented Harvard, Sorbonne and Eton attendance is distinct from his gallery employment.")
ROBERT_MATCH = ("The full initialized name and wartime captain rank agree with the VA memorial "
                "and the published family account. The 82nd’s official chronology, however, rules out "
                "the obituary’s particular January 1941 airborne assignment date.")
ROWS = {
    SIDNEY:("Sidney Roth","T-4",U,ARCHIVE,3,"conflicting",X,
            "The exact unshared field leads to a different Army name. Eight literal no-initial Army name entries remain nonmatching and the closest card differs by one digit.",
            "Request the signed identity and original Army field; no occupation from any candidate is attributed.",("army",)),
    EGAN:("Egan G Rothelini","T SGT",U,ARCHIVE,3,"conflicting",X,
          "The unshared field leads to a different Army name, and the literal initialized name is not present in the bounded name comparison.",
          "Check original signature and variant spelling before attributing an Army entry or civilian role.",("army",)),
    (401,38):("George B Rothenbuesch","CAF-2",U,ARCHIVE,3,U,ARCHIVE,
              "The literal initialized name had no Army hit, and no inspected civilian record connects the CAF-2 filing to earlier work.",
              "Find the signed appointment and civilian employment statement.",("army",)),
    (401,39):("Michael R Rotherus","T-3",U,ARCHIVE,3,U,ARCHIVE,
              "No literal initialized-name Army result or independent wartime workplace was identified. The grade does not establish an earlier specialty.",
              "Check the signed name and service or appointment papers.",("army",)),
    JAMES:("James N Rothschild","1ST LT",U,ARCHIVE,3,U,ID,
           "One initialized-name enlisted card has no field in the index to compare. No commissioning document ties the card to the indexed lieutenant.",
           "Find the signed commission and at least one other corroborating identifier before assigning the civilian category.",("army",)),
    (401,41):("Margaret S Rothschild","CAF-4",U,ARCHIVE,3,U,ARCHIVE,
              "No literal Army name or independently linked prior employment was found for this civilian filing.",
              "Check the original CAF appointment, signed surname variants and earlier workplace.",("army",)),
    WALTER:("Walter Rothschild","T-3",F,ARCHIVE,3,F,TEMPORAL,
            "One initialized-name candidate agrees on the exact nonshared field and April 1943 date. The Army category is residual professional work. The Baden-Baden biography belongs to an older namesake and supplies no occupation for this filer.",
            "Locate a dated professional or employment record and dated service transition.",("army","code171","baden")),
    PAUL:("Paul Rothstein","PVT",F,ARCHIVE,3,F,TEMPORAL,
          "The exact nonshared field distinguishes the June 1943 Army card from another Paul Rothstein. Its civilian category combines stenographers and typists.",
          "Find the employer and earlier appointment; do not assign a named company or exact role from the code.",("army","code171")),
    (401,44):("Betty Rothweth","",U,ARCHIVE,3,U,ARCHIVE,
              "The literal name did not match the Army corpus. No dated appointment linked a plausible alternative spelling to the filing.",
              "Verify the signed surname and earlier civilian work statement.",("army",)),
    (401,45):("Margaret E Rott","CAF-2",U,ARCHIVE,3,U,ARCHIVE,
              "The literal name and checked wartime leads did not identify an earlier employer for this CAF-2 filing.",
              "Request the dated CAF-2 appointment and signed civilian career history.",("army",)),
    SAYMOUR:("Saymour A Rottenberg","T SGT","conflicting",X,3,"conflicting",X,
             "The Army card prints Seymour A. Rottenberg, while the full printed field is shared by the Saymour A. Rottenberg and Seymour A. Rattenberg index filings. The overlapping spelling evidence does not establish that the filings are duplicates.",
             "Compare both signed jackets and the original Army record before resolving the pair or assigning an Army role.",("army","peer634")),
    MAURICE:("Maurice H Rottersmann","PFC","conflicting",X,3,"conflicting",X,
             "The field is shared by the Rottersmann and Rettersmann index filings, and the exact Army field and both initialized-name variants miss.",
             "Inspect both personnel jackets together; the shared number cannot select a spelling or a pre-OSS affiliation.",("army","peer640")),
    LARS:("Lars N Rottinger","T-5",F,DOCUMENTED,3,F,DOCUMENTED,
          "The exact name and field match a September 1942 Army card with a sailor/deckhand category. The earlier Company B association remains separate from Army entry.",
          "Find dated crew or company records and the order documenting selection from Company B to OSS.",("army","code178","denver")),
    MARCELLO:("Marcello G Rotundo","PFC",F,ARCHIVE,3,F,TEMPORAL,
              "The exact name and field match a September 1942 Enlisted Reserve Corps record and a broad student code.",
              "Find a school record, the activation date and the transfer order; reserve entry is not active duty.",("army","code304")),
    DOROTHY:("Dorothy Rouden","",PR,ARCHIVE,3,PR,ARCHIVE,
             "An OSS liquidation memorandum supports a probable same-name administrative lead but does not date a pre-OSS employer or identify the appointment date.",
             "Find the signed appointment before using any liquidation-era role as a prior affiliation.",("rouden","army")),
    LELAND:("Leland L Rounds","",H,DOCUMENTED,3,H,TEMPORAL,ROUNDS_MATCH,
            "Locate the earliest consular orders and the actual sequence of his London liaison duties and formal OSS affiliation.",("fs79","fs46","roundthesis","lafayette","oregon")),
    (402,6):("Scott S Rouse","T-5",U,ARCHIVE,3,U,ARCHIVE,
             "No literal initialized-name Army card or dated earlier work was identified. Modern namesakes do not corroborate this person.",
             "Use a signed service document and dated civilian history rather than the unnumbered filing alone.",("army",)),
    (402,7):("Howard P Roush","PVT",U,ARCHIVE,3,U,ARCHIVE,
             "No literal-name Army card or inspected employment evidence links an earlier role to the unnumbered filing.",
             "Find the original service identity and historical appointment before using namesakes.",("army",)),
    (402,8):("Raymond Rousseau","CAF-9",U,ARCHIVE,3,U,ARCHIVE,
             "The literal Army name comparison and civilian leads do not identify earlier employment for the CAF-9 filer. He is not linked to the separately filed naval lieutenant.",
             "Use the signed appointment and civilian history; keep Theodore and Raymond distinct.",("army",)),
    THEODORE:("Theodore Rousseau","LT NR",H,DOCUMENTED,3,H,FOUND,THEODORE_MATCH,
              "Find Navy posting orders for Lisbon and Madrid and the date of the transfer from naval duties to the OSS unit.",("met","nga","nara-aliu","mmwf")),
    ROUSSES:("Theodore J Rousses","PFC",U,ARCHIVE,3,"conflicting",X,
             "The exact unshared field returns a different Army name and no literal initialized-name card was found.",
             "Check original field and signature independently of the unrelated naval officer Rousseau.",("army",)),
    GEORGE:("George Routis","CPL",U,ARCHIVE,3,"conflicting",X,
            "An exact unshared field retrieves a differently named Army card. A literal and a wider given-name search return no Army entry supporting the indexed name.",
            "Check signed records and documented Greek or alternate spellings before attributing service.",("army",)),
    KOSTAS:("Kostas Routis","CPL",U,ARCHIVE,3,"conflicting",X,
            "An exact unshared field retrieves a differently named Army card. There is no literal Army name result or signed wartime employer evidence.",
            "Confirm the signed name, original field, and any documented alternative spelling; do not infer identity from George Routis.",("army",)),
    (402,13):("William B Routt","",U,ARCHIVE,3,U,ARCHIVE,
              "The literal initialized name does not appear in the Army comparison. No reliable appointment or preceding workplace was located.",
              "Use the personnel file to establish branch, signed full name and prior work.",("army",)),
    PETER:("Peter J Rovang","Cpl",U,ARCHIVE,3,"conflicting",X,
           "The exact nonshared field retrieves a differently named Army entry. No literal initialized-name Army candidate corroborates the filed name.",
           "Compare the original field to the signed file and first military assignment.",("army",)),
    JOHN:("John Rovello","T-3",PR,ARCHIVE,3,PR,ID,
          "The exact field and literal name miss. The wartime group compilation has John Rovello at differing ranks and does not bridge a particular roster row to the index field or establish earlier work.",
          "Inspect signed OSS roster and earlier records before upgrading or attributing prior Army or civilian work.",("army","rovello")),
    ROBERT:("Robert R Rovzar","CAPT",H,DOCUMENTED,3,H,TEMPORAL,ROBERT_MATCH,
            "Obtain original military orders and the Georgetown or American School student records; establish actual unit and transfer dates.",("rovzar","va-rovzar","army82","museum82")),
}


def verify(db,archive):
    printed = db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),
        coalesce(notes_raw,''),archive_location FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert printed==[(*k,*v[:2],"","230/86/39/06") for k,v in ROWS.items()]
    for (page,row),peer in GROUP_PEERS.items():
        actual = db.execute("""SELECT b.source_page,b.source_row_number,b.display_name
            FROM source_records a JOIN source_records b
            ON a.serial_number_normalized=b.serial_number_normalized AND a.source_record_id<>b.source_record_id
            WHERE a.source_page=? AND a.source_row_number=?""",(page,row)).fetchall()
        assert actual==[peer]
    index,review=plan(db,401,402,True)
    view={key:v for key,v in review.items() if (v["page"],v["row"]) in ROWS}
    assert {(v["page"],v["row"]) for v in view.values()}==set(CARDS)|set(MISMATCHES)|MISSES
    assert {(v["page"],v["row"]) for v in view.values() if v["shared_identifier"]}==set(GROUP_PEERS)
    assert all(v["comparison_basis"]=="exact_eight_digit" for v in view.values())
    found={}
    for c in _verified_scan(archive,index,ARMY_BULK_SHA256)[0]:
        if v:=view.get((c.source_record_id,c.person_id)):
            k=v["page"],v["row"]
            assert k not in found
            found[k]=(c.alignment,c.entry_date_code,c.occupation_code,c.card_layout,c.birth_year_code,c.nativity_code)
    assert found==({k:("name_agrees",*v[:5]) for k,v in CARDS.items()}
                  | {k:("name_conflict",*v) for k,v in MISMATCHES.items()})
    for page,expected in ((401,(8,0,0,0,1,0,6,2,0,0,0)),(402,(0,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0))):
        probes,protected_fields = {},{}
        for row,last,first,mi,suffix,field in db.execute("""SELECT source_row_number,last_name,first_name,
            middle_name_or_initial,suffix,serial_number_normalized FROM source_records
            WHERE box_number=? AND source_page=? ORDER BY 1""",(BOX,page)):
            probes[str(row)] = NameProbe(tuple(_tokens(" ".join(filter(None,(last,first,mi,suffix))))),field or "",True)
            protected_fields[row]=field or ""
        if page==401:
            probes["46-variant"]=NameProbe(("ROTTENBERG","SEYMOUR","A"),protected_fields[46])
        else:
            probes["1-variant"]=NameProbe(("RETTERSMANN","MAURICE","H"),protected_fields[1])
            probes["11-variant"]=NameProbe(("ROUTIS","GEORGE"),protected_fields[11],False)
        hits=scan_name_leads(archive,probes)
        assert tuple(len(hits[k]) for k in probes if k.isnumeric())==expected
        if page==401:
            assert min(x.digit_differences for x in hits["36"])==1
            r,=hits["46-variant"]
            assert (r.entry_code,r.name,r.digit_differences)==("180641","ROTTENBERG SEYMOUR A",0)
        else:
            assert hits["1-variant"]==hits["11-variant"]==[]


def documents():
    idx,army,tech,code=official()
    docs=[
        dict(index_doc(idx,P,401,36,BOX),key=P+"index401",locator="Printed p. 401, rows 36–46; Box 663"),
        dict(index_doc(idx,P,402,1,BOX),key=P+"index402",locator="Printed p. 402, rows 1–16; Box 663"),
        dict(index_doc(idx,P,384,43,634),key=P+"peer634"),
        dict(index_doc(idx,P,389,10,640),key=P+"peer640"),
        dict(army,key=P+"army",locator="Exact protected fields and bounded name checks; full identifiers withheld"),
        dict(tech,key=P+"tech",locator="Images 45–46; Army entry and Enlisted Reserve Corps field layouts"),
    ]
    docs += [dict(code,key=P+f"code{i}",stable_url=code["stable_url"]+f"#page={i}",
                  locator=f"Physical image {i}, civilian category fields") for i in (171,178,304)]
    for k,url,title,by,repo,date,locator,quality in (
        ("baden","https://gedenkbuch.baden-baden.de/person/rothschild-walter/","Rothschild, Walter",None,
         "City of Baden-Baden memorial book",None,"Birth cohort and biography exclude an older namesake; no indexed workplace is inferred",B),
        ("denver","https://history.denverlibrary.org/sites/history/files/10th_mountain_index.pdf#page=599","10th Mountain Division Resource Center Name Index",None,
         "Denver Public Library Western History",None,"Rottinger, Lars N., Company B, 99th Infantry Battalion; not a ship or civilian employer record",B),
        ("rouden","https://wartimearchive.com/document/oss-liquidation-files-oss-liquidation-branch-chiefs","OSS Liquidation Files: OSS Liquidation Branch Chiefs",
         "Office of Strategic Services","Wartime Archive",None,"Post-service administrative memorandum; not a pre-OSS history",A),
        ("fs79","https://afsa.org/sites/default/files/fsj-1979-06-june_0.pdf#page=28","The Foreign Service Journal, June 1979",None,
         "American Foreign Service Association","1979-06","PDF image 28; retrospective naming Oran and assigning Rounds to London in the 1942 sequence",C),
        ("fs46","https://afsa.org/sites/default/files/fsj-1946-04-april_0.pdf#page=29","The Foreign Service Journal, April 1946",None,
         "American Foreign Service Association","1946-04","PDF image 29; named Rounds among the State Department honorees for 1942 North Africa work",C),
        ("roundthesis","https://era.ed.ac.uk/server/api/core/bitstreams/7eef966a-a33d-4d7c-b11b-5b71243d079e/content#page=28",
         "The Secret War in the South","Thomas C. Wales","University of Edinburgh Research Archive","2005",
         "Printed pp. 27–28; links the earlier volunteer flyer and the later consular officer",C),
        ("lafayette","https://usafa.insigniails.com/Library/DigitalMedia/Finding%20Aid_MS%2019-Lafayette%20Flying%20Corps%20Association1b05e45fea8c4abcb487cd7d2f5482d4.pdf#page=10",
         "Lafayette Flying Corps Association Records, MS 19",None,"United States Air Force Academy Special Collections",None,
         "Folder 95, Leland L. Rounds; archival pointer, not a wartime assignment order",B),
        ("oregon","https://oregonnews.uoregon.edu/lccn/sn83045782/1917-12-23/ed-1/seq-9/ocr/","The Sunday Oregonian, December 23, 1917",None,
         "University of Oregon, Historic Oregon Newspapers","1917-12-23","Section One, p. 9, roster list naming Leland L. Rounds",C),
        ("met","https://www.libmma.org/digital_files/archives/Theodore_Rousseau_records_b18461839.pdf#page=4","Theodore Rousseau Records, 1928–1974",
         None,"Metropolitan Museum of Art Archives",None,"PDF image 4, biographical note; education, research and 1940–1941 appointment",B),
        ("nga","https://www.nga.gov/about/monuments-officers","Monuments Officers and the National Gallery of Art",None,"National Gallery of Art",
         None,"Theodore Rousseau entry; Assistant Curator of Painting, 1940–1941",B),
        ("nara-aliu","https://www.archives.gov/research/holocaust/art/oss-art-looting-investigation-unit-reports.html",
         "OSS Art Looting Investigation Unit Reports","National Archives and Records Administration","National Archives and Records Administration",
         None,"ALIU formation and personnel; earlier gallery and naval attaché work in Spain and Portugal",A),
        ("mmwf","https://www.mmwf.org/monuments-men-and-women/theodore-rousseau","Lt. Cdr. Theodore D. Rousseau Jr.",None,
         "Monuments Men and Women Foundation",None,"Biography: student institutions, National Gallery and Lisbon/Madrid sequence",B),
        ("rovello","https://ossog.info/personnel.html","Office of Strategic Services Operational Groups Personnel",None,
         "OSS Operational Groups historical compilation",None,"Two John Rovello roster occurrences; ranks differ, pre-OSS work not documented",D_QUALITY),
        ("rovzar","https://www.legacy.com/us/obituaries/providence/name/robert-rovzar-obituary?id=16065331","Robert R. Rovzar obituary",None,
         "The Providence Journal / Legacy","2009","Biographical paragraphs on American School, Georgetown and wartime service; January 1941 unit date disputed",C),
        ("va-rovzar","https://www.vlm.cem.va.gov/ROBERTRROVZAR/E6D5","Robert R. Rovzar",None,"VA Veterans Legacy Memorial",
         None,"E6D5; full initialized name, Army service and captain grade",A),
        ("army82","https://www.army.mil/article/181163/podcast_series_explores_100_year_history_of_82nd_airborne_division",
         "Podcast series explores 100-year history of 82nd Airborne Division","U.S. Army","U.S. Army",None,
         "Early division chronology: reserve before March 1942, airborne redesignation in August 1942",A),
        ("museum82","https://www.82ndairbornedivisionmuseum.com/history-of-the-division/","A Proud Legacy",None,
         "82nd Airborne Division Museum",None,"Timeline: airborne designation August 15, 1942",B),
    ):
        docs.append(source(P+k,url,title,by,repo,date,locator,quality))
    return docs


D_QUALITY = "D_correlative_or_secondary"


def roles(k):
    if k==LELAND:
        return [
            result("frenchair","French aviation service","Volunteer flyer","military_assignment","high",C,
                   "First World War; exact service dates and squadron unknown",EARLY,
                   "The archival dissertation identifies the later consul as an earlier volunteer flyer in French service.",
                   "The association finding aid and contemporary press support the name. No exact squadron, commission date or prewar civilian employer is attested.",
                   ("roundthesis",),("lafayette","oregon","fs46")),
            result("afhq","Allied Force Headquarters","Consultant in London","government_assignment","medium",C,
                   "Documented in 1942 before November; exact dates and relation to OSS unknown",OPEN,
                   "A Foreign Service retrospective describes Rounds being ordered from Oran to London to consult for Allied Force Headquarters in 1942.",
                   "This is distinct from the consular posting; neither a new payroll employer nor OSS entry date is established.",
                   ("fs79",),("fs46",),location=("London",None,"United Kingdom")),
        ]
    if k==THEODORE:
        return [
            result("eton","Eton College","Pupil","student","high",B,"Before higher study; exact dates unknown",EARLY,
                   "Museum and foundation biographies identify Eton as an earlier school.",
                   "Pupil status is not a degree or an employer.",("met","mmwf"),location=("Eton",None,"United Kingdom")),
            result("sorbonne","Sorbonne","Student of art","student","high",B,"Before National Gallery employment; dates unknown",EARLY,
                   "Both biographies report earlier Sorbonne study.",
                   "The sources do not specify a particular faculty, degree or appointment.",("met","mmwf"),location=("Paris",None,"France")),
            result("harvard","Harvard University","Student of art","student","high",B,"Before National Gallery employment; dates unknown",EARLY,
                   "Both biographies report earlier Harvard study.",
                   "Harvard attendance is not evidence of Harvard employment or a particular degree.",("met","mmwf")),
            result(None,None,"Research on medieval French art","unknown","high",B,"During prewar travel in Europe; dates unknown",EARLY,
                   "The Metropolitan Museum finding aid describes Rousseau researching medieval French art in Europe before wartime service.",
                   "No employer, contract or sponsor was established for the research.",("met","mmwf")),
        ]
    if k==ROBERT:
        return [result("american-school","American School","Pupil; graduation reported","student","medium",C,
                   "Before Georgetown; year unverified",EARLY,
                   "The family biography names the American School in the Mexico City education narrative.",
                   "The record does not establish a year, employer, or modern successor.",("rovzar",),
                   location=("Mexico City",None,"Mexico"))]
    if k not in CARDS:
        return []
    raw,occupation,layout,_,_,code,label = CARDS[k]
    title="Enlisted Reserve Corps entry" if layout==RES else "Army entry; unit unknown"
    date=historical_entry_date(raw)
    return [
        result("army","U.S. Army",title,"military_assignment","medium",A,"Recorded Army intake date",OPEN,
               f"The matching Army record dates entry to {date}.",
               "Reserve entry is not activation, and the exact OSS sequence is not established." if layout==RES
               else "Intake does not establish the first unit or the actual date of transfer to OSS.",
               ("army","tech"),start=date),
        result(None,None,label,"student" if k==MARCELLO else "unknown","medium",A,"Civilian category at intake",OPEN,
               f"The Army record uses civilian category {occupation}: {label}.",
               "This broad category does not identify an employer, vessel, educational institution or dated posting.",
               ("army",f"code{code}")),
    ]


def revise(db,b,akey,ckey,org,match,statement,timing,support,context=(),*,prefix=P,**updates):
    cur=db.execute("SELECT * FROM affiliations WHERE affiliation_id=?",(_stable_id("affiliation",akey),))
    a=dict(zip((c[0] for c in cur.description),cur.fetchone(),strict=True))
    a.update(updates)
    for col in ("affiliation_id","organization_id","created_at","updated_at"):
        a.pop(col)
    b["affiliations"].append(dict(a,key=akey,organization_key=prefix+org,research_notes=timing))
    kind="immediate_pre_oss_affiliation" if a["immediate_pre_oss"] else "last_civilian_pre_service" if a["last_civilian_pre_service"] else "other_pre_oss_affiliation"
    b["claims"].append(dict(key=ckey,person_id=a["person_id"],affiliation_key=akey,claim_type=kind,
        claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=match,match_notes=match,
        temporal_assessment=timing,source_quality=a["source_quality"],claim_confidence=a["claim_confidence"],
        publication_status=a["publication_status"],
        sources=[dict(source_key=prefix+v) for v in support]+[dict(source_key=prefix+v,support_type="context_only") for v in context]))


def build(db,archive,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    docs=documents()
    orgs=[existing_org(db,P+"army",ARMY_ID),
          existing_org(db,P+"harvard","45ddf347-21c6-59f5-a8ae-517418adf941"),
          # Same Allied command; Rounds's London assignment location is recorded on his role.
          existing_org(db,P+"afhq","581b2980-5e84-5e29-91fb-e8004e0b74b1")]
    for short,key in (("oran","leland-rounds-state-b824"),("nga","theodore-rousseau-nga-b824"),
                      ("navy","theodore-rousseau-navy-b824"),("82nd","robert-rovzar-82nd-b824")):
        oid,=db.execute("SELECT organization_id FROM affiliations WHERE affiliation_id=?",(_stable_id("affiliation",key),)).fetchone()
        orgs.append(existing_org(db,P+short,oid))
    for key,name,kind,sector,city,country,note in (
        ("frenchair","French aviation service","military service","military",None,"France",
         "First World War era; not the modern French Air and Space Force or a specific squadron."),
        ("eton","Eton College","school","academia_and_research","Eton","United Kingdom","Earlier secondary schooling."),
        ("sorbonne","Sorbonne","university","academia_and_research","Paris","France",
         "Institution as named in biographies; no individual faculty or modern successor inferred."),
        ("american-school","American School (Mexico City)","school","academia_and_research","Mexico City","Mexico",
         "School name as given in the family account; no modern successor asserted."),
    ):
        orgs.append(dict(key=P+key,canonical_name=name,historical_name=name,organization_type=kind,
             sector=sector,city=city,country=country,normalization_notes=note))
    b,ids=None,{}
    for page in (401,402):
        cases={r:(name,BOX,old,n,identity,status,None,match,f"Box 663: {follow}",refs,roles((pg,r)))
               for (pg,r),(name,_,_,old,n,identity,status,match,follow,refs) in ROWS.items() if pg==page}
        page_bundle=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=page,access_date=DATE)
        for a in page_bundle["research_attempts"]:
            r=int(a["key"].rsplit("-",1)[1])
            ids[page,r]=a["person_id"]
            a.update(key=f"{P}attempt-{page}-{r}",query_variant_type="box663_documentary_review",
                query_text=f"{cases[r][0]}: exact and documented variants; military and civilian chronology; "+"; ".join(cases[r][9]),
                candidate_sources_rejected=int((page,r) in {*MISMATCHES,*GROUP_PEERS,JAMES,JOHN}),
                rejection_reasons=cases[r][7])
        # The assembler's keys are normally used for a single page. Disambiguate both
        # pages here so that replay stays stable even when their row numbers overlap.
        for a in page_bundle["affiliations"]:
            a["key"]=a["key"].replace(P,f"{P}{page}-",1)
        for c in page_bundle["claims"]:
            for field in ("key","affiliation_key"):
                c[field]=c[field].replace(P,f"{P}{page}-",1)
        if b is None:
            b=page_bundle
        else:
            for field in ("research_attempts","person_updates","affiliations","claims"):
                b[field].extend(page_bundle[field])
    revise(db,b,"leland-rounds-state-b824","prewar-leland-rounds-state-b824","oran",ROUNDS_MATCH,
           "Leland L. Rounds served as American vice consul at Oran before a later 1942 London assignment.",
           "The consular assignment is distinct from London liaison work. The evidence does not give an OSS transfer date.",
           ("roundthesis","fs79","fs46"),start_date=None,end_date=None,
           date_precision="Documented at Oran in 1941 and recalled to London in the 1942 sequence")
    revise(db,b,"theodore-rousseau-nga-b824","last-civilian-theodore-rousseau-nga-b824","nga",THEODORE_MATCH,
           "Theodore D. Rousseau Jr. was Assistant Curator of Painting at the National Gallery of Art in 1940–1941.",
           "The Gallery and Met identify the documented last civilian employer, separate from naval wartime duties.",
           ("nga","met"),("nara-aliu",))
    revise(db,b,"theodore-rousseau-navy-b824","immediate-theodore-rousseau-navy-b824","navy",THEODORE_MATCH,
           "Rousseau’s latest documented military affiliation before OSS was his Naval Reserve attaché work.",
           "The foundation names Lisbon and Madrid. The National Archives confirms Navy attaché work in Portugal and Spain, not a dated direct transfer.",
           ("mmwf","nara-aliu"),date_precision="Wartime Lisbon and Madrid postings; posting and transfer dates not established")
    revise(db,b,"robert-rovzar-82nd-b824","immediate-robert-rovzar-82nd-b824","82nd",ROBERT_MATCH,
           "Rovzar’s obituary reports 82nd Airborne service and later OSS duty, but gives an impossible date for the airborne assignment.",
           "The 82nd Airborne designation dates to August 1942. No precise 82nd posting date or immediate transfer into OSS is established.",
           ("rovzar",),("army82","museum82","va-rovzar"),start_date=None,end_date=None,
           date_precision="Reported wartime service; exact dates disputed",immediate_pre_oss=False,
           pre_oss_temporal_basis=OPEN)
    b["claims"].append(dict(key=P+"conflict-rovzar-date",person_id=ids[ROBERT],affiliation_key="robert-rovzar-82nd-b824",
        claim_type="other_pre_oss_affiliation",claim_text="Rovzar’s obituary gives January 1941 for an 82nd Airborne assignment; the division did not have that designation until August 1942.",
        evidence_paraphrase="The reported date conflicts with the Army’s unit chronology. The wartime service claim is kept qualified; the January date and an immediate transfer are not stated as facts.",
        identity_match_assessment=ROBERT_MATCH,temporal_assessment="Different accounts cannot support a start date for the named assignment.",
        match_notes="Check the original paratrooper and officer training orders for the actual dates.",
        source_quality=A,claim_confidence="conflicting",publication_status="conflicting",
        sources=[dict(source_key=P+"army82"),dict(source_key=P+"museum82"),dict(source_key=P+"rovzar",support_type="contradicts")]))
    for k in sorted(set(MISMATCHES)|{JAMES,JOHN}):
        page,row=k
        match,follow=ROWS[k][7:9]
        conflict=k in MISMATCHES
        key=f"{P}identity-{page}-{row}"
        citations=[dict(source_key=P+f"index{page}",locator_override=f"Printed p. {page}, row {row}"),dict(source_key=P+"army")]
        if k==SAYMOUR:
            citations.append(dict(source_key=P+"peer634"))
        b["claims"].append(dict(key=key,person_id=ids[k],claim_type="identity",claim_text=match,
            evidence_paraphrase=match,identity_match_assessment=match,match_notes=follow,
            temporal_assessment="No prior posting or occupation is attributed from this comparison.",
            source_quality=A,claim_confidence="conflicting" if conflict else "low",
            publication_status="conflicting" if conflict else "withheld_low_confidence",sources=citations))
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
