"""Review Box 658 and distinguish dated early roles from unproved transitions."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import A, B, EARLY, ENTRY, OCC, OPEN

DATE,PAGE,BOX,P="2026-12-05",399,658,"b1394-box658-"
OUT=ROOT/f"research/evidence-box658-closeout_batch-1394_{DATE}.json"
REVIEWER="Before OSS: Box 658 documentary review"
U,H,F,PR,ID,X="unresolved","high_confidence","confirmed","probable","needs_identity_review","conflicting_sources"
FOUND,DOCUMENTED="verified_employer_found","documented_prewar_employer_found"
RONCOLI,RONDEAU,ROODVOETS,ROOF,ROOK,EDWARD,FRANK,HELEN,ROORBACH,ROOS,ROOSEBOOM=range(12,23)
KERMIT,QUENTIN,ELMO,EUGENE,MACK,MARY=range(25,31)
CARDS={
    ROODVOETS:("241042","992","ROODVOETS ROBERT K",304,"Student category; school not named"),
    ROOF:("250241","736","ROOF WILLIAM R",174,"Chauffeurs and drivers (bus, taxi, truck and tractor)"),
    FRANK:("180742","001","ROONEY FRANK M",170,"Accountants and auditors"),
    ROOSEBOOM:("140143","619","ROOSEBOOM AUGUST",173,"Occupations in manufacture of textiles, not elsewhere classified"),
}
MISMATCH={
    RONDEAU:("name_conflict","250942","517","RONDEAU ROLAND J",ENTRY),
    ROOK:("name_conflict","070541","999","WHITLEY LEWIS B",ENTRY),
}
NO_HIT,PADDED={EDWARD,ROOS,KERMIT,MACK},{KERMIT}
# Read-only name checks: outputs contain only observed names, dates and
# digit-difference counts; they never carry the original protected field.
PROBES={
    RONCOLI:(("RONCOLI VINCENZO",False,(("RONCOLI VINCENZO","071242",None),)),("RONCOLI VINCENT",False,())),
    RONDEAU:(("RONDEAU JOHN R",True,()),("RONDEAU ROLAND J",True,(("RONDEAU ROLAND J","141042",5),("RONDEAU ROLAND J","250942",0)))),
    ROOK:(("ROOK GEORGE R",True,(("ROOK GEORGE R","281243",2),)),),
    EDWARD:(("ROONEY EDWARD J",True,(("ROONEY EDWARD J","091040",8),("ROONEY EDWARD J","050342",7),
                                   ("ROONEY EDWARD J","130343",5),("ROONEY EDWARD J","290643",5),
                                   ("ROONEY EDWARD J","160344",8),("ROONEY EDWARD J","310344",8))),),
    ROORBACH:(("ROORBACH EMMETT",False,()),("ROHRBAUGH EMMETT",False,(("ROHRBAUGH EMMETT E","071041",None),)),
              ("ROHRBACH EMMETT",False,())),
    ROOS:(("ROOS ROBERT C",False,(("ROOS ROBERT C","241141",6),)),),
    KERMIT:(("ROOSEVELT KERMIT",False,(("ROOSEVELT KERMIT","010444",None),("ROOSEVELT KERMIT T","071042",None))),),
    QUENTIN:(("ROOSEVELT QUENTIN",False,(("ROOSEVELT QUENTIN C","050341",None),)),),
    EUGENE:(("ROPER EUGENE A JR",False,(("ROPER EUGENE A JR","030142",None),)),),
    MACK:(("ROPER MACK A",True,()),),
}
KERMIT_MATCH=("The Caltech catalog identifies Kermit Roosevelt Jr. by full name and gives an appointment chronology "
              "consistent with his documented academic career. The civilian records are not evidence of an Army commission date. "
              "A later obituary places him at Harvard at recruitment; the inspected period catalog only documents the earlier Harvard post.")
QUENTIN_MATCH=("A July 1941 photograph caption places the recently graduated Quentin Roosevelt with Field Artillery "
               "at Fort Devens. The Library of Congress and the later named Entry 210 OSS records support the "
               "second Quentin Roosevelt, not his World War I namesake.")
ROPER_MATCH=("The 1941 federal bulletin names Elmo Roper as a consultant and the Office for Emergency Management "
             "handbook names him as a COI deputy. The official War Report records his loan to the Office of Facts "
             "and Figures. Cornell’s biography connects the same polling researcher to Donovan; it does not resolve an exact individual transfer into formal OSS.")
# Verbatim fields and documentary dispositions.
ROWS={
    RONCOLI:("Vincenzo Roncoli","PVT","",ARCHIVE,2,PR,ID,
       "One uncommon exact-name Army candidate dates December 1942. Neither the printed private’s rank nor the candidate’s same name replaces the missing protected field or an independently signed link.",
       "Check signed full name and Army entry from Box 658 before attributing the Army card’s civilian category.",()),
    RONDEAU:("John R Rondeau","T-4","",X,2,"conflicting",X,
       "The printed name order is John R. Rondeau. The exact field identifies Roland J. Rondeau, and a separate card for that name has a different field. A first-name or middle-initial transposition is possible, not established.",
       "Compare the original signed applications before recognizing a name variant or attributing the occupation.",()),
    ROODVOETS:("Robert K Roodvoets","S SGT","",ARCHIVE,2,F,TEMPORAL,
       "An exact, nonshared Army match documents an October 1942 intake and the Students category. The card does not identify a school, degree, civilian employer or relation to his OSS entry.",
       "Look for dated enrollment or a civilian work record and the original OSS appointment.",()),
    ROOF:("William R Roof","PFC","",ARCHIVE,2,F,OCC,
       "The exact February 1941 Army record predates OSS and gives the combined chauffeurs and drivers category. No employer, specific vehicle or exact post is stated.",
       "Find a dated employer and original route or military duty order before stating a more specific role.",()),
    ROOK:("George R Rook","PFC","",X,2,"conflicting",X,
       "The exact field points to Lewis B. Whitley, not Rook. An exact-name George R. Rook card differs in two digits. Do not import either card’s job or intake into the profile.",
       "Check both candidate records against the signed file and exact OSS appointment.",()),
    EDWARD:("Edward J Rooney","S SGT","",ARCHIVE,3,U,ID,
       "The exact field misses. Six initialized-name returns have at least five differing digits and do not support a specific service or civilian work history.",
       "Confirm full name and original field before identifying a namesake.",()),
    FRANK:("Frank M Rooney","T SGT","",ARCHIVE,2,F,TEMPORAL,
       "The exact July 1942 Army card records accountants and auditors. It does not specify a workplace, a license, exact duties or OSS chronology.",
       "Review signed employment history and transfer orders for an employer or actual last posting.",()),
    HELEN:("Helen M Rooney","CAP-5","",ARCHIVE,2,U,ARCHIVE,
       "CAP-5 is the literal printed grade. There is no independent basis to expand it, reclassify it, or infer a prior workplace from it.",
       "Find the original appointment and signed work history; retain the printed grade.",()),
    ROORBACH:("Emmett Roorbach","","",ARCHIVE,2,PR,ID,
       "The unnumbered Box 658 filing is possibly related to Box 657’s Emmett E. Rohrbaugh. The latter has a nonshared October 1941 Army match, but that field does not appear in this filing. The alternate surname alone is not sufficient for a merge.",
       "Compare both jackets or a document citing both spellings. Do not assign the Box 657 farmhand category to this filing.",("rohrbaugh-index",)),
    ROOS:("Robert C Roos III","SGT","",ARCHIVE,2,U,ID,
       "The exact field misses. A separate initialized Army name lacks the printed III suffix and differs in six digits. It does not identify this filing.",
       "Check the original suffix and field on signed service records.",()),
    ROOSEBOOM:("August Rooseboom","PFC","",ARCHIVE,3,F,TEMPORAL,
       "The nonshared Army match records January 1943 entry and a broad textile manufacturing category. It does not name a mill, employer or job specialty, and the Army-to-OSS sequence is not dated.",
       "Seek a named textile workplace and original wartime transfer documentation.",()),
    KERMIT:("Kermit Roosevelt Jr.","2D LT","son of K",DOCUMENTED,3,H,TEMPORAL,KERMIT_MATCH,
       "Look for payroll end dates and any later Harvard appointment or interim assignment before OSS. Do not present any of the three documented academic roles as immediately preceding OSS.",
       ("caltech42","caltech41","cia-career","times")),
    QUENTIN:("Quentin Roosevelt","MAJ","son of T","completed",2,H,TEMPORAL,QUENTIN_MATCH,
       "Find the orders after Fort Devens and the exact transfer to OSS. The 1941 caption names an earlier unit, not necessarily the last pre-OSS unit.",
       ("quentin","loc","entry210")),
    ELMO:("Elmo Roper","","",FOUND,2,H,FOUND,ROPER_MATCH,
       "Establish the exact dates of the OFF loan, whether he returned to COI, and the date and legal basis of any personal transfer into formal OSS.",
       ("opm","handbook","war","cornell","fortune","time")),
    EUGENE:("Eugene A Roper Jr.","2D LT","",ARCHIVE,2,PR,ID,
       "An exact-name and suffix Army card dates January 1942, but a matching commission or original field has not been found. The card is an alternative, not a proven job source.",
       "Check original officer appointment and enlistment or officer registers before assigning the card.",()),
    MACK:("Mack A Roper","CPL","",ARCHIVE,2,F,ARCHIVE,
       "The contemporaneous London OSS roster matches his printed name and protected field. No exact Army enlistment hit or earlier work record follows from that roster.",
       "Find signed earlier military and civilian records; do not read the London posting backward.",("mack",)),
    MARY:("Mary L Roper","CAF-4","",ARCHIVE,2,U,ARCHIVE,
       "No signed appointment or dated earlier work connects the initialized name and CAF-4 grade to an employer.",
       "Request original appointment and dated previous work; keep similarly named people separate.",()),
}


def verify(db,archive):
    printed=db.execute("""SELECT source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),archive_location
                          FROM source_records WHERE source_page=? AND box_number=? ORDER BY 1""",(PAGE,BOX)).fetchall()
    assert printed==[(r,*case[:3],"230/86/39/05") for r,case in ROWS.items()]
    assert db.execute("""SELECT source_row_number,box_number FROM source_records WHERE source_page=399
                         AND source_row_number IN (23,24) ORDER BY 1""").fetchall()==[(23,243),(24,243)]
    (other_name,other_box)=db.execute("""SELECT display_name,box_number FROM source_records
                                         WHERE source_page=398 AND source_row_number=32""").fetchone()
    assert (other_name,other_box)==("Emmett E Rohrbaugh",657)
    index, view=plan(db,PAGE,PAGE,True)
    cohort={k:v for k,v in view.items() if v["row"] in ROWS}
    assert {v["row"] for v in cohort.values()}==set(CARDS)|set(MISMATCH)|NO_HIT
    assert not any(v["shared_identifier"] for v in cohort.values())
    assert {v["row"] for v in cohort.values() if v["comparison_basis"]=="seven_digit_zero_padded_lead"}==PADDED
    observed={}
    for c in _verified_scan(archive,index,ARMY_BULK_SHA256)[0]:
        v=cohort.get((c.source_record_id,c.person_id))
        if v:
            assert v["row"] not in observed
            observed[v["row"]]=(c.alignment,c.entry_date_code,c.occupation_code,c.army_name,c.card_layout)
    assert observed==MISMATCH|{k:("name_agrees",*d[:3],ENTRY) for k,d in CARDS.items()}
    probes,expected={},{}
    for row,variants in PROBES.items():
        (field,)=db.execute("""SELECT coalesce(serial_number_normalized,'') FROM source_records
                               WHERE source_page=? AND source_row_number=?""",(PAGE,row)).fetchone()
        for i,(name,exact,agrees) in enumerate(variants):
            key=f"{row}/{i}"
            probes[key]=NameProbe(tuple(name.split()),field,exact)
            expected[key]=agrees
    hits=scan_name_leads(archive,probes)
    assert {k:tuple((m.name,m.entry_code,m.digit_differences) for m in v) for k,v in hits.items()}==expected


def documents():
    idx,army,tech,code=official()
    docs=[dict(index_doc(idx,P,PAGE,12,BOX),locator="Printed p. 399, rows 12–22 and 25–30; Box 658"),
          dict(index_doc(idx,P,398,32,657),key=P+"rohrbaugh-index",locator="Printed p. 398, row 32; separate Box 657 filing"),
          dict(army,key=P+"army",locator="Exact-field and bounded name comparisons; protected fields withheld"),
          dict(tech,key=P+"tech",locator="Images 45–46; Army intake date and civilian category fields")]
    docs.extend(dict(code,key=P+f"code{i}",stable_url=code["stable_url"]+f"#page={i}",
                     locator=f"Physical image {i}, visually checked civilian occupational groups") for i in (170,173,174,304))
    for key,url,title,author,repo,date,locator,grade in (
        ("caltech42","https://campuspubs.library.caltech.edu/83/01/1942.pdf#page=34","Bulletin of the California Institute of Technology: Interim Catalogue, January–July 1942","California Institute of Technology","Caltech Library","1942","Printed p. 32, PDF image 34; Harvard, Caltech and Huntington titles; addresses not transcribed",B),
        ("caltech41","https://campuspubs.library.caltech.edu/25/1/1941.pdf#page=34","Bulletin of the California Institute of Technology, 1941","California Institute of Technology","Caltech Library","1941","Physical image 34, faculty appointment directory",B),
        ("cia-career","https://www.cia.gov/readingroom/docs/the%20central%20intelligence%20%5B15369853%5D.pdf#page=29","Zendebad, Shah! (CIA historical study)","CIA History Staff","CIA Reading Room",None,"C01267813, physical image 29; biographical paragraph, earlier teaching and OSS service only",B),
        ("times","https://www.latimes.com/archives/la-xpm-2000-jun-11-me-39909-story.html","Kermit Roosevelt; Arranged Iran Coup","Times staff and wire reports","Los Angeles Times","2000-06-11","Obituary opening, second biographical paragraph; describes Harvard teaching at OSS entry, not corroborated for that date",C),
        ("quentin","https://docs.daviecountync.gov/weblink/1/edoc/122032/07-July-Mocksville%20Enterprise.pdf#page=19","Follow in TR’s Footsteps",None,"The Mocksville Enterprise; Davie County digital archive","1941-07-18","Printed p. 2, physical image 19; photograph caption, 33d Field Artillery, rank and Fort Devens",C),
        ("loc","https://www.loc.gov/collections/naxi-manuscripts/articles-and-essays/quentin-roosevelt/","Quentin Roosevelt","Library of Congress","Library of Congress",None,"Harvard thesis, graduation and Army chronology",B),
        ("entry210","https://www.archives.gov/iwg/declassified-records/rg-226-oss/entry-210.pdf","Records of the Office of Strategic Services: Entry 210","National Archives and Records Administration","National Archives and Records Administration",None,"RG 226, WN#09908, WN#09912 and WN#18751; later wartime records for Quentin Roosevelt",A),
        ("opm","https://www.govinfo.gov/content/pkg/GOVPUB-PR32_400-008eb0c3ba581297b9bd36ebe60171c7/html/GOVPUB-PR32_400-008eb0c3ba581297b9bd36ebe60171c7.htm","Defense: Official Weekly Bulletin of Defense Agencies, vol. 2, no. 39","Office for Emergency Management","U.S. Government Printing Office; GovInfo","1941-09-30","Printed p. 22, Purchases Division organization; named consultant Elmo Roper",A),
        ("handbook","https://www.govinfo.gov/content/pkg/GOVPUB-PR32_400-272047ac9380087c028e8ef11451a17f/pdf/GOVPUB-PR32_400-272047ac9380087c028e8ef11451a17f.pdf#page=71","OEM Handbook","Office for Emergency Management","U.S. Government Printing Office; GovInfo","1942","Printed p. 69, concluding staff list for the Coordinator of Information",A),
        ("war","https://www.governmentattic.org/58docs/WarRptOSSvolI_1947_1976.pdf#page=52","War Report of the OSS, Volume I","Strategic Services Unit, War Department","Official wartime agency report; GovernmentAttic FOIA copy","1947","Printed p. 31, physical image 52; COI unit establishment and Roper’s loan to the Office of Facts and Figures",A),
        ("cornell","https://ropercenter.cornell.edu/pioneers-polling/elmo-roper","Elmo Roper","Roper Center for Public Opinion Research","Cornell University",None,"Career paragraphs; 1940 polling, later wartime affiliations and recruitment by Donovan",B),
        ("fortune","https://fraser.stlouisfed.org/docs/historical/morgenthau/morgenthau-diaries-0952.pdf#page=37","Henry Morgenthau Jr. Diaries, book 673, November 4, 1943","U.S. Treasury Department","Franklin D. Roosevelt Presidential Library; FRASER","1943-11-04","Memo footnote, physical image 37, printed diary p. 31; credits Roper’s firm with the 1941 Fortune surveys",A),
        ("time","https://content.time.com/time/subscriber/article/0%2C33009%2C884349%2C00.html","National Affairs: High Strategist",None,"TIME","1941-08-04","Open portion of article; names Fortune Survey’s Roper among Donovan’s first COI assistants",C),
        ("mack","https://www.archives.gov/files/research/jfk/releases/2022/104-10165-10141.pdf","London OSS Personnel Roster","Office of Strategic Services","National Archives and Records Administration","1944–1945","JFK record 104-10165-10141, Mack A. Roper entry; protected field withheld",A),
    ):
        docs.append(source(P+key,url,title,author,repo,date,locator,grade))
    return docs


def roles(row):
    if row==KERMIT:
        return [
            result("caltech","California Institute of Technology","Instructor in History","employment","high",B,
                   "From 1939; listed in the January–July 1942 interim catalog; end date not given",EARLY,
                   "Caltech’s January–July 1942 catalog lists Kermit Roosevelt Jr. as an instructor in history, an appointment dating from 1939.",
                   "The catalog supports a named earlier employer. Neither it nor the institutional biography proves the role was immediately before OSS or establishes a 1941 end date.",
                   ("caltech42","caltech41"),("cia-career",),start="1939",field="named",location=("Pasadena","California","United States")),
            result("harvard","Harvard University","Assistant in History","employment","high",B,
                   "Academic years; listed as 1937–1939 in the 1942 catalog",EARLY,
                   "His faculty biography documents an assistantship in history at Harvard University from 1937 to 1939.",
                   "This is a specific academic appointment, distinct from his Harvard degree. It does not verify a separate later Harvard job immediately before OSS.",
                   ("caltech42",),start="1937",end="1939",field="named",location=("Cambridge","Massachusetts","United States")),
            result("huntington","Huntington Library","Assistant in Research","professional_affiliation","high",B,
                   "From 1940, as listed in the January–July 1942 catalog; relation to departure unknown",EARLY,
                   "The 1942 Caltech faculty biography also names him as an Assistant in Research at the Huntington Library from 1940.",
                   "The title is documented alongside the Caltech appointment. The notice does not specify a separate payroll, full-time work or when either appointment ended.",
                   ("caltech42",),start="1940",location=("San Marino","California","United States")),
        ]
    if row==QUENTIN:
        return [result("artillery","33d Field Artillery","Second lieutenant","military_assignment","high",C,
                       "Documented at Fort Devens by July 18, 1941; assignment dates not stated",EARLY,
                       "A July 1941 photograph caption identifies the newly graduated Quentin Roosevelt as a second lieutenant in the 33d Field Artillery at Fort Devens.",
                       "This unit precedes his separate later OSS records. The caption does not establish the unit’s organizational subtype or whether it was his last pre-OSS posting.",
                       ("quentin",),("loc","entry210"),location=("Fort Devens","Massachusetts","United States"))]
    if row==ELMO:
        return [
            result("firm","firm of Elmo Roper","Polling firm principal and public-opinion researcher","self_employment","high",B,
                   "Firm documented in 1940–1941; exact corporate style and end date unresolved",EARLY,
                   "Cornell documents his polling organization in 1940; a Treasury memorandum credits his firm with the 1941 Fortune Survey.",
                   "Fortune published the survey; this does not prove it employed Roper. Wartime federal roles intervene in the chronology, so the polling firm is not labeled an immediate OSS predecessor.",
                   ("cornell","fortune"),("time",),start="1940"),
            result("opm","Office of Production Management","Purchases Division consultant","government_assignment","high",A,
                   "Named on September 30, 1941; duration and appointment basis unknown",EARLY,
                   "The September 30, 1941, federal defense bulletin lists Elmo Roper as a consultant to the Office of Production Management’s Purchases Division.",
                   "This dated appointment may overlap with his COI work. The bulletin does not establish pay, tenure or a direct transfer to OSS.",
                   ("opm",),("time",),location=("Washington","District of Columbia","United States")),
            result("coi","Coordinator of Information","Deputy Coordinator","government_assignment","high",A,
                   "COI engagement documented in 1941; listed as deputy in the 1942 OEM handbook",EARLY,
                   "A 1942 government handbook lists Roper as a Deputy Coordinator of Information. The official war report describes his earlier work in the Coordinator’s Office.",
                   "The title is for COI. The office preceded OSS, but institutional succession does not demonstrate his personal transfer or date of entry into formal OSS.",
                   ("handbook","war"),("time",),location=("Washington","District of Columbia","United States")),
            result("off","Office of Facts and Figures","Loaned survey-research staff member","government_assignment","high",A,
                   "Loan follows formation of OFF on October 24, 1941; loan dates not given",EARLY,
                   "The official war report records that Donovan made Roper available on loan after transferring a research unit to the Office of Facts and Figures.",
                   "A loan is not a permanent personnel transfer. The report does not date a return to COI or show which specific assignment immediately preceded OSS.",
                   ("war",),location=("Washington","District of Columbia","United States")),
        ]
    if row not in CARDS:
        return []
    date_code,occ,_,page,label=CARDS[row]
    date=historical_entry_date(date_code)
    grade,basis=("high",EARLY) if row==ROOF else ("medium",OPEN)
    return [
        result("army","U.S. Army","Army entry (unit unknown)","military_assignment",grade,A,
               "Army intake date",basis,f"The exact Army card dates entry to {date}.",
               "Army entry does not name the first unit or establish OSS timing.",("army","tech"),start=date),
        result(None,None,label,"student" if occ=="992" else "unknown",grade,A,
               "Civilian category at Army intake",basis,f"The exact Army card lists civilian category {occ}: {label}.",
               "The code is not an independent school, degree, employer or named job record.",("army",f"code{page}")),
    ]


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("A review cannot end before it begins.")
    verify(db,archive)
    orgs=[existing_org(db,P+key,oid) for key,oid in (
        ("army",ARMY_ID),("caltech","0d0f9ed1-c7cd-5006-a408-18a520a27607"),
        ("harvard","45ddf347-21c6-59f5-a8ae-517418adf941"),("firm","a195519d-3f15-5e94-873e-d86860fc4920"),
        ("opm","68d72760-88d8-5d06-a8b2-598b571bb6a8"),("coi","70915c6a-2d7e-51e7-b1c5-55de6a714851"),
        ("off","567ed37c-b0f6-55ab-b481-eee672f82a16"))]
    orgs.extend([
        dict(key=P+"artillery",canonical_name="33rd Field Artillery (1941)",historical_name="33d Field Artillery",
             sector="military",organization_type="U.S. Army unit",country="United States",
             normalization_notes="The 1941 caption identifies the unit but does not specify its organizational subtype."),
        dict(key=P+"huntington",canonical_name="Huntington Library",historical_name="Huntington Library",
             sector="academia_and_research",organization_type="research library",city="San Marino",
             state_or_region="California",country="United States",
             normalization_notes="Name as found in the 1942 Caltech catalog; affiliation is distinct from Caltech employment."),
    ])
    cases={}
    for r,(name,_,_,baseline,n,identity,status,assessment,follow,refs) in ROWS.items():
        keys=(*refs,"army") if r in CARDS or r in PROBES or r in NO_HIT else refs
        cases[r]=(name,BOX,baseline,n,identity,status,None,assessment,f"Box 658: {follow}",keys,roles(r))
    b=assemble(db,started,completed,documents(),orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE,access_date=DATE)
    ids={int(a["key"].rsplit("-",1)[1]):a["person_id"] for a in b["research_attempts"]}
    for a in b["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        a.update(query_variant_type="box658_documentary_review",
                 query_text=f"{cases[r][0]}: original printed row; Army or prior identity review; " +
                    ("; ".join(cases[r][9]) or "check earlier role and retained archival candidates"),
                 rejection_reasons=cases[r][7],candidate_sources_rejected=int(r in {RONCOLI,RONDEAU,ROOK,EDWARD,HELEN,ROORBACH,ROOS,KERMIT,EUGENE,MACK,MARY}))
    # Correct the previous public hypotheses in place. Do not leave a
    # competing unqualified predecessor or invent a separate named employer.
    for row,aff,claim in ((KERMIT,"kermit-roosevelt-caltech","kermit-roosevelt-caltech-immediate"),
                          (ELMO,"elmo-roper-organization-b819","elmo-roper-organization-claim-b819")):
        new=P+f"{row}-1"
        next(a for a in b["affiliations"] if a["key"]==new)["key"]=aff
        next(c for c in b["claims"] if c["key"]==new+"-claim").update(key=claim,affiliation_key=aff)
    b["claims"].append(dict(key="kermit-roosevelt-caltech-last-civilian",person_id=ids[KERMIT],
        affiliation_key="kermit-roosevelt-caltech",claim_type="last_civilian_pre_service",
        claim_text="The last appointment immediately before Kermit Roosevelt Jr.’s OSS service is not established.",
        evidence_paraphrase="Caltech lists its own appointment plus concurrent Huntington work in 1942. A later obituary instead places Roosevelt at Harvard when he joined OSS, without supplying a later Harvard appointment date.",
        identity_match_assessment=KERMIT_MATCH,
        temporal_assessment="The primary source places Harvard in 1937–1939. Neither source documents the last dated transition into OSS.",
        source_quality=B,claim_confidence="conflicting",publication_status="conflicting",
        match_notes="Both accounts are retained; no later Harvard employment, last civilian employer or immediate affiliation is published as fact.",
        sources=[dict(source_key=P+"caltech42",support_type="context_only"),
                 dict(source_key=P+"times",support_type="context_only")]))
    b["claims"].append(dict(key="identity-elmo-roper-b819",person_id=ids[ELMO],claim_type="identity",
        claim_text="The Elmo Roper listed in the personnel index is the polling researcher documented with Donovan’s Coordinator of Information.",
        evidence_paraphrase=ROPER_MATCH,identity_match_assessment=ROPER_MATCH,
        temporal_assessment="COI and the 1941–1942 federal duties are documented; the exact transition into formal OSS remains unverified.",
        source_quality=A,claim_confidence="high",publication_status="published",
        match_notes="The contemporaneous title of Deputy Coordinator belongs to COI. It is not treated as proof of the same office in formal OSS.",
        sources=[dict(source_key=P+k) for k in ("index","handbook","war","cornell")]))
    for r in (RONCOLI,RONDEAU,ROOK,ROORBACH,ROOS,EUGENE):
        match,follow=ROWS[r][7:9]
        evidence=[dict(source_key=P+"index",locator_override=f"Printed p. 399, row {r}"),dict(source_key=P+"army")]
        if r==ROORBACH:
            evidence.append(dict(source_key=P+"rohrbaugh-index"))
        b["claims"].append(dict(key=f"{P}candidate-{r}",person_id=ids[r],claim_type="identity",claim_text=match,
            evidence_paraphrase=match,identity_match_assessment="Unconfirmed alternative; no job, alias or unit transferred.",
            temporal_assessment="An observation attached to a candidate is not a proven timeline for the indexed person.",
            match_notes=follow,source_quality=A,claim_confidence="low",publication_status="withheld_low_confidence",sources=evidence))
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
