"""Check the 22 Box 665 filings and replay their reviewed evidence."""

import argparse
from contextlib import closing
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
from scripts.generate_batch1388_box652_closeout import A, B, EARLY, ENTRY, OPEN
from scripts.generate_batch1399_box663_closeout import revise

DATE, BOX, P = "2026-12-05", 665, "b1401-box665-"
OUT = ROOT / f"research/evidence-box665-closeout_batch-1401_{DATE}.json"
REVIEWER = "Before OSS: Box 665 London careers, radio and Army evidence"
U, F, H, PR = "unresolved","confirmed","high_confidence","probable"
X, ID, DOC, OCC = "conflicting_sources","needs_identity_review","documented_prewar_employer_found","occupation_only_found"
RUBY, RUCKER, RUDAS, RUDD, RUDDOCK, RUDER, ERYL, JACK, RUESCH = ((403,r) for r in (2,4,6,8,11,14,16,17,21))
RODD=(396,46)
SHARED_REVIEW_GROUP="review-b1401-rudd-rodd"
CARDS={RUBY:("141042","907","12","23",None),RUDAS:("110343","074","22","N4","Store buyer or department head category"),
       RUDER:("070443","105","16","95","General office clerk category"),RUESCH:("220642","027","08","O2","Social or welfare worker category")}
SHORT={(402,46),(403,5),RUDD,(403,20)}
MISSES=SHORT|{(403,1)}
RUDLIN_MATCH=("The 1946 State Department register identifies Eryl J. Rudlin by the distinctive name, explicitly dates OSS analyst service "
              "to 1943–1945, and records her transfer at grade P-3, the grade printed in this filing. The 1941 letter confirms the spelling "
              "in a separate contemporary source, not her workplace.")
RUDDOCK_MATCH=("The CIA historical register names Merritt K. Ruddock in wartime OSS. Two contemporary radio publications identify "
               "the same distinctive name at Mutual Broadcasting System; its announcement also identifies WRNL and Harvard. "
               "An unnumbered name-only Army card does not establish his personal commission sequence.")
JACK_MATCH=("The family obituary explicitly links Jack Marlin Rudolph's full name, Army rank of major, and OSS service to his Purdue "
            "training and work at Kimberly-Clark. The Army nominal lead has a different birth cohort and state and is not used.")
RUCKER_MATCH=("The National Park Service identifies the junior name, Army background and June 1942 move from Fort Benning into OSS. "
              "The same account later uses the lieutenant colonel grade; no exact pre-OSS regiment or commission date appears.")
ROWS={
 (402,46):("Christopher Rubio","SP 1C",ARCHIVE,3,U,ARCHIVE,"The comparison-only shorter field and literal Army name miss. This bulk file cannot settle a naval specialist-grade filing.","Request the Navy muster or signed appointment and earlier employment history.",()),
 (403,1):("Howard L Ruble","PVT",ARCHIVE,4,U,ARCHIVE,"The exact unshared field and initialized-name Army comparison both miss. No observed dated workplace bridges the filing.","Inspect original Army and OSS records before applying a similarly spelled occupation.",()),
 RUBY:("Theobald J Ruby","S SGT",ARCHIVE,4,F,TEMPORAL,"An exact unshared field and name date Army intake to October 14, 1942. Civilian code 907 was not verified in the inspected civilian guide and is not interpreted using a military specialty glossary.","Look for the original civilian occupation line and orders connecting Army intake to OSS.",("code174",)),
 (403,3):("Ellen T Rucker","CAF-4",ARCHIVE,4,U,ARCHIVE,"The literal Army and wartime-work comparison did not attach this civilian filing to a prior employer; no link to Lucius Rucker is established.","Find the CAF appointment and signed earlier work history.",()),
 RUCKER:("Lucius O Rucker Jr.","LT COL","completed",4,H,"completed",RUCKER_MATCH,"Find his earlier military appointment and unit orders if available; no civilian employer inferred.",("nps",)),
 (403,5):("Scott Ruckman","2D LT",ARCHIVE,4,U,ARCHIVE,"A comparison-only shorter field and the literal Army name miss, which does not exclude commissioned service.","Request a commission, branch corroboration and civilian employment or school record.",()),
 RUDAS:("Joseph Rudas","T-3",ARCHIVE,4,F,TEMPORAL,"The exact field validates March 1943 intake and a store buyer or department head category. Other records bearing the common given name cannot name the indexed worker's store.","Find a pre-service workplace and original transfer order, keeping independently dated namesakes separate.",("code171",)),
 (403,7):("Irving G Rudd","P-6",ARCHIVE,4,U,ARCHIVE,"No inspected literal-name military or prewar employer record identifies this professional-grade filer. The grade does not establish a profession.","Check signed application and civilian work history, not the unrelated Rudd military filings.",()),
 RUDD:("John B Rudd","1ST LT",X,4,"conflicting",X,"The shorter printed field also occurs in the John B. Rodd filing, with a different grade, spelling, box and location. Its comparison-only form misses the Army file; two literal-name results are unbridged.","Pull both original jackets and commission records; no occupation or service from either nominal card is attributed.",("peer",)),
 (403,9):("Paul V Rudden","",ARCHIVE,4,U,ARCHIVE,"No literal Army hit or corroborated prior appointment supported the ungraded entry.","Find the signed name and civilian duties in the appointment paperwork.",()),
 (403,10):("Roscoe Ruddle","",ARCHIVE,4,U,ID,"One literal Army name is a late-war entry with no field to compare; it does not identify an earlier role of the person in this ungraded filing.","Inspect a signed file for a corroborating birth cohort or transfer date.",()),
 RUDDOCK:("Merritt K Ruddock","1ST LT",DOC,4,H,DOC,RUDDOCK_MATCH,"Locate the Army commission, start of OSS work and actual dates of the station and network contracts.",("cia","broadcasting","may","june","radio-index")),
 (403,12):("Ann B Ruddy","CAF-2",ARCHIVE,4,U,ARCHIVE,"No literal Army name or independently corroborated prior civilian appointment links to the CAF-2 filing.","Request the original application and prior employer statement.",()),
 (403,13):("Ellen M Rudebeck","",ARCHIVE,4,U,ARCHIVE,"No bounded exact-name Army result or contemporary source established a workplace for this filer.","Use a signed name variant, appointment and work history to disambiguate any future lead.",()),
 RUDER:("Carl E Ruder","PVT",ARCHIVE,6,F,TEMPORAL,"The exact field distinguishes the April 1943 record from an initialized-name Ohio candidate. The accepted card places him in a general office clerk category only.","Find the earlier office and organization and the original OSS transfer date.",("code171",)),
 (403,15):("Joanna V Rudis","CAF-4",ARCHIVE,4,U,ARCHIVE,"No literal Army result or reliable earlier employment evidence was linked to the indexed spelling.","Check the CAF appointment and signed name variants rather than assigning a similarly spelled person.",()),
 ERYL:("Eryl Rudlin","P-3",ARCHIVE,4,F,OCC,RUDLIN_MATCH,"Find the names of the newspaper syndicate, the prison employer and the professor; verify the 1934–1943 interval rather than inferring a last employer.",("rudlin-register","letter","roundtable","francis-a","francis-b")),
 JACK:("Jack M Rudolph","MAJ",DOC,4,H,"verified_employer_found",JACK_MATCH,"Request the Purdue degree list and company appointment papers; distinguish his prewar job title from the postwar paper chemist and plant engineer roles.",("obit","purdue-guide")),
 (403,18):("Selna Rudy","CAF-5",ARCHIVE,4,U,ARCHIVE,"No initialized or literal Army match or dated pre-OSS workplace was attached to the printed Selna spelling.","Check the signed first name and civilian application. Preserve the original spelling pending evidence.",()),
 (403,19):("Walter H Ruef","PFC",ARCHIVE,4,U,ARCHIVE,"No literal initialized-name Army hit or independent check links earlier work to the unnumbered grade.","Find the original Army field and earlier employer; keep the Rueff and Ruesch filings distinct.",()),
 (403,20):("William F Rueff","1ST LT",ARCHIVE,4,U,ID,"A shorter-field comparison misses. One literal-name Army result lacks an exact private identifier or commission bridge.","Use a signed commission and original identifier before assigning Army or civilian history.",()),
 RUESCH:("Fritz Ruesch","CPL",ARCHIVE,4,F,TEMPORAL,"The exact field validates June 1942 Army intake and a broad social/welfare category. The occupation code names no agency, institution or particular role.","Request the original intake and OSS dates and a named welfare organization if the file supplies it.",("code171",)),
}


def verify(db,path):
    printed=db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),archive_location
        FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert printed==[(*k,*v[:2],"","230/86/39/06") for k,v in ROWS.items()]
    peer=db.execute("""SELECT b.source_page,b.source_row_number,b.display_name,b.box_number FROM source_records a
        JOIN source_records b ON a.serial_number_normalized=b.serial_number_normalized AND a.source_record_id<>b.source_record_id
        WHERE a.source_page=? AND a.source_row_number=?""",RUDD).fetchall()
    assert peer==[(*RODD,"John B Rodd",653)]
    groups=db.execute("""SELECT p.possible_duplicate_group IS NOT NULL, (SELECT count(*) FROM person_entities q
        WHERE q.possible_duplicate_group=p.possible_duplicate_group) FROM person_entities p
        JOIN person_source_links l USING(person_id) JOIN source_records s USING(source_record_id)
        WHERE (s.source_page,s.source_row_number) IN ((?,?),(?,?))""",(*RUDD,*RODD)).fetchall()
    assert groups==[(1,1),(1,1)], "Do not reassign a group with additional members."
    index,review=plan(db,402,403,True)
    selected={k:v for k,v in review.items() if (v["page"],v["row"]) in ROWS}
    assert {(v["page"],v["row"]) for v in selected.values()}==set(CARDS)|MISSES
    assert {(v["page"],v["row"]) for v in selected.values() if v["comparison_basis"]!="exact_eight_digit"}==SHORT
    assert {(v["page"],v["row"]) for v in selected.values() if v["shared_identifier"]}=={RUDD}
    found={}
    for c in _verified_scan(path,index,ARMY_BULK_SHA256)[0]:
        if v:=selected.get((c.source_record_id,c.person_id)):
            k=v["page"],v["row"]
            assert k not in found and c.card_layout==ENTRY and c.alignment=="name_agrees"
            found[k]=(c.entry_date_code,c.occupation_code,c.birth_year_code,c.nativity_code)
    assert found=={k:v[:4] for k,v in CARDS.items()}
    observed={}
    for pg,row,last,first,mi,suffix,field in db.execute("""SELECT source_page,source_row_number,last_name,first_name,middle_name_or_initial,suffix,
        serial_number_normalized FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)):
        observed[f"{pg}-{row}"]=NameProbe(tuple(_tokens(" ".join(filter(None,(last,first,mi,suffix))))),field or "",True)
    hits=scan_name_leads(path,observed)
    assert {k:len(v) for k,v in hits.items() if v}=={"403-2":1,"403-6":1,"403-8":2,"403-10":1,"403-11":1,"403-14":2,
                                                     "403-17":1,"403-20":1,"403-21":1}
    r,=hits["403-17"]
    assert (r.entry_code,r.birth_year_code,r.nativity_code)==("191140","19","53")


def documents():
    idx,army,tech,code=official()
    docs=[dict(index_doc(idx,P,pg,rows[0],BOX),key=P+f"index{pg}",locator=f"Printed p. {pg}, rows {rows[0]}–{rows[1]}; Box 665")
          for pg,rows in ((402,(46,46)),(403,(1,21)))]
    docs += [dict(docs[1],key=P+"index"),dict(index_doc(idx,P,396,46,653),key=P+"peer"),
             dict(army,key=P+"army",locator="Exact protected fields and bounded nominal comparison; no private fields reproduced"),
             dict(tech,key=P+"tech",locator="Physical images 45–46: entry and civilian occupation fields")]
    for pg,label in ((171,"social/welfare, store buyers and general office clerk categories"),(174,"civilian classification skips from 9-05 to 5-08 and 9-09; no verified 9-07 label")):
        docs.append(dict(code,key=P+f"code{pg}",stable_url=code["stable_url"]+f"#page={pg}",locator=f"Physical image {pg}: {label}"))
    for k,url,title,by,repo,date,loc,quality in (
        ("rudlin-register","https://archive.org/stream/registercontaini1946unit/registercontaini1946unit_djvu.txt","Register of the Department of State, 1946","U.S. Department of State","Government Printing Office / Internet Archive","1946-12-01","Printed p. 396, Eryl J. Rudlin: London education and work; OSS dates and October 1945 P-3 transfer",A),
        ("letter","https://www.raabcollection.com/literary-autographs/einstein-12-20-41","Albert Einstein to Eryl Rudlin","Albert Einstein","The Raab Collection digital facsimile","1941-12-20","Original letter showing recipient's name; not evidence of a job",A),
        ("roundtable","https://www.parliament.uk/about/living-heritage/evolutionofparliament/legislativescrutiny/parliament-and-empire/collections1/collections2/1931-round-table-conference/1931-indian-round-table-conference1/","1931 Indian Round Table Conference",None,"UK Parliament",None,"Conference series and Indian delegates; institutional context only",B),
        ("francis-a","https://www.fhs-nw1.org.uk/about-us/history/","Founded in 1878",None,"Francis Holland Regent’s Park",None,"Original school and early location; institutional context only",B),
        ("francis-b","https://www.fhs-sw1.org.uk/about-us/established-in-1881/","Our History: Established in 1881",None,"Francis Holland Sloane Square",None,"Distinct London school also existed; campus not identified by government register",B),
        ("nps","https://www.nps.gov/articles/transforming-prince-william-forest-park-into-military-camps.htm","Transforming Prince William Forest Park into Military Camps",None,"National Park Service",None,"June 1942 Fort Benning-to-OSS move; footnote 43 and later recognition at lieutenant colonel grade",A),
        ("cia","https://www.cia.gov/resources/csi/static/CIA-Under-Harry-Truman-CIA-Documents-1994-FrontMatter.pdf#page=35","The CIA Under Harry Truman: Persons Mentioned","Michael Warner, editor","CIA Center for the Study of Intelligence","1994","Printed p. xxxviii: Merritt K. Ruddock, wartime OSS",A),
        ("broadcasting","https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1941/1941-12-22-BC.pdf#page=18","Broadcasting, December 22, 1941",None,"Broadcasting / World Radio History","1941-12-22","PDF image 18, New MBS Analyst: Mutual, WRNL and Harvard",C),
        ("may","https://www.worldradiohistory.com/Archive-Radio-Guide/1942/Movie-Radio-Guide-1942-05-23.pdf#page=19","Movie-Radio Guide, May 23, 1942",None,"Movie-Radio Guide / World Radio History","1942-05-23","PDF image 19: Merritt Ruddock’s scheduled Mutual news broadcasts",C),
        ("june","https://www.worldradiohistory.com/Archive-Radio-Guide/1942/Movie-Radio-Guide-1942-06-06.pdf#page=17","Movie-Radio Guide, June 6, 1942",None,"Movie-Radio Guide / World Radio History","1942-06-06","PDF image 17: Merritt Ruddock’s Mutual news broadcasts; no payroll end date",C),
        ("radio-index","https://www.worldradiohistory.com/BOOKSHELF-ARH/Business/Encyclopedia-of-American-Radio.pdf#page=495","Encyclopedia of American Radio",None,"World Radio History digital copy",None,"Printed p. 489: retrospective gives WRNI, not the call sign printed in the 1941 trade notice","D_correlative_or_secondary"),
        ("obit","https://www.dignitymemorial.com/obituaries/springfield-il/jack-rudolph-11459637","Jack Marlin Rudolph obituary",None,"Boardman-Smith Funeral Home / Dignity Memorial","2008-01-17","Biographical paragraph: Purdue, earlier Kimberly-Clark work and later Army service; postwar titles not backdated",C),
        ("purdue-guide","https://collections.lib.purdue.edu/fa/pdf/msp158_pu_com_prog.pdf#page=6","Purdue University commencement programs and invitations",None,"Purdue University Archives and Special Collections","2017-08-03","PDF image 6, Box 2, folders 6–9; commencement-series pointer, not evidence of Rudolph's attendance",B),
    ):
        docs.append(source(P+k,url,title,by,repo,date,loc,quality))
    return docs


def roles(k):
    if k in CARDS:
        raw,code,_,_,label=CARDS[k]; date=historical_entry_date(raw)
        roles_=[result("army","U.S. Army","Army entry; first unit unknown","military_assignment","high",A,
                       "Date recorded on exact-match Army entry",OPEN,
                       f"The matching exact unshared Army field and name date entry to {date}.",
                       "Individual OSS entry and the first Army unit have not been established.",("army","tech"),start=date)]
        if label:
            roles_.append(result(None,None,label,"unknown","medium",A,"Civilian category recorded at intake",OPEN,
                     f"The Army record gives civilian category {code}: {label}.",
                     "No employer, payroll record or named institution is identified.",("army","code171")))
        return roles_
    if k==ERYL:
        return [
            result("francis","Francis Holland School","Pupil; graduated","student","high",A,"Graduation year and London campus not specified",EARLY,
                   "The State Department register identifies earlier graduation from Francis Holland School in London.",
                   "The register does not select the London campus, name a workplace or identify an employment relationship.",
                   ("rudlin-register",),("francis-a","francis-b"),location=("London",None,"United Kingdom")),
            result("lse","London School of Economics","Student","student","high",A,"Attended 1926–1930; degree not stated",EARLY,
                   "The register places Rudlin at the London School of Economics from 1926 to 1930.",
                   "Attendance and dates are stated, not a degree or employment.",("rudlin-register",),start="1926",end="1930",location=("London",None,"United Kingdom")),
            result(None,None,"Assistant to a newspaper syndicate’s advertising manager","employment","high",A,"Recorded in 1931; syndicate unnamed",EARLY,
                   "The register describes advertising-assistant work with an unnamed newspaper syndicate in 1931.",
                   "The source does not identify the syndicate or the position's exact dates.",("rudlin-register",),field="unnamed",start="1931"),
            result("delegation","Indian delegation, Indian Round Table Conference","Research assistant to the Indian delegation","professional_affiliation","high",A,
                   "London, 1931–1932",EARLY,"The register describes research assistance to the Indian delegation at the London conference in 1931–1932.",
                   "This is a documented affiliation. The host institution is not inferred to have employed her.",("rudlin-register",),("roundtable",),
                   start="1931",end="1932",location=("London",None,"United Kingdom")),
            result(None,None,"Assistant to the chief social-work organizer","employment","high",A,"London boys’ prison, 1932; formal employer unnamed",EARLY,
                   "Her biography describes 1932 work assisting the organizer at a boys’ prison in London.",
                   "The facility is described but not identified beyond the wording of the register; the employer is not assigned.",
                   ("rudlin-register",),field="unnamed",start="1932",location=("London",None,"United Kingdom")),
            result(None,None,"Research assistant to a professor","employment","high",A,"1932–1934; professor and institution unnamed",EARLY,
                   "The register reports research work for an unnamed professor in 1932–1934.",
                   "No university, sponsor, payroll or job during the gap before OSS is established.",("rudlin-register",),field="unnamed",start="1932",end="1934"),
        ]
    if k==JACK:
        return [result("purdue","Purdue University","Chemical engineering student; graduated","student","medium",C,"Before joining Kimberly-Clark; graduation year not verified",EARLY,
                       "The obituary identifies a chemical engineering degree from Purdue before his industry work.",
                       "The university archive lists contemporary commencement files but the individual degree record has not been verified.",
                       ("obit",),("purdue-guide",))]
    if k==RUDDOCK:
        return [result("harvard","Harvard University","Student; graduated","student","medium",C,"Graduation reported by December 1941; year and degree unknown",EARLY,
                       "The contemporary Broadcasting notice describes Ruddock as a Harvard graduate.",
                       "The notice does not identify the degree or graduation year; no Harvard employment is inferred.",("broadcasting",))]
    return []


def build(db,path,started,completed):
    verify(db,path)
    known={"army":ARMY_ID,"harvard":"45ddf347-21c6-59f5-a8ae-517418adf941","purdue":"8040e35f-6c27-5b7d-90ac-c15718c3ebfb"}
    for k,stable in (("rucker","lucius-rucker-us-army-b826"),("mbs","merritt-ruddock-mbs-b826"),("wrnl","merritt-ruddock-wrnl-b826"),
                     ("kimberly","jack-rudolph-kimberly-clark-b826")):
        known[k],=db.execute("SELECT organization_id FROM affiliations WHERE affiliation_id=?",(_stable_id("affiliation",stable),)).fetchone()
    orgs=[existing_org(db,P+k,v) for k,v in known.items()]
    for k,name,kind,sector,note in (
        ("francis","Francis Holland School (London; campus unspecified)","school","academia_and_research","Register does not distinguish the two London campuses."),
        ("lse","London School of Economics","university","academia_and_research","Named institution; attendance not employment."),
        ("delegation","Indian delegation, Indian Round Table Conference","conference delegation","federal_government","Historical 1931–1932 delegation, not a named employer or a modern successor."),
    ):
        orgs.append(dict(key=P+k,canonical_name=name,historical_name=name,organization_type=kind,sector=sector,
                         city="London",country="United Kingdom",normalization_notes=note))
    b=None; ids={}
    variants={ERYL:["Eryl J. Rudlin"],JACK:["Jack Marlin Rudolph"]}
    for pg in (402,403):
        cases={r:(name,BOX,old,n,i,status,variants.get((p,r)),match,f"Box 665: {follow}",("army",*refs),roles((p,r)))
               for (p,r),(name,_,old,n,i,status,match,follow,refs) in ROWS.items() if p==pg}
        got=assemble(db,started,completed,documents(),orgs,cases,prefix=P,reviewer=REVIEWER,page=pg,access_date=DATE)
        # Page 402 contributes one attempt and one person update, but no roles.
        for a in got["research_attempts"]:
            row=int(a["key"].rsplit("-",1)[1]); k=pg,row; ids[k]=a["person_id"]
            a.update(key=f"{P}attempt-{pg}-{row}",query_variant_type="box665_documentary_review",
                     query_text=f"{cases[row][0]}: Army exact field, literal names and earlier work; "+"; ".join(cases[row][9]),
                     candidate_sources_rejected=int(k in {RUDD,RUDDOCK,(403,10),RUDER,JACK,(403,20)}),rejection_reasons=ROWS[k][6])
        if b is None: b=got
        else:
            for field in ("research_attempts","person_updates","affiliations","claims"):
                b[field].extend(got[field])
    revise(db,b,"lucius-rucker-us-army-b826","affiliation-lucius-rucker-army-b826","rucker",RUCKER_MATCH,
           "Rucker was a career U.S. Army officer and paratrooper before his June 1942 move from Fort Benning to OSS duties.",
           "Fort Benning is the documented point of departure, not an independently identified regiment or a dated posting order.",
           ("nps",),prefix=P,city="Fort Benning",state_or_region="Georgia",country="United States")
    revise(db,b,"merritt-ruddock-mbs-b826","affiliation-merritt-ruddock-mbs-b826","mbs",RUDDOCK_MATCH,
           "Mutual Broadcasting System announced Merritt Ruddock as a new analyst in December 1941. Contemporary schedules still list him in May and June 1942.",
           "Scheduled broadcasts are not a contract or a payroll end date. No dated OSS transfer is inferred.",("broadcasting","may","june"),("cia",),
           prefix=P,start_date=None,date_precision="Announced December 22, 1941; still scheduled June 1942; payroll dates unknown")
    revise(db,b,"merritt-ruddock-wrnl-b826","affiliation-merritt-ruddock-wrnl-b826","wrnl",RUDDOCK_MATCH,
           "The December 1941 trade notice identifies Ruddock as a newsman at WRNL in Richmond, alongside his new Mutual assignment.",
           "Retain the contemporary call sign WRNL; a later index gives WRNI. The notice does not establish an end date or a departure for Mutual.",
           ("broadcasting",),("radio-index",),prefix=P,end_date=None,date_precision="Observed December 22, 1941; start and end dates unknown")
    revise(db,b,"jack-rudolph-kimberly-clark-b826","affiliation-jack-rudolph-kimberly-clark-b826","kimberly",JACK_MATCH,
           "Kimberly-Clark Corporation employed Jack Rudolph in Kimberly, Wisconsin after Purdue and before his Army service.",
           "The obituary lists paper chemist and plant engineer after his return, not as verified prewar titles.",
           ("obit",),prefix=P,date_precision="After Purdue and before Army service; exact job title and dates unverified")
    for k,key,confidence,status,refs in (
        (ERYL,"identity-eryl-rudlin-b826","confirmed","published",("rudlin-register","letter")),
        (RUDD,"conflict-john-rudd-b826","conflicting","conflicting",("army","peer")),
        ((403,10),P+"lead-ruddle","low","withheld_low_confidence",("army",)),
        (RUDDOCK,P+"lead-ruddock-army","low","withheld_low_confidence",("army","cia")),
        (JACK,P+"lead-rudolph-army","low","withheld_low_confidence",("army","obit")),
        ((403,20),P+"lead-rueff","low","withheld_low_confidence",("army",)),
    ):
        pg,row=k; match,follow=ROWS[k][6:8]
        b["claims"].append(dict(key=key,person_id=ids[k],claim_type="identity",claim_text=match,evidence_paraphrase=match,
           identity_match_assessment=match,match_notes=follow,temporal_assessment="No occupation or dates beyond the linked evidence are attributed.",
           source_quality=A,claim_confidence=confidence,publication_status=status,
           sources=[dict(source_key=P+f"index{pg}",locator_override=f"Printed p. {pg}, row {row}")]+[dict(source_key=P+v) for v in refs]))
    # Both were isolated singleton review groups. Establish a reciprocal review
    # link without merging rows, people, affiliations, or claims.
    peer,prior,count=db.execute("""SELECT p.person_id,p.research_status,p.research_attempt_number FROM person_entities p
        JOIN person_source_links l USING(person_id) JOIN source_records s USING(source_record_id)
        WHERE s.source_page=? AND s.source_row_number=?""",RODD).fetchone()
    assert prior==X and peer!=ids[RUDD]
    claim="Compare the separately indexed John B. Rodd and John B. Rudd jackets. A shared incomplete field and two nominal Army results do not resolve the identity."
    follow="Boxes 653 and 665: request both original jackets, commission orders, and an independent identifier for each filing."
    for u in b["person_updates"]:
        if u["person_id"]==ids[RUDD]:
            u.update(possible_duplicate_group=SHARED_REVIEW_GROUP,archival_review_priority="critical",next_action=follow)
    b["person_updates"].append(dict(person_id=peer,possible_duplicate_group=SHARED_REVIEW_GROUP,
        manual_review_required=True,archival_review_priority="critical",next_action=follow))
    b["research_attempts"].append(dict(key=f"{P}attempt-396-46",person_id=peer,source_adapter="manual_primary_source_review",
        attempt_number=count+1,started_at=started,completed_at=completed,query_text="John B Rodd / John B Rudd: compare two original index rows and a bounded Army name check",
        query_variant_type="reciprocal_index_conflict_review",outcome="source_reviewed",sources_reviewed=3,candidate_sources_rejected=1,
        research_notes=claim,rejection_reasons="No signed record corroborates a merge or assigns an Army work category.",
        next_action=follow,research_agent_version=P+"v1"))
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
