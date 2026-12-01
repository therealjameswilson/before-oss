"""Complete the remaining first inspections on printed page 131."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

P = "b1232-p131-close-"
PAGE = 131
DATE = "2026-12-01"
OUT = ROOT / "research/evidence-page131-closeout_batch-1232_2026-12-01.json"
REVIEWER = "Before OSS: Isabel Eccles oral history, Zachariah Ebaugh campus records, and page 131 dossier follow-up"
I, R, W, F = "needs_identity_review", "requires_archival_review", "in_progress", "candidate_found"
PRESS = {
 21: "sn88063294/1945-04-04/ed-1/?sp=2",
 30: "sn83020847/1940-05-09/ed-1/?sp=7 sn83045462/1941-02-23/ed-1/?sp=65 sn83045462/1963-03-19/ed-1/?sp=40 sn85042243/1935-01-14/ed-1/?sp=5 sn97063183/1940-10-24/ed-1/?sp=1",
 38: "sn84024234/1941-08-01/ed-1/?sp=4 sn89060136/1939-11-24/ed-1/?sp=5 sn89060136/1940-01-26/ed-1/?sp=5 sn89060136/1941-02-14/ed-1/?sp=5 sn89060136/1942-03-13/ed-1/?sp=5",
}
CENSUS = {
 1:(0,0,0),2:(0,0,0),6:(0,0,0),7:(27,1,0),9:(0,0,0),10:(0,0,0),11:(1,0,0),
 15:(3,1,0),16:(3,1,0),18:(4,0,1),19:(1,1,0),21:(2,0,1),22:(10,0,0),23:(1,0,0),
 24:(0,0,0),25:(0,0,0),27:(1,0,0),29:(3,1,0),30:(0,0,0),31:(0,0,0),35:(0,0,0),
 38:(1,0,0),41:(0,0,0),44:(0,0,0),45:(2,1,0),46:(0,0,0),
}
HOLDS = {
 2: ("Gertrude E Ebbert",211,W,R,"Gertrude E./Gertrude Ebbert; Ebbert and Ebert spelling search, wartime civilian and institutional checks.",
     "No literal Army result or period job is independently connected to the initialed original. A local historical compilation gives a full-name lead but does not resolve the wartime identity.",
     "Verify the signed full E., surname and 1940–45 locality. Look for a dated occupation or first institutional appointment in the documented locality.",()),
 6: ("Lorraine Eberline",211,W,R,"Lorraine Eberline, Eberlein as search spelling; wartime student and employment sources.",
     "No literal Army entry or independently linked work before OSS. Other Eberline veterans do not establish a relationship or an alternate spelling.",
     "Verify exact spelling and any middle name, wartime location and first assignment; seek an independent local employment or school record.",()),
 7: ("Robert G Ebert",211,W,I,"Robert G./Robert Ebert, Eberhardt spellings as discovery only; wartime office, student and military checks.",
     "One of 27 literal Army names gives G. The unnumbered filing does not supply a date, place or branch that corroborates it or establishes earlier work.",
     "Find signed full G., dated locality and work or first military appointment before selecting an Army or civilian candidate.",()),
 11: ("Emmett D Echols",211,W,I,"Emmett D./Emmett Echols, short field, contemporary wartime press and Army comparisons.",
      "The one literal Army name has a different middle marker. The six-character field is outside the exact and comparison-only formats; Lee Elmer Echols's documented Customs career belongs to the next original.",
      "Verify the signed full D., service or archive field type and an independent appointment date. Do not link the two Echols profiles from their surnames.",()),
 15: ("Paul E Eckel",211,I,I,"First unnumbered Paul E. Eckel original; compare wartime Far Eastern Quarterly writer and independently dated namesakes.",
      "One of three literal Army names gives E. The contemporary journal credits Paul E. Eckel for Far East writing, but neither that authorship nor the postwar federal memo selects this filing. The separately dated younger Paul Edward Eckel biography does not establish a wartime match.",
      "Compare signed initials, branch, service dates and other identifiers from both OSS folders with the wartime author and archive trail.",("eckel-journal","eckel-obit")),
 16: ("Paul E Eckel",211,I,I,"Second unnumbered Paul E. Eckel original; wartime Far Eastern Quarterly and Army name comparison.",
      "This second unnumbered original has the same printed name and box, but no additional identifier. The same single matching initialized Army lead and wartime authorship cannot be copied to both or used to collapse them.",
      "Examine the second signed jacket independently and compare it with the first folder and wartime author before accepting any earlier workplace.",("eckel-journal",)),
 18: ("David F Ecker",211,W,I,"David F./David Ecker, wartime civil work and focus on the independently matched David S. neighbor.",
      "None of four literal Army names gives F.; one omits the middle. The numbered David S. Army student category belongs to the preceding filing and supplies no education for this person.",
      "Verify full F., locality and first appointment, then check the correct employment or enrollment record.",()),
 19: ("Kenneth S Eckerd",211,W,I,"Kenneth S./Kenneth Eckerd and Eckert variants, Army comparison and Library of Congress wartime collection discovery.",
      "The exact Army field returns no hit. The one initialized literal Army name agrees, but the uncorroborated Library of Congress collection points to Kenneth C. Eckerd. The different marker and lack of independent linkage prevent attributing that interview or a career.",
      "Obtain the signed full S., field type, branch and locality; compare only independently matched military records.",()),
 21: ("Otto K Eckert",211,F,I,"Otto K./Otto Eckert, Army field, aircrew roster and April 1945 press image.",
      "The exact Army field returns no hit. Neither of two literal Army names gives K.; one omits the middle. The separately numbered 328th Squadron airman does not share the private index field. The saved April 1945 page did not open.",
      "Verify signed full K., branch and the field type. Compare the dated press image and aircrew lead with the original before applying a unit or workplace.",("eckert-aircrew",)),
 22: ("Paul D Eckert",212,W,I,"Paul D./Paul Eckert, Eckart comparison, wartime military and occupation searches.",
      "None of ten literal Army names gives D. No occupation is independently linked to the original; a different surname spelling or initials are insufficient.",
      "Verify full D., spelling, dated locality and first assignment before selecting the candidate pool.",()),
 23: ("Francis W Eckery",212,W,I,"Francis W./Francis Eckery, Eckerty search expansion, exact Army field and wartime employment.",
      "The protected field returns no exact Army match. The one literal Army name gives a different middle marker, and the alternative spelling remains unverified.",
      "Check signed full W., surname spelling and field type; verify first assignment or civilian appointment separately.",()),
 24: ("August G Eckhardt",212,W,R,"August G./August Eckhardt, Eckhart spelling discovery, wartime civilian and institutional checks.",
      "No literal Army result. University records for Karl August Eckhardt are for a differently named scholar, without a corroborating link to this filing.",
      "Recover signed full G. and dated nationality, branch or civilian assignment; do not transfer the academic career.",("eckhardt-tu",)),
 25: ("Catherine H Eckhardt",212,W,R,"Catherine H./Catherine Eckhardt; Katherine or Eckhart only as search variants, wartime work and institutional checks.",
      "No literal Army match or independently linked contemporary work or student status. The other Eckhardt filings do not establish any relationship or spelling variant.",
      "Find signed full H., given-name spelling and earliest appointment, then select a dated institutional record.",()),
 27: ("Roy W Eckhardt",212,W,I,"Roy W./Roy Eckhardt, exact Army field, Eckhart spelling and wartime roster searches.",
      "The exact Army field returns no hit. The one literal Army match differs at the middle marker, and later same-name indexing does not establish a wartime identity or prior employment.",
      "Check signed full W., field type and locality before making a wartime match or using any later record.",()),
 29: ("Richard D Eckler",212,W,I,"Richard D./Richard Eckler, period records and Army literal matches.",
      "One of three literal Army names gives D., but no independent locality or dated first assignment identifies this filing. The 1937 uninitialized institutional pointer did not open and is not treated as employment evidence.",
      "Verify signed full D., locality and first duty; compare the institutional record only after recovering the original identifiers.",()),
 30: ("W I Eckstrom",212,I,I,"W. I. Eckstrom, printed second lieutenant; distinguish Wilbur I., wartime newspapers and amateur radio.",
      "An initial-only given field cannot enter the literal Army census. Five saved newspaper pages did not open. The postwar radio list cannot expand W. as Wilbur or establish an employer, and neither original establishes that the other is a duplicate.",
      "Read both signed files and obtain complete W., rank and first duty before associating the 1953 radio name or either chronology.",("eckstrom-radio",)),
 31: ("Wilbur I Eckstrom",212,I,I,"Wilbur I./Wilbur Eckstrom, Pengilly amateur-radio lead, wartime branches and the separate W. I. filing.",
      "No literal Army hit. The 1953 call list describes an amateur radio participant, not Voice of America employment, and alternate indexing renders the initial differently. There is no independent evidence linking it to the wartime row or justifying transfer of the other filing’s rank.",
      "Obtain signed full I., locality and first posting. Compare call records and date the civilian work separately before considering a merge.",("eckstrom-radio",)),
 35: ("Eric B Edberg",212,W,I,"Eric B./Eric Edberg, historical radio call books, industry and federal name sources.",
      "No literal Army result. The 1940 call book lists Eric B. Edberg as a radio amateur; ARRL reports a later same-initial radio club member. Neither identifies a paid radio workplace or independently links its member to OSS.",
      "Locate signed full B., wartime locality and first assignment; match civilian payroll or directories separately from amateur credentials.",("edberg-radio","edberg-arrl")),
 38: ("Mary L Eddy",212,F,I,"Mary L./Mary Eddy, civilian employment, Army and five saved 1939–42 newspaper images.",
      "The only literal Army result gives a different middle marker. The five saved period pages could not be inspected. Neither this source nor the separately documented William Eddy career identifies her pre-OSS work.",
      "Check signed full L., earliest assignment and locality; review the saved newspaper issues against independent chronology before using a named workplace.",()),
 41: ("Sara B Edelstein",212,W,R,"Sara B./Sara Edelstein, Sarah search variant; period local and institutional records.",
      "No literal Army match. A spelling variant or surname-only historical record does not independently identify her work, school or first appointment.",
      "Seek original signed first names, any corroborated alternate spelling, wartime locality and dated appointment.",()),
 44: ("Olive D Edgar",212,W,R,"Olive D./Olive Edgar, Dixon discovery variant and historical records.",
      "No literal Army match or independently linked wartime occupation. The possible Dixon expansion from a burial name search is not enough to link the person or establish work.",
      "Verify full D. and dated locality directly from the signed folder; then compare earlier professional or institutional records.",()),
 45: ("Claude L Edge",212,W,I,"Claude L./Claude Edge, comparison-only padded lead, wartime aircrew and period campus checks.",
      "One of two literal Army names gives L. A padded comparison agrees on the name but is dated January 1946, after OSS; it does not establish earlier employment or a secure service-field match. The separate aircrew record gives A. as the middle marker.",
      "Verify the signed full L. and field type, then review wartime first assignment and dated work before using the postwar lead.",("edge-aircrew",)),
 46: ("Anne E Edgell",212,W,R,"Anne E./Anne Edgell; Ann or Edgel discovery, occupational and institutional checks.",
      "No literal Army hit or period workplace independently associated with the initialized filing. The alternate given and family spellings remain discovery leads only.",
      "Obtain signed full E. and first appointment; seek a historical directory in the independently documented locality.",()),
}
MEMOIR = "https://upload.wikimedia.org/wikipedia/commons/4/4b/FEDLINK_-_United_States_Federal_Collection_%28IA_reminiscencesofi00eccl%29.pdf"

def build(db, comparison, census, started, completed):
    pin=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    )!=(*pin,PAGE) or datetime.fromisoformat(started) > datetime.fromisoformat(completed):
        raise ValueError("Use pinned page 131 inputs and ordered timestamps.")
    pending=select_gaps(db,page=PAGE,limit=46)
    if pending["people_matching"]!=26 or {p["row_in_page"] for p in pending["people"]}!=CENSUS.keys() or (
       HOLDS.keys() | {1,9,10}
    )!=CENSUS.keys():
        raise ValueError("Recheck the page 131 first-inspection population.")
    before=db.execute("""SELECT s.source_row_number,a.source_adapter,a.outcome,a.sources_reviewed
       FROM source_records s JOIN person_source_links USING(source_record_id)
       JOIN research_attempts a USING(person_id) WHERE s.source_page=?""",(PAGE,)).fetchall()
    for r,count in CENSUS.items():
        d=census["counts_by_printed_row"].get(str(r),{})
        expected=[("loc","candidate_found" if r in PRESS else "no_result",0)]
        if r==16:
            expected.append(("loc","planned",0))
        previous=[(which,out,n) for row,which,out,n in before if row==r]
        if (sum(d.values()),d.get("middle_agrees",0),d.get("middle_absent",0))!=count or sorted(expected)!=sorted(previous):
            raise ValueError(f"Recheck the literal Army census and prior discovery at {PAGE}/{r}.")
    if "30" in census["counts_by_printed_row"]:
        raise ValueError("Do not read an initial-only given name as a full literal name.")
    compared={r["row"]:(r["comparison_basis"],len(r["matches"]))
              for r in comparison["rows"] if r["page"]==PAGE and r["row"] in CENSUS}
    if compared!={19:("exact_eight_digit",0),21:("exact_eight_digit",0),23:("exact_eight_digit",0),
                  27:("exact_eight_digit",0),45:("seven_digit_zero_padded_lead",1)}:
        raise ValueError("Recheck all applicable protected-field comparisons.")
    edge=next(r for r in comparison["rows"] if (r["page"],r["row"])==(PAGE,45))["matches"][0]
    if (edge["name_alignment"],edge["army_entry_date_code"])!=("name_agrees","310146"):
        raise ValueError("Recheck the padded postwar date; not a pre-OSS claim.")
    shorts=db.execute("""SELECT source_row_number,length(serial_number_normalized)
        FROM source_records WHERE source_page=? AND source_row_number IN (1,9,11,15,16,30,31) ORDER BY 1""",(PAGE,)).fetchall()
    if shorts!=[(1,6),(9,6),(11,6),(15,None),(16,None),(30,None),(31,None)]:
        raise ValueError("Recheck the short and unnumbered originals.")
    for r,paths in PRESS.items():
        found=db.execute("""SELECT c.candidate_url,c.match_assessment FROM source_records s
          JOIN person_source_links USING(source_record_id) JOIN candidate_matches c USING(person_id)
          WHERE s.source_page=? AND s.source_row_number=? AND c.candidate_type='source'""",(PAGE,r)).fetchall()
        if sorted(found)!=sorted(("http://www.loc.gov/resource/"+p,"unreviewed") for p in paths.split()):
            raise ValueError(f"Recheck the newspaper discovery pointers for {PAGE}/{r}.")

    idx,army,*_=official()
    docs=[
      dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=131",archival_identifier="RG 226, Entry A1-224, boxes 211–212",
           locator="Printed page 131; separate unnumbered Eckel and Eckstrom filings, protected fields withheld"),
      dict(army,key=P+"army",locator="Pinned Army name census, exact and comparison-only protected-field checks"),
    ]
    for k,url,title,author,pub,when,where,quality,ident in (
      ("eb-catalog","https://hoover.mcdaniel.edu/archives/Catalog/cat1942.pdf#page=89",
       "Western Maryland College catalogue, 1942","Western Maryland College","McDaniel College Archives","1942",
       "PDF image 89, junior class lists Zachariah Charles Ebaugh of Reisterstown",A,None),
      ("eb-press","https://hoover.mcdaniel.edu/archives/Newspapers/TheGoldBug1941-42a.pdf#page=4",
       "Freshmen Orientation Week",None,"The Gold Bug / McDaniel College Archives","1941-09-18",
       "PDF image 4, campus class list names Zachariah Ebaugh among sophomores",C,None),
      ("eb-yearbook","https://hoover.mcdaniel.edu/archives/Yearbooks/YB1942.pdf#page=90",
       "Western Maryland College yearbook, 1942","Western Maryland College","McDaniel College Archives","1942",
       "PDF image 90; fraternity account identifies Zachariah Ebaugh and marks senior military cadet status",B,None),
      ("eb-army","https://arsof-history.org/articles/v4n2_wings_over_burma_page_1.html",
       "Wings Over Burma",None,"U.S. Army Special Operations History",None,
       "Historic image caption identifies CPT Zachariah Ebaugh serving in an OSS Detachment 101 field unit",A,None),
      ("eb-veteran","https://www.interment.net/united-states/ohio/medina-county/ohio-western-reserve-national-cemetery/transcription/400.php?alpha=E",
       "Ohio Western Reserve National Cemetery transcription",None,"Interment.net",None,
       "Zachariah C. Ebaugh entry, Army major and WWII veteran; date supports the college generation",C,None),
      ("ebright-army","https://www.armyheritage.org/wp-content/uploads/ref-bibs/subjects/Civilian%20Conservation%20Corps.pdf#page=10",
       "Civilian Conservation Corps and Army historical reference bibliography","U.S. Army Military History Institute","Army Heritage Center Foundation",None,
       "PDF image 10; references a December 1941 assignment of Capt. Albert P. Ebright, 11th Cavalry",B,None),
      ("ebright-nmmi","https://alumni.nmmi.edu/deceased-alumni/deceased-alumni-1921-1940/",
       "Deceased Alumni 1921–1940","New Mexico Military Institute Alumni","New Mexico Military Institute",None,
       "Entry for COL (Ret.) Albert Peter Ebright, high school 1921 and junior college 1922",B,None),
      ("ebright-sd","https://sandiego.cfwebtools.com/images/files/CR%20-%20919-929%20Island%20Ave.pdf#page=46",
       "Historical Resource Technical Report, 919–929 Island Avenue",None,"City of San Diego historical resources",None,
       "PDF image 46; distinguishes younger Albert P. Ebright, 11th Cavalry captain, from Albert H. Ebright",B,None),
      ("eccles-52",MEMOIR+"#page=113","Reminiscences of Isabel Eccles","Isabel Eccles (oral history interviewee)",
       "Naval War College Oral History Program / FEDLINK digital copy","1992-10-02",
       "Printed pp. 52–54 and 57, PDF images 113–117 and 123: course, Sperry employment, relocation and later OSS file work",A,"MSC-382, Item OH 154"),
      ("eccles-48",MEMOIR+"#page=105","Reminiscences of Isabel Eccles","Isabel Eccles (oral history interviewee)",
       "Naval War College Oral History Program / FEDLINK digital copy","1992-10-02",
       "Printed p. 48, PDF image 105, prewar Washington Red Cross Gray Lady service and occupational activities instruction",A,"MSC-382, Item OH 154"),
      ("eccles-archive","https://www.usnwcarchives.org/repositories/2/archival_objects/219523",
       "Isabel Eccles oral history, 1992",None,"Naval War College Archives","1992",
       "Collection of oral histories, MSC-382, Item OH 154; finding aid for the interview",A,"MSC-382, Item OH 154"),
      ("eccles-letters","https://www.govinfo.gov/content/pkg/GOVPUB-D208_200-PURL-gpo172529/pdf/GOVPUB-D208_200-PURL-gpo172529.pdf#page=34",
       "To the Java Sea: Selections from the Diary, Reports, and Letters of Henry E. Eccles, 1940–1942",
       "John B. Hattendorf and Pelham Boyer, editors","Naval War College Press via GovInfo","2020",
       "PDF image 34, introduction names Isabel’s own clerical position with OSS after returning to Washington",B,None),
      ("sperry-context","https://www.history.navy.mil/our-collections/photography/numerical-list-of-images/nhhc-series/nh-series/NH-115000/NH-115150.html",
       "The Sperry Gyroscope Company, Brooklyn, New York",None,"Naval History and Heritage Command",None,
       "Photo catalog title corroborates historical company name and Brooklyn plant, not an individual payroll date",A,"NH 115150"),
      ("gray-context","https://www.redcross.org/about-us/news-and-events/news/2021/women-an-important-part-of-american-red-cross-history.html",
       "140 years of service: Women an important part of American Red Cross history",None,"American Red Cross","2021",
       "History identifies Gray Ladies as volunteers, not salaried employment",B,None),
      ("eckel-journal","https://www.cambridge.org/core/services/aop-cambridge-core/content/view/A98D576C7C32FB477217B61EA1DAD3E8/S0021911800121710a.pdf/div-class-title-jas-volume-1-issue-2-front-matter-div.pdf",
       "The Far Eastern Quarterly, Volume 1, No. 2, front matter",None,"Cambridge University Press",None,
       "Table of contents credits Paul E. Eckel on Dutch monopoly of Japanese trade; not an employer or filing identifier",C,None),
      ("eckel-obit","https://www.walkerfuneralhomes.com/obituaries/paul-eckel",
       "Paul Edward Eckel obituary",None,"Walker Funeral Homes & Crematory","2021",
       "Younger same-name veteran chronology; no independent connection to either OSS filing",C,None),
      ("eckert-aircrew","https://b24.net/burials.htm",
       "Second Air Division Overseas Burials & MIA Roll",None,"Second Air Division historical compilation",None,
       "Otto Eckert, 328th Squadron; the privately compared field does not match the indexed individual",C,None),
      ("eckhardt-tu","https://homepage.uni-tuebingen.de/gerd.simon/ChrEckhardt.pdf#page=69",
       "Chronologie Karl August Eckhardt",None,"University of Tübingen (host)",None,
       "Karl August Eckhardt context; different name, no corroboration for August G.",C,None),
      ("eckstrom-radio","https://www.worldradiohistory.com/Archive-DX/QST/50s/QST-1953-03.pdf#page=49",
       "QST, March 1953","American Radio Relay League","World Radio History","1953-03",
       "PDF image 49, Voice of America Amateur Program Schedule; amateur call entry, not War Department or VOA payroll",C,None),
      ("edberg-radio","https://leehite.org/callbooks/Spring_1940_Radio_Amateur_Callbook.pdf#page=39",
       "Radio Amateur Call Book Magazine, Spring 1940",None,"Radio Amateur Callbook (digital copy)","1940",
       "PDF image 39, printed p. 38, Eric B. Edberg amateur call entry; no paid job stated",C,None),
      ("edberg-arrl","https://www.arrl.org/arrlletterissue?issue=1998-01-23",
       "ARRL Letter, January 23, 1998",None,"American Radio Relay League","1998-01-23",
       "Eric B. Edberg memorial; same initialized radio candidate and later club work, no wartime employer",B,None),
      ("edge-aircrew","https://www.97bg.org/edge-claude-e3388-97bg.cfm",
       "Claude Edge, 97th Bombardment Group",None,"Army Air Corps Library and Museum",None,
       "Unit roster identifies Claude A. Edge, not the printed L.; no alternate initial confirmed",C,None),
    ):
        d=source(P+k,url,title,author,pub,when,where,quality)
        if ident:
            d["archival_identifier"]=ident
        docs.append(d)
    orgs=[dict(supplied_organization(db,"red-cross","08dc57ba-b5cb-549c-99cd-5e0ced0edb1e","American Red Cross"),
               key=P+"red-cross")]
    for k,n,typ,sector,city,state,country,note in (
        ("wmc","Western Maryland College","college","academia_and_research","Westminster","Maryland","United States","Use the wartime historical name, not the later McDaniel College name."),
        ("sperry","Sperry Gyroscope Company","instrument manufacturer","engineering_science_and_technology","Brooklyn","New York","United States","The oral history gives Sperry Gyroscope; the Navy photo catalog supplies the company’s historical name and Brooklyn site."),
        ("cavalry","United States Army, 11th Cavalry Regiment","military regiment","military",None,None,"United States","1941 11th Cavalry placement for a candidate; no OSS transfer or continuity asserted."),
    ):
        orgs.append(dict(key=P+k,canonical_name=n,historical_name=n,organization_type=typ,sector=sector,
            city=city,state_or_region=state,country=country,normalization_notes=note))

    cases={r:(name,box,old,2 if r==16 else 1,"ambiguous" if state==I else "unresolved",
              state,None,reason,f"Box {box}: {follow}",("army",)+context,[])
           for r,(name,box,old,state,query,reason,follow,context) in HOLDS.items()}
    cases.update({
      1: ("Zacharia C Ebaugh Jr.",211,W,1,"high_confidence","occupation_only_found",["Zachariah Charles Ebaugh","Zack Ebaugh"],
           "The U.S. Army’s official history identifies the distinctive first and last name, captain grade and OSS Detachment 101 service. Contemporary college records give the C. expansion and student-cadet history; a WWII Army major’s burial record corroborates the generation. The index's short field is not assigned an Army meaning.",
           "Box 211: verify class and first commission dates, civilian work if any, and the unit or training immediately prior to OSS. Do not treat a campus plan for military service as a signed order.",
           ("army","eb-veteran"),[
        result("wmc","Western Maryland College","Student and military cadet","student","high",B,
           "Attested in 1941 campus reporting, the 1942 college catalog and the 1942 yearbook; exact start and end not confirmed",
           "documented_prewar",
           "Western Maryland College publications list Zachariah Charles Ebaugh as a student and describe Zack Ebaugh as a senior military cadet.",
           "Attendance and cadet status are not paid work, commissioned service, or evidence of the first assignment before OSS.",
           ("eb-catalog","eb-press","eb-yearbook"),("eb-army",),location=("Westminster","Maryland","United States")),
      ]),
      9: ("Albert P Ebright",211,W,1,"probable",I,None,
           "The institutional records identify retired colonel Albert Peter Ebright and document an Albert P. Ebright, 11th Cavalry captain in 1941. The city report distinguishes his similarly named father. The printed OSS row has no corroborating grade, duty or directly comparable Army field.",
           "Box 211: compare signed full P., the short field and rank or first duty with the colonel's Army record before attributing a cavalry assignment.",
           ("army","ebright-nmmi","ebright-sd"),[
        result("cavalry","11th Cavalry","Cavalry captain — identity candidate only","military_assignment","medium",B,
           "Candidate documented in December 1941, before OSS existed","documented_prewar",
           "An Army reference bibliography places Capt. Albert P. Ebright in the 11th Cavalry in December 1941.",
           "The original OSS row does not distinguish the officer from any alternate namesake. The exact unit or immediate transfer is not published.",
           ("ebright-army",),("ebright-nmmi","ebright-sd")),
      ]),
      10: ("Isabel M Eccles",211,W,1,"confirmed","documented_prewar_employer_found",["Isabel Eccles"],
           "The Naval War College interviewee identifies herself and recounts her own OSS employment. The edited Naval War College publication independently names her later clerical appointment. The distinct archival name and chronology identify the indexed Isabel Eccles; this is not a transfer from another person's service or work history.",
           "Box 211: verify the date of the OSS clerical appointment and whether any paid work occurred between the Brooklyn job and OSS. Seek a Sperry payroll entry for the exact job title and dates.",
           ("army","eccles-archive"),[
        result("sperry","Sperry Gyroscope","Gyroscope production worker","employment","confirmed",A,
           "Brooklyn job recalled before the 1942 move to Washington and later OSS employment; exact dates unknown",
           "documented_prewar",
           "In her oral history, Isabel Eccles says that she took a bench assembly and inspection course and then worked at Sperry Gyroscope in Brooklyn. She describes leaving that job and later finding work with OSS.",
           "The interview identifies the employer and kind of work, but not a payroll title, exact dates, or an exhaustive record of intervening employment.",
           ("eccles-52",),("eccles-letters","sperry-context"),location=("Brooklyn","New York","United States")),
        result("red-cross","Red Cross","Gray Lady volunteer instructor","volunteer","high",A,
           "Described in the interview section on residence in Washington, D.C., about 1938–1940","documented_prewar",
           "Eccles recalls serving as a Red Cross Gray Lady and teaching activities after taking a course in occupational therapy.",
           "The interview situates the volunteer service in prewar Washington. It does not give a paid position, a formal professional credential, or exact appointment dates.",
           ("eccles-48",),("eccles-archive","gray-context"),location=("Washington","District of Columbia","United States")),
      ]),
    })
    bundle=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    for d in bundle["sources"]:
        d["access_date"]=DATE
    for item in (*bundle["claims"],*bundle["affiliations"]):
        if item["key"].startswith(P+"9-"):
            item["publication_status"]="needs_review"
    custom={1:"Zachariah Charles/Zack Ebaugh; Western Maryland College rolls and Army OSS history.",
            9:"Albert P./Albert Peter Ebright; Army bibliography, historical city report and military school alumni records.",
            10:"Isabel M./Isabel Eccles; Naval War College interview, edited wartime chronology, Sperry company and Red Cross."}
    for attempt in bundle["research_attempts"]:
        row=int(attempt["key"].rsplit("-",1)[1])
        attempt.update(query_text=f"p. {PAGE}/{row}, {cases[row][0]}: "+(HOLDS[row][4] if row in HOLDS else custom[row]),
                       query_variant_type="archival_and_identity_followup",rejection_reasons=cases[row][7])
        if row in PRESS:
            attempt["last_error_redacted"]=f"{len(PRESS[row].split())} Library of Congress press page request(s) inaccessible; not counted as reviewed."
        if row==29:
            attempt["last_error_redacted"]="One institutional document not accessible; not counted as reviewed."
    if len(bundle["research_attempts"])!=26 or len(bundle["claims"])!=4:
        raise ValueError("Recheck 26 first inspections, three published findings and one held candidate.")
    return bundle


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
