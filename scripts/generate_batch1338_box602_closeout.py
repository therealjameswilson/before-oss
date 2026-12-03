"""Review Box 602: media, civilian relief, trade, and wartime personnel evidence."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import historical_entry_date
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE,BOX,PAGE,LOC,P="2026-12-03",602,367,"230/86/38/04","b1338-p367-"
OUT=ROOT/f"research/evidence-box602-closeout_batch-1338_{DATE}.json"
PRIOR=(ROOT/"research/evidence-page367-petty-phaneuf-review_batch-753_2026-10-12.json",
       ROOT/"research/evidence-page367-phelan-phillips-review_batch-754_2026-10-12.json")
U,H,PR,CF,YES="unresolved","high_confidence","probable","conflicting","confirmed"
ID,EMP="needs_identity_review","documented_prewar_employer_found"
PFLAUM,PFLEEGER,PFLIEGER,PHANEUF,JULIA,REG,PHENIX,PHIEBIG,JACQUES=20,21,22,23,27,28,31,33,38
NEWS="https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/"

CASES={
    PFLAUM:("Irving P Pflaum",None,H,"The rare exact I. P. byline, United Press career, contemporary Chicago Times role and wartime FIS correspondence identify the same person. The archive documents COI/FIS and the move of that service to OWI, not personal transfer into formal OSS.",
            "Find the parent extract and any individual OSS appointment. Do not infer an OSS transfer from the COI reorganization.",("pflaum-nara","pflaum-harry","pflaum-icwa")),
    PFLEEGER:("Walter C Pfleeger","Pvt",H,"The exact nonshared Army card dates August 1942 entry and a residual mechanical metal-treatment group. The printed Docume note does not identify a shop or earlier employer.",
               "Trace the source behind the printed note, find civilian workplace and date his first wartime assignment.",()),
    PFLIEGER:("Robert P Pflieger","Lt Col",YES,"The established OSS record and distinct name agree with the cotton trade court record and period corporate directory. These earlier references document a partnership and business affiliations, not a dated transition from a particular employer into OSS.",
               "Read the 1941–42 Bullitt correspondence and signed Army file to establish the next work or assignment after his cotton trade roles.",("pflieger-court","pflieger-nara","pflieger-yale")),
    PHANEUF:("Joseph A Phaneuf",None,PR,"A seven-digit padded comparison yields a compatible Army card, but is not an exact reference; a roster J. A. Phaneuf is not a second strong identifier. Keep the proposed earlier record private.",
              "Compare the signed officer or serviceman file and unpadded record before publishing a wartime assignment or job.",("greek-roster",)),
    24:("Agnes G Phelan","CAF-2",U,"The middle initial and CAF-2 grade do not connect a credible employer record to this civilian filing.",
        "Find the signed appointment and prior work statement.",()),
    25:("Charles E Phelps","Lt. Cmdr",U,"The lieutenant commander grade narrows a common-name search but no independent record ties his first Navy assignment or civilian occupation to this filing.",
        "Find original Navy commissioning and transfer orders and signed prior employment.",()),
    26:("Flora L Phelps",None,U,"The reference note is only Also in B. Neither a full cross-reference nor a corroborated earlier occupation is found.",
        "Identify the second filing from the jacket and obtain the signed job chronology.",()),
    JULIA:("Julia G Phelps",None,H,"Harvard identifies Julia Gray Sears Phelps and September 1944 OSS entry. Radcliffe study is retained, but later university and museum jobs cannot be moved backward.",
           "Inspect the parent extract and original appointment for an earlier civilian employer or other role.",("harvard",)),
    REG:("Reginald H Phelps",None,H,"Harvard dates German teaching and administrative work through 1944 and OSS entry in September. The Gazette also reports earlier Boston Transcript contributions and a 1930 fellowship, distinct from his Harvard appointment.",
         "Find first OSS orders and exact prior Harvard administrative title; confirm the terms and publication dates of his newspaper contributions.",("harvard",)),
    29:("William L Phelps","Cpl",U,"The protected field has a spreadsheet-like printed form and is not normalized into a service number. Namesake Army records are insufficient.",
        "Inspect the index source or signed jacket to recover the protected reference privately and establish earlier work.",()),
    30:("William R Phelps",None,U,"The R initial and common name do not distinguish a reliable match for an earlier employer or wartime posting.",
        "Find signed full name and wartime appointment.",()),
    PHENIX:("Elizabeth Q Phenix","CAF-7",PR,"Harvard documents Elizabeth Phenix Wiesner, wartime civilian relief and OSS work. The indexed Q is not independently documented in the consulted records, and the role candidates remain qualified.",
            "Compare the original signed OSS appointment and Schlesinger letters with the Q filing; establish the Red Cross departure date, duties and employment terms.",("phenix-harvard","phenix-auburn")),
    32:("Richard Phenix","Capt",U,"The surname and captain grade do not independently establish an earlier branch, posting or employer.",
        "Verify original unit and commission orders before selecting a namesake.",()),
    PHIEBIG:("Albert J Phiebig",None,H,"The exact name and German émigré OSS career agree across scholarship. The book-trade study dates chief statistician work through 1938 and treats the New York book business as postwar; the contemporary family-research materials distinguish a parallel civic role.",
             "Find the immediate pre-OSS U.S. employer and consultancy start, and confirm the titles of earlier public service and statistical posts.",("phiebig-oss","phiebig-museum")),
    34:("George F Philip",None,U,"The ungraded filing cannot be assigned to the decorated Navy namesake on name and middle initial alone.",
        "Find a signed branch or commission record and the actual earlier employer.",()),
    35:("Hallie L Philippi",None,U,"Neither name variants nor the middle initial provide a reliable independent match to earlier work or appointment.",
        "Find signed full name and wartime civilian or military records.",()),
    36:("Karl Philippi","M/Sgt",H,"The exact nonshared U.S. Army card dates April 1943 entry and a residual managerial category. German-service same-name results do not establish this person's nationality or employer.",
        "Check actual managerial work and earlier unit in the signed records.",()),
    37:("Stephanos J Philippides","S/Sgt",H,"The exact Army card dates August 1943 entry and the mechanical engineers category. The Greek Group II roster supports wartime identity but not an employer or unit immediately before OSS.",
        "Obtain earlier employment and first Army and OSS orders; the engineer category does not name a company or employer.",("greek-roster",)),
    JACQUES:("Jacques L Philippot","Sgt",CF,"The matching Army reference is attached to a substantially different name. No signed source establishes a spelling variant or an alias; the candidate occupation is not assigned.",
             "Read the original French or U.S. service papers and the signed OSS filing before using the candidate.",()),
    39:("Alexander P Phillips","Cpl",H,"The exact nonshared Army card dates June 1943 entry without a specific civilian occupation. A Greek Group IV roster concerns wartime context, not an earlier job.",
        "Find the signed prior civilian history and verify first duty orders.",("greek-roster",)),
    40:("Beatrice Phillips",None,U,"Previously located namesakes lack a direct bridge to this ungraded filing. Do not attribute an employer on family connections.",
        "Find a fuller signed name and appointment papers before linking any earlier occupation.",()),
    41:("Earl L Phillips","T/3",H,"The exact nonshared Army card dates October 1942 entry and the draftsmen category. It does not identify a firm, trade specialty, or government office.",
        "Find the actual drafting employer and the date of first OSS work.",()),
    42:("Frederick L Phillips","T/Sgt",H,"The exact nonshared Army card dates September 1942 entry and the fishers and oystermen group, not a vessel, company or employing arrangement.",
        "Find the fishery or employer and establish the first wartime assignment sequence.",()),
    43:("George C Phillips","CAF-11",U,"The civilian grade and common name do not establish a department, occupation or prior employer.",
        "Retrieve the civilian appointment and preceding work statement.",()),
}
M,E="name_agrees","enlistment"
MATCHES={
    PFLEEGER:(M,"060842","488",E),PHANEUF:(M,"090440","556",E),
    36:(M,"280443","097",E),37:(M,"090843","019",E),JACQUES:("name_conflict","020442","105",E),
    39:(M,"160643","992",E),41:(M,"051042","048",E),42:(M,"150942","387",E),
}
OCCS={
    PFLEEGER:("Mechanical treatment of metals, not elsewhere classified",174),36:("Managers and officials not elsewhere classified",171),
    37:("Mechanical engineers",170),41:("Draftsmen",171),42:("Fishermen and oystermen",172),
}
NOTES={PFLAUM:"Extract fr",PFLEEGER:"Docume",26:"Also in B",JULIA:"Extract fr"}
OLD={PFLAUM:EMP,PFLIEGER:EMP,REG:"verified_employer_found",JACQUES:ID}
NEW={**OLD,**dict.fromkeys(MATCHES.keys()-{PHANEUF,JACQUES},TEMPORAL),PHANEUF:ID,PHENIX:ID,PHIEBIG:EMP}


def validate(db,archive):
    printed={r:(p,grade,loc,note) for p,r,grade,loc,note in db.execute(
        "SELECT source_page,source_row_number,rank_raw,archive_location,notes_raw FROM source_records WHERE box_number=?",(BOX,))}
    if printed!={r:(PAGE,d[1],LOC,NOTES.get(r)) for r,d in CASES.items()}:
        raise ValueError("Recheck printed Box 602 scope, grade and notes.")
    items={r["row"]:r for r in compare(db,archive,PAGE,PAGE,True,True)["rows"] if r["row"] in CASES}
    if items.keys()!=MATCHES.keys():
        raise ValueError("Recheck which Box 602 rows were eligible for Army comparison.")
    for k,row in items.items():
        cards=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
               for m in row["matches"]]
        if cards!=[MATCHES[k]] or row["shared_identifier"] or (
            row["comparison_basis"]!=("seven_digit_zero_padded_lead" if k==PHANEUF else "exact_eight_digit")
        ):
            raise ValueError(f"Recheck Army card comparison at row {k}.")


def findings(k):
    if k==PFLAUM:
        return [
            result("united-press","United Press","Foreign correspondent","employment","high",C,
                "Spanish Civil War reporting through summer 1938; hiring date not fixed","documented_prewar",
                "A 1939 essay and a 1942 trade report identify Pflaum as a former United Press correspondent.",
                "The full I. P. byline and the correspondence from the wartime news division support the identity. This work predates later newspaper and government assignments.",
                ("pflaum-mercury","pflaum-august"),("pflaum-harry",),end="1938",field="named"),
            result("chicago-times","Chicago Times","Foreign editor","employment","high",C,
                "Described as foreign editor in 1941 and as a former editor in July 1942; exact dates not fixed","documented_prewar",
                "Contemporary Broadcasting reports identify Pflaum as foreign editor of the Chicago Times before the government newsroom.",
                "The earlier newspaper role does not establish what job he held immediately before any OSS service.",
                ("pflaum-september","pflaum-july"),("chicago-authority",),
                location=("Chicago","Illinois","United States"),field="named"),
            result("fis","Foreign Information Service, Coordinator of Information","News Division staff; reported newsroom chief",
                "government_assignment","high",A,
                "Documented by March 1942; exact appointment dates and any later individual OSS transfer unknown","documented_prewar",
                "The Harry Ransom Center lists two March 1942 documents from Pflaum of the COI Foreign Information Service News Division; Broadcasting identifies him as the newsroom chief.",
                "FIS as a unit went to OWI in June 1942; this does not prove that Pflaum himself transferred to formal OSS.",
                ("pflaum-harry","pflaum-august"),("pflaum-nara","pflaum-july")),
        ]
    if k==PFLIEGER:
        return [
            result("cotonaf","Société française des cotons africains (COTONAF)","Board member","professional_affiliation","high",B,
                "Listed in the 1937 directory; appointment and departure dates not stated","documented_prewar",
                "The 1937 trade directory lists Robert P. Pflieger on the board of Société française des cotons africains.",
                "The listing neither establishes a salaried appointment nor dates the end of the earlier cotton partnership.",
                ("pflieger-directory",),("pflieger-court",)),
            result("ghent","Ghent Cotton Exchange","Exchange representative (reported)","professional_affiliation","medium",C,
                "Documented in a March 1925 trade meeting report","documented_prewar",
                "The Commercial and Financial Chronicle identifies Robert P. Pflieger with the Ghent Cotton Exchange at a 1925 cotton-industry meeting.",
                "The report provides no job title or proof of employment by the exchange.",
                ("pflieger-chronicle",),("pflieger-directory",)),
        ]
    if k==REG:
        return [result("boston-transcript","Boston Transcript","Contributing writer (reported)","professional_affiliation","medium",B,
                "Early career account; exact bylines and publication dates not recovered","documented_prewar",
                "Harvard reports that Phelps contributed articles on League of Nations negotiations to the Boston Transcript.",
                "The tribute does not establish a staff position or pay. This is separate from the documented Harvard employment.",
                ("harvard",),("transcript-authority",))]
    if k==PHENIX:
        return [
            result("red-cross","American Red Cross","Wartime relief service (candidate)","professional_affiliation","medium",B,
                "Red Cross 1943–44 and OSS from 1944 in Harvard's chronology; transfer date unknown","probable_immediate",
                "Harvard Library describes Elizabeth Phenix Wiesner serving with the American Red Cross in North Africa and Italy before her reported OSS period.",
                "The accessible source does not verify the indexed Q, the exact transfer or whether the Red Cross role was paid.",
                ("phenix-harvard",),("phenix-auburn",),start="1943",end="1944"),
            result("defense-corps","Massachusetts Women's Defense Corps","Member (candidate)","professional_affiliation","medium",B,
                "Earlier membership reported; dates not supplied","temporal_relation_uncertain",
                "Harvard Library also identifies Wiesner as a member of the Massachusetts Women's Defense Corps.",
                "The description does not identify a title, pay or a dated transition to OSS work.",
                ("phenix-harvard",)),
            result(None,None,"Medical secretary (candidate)","employment","medium",B,
                "Prior occupation reported; exact dates not given","temporal_relation_uncertain",
                "The Harvard guide reports that Wiesner worked as a medical secretary.",
                "The employer, dates and indexed middle initial are unverified.",
                ("phenix-harvard",),field="unnamed"),
        ]
    if k==PHIEBIG:
        return [
            result("reichsvertretung","Reichsvertretung der Juden in Deutschland","Chief statistician","employment","high",C,
                "1933–1938 as reported in the book-trade study; 1939 emigration followed","documented_prewar",
                "An archive-based study records Phiebig as the chief statistician for the Reichsvertretung der Juden in Deutschland from 1933 to 1938.",
                "The same study connects him to OSS and dates the book-import business after the war. It does not resolve his last U.S. job before OSS.",
                ("phiebig-booktrade",),("phiebig-oss",),start="1933",end="1938",location=(None,None,"Germany"),field="named"),
            result("genealogy","Gesellschaft für jüdische Familienforschung","Secretary and board member","professional_affiliation","high",C,
                "Prewar board activity documented in the history and 1930s museum holdings","documented_prewar",
                "The scholarly history names Phiebig as the society's secretary and a board member.",
                "The Jewish Museum's catalog corroborates genealogical work, not a paid employee relationship.",
                ("phiebig-thulin",),("phiebig-museum",),location=("Berlin",None,"Germany")),
            result(None,None,"Commissioned genealogical researcher","unknown","medium",C,
                "Reported after the end of his legal career in Germany and before the 1939 emigration","documented_prewar",
                "A Leo Baeck Institute historian records Phiebig undertaking commissioned genealogical work in Germany after losing his legal career.",
                "The source does not name a consulting business, customer, exact dates or a final pre-OSS job.",
                ("phiebig-mecklenburg",),("phiebig-museum","phiebig-booktrade"),location=(None,None,"Germany")),
        ]
    if k not in MATCHES or k in (JACQUES,PHANEUF):
        return []
    _,raw,code,_=MATCHES[k]
    day=historical_entry_date(raw)
    out=[result("army","U.S. Army","U.S. Army enlistment","military_assignment","medium",A,
                f"Army record dated {day}; first duty and transfer not established","temporal_relation_uncertain",
                f"The exact nonshared Army record dates enlistment to {day}.",
                "Army entry does not date first OSS duty or prove a previous military unit.",
                ("army-data","tech"),("timeline",),start=day)]
    if k in OCCS:
        label,img=OCCS[k]
        out.append(result(None,None,label+" (Army civilian category)","unknown","medium",A,
                   f"Category recorded at {day} Army entry; job dates not fixed","temporal_relation_uncertain",
                   f"The Army card gives civilian category {code}: {label.lower()}.",
                   "The occupation group does not identify a named employer, worksite or exact most recent job.",
                   ("army-data",f"code-{img}"),("tech",)))
    return out


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate(db,archive)
    prev={s["key"]:s for path in PRIOR for s in json.loads(path.read_text(encoding="utf-8"))["sources"]}
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,P,PAGE,20,BOX),locator="Printed p. 367, rows 20–43; protected fields withheld"),
        dict(army,key=P+"army-data",locator="Army exact-field and comparison-only padded review; protected fields withheld"),
        dict(tech,key=P+"tech",locator="Army enlistment layout and civilian category fields"),
        source(P+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
               "COI, formal OSS establishment and dissolution",A),
        *[dict(codes,key=P+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
               locator=f"Army occupation classification, PDF image {im}") for im in sorted({i for _,i in OCCS.values()})],
        *[dict(prev[old],key=P+k) for old,k in (
            ("american-mercury-pflaum-b753","pflaum-mercury"),("nara-pflieger-b753","pflieger-nara"),
            ("case-pflieger-b753","pflieger-court"),("harvard-phelps-b754","harvard"),("auburn-wiesner-b754","phenix-auburn"),
            ("nomos-phiebig-b754","phiebig-oss"),("ossog-greek-groups-b754","greek-roster"))],
        source(P+"pflaum-september",NEWS+"BC-1941/1941-09-22-BC.pdf#page=40","Broadcasting: Irving Pflaum leaves a Chicago commentary program",
               None,"Broadcasting","1941-09-22","PDF image 40, trade news brief identifying the Chicago Times foreign editor",C),
        source(P+"pflaum-july",NEWS+"BC-1942/1942-07-20-BC.pdf#page=16","OWI Sends Trio To Set Up Branch Office in London",
               None,"Broadcasting","1942-07-20","Printed p. 16, former Chicago Times role and transfer of COI's Foreign Information Service to OWI",C),
        source(P+"pflaum-august","https://www.worldradiohistory.com/Archive-BC/BC-1942/1942-08-10-BC.pdf#page=6",
               "OWI Shifts Pair To Post at London",None,"Broadcasting","1942-08-10",
               "PDF image 6, Pflaum Coming Back: United Press and the Donovan newsroom",C),
        dict(source(P+"pflaum-harry","https://research.hrc.utexas.edu/fasearch/findingAid.cfm?eadID=00917",
                    "Joseph Hergesheimer: An Inventory of His Collection at the Harry Ransom Center",None,
                    "Harry Ransom Center, University of Texas at Austin",None,
                    "Container 35.7, March 6 and March 10, 1942 items naming Irving Pflaum of the FIS News Division",A),
             archival_identifier="Joseph Hergesheimer Collection 00917, container 35.7"),
        source(P+"pflaum-nara","https://text-message.blogs.archives.gov/2018/07/12/british-opinion-about-the-united-states-after-pearl-harbor/",
               "British Opinion About The United States After Pearl Harbor",None,"National Archives","2018-07-12",
               "January 28, 1942 memorandum naming Pflaum, and contextual note on FIS transfer to OWI",A),
        source(P+"pflaum-icwa","https://www.icwa.org/wp-content/uploads/2015/11/IPP-11.pdf#page=1","A Note on Cuba",
               "Irving P. Pflaum","Institute of Current World Affairs",None,
               "Page 1, author byline and career summary; postwar source for name only",B),
        source(P+"chicago-authority","https://www.library.illinois.edu/hpnl/newspapers/results_full.php?bib_id=2356",
               "Newspaper Database: Chicago Daily Times",None,"University of Illinois Urbana-Champaign Library",None,
               "Historical newspaper title; correspondence uses the shortened Chicago Times",B),
        source(P+"pflieger-directory","https://www.entreprises-coloniales.fr/afrique-equatoriale/AEC_1937-AEF-Cameroun.pdf#page=20",
               "Annuaire des entreprises coloniales: Afrique équatoriale française et Cameroun",None,
               "Annuaire des entreprises coloniales (digital facsimile)","1937",
               "PDF image 20, entry 468, board listing for Société française des cotons africains",B),
        source(P+"pflieger-chronicle","https://fraser.stlouisfed.org/title/commercial-financial-chronicle-1339/march-14-1925-518303/fulltext",
               "Commercial and Financial Chronicle, March 14, 1925",None,
               "Commercial and Financial Chronicle / FRASER","1925-03-14","Vol. 120, no. 3116, cotton meeting participants",C),
        dict(source(P+"pflieger-yale","https://ead-pdfs-new.library.yale.edu/4435.pdf#page=45",
                    "Guide to the William C. Bullitt Papers",None,"Yale University Library",None,
                    "PDF image 45, Box 66 Folder 1629, Robert P. Pflieger correspondence 1941–1942; finding aid only",B),
             archival_identifier="William C. Bullitt Papers, Box 66 Folder 1629"),
        source(P+"transcript-authority","https://sirismm.si.edu/EADpdfs/AAA.carninst.pdf#page=54","Carnegie Institution records",
               None,"Smithsonian Archives of American Art",None,
               "PDF image 54, Box 21 Folders 65–66: Boston Transcript/Boston Evening Transcript",B),
        source(P+"phenix-harvard","https://guides.library.harvard.edu/c.php?g=357201&p=2468919",
               "World War II: Women in Government",None,"Schlesinger Library, Harvard Library",None,
               "Elizabeth Phenix Wiesner entry: earlier secretarial work and Defense Corps; Red Cross 1943–44 and later OSS",B),
        dict(source(P+"phiebig-booktrade","https://www.academia.edu/4906179/Deutsche_und_%C3%B6sterreichische_Antiquare_in_der_amerikanischen_Emigration",
                    "Deutsche und österreichische Antiquare in der amerikanischen Emigration",None,
                    "De Gruyter (public copy on Academia.edu)",None,"Paragraph on Albert J. Phiebig; note 44 cites Phiebig’s unpublished account",C),
             archival_identifier="DOI 10.1515/9783110967975-015"),
        source(P+"phiebig-thulin","https://doi.org/10.25932/PUBLISHUP-48553",
               "Arthur Czellitzer (1871–1943) and the Society for Jewish Family Research","Mirjam Thulin",
               "PaRDeS / Universitätsverlag Potsdam","2020","Board organization section identifying Phiebig as secretary",C),
        source(P+"phiebig-mecklenburg","https://doi.org/10.25932/PUBLISHUP-48558","Family history and the Leo Baeck Institute",
               "Frank Mecklenburg","PaRDeS / Universitätsverlag Potsdam","2020",
               "Paragraph on Phiebig’s legal career and commissioned family research",C),
        source(P+"phiebig-museum","https://objekte.jmberlin.de/gobject/jmb-obj-530508/Ahnentafel-Sammlung%2Bder%2BGesellschaft%2Bf%C3%BCr%2Bj%C3%BCdische%2BFamilienforschung?qps=f.personId%3D21944%253A%253AFriedrich%2BAlexander%2BSolon&se=Suche",
               "Society for Jewish Family Research: collection of genealogical tables",None,
               "Jewish Museum Berlin",None,"Collection context for Phiebig’s earlier genealogical work",B),
    ]
    orgs=[existing_org(db,P+k,o) for k,o in (
        ("army",ARMY_ID),("united-press","ea6250da-ba89-5ae0-8c8c-d3d2897c6a21"),
        ("chicago-times","65769ebf-479d-5caa-96a9-65826d4aec6a"),("fis","80673d7f-1048-5e23-b526-3377e0cb13f2"),
        ("boston-transcript","555f7c71-a063-5ce5-b0dc-126860ff96e0"),("red-cross","08dc57ba-b5cb-549c-99cd-5e0ced0edb1e"))]
    for k,name,kind,sector,note in (
        ("cotonaf","Société française des cotons africains","cotton company","business_and_industry",
         "Historical company in the 1937 directory (COTONAF); do not conflate with the Société Textile africaine."),
        ("ghent","Ghent Cotton Exchange","commodity exchange","business_and_industry",
         "Name from the contemporary trade report. No legal successor or employment relationship inferred."),
        ("defense-corps","Massachusetts Women's Defense Corps","civil defense organization","state_or_local_government",
         "Organization named by Harvard's guide; volunteer or payroll terms not established."),
        ("reichsvertretung","Reichsvertretung der Juden in Deutschland","representative association","labor_nonprofit_and_religion",
         "Institution named in the scholarly account. Contemporary naming changes and successors are not silently collapsed."),
        ("genealogy","Gesellschaft für jüdische Familienforschung","genealogical society","labor_nonprofit_and_religion",
         "Prewar Berlin society named in the institutional and scholarly evidence."),
    ):
        orgs.append(dict(key=P+k,canonical_name=name,historical_name=name,organization_type=kind,
                         sector=sector,normalization_notes=note))
    cases={}
    for k,(name,_,identity,match,follow,context) in CASES.items():
        old=OLD.get(k,ARCHIVE)
        cases[k]=(name,BOX,old,4 if k==39 else 2,identity,NEW.get(k,old),None,match,
                  f"Box {BOX}, {LOC}: {follow}",context+(("army-data",) if k in MATCHES else ()),findings(k))
    payload=assemble(db,started,completed,docs,orgs,cases,page=PAGE,prefix=P,
                     reviewer="Before OSS: Box 602 documentary review")
    payload["bundle_version"]="b1338-box602-closeout-v1"
    for s in payload["sources"]:
        s["access_date"]=DATE
    aff=next(a for a in payload["affiliations"] if a["key"]==P+"20-1")
    claim=next(c for c in payload["claims"] if c["affiliation_key"]==aff["key"])
    aff["key"]="irving-pflaum-united-press-b753"
    claim.update(key="affiliation-irving-pflaum-united-press-b753",affiliation_key=aff["key"])
    for attempt in payload["research_attempts"]:
        k=int(attempt["key"].rsplit("-",1)[-1])
        name,_,_,match,_,_=CASES[k]
        attempt.update(query_variant_type="box602_documentary_review",research_notes=match,rejection_reasons=match,
                       query_text=f"{name}: printed filing, relevant earlier institutional and employment records and eligible Army comparison.")
    for update in payload["person_updates"]:
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(update["person_id"],)).fetchone()
        update["archival_review_priority"]=priority
    return payload


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        payload=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(payload)
    OUT.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
