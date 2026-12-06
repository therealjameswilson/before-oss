"""Review Box 681 without conflating education, coded work, or military transfers."""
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
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import A, EARLY, ENTRY, OPEN

P, BOX, PAGE, DATE = "b1417-box681-", 681, 411, "2026-12-06"
OUT = ROOT / f"research/evidence-box681-closeout_batch-1417_{DATE}.json"
REVIEWER = "Before OSS: Box 681 protected Army crosswalk, participant accounts, and period newspapers"
H, U, F = "high_confidence", "unresolved", "confirmed"
ID, VERIFIED = "needs_identity_review", "verified_employer_found"
KURT = ("The wartime press gives Pfc. Kurt P. Schaffenberger and West Hartford. His own accounts identify that home town, "
        "the named OSS transition and the master sergeant grade printed in the index, which truncates his surname. "
        "The printed protected field returned no exact Army match; no enlistment day is inferred.")
FRANKLIN = ("The Directors Guild account ties Franklin J. Schaffner, naval lieutenant, to OSS work in the Far East. "
            "His college's archival exhibition independently documents the 1942 diploma, student activities and Navy service. "
            "The record does not identify the last ship, transfer date, or whether he enrolled at Columbia.")
SCHAAF = ("The complete indexed field and literal name agree with a May 1943 Army intake. The institutional obituary supplies "
          "John Richard Schaaf, St. Paul, and a named OSS assignment. It identifies his ownership of the family company, "
          "but does not say he worked there before the Army.")
SCERRA = ("The exact protected field agrees with Chester A. Scerra, and the Army birth year agrees with the obituary. "
          "The obituary and New York Senate both identify Sgt. Chester A. Scerra and his wartime service; neither "
          "names an employer before induction. Their descriptions of his OSS-era unit are not asserted as pre-OSS assignments.")
SCHANTZ = ("Only Raymond B. Schantz in Box 681 has a complete field matching a literal Army card. The contemporary newspaper "
           "reports Pvt. Raymond B. Schantz at Camp Foster in 1943 and describes an earlier Camp McCoy posting. "
           "The unnumbered Scantz filing remains a separate possible duplicate; these assignments are not attributed to it.")
OSCAR = ("The bounded literal Army probe has a different birth year from the Columbia Law professor, whose oral history "
         "documents FCC, State Department and relief work but does not establish OSS service. Neither candidate is linked "
         "to this unnumbered filing by an independent identifier.")

# Name, printed rank, note, prior status and attempt count, reviewed identity and status, evidence keys and variants.
ROWS = {
 12:("Chester A Scerra","SGT","",ARCHIVE,1,F,TEMPORAL,("scerra-obit","senate","code173"),None,SCERRA,
     "Locate the boot or shoe factory and verify his first unit and OSS transfer date; exclude the postwar employers."),
 13:("John R Schaaf","PVT","",ARCHIVE,1,H,TEMPORAL,("schaaf-obit","code174"),["John Richard Schaaf"],SCHAAF,
     "Request the original intake and a dated school or manufacturing record; do not assume employment at his family business."),
 14:("Sterling Schaar","SGT","",ARCHIVE,1,U,ARCHIVE,(),None,
     "No literal Army bridge was found for the unnumbered sergeant. Scha(a)r and related surname hits do not resolve this filing.",
     "Compare signed name, first posting and ranked contemporary rosters."),
 15:("Oscar Schachter","","",ARCHIVE,1,U,ID,("columbia","oscar-oral","fcc"),None,OSCAR,
     "Find a birth year, department or signature in the jacket; do not assign the professor's career or the literal Army lead."),
 16:("Yvette Schachter","","",ARCHIVE,1,U,ARCHIVE,(),None,
     "No literal Army lead or contemporary personal appointment with corroborating identifiers was attributable. The earlier namesake checks remain unresolved.",
     "Read the signed filing before assigning a spelling variant, occupation or link to another Schachter."),
 17:("Dorothy F Schackleton","CAF-5","",ARCHIVE,1,U,ARCHIVE,(),None,
     "The civilian-grade filing supplies no comparable Army field. Shackleton spellings supplied no independent appointment or employer.",
     "Find the original civilian appointment, middle name, and dated employer."),
 18:("Charles W Schad","CPL","",ARCHIVE,2,U,ID,(),None,
     "The full field misses. The single literal Army result differs by one digit and has no independent corroborating identifier.",
     "Check the signed file and the protected field before adopting the neat-looking Army candidate."),
 19:("Martin Schadi","","",ARCHIVE,1,H,ARCHIVE,("schadi-obit",),None,
     "The obituary supplies the distinctive name and OSS association, but its electronics business and sales work are postwar. "
     "No literal Army card establishes an earlier assignment.",
     "Obtain the consular or military chronology and a pre-OSS workplace; do not backdate postwar electronics sales."),
 20:("Carl Schaefer","","",ARCHIVE,1,U,ID,("war-museum",),None,
     "The Canadian War Museum identifies an RCAF war artist of this name, but the unnumbered OSS filing provides "
     "no branch, nationality note, specialty or independent bridge to his professional biography.",
     "Recover the signed full name and role; do not attribute the Canadian artist's teaching or military post by name alone."),
 21:("George H Schaefer","CAPT","",ARCHIVE,1,U,ID,(),None,
     "Five initialized Army records span different intake dates. None supplies the comparative officer field or a documented commission bridge.",
     "Find the service branch, full name and dated officer appointment before choosing an Army candidate."),
 22:("John W Schaefer","1ST LT","",ARCHIVE,1,U,ID,(),None,
     "Two initialized Army leads do not establish a commission or a connection to the short indexed field.",
     "Find the active-duty appointment and distinguish other John W. Schaefers from this lieutenant."),
 23:("Leland L Schaefer","CPL","French",ARCHIVE,1,U,ID,("index",),None,
     "The PDF explicitly prints French for this row. One literal Army lead does not independently explain the note, "
     "identify nationality or establish this filing's identity.",
     "Read the original note in context and verify the branch and earlier work without inferring nationality."),
 24:("Mack J Schaefer","","",ARCHIVE,2,U,ARCHIVE,(),None,
     "No literal initialized card or verified alternative spelling tied an earlier workplace to this ungraded filing.",
     "Find the signed name and a dated appointment; use spelling alternatives as search terms only."),
 25:("Raymond M Schaefer","","",ARCHIVE,2,U,ARCHIVE,(),None,
     "Other Raymond Schaefer records are not a match for the initialized filing without additional personal evidence.",
     "Find middle name and an original dated workplace or OSS appointment document."),
 26:("Sydney L Schaefer","CAPT","",ARCHIVE,2,U,ID,(),None,
     "The shorter field comparison misses. A single literal Army result does not identify the indexed officer or date his commission.",
     "Find branch, signed appointment and service path before assigning the Army result."),
 27:("Ralph A Schaff","CPL","",ARCHIVE,2,U,ARCHIVE,(),None,
     "The full field and the bounded literal name search miss; nearby longer spellings do not establish an alias.",
     "Check the original signature and the field, then obtain the first posting and civilian workplace."),
 28:("Kurt P Schaffenberge","MS SGT","", "documented_prewar_employer_found",2,H,VERIFIED,
     ("crusader","graphic","stars","bald"),["Kurt P. Schaffenberger","Kurt Schaffenberger"],KURT,
     "Find military personnel orders and the unnamed shop where he worked summers at Pratt. No unsupported official name or exact duration for the Army art office."),
 29:("Joanne L Schaffer","CAF-3","",ARCHIVE,2,U,ARCHIVE,(),None,
     "No comparable Army field, exact civilian appointment, or dated employer independently resolved the initialized CAF-3 filing.",
     "Read the signed appointment and establish the agency, spelling and job before recruitment."),
 30:("Franklin J Schaffner","LT","",ARCHIVE,2,H,TEMPORAL,
     ("dga","fandm","fandm-exhibit"),["Franklin James Schaffner"],FRANKLIN,
     "Locate naval orders and an OSS accession date; distinguish the recorded college diploma from the reported Columbia plan."),
 31:("Harold E Schagrin","CPC 3","",ARCHIVE,2,U,ID,(),None,
     "The literal Army candidate records reserve enlistment, not activation or a link to the indexed civilian grade.",
     "Obtain the original civilian appointment, identity and any orders showing activation or assignment."),
 32:("Harold J Schaller","SP 3C","",ARCHIVE,2,U,ARCHIVE,(),None,
     "The Army literal probe misses. An Army null result is not evidence about his naval service or civilian job.",
     "Find original naval specialty and first posting along with an independently dated civilian employer."),
 33:("Raymond B Schantz","PFC","",ARCHIVE,2,H,TEMPORAL,("schantz-jan","schantz-apr","code174","index2"),None,SCHANTZ,
     "Compare the Box 681 Schantz jacket with the Box 680 Scantz jacket and date the first OSS posting; find the route-work employer."),
 34:("Edward M Scharf","1ST SG","",ARCHIVE,2,H,TEMPORAL,("code171",),None,
     "The unshared complete field and initialized name agree. A combined bookkeeping and cashier category does not distinguish his job or employer.",
     "Identify the first Army unit, exact civilian role and dated employer; do not assume the cashier worked for a bank."),
 35:("Mathilde M Scharff","CAF-5","",ARCHIVE,2,U,ARCHIVE,(),None,
     "Civilian grade and close spelling are insufficient to connect this record to the neighboring Army sergeant or to a civilian namesake.",
     "Use the signed name, duty station and dated appointment to disambiguate the civilian filing."),
 36:("Max Schatzberg","T SGT","",ARCHIVE,2,H,TEMPORAL,("code171",),None,
     "The literal name and full field agree, and the period civilian group covers physicians and surgeons. "
     "No independently dated hospital, practice, licensure or wartime medical unit was found.",
     "Find the specific role and workplace in a dated directory or file; unrelated clinicians and later directories cannot identify it."),
}

CARDS = {12:("231042","661"),13:("290543","480"),33:("260842","735"),34:("181242","101"),36:("070443","026")}
FULL_MISSES = {18,27,28}
SHORT_MISSES = {26}
LITERAL = {12:1,13:1,15:1,18:1,21:5,22:2,23:1,26:1,31:1,33:1,34:1,36:1}
CODES = {12:(173,"Boot and shoe manufacturing category"),
         13:(174,"Tinsmith, coppersmith or sheet-metal worker category"),
         33:(174,"Route workers category"),34:(171,"Bookkeeping and non-bank cashier category"),
         36:(171,"Physicians and surgeons category")}


def verify(db, archive):
    actual=db.execute("""SELECT source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),archive_location
      FROM source_records WHERE box_number=? AND source_page=? ORDER BY source_row_number""",(BOX,PAGE)).fetchall()
    assert actual==[(r,*v[:3],"230/86/40/02") for r,v in ROWS.items()]
    ids, review = plan(db,PAGE,PAGE,True)
    selected={k:v["row"] for k,v in review.items() if v["row"] in ROWS}
    assert set(selected.values())==set(CARDS)|FULL_MISSES|SHORT_MISSES
    assert all(not review[k]["shared_identifier"] and review[k]["comparison_basis"]==
        ("seven_digit_zero_padded_lead" if r in SHORT_MISSES else "exact_eight_digit") for k,r in selected.items())
    found={}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        if r:=selected.get((card.source_record_id,card.person_id)):
            assert r not in found and card.alignment=="name_agrees" and card.card_layout==ENTRY
            found[r]=(card.entry_date_code,card.occupation_code)
            if r==12:
                assert card.birth_year_code=="21"
    assert found==CARDS
    rows=db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,suffix,
                       coalesce(serial_number_normalized,'') FROM source_records WHERE box_number=? ORDER BY source_row_number""",(BOX,)).fetchall()
    probes={}
    for group in (rows[:13],rows[13:]):
        probes.update(scan_name_leads_bounded(archive,{str(r):NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
                                                      for r,s,f,m,x,v in group}))
    assert not any(v.saturated for v in probes.values())
    assert {int(k):len(v.leads) for k,v in probes.items() if v.leads}==LITERAL
    assert [v.digit_differences for v in probes["18"].leads]==[1]
    assert [v.birth_year_code for v in probes["15"].leads]==["22"]
    assert [v.card_layout for v in probes["31"].leads]==["enlisted_reserve_corps"]


def sources(b842,b843):
    idx,army,tech,code=official()
    ds=[dict(index_doc(idx,P,PAGE,12,BOX),locator="Printed p. 411, Box 681, lines 12–36, location 230/86/40/02"),
        dict(index_doc(idx,P,PAGE,2,BOX),key=P+"index2",locator="Printed p. 411, separate rows 2 and 33 in Boxes 680 and 681"),
        dict(army,key=P+"army",locator="Box 681 exact comparisons and bounded literal checks; protected fields withheld"),
        dict(tech,key=P+"tech",locator="PDF images 44–46, civilian occupation and Army entry field")]
    for pg,label in ((171,"professional, clerical and sales groups"),(173,"footwear manufacture"),(174,"sheet metal and route workers")):
        ds.append(dict(code,key=P+f"code{pg}",stable_url=code["stable_url"]+f"#page={pg}",locator=f"PDF image {pg}: {label}"))
    for k,key,old in (("scerra-obit","scerra-obituary-b842",b842),("schadi-obit","washington-post-schadi-b842",b842),
                      ("dga","dga-schaffner-b843",b843),("graphic","graphic-visions-schaffenberger-b843",b843),
                      ("stars","stars-stripes-schaffenberger-b843",b843)):
        prev,=(d for d in old["sources"] if d["key"]==key)
        ds.append(dict(prev,key=P+k))
    ds.extend(source(P+k,*v) for k,*v in (
      ("senate","https://www.nysenate.gov/newsroom/articles/2010/james-l-seward/time-honor-our-veterans?page=7",
       "A Time to Honor Our Veterans","James L. Seward","New York State Senate","2010",
       "Chester A. Scerra section: sergeant, wartime service; not an earlier employer source",A),
      ("schaaf-obit","https://www.ohalloranmurphy.com/obituary/John-Schaaf",
       "Obituary for John Richard Schaaf",None,"O’Halloran & Murphy","2009-11",
       "St. Paul, OSS Detachment F, schools, and undated family-company ownership",C),
      ("oscar-oral","https://www.ralphbuncheinstitute.org/un-intellectual-history-project/PDFs/Schachter.pdf#page=4",
       "Transcript of interview of Oscar Schachter","Oscar Schachter and Thomas G. Weiss","Ralph Bunche Institute","2001-09-06",
       "Printed pp. 3–5: recalls federal and relief roles; no personal bridge to the OSS filing",B),
      ("columbia","https://www.law.columbia.edu/news/archive/professor-oscar-schachter-1915-2003",
       "Professor Oscar Schachter, 1915–2003","Columbia Law School","Columbia University",None,
       "Birth year and legal career of the unresolved candidate",B),
      ("fcc","https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1943/1943-07-12-BC.pdf#page=54",
       "Broadcasting: BWC investigation report",None,"Broadcasting (digital copy, World Radio History)","1943-07-12",
       "PDF image 54: then-FCC attorney Oscar Schachter; not an OSS link",C),
      ("war-museum","https://www.warmuseum.ca/cwm/exhibitions/artists/schaefer1eng.html",
       "Biography of Carl Schaefer",None,"Canadian War Museum",None,
       "Namesake's Canadian military art service, no OSS bridge",B),
      ("crusader","https://www.kenmeyerjr.com/uploads/5/5/7/8/55780583/comiccrusader15.pdf#page=22",
       "Schaffenberger!","Kurt Schaffenberger and Martin L. Greim","The Comic Crusader, no. 15 (digital facsimile)","1973",
       "PDF images 22–23; autobiographical excerpt and interview, unnamed machine shop, Binder and wartime assignments",C),
      ("bald","https://twomorrows.com/media/AlterEgo55Preview.pdf#page=7",
       "Interview with Ken Bald","Ken Bald and Jim Amash","Alter Ego / TwoMorrows",None,
       "PDF image 7: former coworker recalls Schaffenberger at the Binder studio",C),
      ("fandm","https://www.fandm.edu/alumni/diplomats-forever/",
       "Diplomats Forever: Franklin J. Schaffner ’42","Franklin & Marshall College","Franklin & Marshall College",None,
       "College and Navy lieutenant subsection; CBS is postwar",B),
      ("fandm-exhibit","https://www.fandm.edu/stories/archives-intern-directs-displays-for-alumnus-filmmaker.html",
       "Archives Intern Directs Displays for Alumnus Filmmaker","Peter Durantine","Franklin & Marshall College","2021-08-24",
       "Original diploma, 1941 Green Room program, yearbook, Navy artifacts",B),
      ("schantz-jan","https://www.buchananlibrary.org/files/16e0b5fc6/1943-01-07_BCR.pdf#page=1",
       "Berrien County Record, January 7, 1943",None,"Berrien County Record / Buchanan District Library","1943-01-07",
       "Printed p. 1: local wartime report, move from Camp McCoy to Company D of the 763rd Military Police Battalion",C),
      ("schantz-apr","https://www.buchananlibrary.org/files/8f21c5e9f/1943-04-08_BCR.pdf#page=8",
       "Berrien County Record, April 8, 1943",None,"Berrien County Record / Buchanan District Library","1943-04-08",
       "Printed p. 8: local announcement still identifies Pvt. Raymond B. Schantz at Camp Foster",C),
    ))
    return ds


def roles(r):
    if r==28:
        return [
          result("pratt","Pratt Institute","Art student on scholarship","student","high",C,
                 "Before graduation and the Binder job in 1941",EARLY,
                 "Schaffenberger recalls attending Pratt on a scholarship before leaving for Jack Binder’s studio.",
                 "Attendance and outside work were separate; Pratt was not named as his employer.",("crusader","graphic"),end="1941",
                 location=("Brooklyn","New York","United States")),
          result(None,None,"Summer machine-shop work","employment","high",C,
                 "Four summers during art school, before his 1941 graduation",EARLY,
                 "Schaffenberger says he worked four summers in a machine shop to help fund his Pratt studies.",
                 "He did not name the shop, identify specific trade duties, or place it after graduation.",("crusader",),field="unnamed"),
          result("army","1st Special Service Company","Troop entertainment and poster work","military_assignment","high",C,
                 "Army posting in England before subsequent Army art work and OSS",EARLY,
                 "In his autobiography, Schaffenberger identifies 1st Special Service Company as his overseas posting and describes making posters.",
                 "The company precedes the later Army art unit; no exact posting date is inferred.",("crusader","graphic"),("stars",),
                 location=(None,"England","United Kingdom")),
        ]
    if r not in CODES:
        return []
    pg,label=CODES[r]
    date=historical_entry_date(CARDS[r][0])
    persons=[result("army","U.S. Army","Army intake; first posting not dated","military_assignment","high",A,
                   "Army entry date, not OSS transfer",EARLY if r in {12,13} else OPEN,
                   f"The literal name and full field link to Army entry on {date}.",
                   "This date is not a commission, first unit posting, or OSS appointment.",
                   ("army","tech"),("scerra-obit","senate") if r==12 else ("schaaf-obit",) if r==13 else (),start=date),
             result(None,None,label,"unknown","medium",A,"Civilian occupation category at Army intake",OPEN,
                   f"The Army card records the civilian category: {label}.",
                   "The grouped occupational code does not identify an employer, verify licensure or a precise job title, or date the last civilian job.",
                   ("army",f"code{pg}"))]
    if r==33:
        persons.extend([
          result("army","Camp McCoy","Army posting at Camp McCoy","military_assignment","medium",C,
                 "Before the Camp Foster transfer reported January 7, 1943",OPEN,
                 "The local newspaper names Camp McCoy as Pvt. Raymond B. Schantz’s prior post.",
                 "It gives neither the exact start date nor his OSS appointment date.",("schantz-jan",),("schantz-apr","army"),
                 location=(None,"Wisconsin","United States")),
          result("army","Company D, 763rd Military Police Battalion","Military police duty, Camp Foster","military_assignment","high",C,
                 "Reported January and April 1943; exact posting dates not established",OPEN,
                 "The January report gives Company D at Camp Foster; the April report still places Raymond B. Schantz there.",
                 "The posting is contemporary, but the article does not establish whether it immediately preceded OSS or when he left.",
                 ("schantz-jan","schantz-apr"),("army",),location=("Chicago","Illinois","United States")),
        ])
    return persons


def build(db,archive,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    b842=json.loads((ROOT/"research/evidence-page411-scannell-schaefer-review_batch-842_2026-10-16.json").read_text())
    b843=json.loads((ROOT/"research/evidence-page411-schaefer-scheiber-review_batch-843_2026-10-16.json").read_text())
    ds=sources(b842,b843)
    orgs=[existing_org(db,k,v) for k,v in ((P+"army",ARMY_ID),(P+"pratt","83cfbbef-6eaf-5478-b131-ca5845eada73"),
        ("us-army-b843",ARMY_ID),("us-navy-b843","3960fa8e-a551-56cf-8305-b2b9e4961b9d"),
        ("binder-studio-b843","5731e99c-4a5b-5d0e-b347-7ace9a2e326b"),
        ("franklin-marshall-b843","01b16696-841c-5aad-ae16-d0083b4ca1dd"))]
    b=assemble(db,started,completed,ds,orgs,{
        r:(n,BOX,prior,count,identity,status,variants,match,f"Box {BOX}: {next_}",("army",*refs),roles(r))
        for r,(n,_,_,prior,count,identity,status,refs,variants,match,next_) in ROWS.items()},
        prefix=P,reviewer=REVIEWER,page=PAGE,access_date=DATE)
    for r,u,a in zip(ROWS,b["person_updates"],b["research_attempts"],strict=True):
        _,_,_,_,_,identity,_,_,_,match,_=ROWS[r]
        a.update(query_variant_type="box681_documentary_review",query_text=f"{ROWS[r][0]}: printed index, bounded literal Army lookup, eligible field checks and applicable documentary leads.",
                 candidate_sources_rejected=int(identity==U or r in {12,13,19,28,30,33,36}),rejection_reasons=match)
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if priority:
            u["archival_review_priority"]=priority
        if r==33:
            u["possible_duplicate_group"]="raymond-b-scantz-schantz-b842"

    def aff(key,**kw):
        prior,=(x for x in b843["affiliations"] if x["key"]==key)
        b["affiliations"].append(dict(prior,**kw))
    def claim(key,refs,match,**kw):
        prior,=(x for x in b843["claims"] if x["key"]==key)
        b["claims"].append(dict(prior,sources=[dict(source_key=P+x) for x in refs],identity_match_assessment=match,match_notes=match,**kw))
    aff("kurt-schaffenberger-binder-b843",claim_confidence="high",publication_status="published",
        start_date="1941",end_date=None,date_precision="From 1941 after Pratt until Army induction about one year later",
        research_notes="Schaffenberger names the studio as the first job after Pratt and describes no intervening civilian employer before induction. Fawcett was a publisher client; his direct Fawcett work is described after the war.")
    claim("kurt-schaffenberger-binder-claim-b843",("crusader","graphic","bald"),KURT,claim_confidence="high",publication_status="published",
          claim_text="Kurt Schaffenberger worked at Jack Binder’s Englewood studio after Pratt until he entered the Army.",
          evidence_paraphrase="Schaffenberger dates the studio job to the interval between Pratt and induction. Ken Bald independently places him at Binder’s studio.",
          temporal_assessment="The first-person chronology gives one year from art school to induction, with Binder work in that interval. No exact hiring or intake day is known.")
    aff("kurt-schaffenberger-army-b843",organization_name_as_found="United States Army (training art and display work)",
        role_title="Training art and display work",claim_confidence="high",publication_status="publish_qualified",
        date_precision="After 1st Special Service Company; disbandment linked to the Battle of the Bulge; transfer day unknown",
        research_notes="The memoir describes an unnamed Army art assignment and subsequent OSS recruitment. It does not supply the unit’s formal name or signed transfer date.")
    claim("kurt-schaffenberger-army-claim-b843",("crusader","graphic","stars"),KURT,claim_confidence="high",publication_status="publish_qualified",
          claim_text="Schaffenberger recalls producing training posters and displays in an Army art unit before joining OSS.",
          evidence_paraphrase="He describes earlier entertainment work, followed by an Army training-art assignment that disbanded, then OSS recruitment.",
          temporal_assessment="His first-person sequence supports the Army as the probable immediate predecessor. The exact assignment and transfer dates remain unknown.")
    aff("franklin-schaffner-fandm-b843",organization_name_as_found="Franklin & Marshall College",role_title="Government and English student",
        end_date="1942",date_precision="Original 1942 diploma and 1941 Green Room Theatre program",
        research_notes="The college archive documents student leadership in the Green Room Theatre and law society; neither is paid employment.")
    claim("franklin-schaffner-fandm-claim-b843",("fandm-exhibit","fandm","dga"),FRANKLIN,
          claim_text="Schaffner studied government and English and graduated from Franklin & Marshall College in 1942.",
          evidence_paraphrase="The college exhibition cites his diploma, student yearbook, and 1941 theater program.",
          temporal_assessment="The documented college study predates Navy service; a contemplated Columbia law course is not established here as attendance.")
    aff("franklin-schaffner-navy-b843",pre_oss_temporal_basis="probable_immediate",publication_status="publish_qualified",
        date_precision="After the 1942 college degree and before later wartime OSS service; transfer date not established",
        research_notes="The institutional accounts put Navy amphibious service before OSS; neither establishes the final ship, station or date of transfer.")
    claim("franklin-schaffner-navy-claim-b843",("dga","fandm","fandm-exhibit"),FRANKLIN,publication_status="publish_qualified",
          claim_text="Schaffner served as a Navy lieutenant with amphibious forces before later service with OSS in the Far East.",
          evidence_paraphrase="The Directors Guild describes this sequence; the college evidence corroborates the lieutenant’s Navy service.",
          temporal_assessment="The assignment is documented before OSS, but immediacy is qualified without dated transfer orders.")
    return b


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for key,typ in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        p.add_argument(f"--{key}",type=typ,required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,a.army_zip,a.started,a.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
