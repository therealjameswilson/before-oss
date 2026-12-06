"""Review Box 713: distinguish contemporaneous appointments, occupation codes and similar-name filings."""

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
from scripts.generate_batch1298_box562_recheck import RESERVE_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import AMB, H, ID, POSS, U, VER, load_old

BOX, DATE, PREFIX = 713, "2026-12-06", "b1449-box713-"
OUT = ROOT / f"research/evidence-box713-closeout_batch-1449_{DATE}.json"
CONFLICT = "conflicting_sources"
HANS, PIERRE, DANIEL = (429,23),(429,10),(429,18)
HANS_ID = ("The New School institutional biography and scholarship on the same scholar independently support "
           "his academic career; the scholarly account explicitly describes brief OSS work. Period German newspapers "
           "document his earlier appointments. Neither an OSS appointment record nor a row-specific identifier was found.")
HANS_TIMING = ("The New School records joining its Graduate Faculty in 1935 and deanship from 1943. "
               "The scholarly account documents brief wartime OSS work but does not date its start or show resignation, "
               "recruitment directly from a post, or the relative sequence of the deanship and first OSS assignment.")
JOSEPH = ("The wartime commendation names an M Sgt Joseph Simon. Two index rows repeat that name and rank without "
          "a protected field; the numbered Joseph T Simon filing disagrees by one digit. The exact accepted Army "
          "match belongs to a separate unranked Joseph Simon row. Do not transfer the commendation or card between rows.")
PIERRE_ID = ("The exact nonshared field retrieves an Enlisted Reserve Corps card whose damaged name is not fully aligned. "
             "The company history and independent reporting describe a same-name Army and OSS liaison career. "
             "That is not enough to use the damaged card's date or retail category; the reported military role is qualified.")

ROWS = {
    (428,38):("Alfred Simon",1,H,ARCHIVE,TEMPORAL,"The exact protected match dates an Army intake and a residual mechanics grouping. The other Alfred Simon has a different card and civilian category.","Locate the named workplace and first assignment; compare signatures, not just names.",()),
    (428,39):("Alfred Simon",1,H,ARCHIVE,TEMPORAL,"The distinct matching card records a dated Enlisted Reserve Corps event and student grouping. It neither identifies a school nor documents an active-duty date.","Get school or earlier work and first active-duty orders. Keep the other Alfred Simon separate.",()),
    (428,40):("Arthur Simon",1,U,ARCHIVE,ID,"The leading-zero comparison missed. The rank 2nd LT on this row does not identify an Army or workplace namesake.","Compare the original commission, complete name and protected field with both jackets.",()),
    (428,41):("Arthur Simon",1,U,ARCHIVE,ID,"The unranked filing has a different field and did not match under comparison-only padding. The nine literal Army leads do not identify either Arthur filing.","Seek a signed work statement and service orders; do not assign the nearby lieutenant's grade.",()),
    (428,42):("Bertram Simon",1,U,ARCHIVE,ARCHIVE,"No independent, dated earlier work was linked to the exact unranked name.","Verify the complete signed name, locality and first appointment.",()),
    (428,43):("Bessie Simon",1,U,ARCHIVE,ID,"The Peace Now Movement secretary in the institutional finding aid is not independently identified as this indexed person.","Seek a signed name and dated pre-OSS workplace; do not transfer the candidate's organizational affiliations.",("bessie",)),
    (428,44):("Charles E Simon",1,H,ARCHIVE,TEMPORAL,"The December 1941 intake records a broad driver grouping. It supplies neither a company nor a particular vehicle or branch.","Find the original civilian employer and first duties; do not infer a COI relationship from dates.",("chronology",)),
    (428,45):("Edward Simon",1,U,ARCHIVE,ID,"Ten bounded literal matches to this common name lack a protected or independent OSS link.","Use the signed name with at least two independent identifiers before assigning earlier work.",()),
    (428,46):("Frederick J Simon",1,U,ARCHIVE,ID,"Four literal Army leads lack an independently tied field or workplace. Fred W Simons is a different filing.","Confirm the middle name, signature, branch and earlier employment.",()),
    (429,1):("Harland Simon",1,U,ARCHIVE,ARCHIVE,"No independently matched dated career record was found for the printed unranked name.","Check signed spelling and the first employment or transfer statement.",()),
    (429,2):("Joseph Simon",1,H,ARCHIVE,TEMPORAL,"The exact nonshared Army card dates intake and records the mining and mining-machine grouping. No mine, company or relationship to the master sergeant's commendation is documented.","Find the named workplace and first orders; do not move the 1944 commendation to this filing.",("commendation","chronology")),
    (429,3):("Joseph T Simon",1,AMB,ARCHIVE,ID,"The padded comparison missed. The literal middle-initial lead is not linked to this specific row or the separate near-match commendation row.","Compare the original field and both signed Joseph T Simon jackets before making any identity or career attribution.",("commendation",)),
    (429,4):("Joseph Simon",1,"conflicting",CONFLICT,CONFLICT,JOSEPH,"Request both unnumbered M/SGT jackets and the underlying award recommendation; leave both filings visible.",("commendation",)),
    (429,5):("Joseph T Simon",1,"conflicting",CONFLICT,CONFLICT,JOSEPH,"Verify the original Army and OSS paperwork and the one-digit difference; do not declare a transcription correction.",("commendation",)),
    (429,6):("Joseph Simon",1,"conflicting",CONFLICT,CONFLICT,JOSEPH,"Compare both unnumbered M/SGT jackets and the 1944 commendation. No previous assignment is inferred.",("commendation",)),
    (429,7):("Julius Simon",1,H,ARCHIVE,TEMPORAL,"The matching Army date is documented, but the civilian token was not resolved in the manual. Do not substitute an adjacent code. The earlier obituary namesake lacks corroboration.","Find the signed occupation and first assignment without importing an unlinked scrap-metal career.",("julius",)),
    (429,8):("Martin Simon",1,U,ARCHIVE,ID,"The candidate's obituary describes Army intelligence but lacks an OSS and protected-field bridge. The literal results do not prove his training or work belongs to this filing.","Compare the signed middle name, first assignment and earlier work.",("martin",)),
    (429,9):("Philip Simon",1,H,ARCHIVE,TEMPORAL,"The exact card records the retail managers category. It does not name a store or link the record to Philip Simone.","Find the retail business and documented first service orders.",("chronology",)),
    PIERRE:("Pierre Simon",1,H,ARCHIVE,TEMPORAL,PIERRE_ID,"Obtain the original Reserve Corps card and OSS orders. Determine his earlier employer or unit; the 1948 firm does not belong in the pre-OSS record.",("pierre-company","pierre-report")),
    (429,11):("Salim I Simon",1,H,ARCHIVE,TEMPORAL,"The exact June 1943 Army record records a broad managers and officials category. It names no company, agency or specific managerial title.","Find the organization in a signed work history and date the earliest service posting.",()),
    (429,12):("Swils Simon",1,H,ARCHIVE,TEMPORAL,"The exact August 1940 Army event predates COI and OSS. The civilian token does not establish an occupation, employment or unemployment. Preserve Swils.","Confirm the actual civilian history and initial service assignment.",("chronology",)),
    (429,13):("Theodore Simon",1,POSS,ARCHIVE,ID,"A reproduced wartime chart names a Major Theodore Simon, but no independent protected or box-level bridge identifies this filing. The literal Army lead is not corroboration.","Request his personnel jacket and underlying chart, verify grade and find the pre-OSS record.",("theodore",)),
    (429,14):("Roy L Simonds",1,H,ARCHIVE,TEMPORAL,"The exact Enlisted Reserve Corps event carries a residual mechanics grouping. The card names no shop, initial active-duty posting, or branch of repair work.","Seek original employer and active-duty reporting date.",()),
    (429,15):("Philip Simone",1,U,ARCHIVE,ID,"The exact eligible comparison missed. The separate Philip Simon card is not evidence for this spelling.","Verify the signed surname, protected field and earlier employment.",()),
    (429,16):("Yseulte W Simone",1,U,ARCHIVE,ID,"A Chilean library catalog points to a 1946 Mistral letter addressed to Yseulte Warre Simone. The underlying letter was not inspected. The pointer suggests a name expansion but is neither an OSS record nor evidence of employment.","Request item AE0012606 and a signed Box 713 record before accepting a variant or assigning a pre-OSS role.",("mistral",)),
    (429,17):("Henry J Simoneau",1,H,ARCHIVE,TEMPORAL,"The exact reserve event records a sports-related civilian grouping. It cannot distinguish athlete, instructor, official, institution or employer.","Find any earlier team, employer or school independently and check first active duty.",()),
    DANIEL:("Daniel J Simonelli",3,H,ARCHIVE,TEMPORAL,"The exact matching card is dated January 1946, after formal OSS was dissolved. It corroborates identity but not an earlier posting or its civilian field's pre-OSS timing.","Obtain wartime orders and original work history; do not use the 1946 card to date entry to OSS.",("dissolution",)),
    (429,19):("Johnnie S Simoni",1,U,ARCHIVE,ID,"The eligible protected comparison missed; no variant spelling or dated role is attributable on the available evidence.","Inspect the signed original spelling, branch and date of first service.",()),
    (429,20):("Arthur Simons",1,U,ARCHIVE,ID,"One Army name lead and well-known same-name careers do not resolve this filing's identity or earlier workplace.","Verify complete middle name, service record and appointment rather than using a famous biography.",()),
    (429,21):("Eliza J Simons",1,U,ARCHIVE,ARCHIVE,"No earlier employment was independently linked to the indexed initialized name.","Retrieve signed work history and first appointment.",()),
    (429,22):("Fred W Simons",1,H,ARCHIVE,TEMPORAL,"The exact June 1943 Army card records photoengraving, not a particular publisher or employer. Frederick J Simon is a different filing.","Find the pre-service printing or engraving business and relevant dates.",()),
    HANS:("Hans Simons",1,H,VER,VER,HANS_ID+" "+HANS_TIMING,"Find an original New School course listing and the first OSS appointment or payroll date. Keep the timing of the 1943 deanship separate.",("newschool","nietzel","federal","martiny","darmstadt","schlesische","hess-league","hess-degree","catalog")),
}

# Dates and codes from the official bulk series; no protected service values.
CARDS = {
    (428,38):("060242","783",ENTRY,175,"Mechanics and repairmen, not elsewhere classified","unknown"),
    (428,39):("290942","992",RES,304,"Student category; school not identified","student"),
    (428,44):("311241","736",ENTRY,174,"Chauffeurs and bus, taxi, truck or tractor drivers","unknown"),
    (429,2):("280142","721",ENTRY,174,"Miners and mining-machine operators","unknown"),
    (429,7):("290343","047",ENTRY,None,None,None),
    (429,9):("230542","072",ENTRY,171,"Retail managers","unknown"),
    (429,11):("110643","097",ENTRY,171,"Managers and officials, not elsewhere classified","unknown"),
    (429,12):("070840","999",ENTRY,None,None,None),
    (429,14):("161142","783",RES,175,"Mechanics and repairmen, not elsewhere classified","unknown"),
    (429,17):("041142","057",RES,171,"Athletes, sports instructors and sports officials","unknown"),
    DANIEL:("290146","373",ENTRY,None,None,None),
    (429,22):("140643","447",ENTRY,173,"Photoengravers","unknown"),
}
WITHHELD = {PIERRE:("name_conflict","180942","072",RES)}
MISSES = {(429,5),(429,15),(429,19)}
PADDED = {(428,40),(428,41),(429,3)}
RANKS = {(428,40):"2nd LT",(429,4):"M/SGT",(429,6):"M/SGT"}
LITERALS = {(428,38):6,(428,39):6,(428,40):9,(428,41):9,(428,44):7,(428,45):10,(428,46):4,
            (429,2):30,(429,3):1,(429,4):30,(429,5):1,(429,6):30,(429,7):8,(429,8):5,
            (429,9):9,(429,11):1,(429,12):1,(429,13):1,(429,14):1,(429,17):1,DANIEL:1,(429,20):1,(429,22):1}


def verify(db, archive):
    rows = db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),
        archive_location,last_name,first_name,middle_name_or_initial,suffix,coalesce(serial_number_normalized,'')
        FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(row)[:6] for row in rows]==[(pg,r,d[0],RANKS.get((pg,r),""),"","230/86/40/06")
                                             for (pg,r),d in ROWS.items()]
    ids,diag = plan(db,428,429,True)
    selected = {k:(v["page"],v["row"]) for k,v in diag.items() if (v["page"],v["row"]) in ROWS}
    assert len(selected)==19 and set(selected.values())==CARDS.keys() | WITHHELD.keys() | MISSES | PADDED
    assert all(not diag[k]["shared_identifier"] and diag[k]["comparison_basis"]==(
        "seven_digit_zero_padded_lead" if pos in PADDED else "exact_eight_digit") for k,pos in selected.items())
    observed = {}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        pos = selected.get((card.source_record_id,card.person_id))
        if pos:
            assert pos not in observed
            observed[pos] = (card.alignment,card.entry_date_code,card.occupation_code,card.card_layout)
    assert observed=={**{pos:("name_agrees",dt,code,layout) for pos,(dt,code,layout,*_) in CARDS.items()},**WITHHELD}
    counts = {}
    for i in range(0,len(rows),12):
        probes = {f"{pg}:{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
                  for pg,r,_,_,_,_,s,f,m,x,v in rows[i:i+12]}
        for k,hits in scan_name_leads_bounded(archive,probes).items():
            assert not hits.saturated
            if hits.leads:
                counts[tuple(map(int,k.split(":")))] = len(hits.leads)
    assert counts==LITERALS


def roles(pos):
    if pos==HANS:
        return [
            result("league","Deutsche Liga für den Völkerbund","Secretary and executive work","professional_affiliation","medium",C,
                   "Documented in 1919; end date and employment terms unknown",EARLY,
                   "Heß documents his secretary and executive duties for the German League for the League of Nations, citing Simons's January 1919 memorandum.",
                   "The domestic association is not the international League of Nations. No employment contract or exact tenure is established.",
                   ("hess-league",),("nietzel",),start="1919",location=("Berlin",None,"Germany")),
            result("koenigsberg","Albertus-Universität Königsberg","Doctoral student in law","student","high",C,
                   "Enrolled in September 1920; doctorate in 1921",EARLY,
                   "Heß cites the university's September 1920 matriculation record and the 1921 dissertation. The New School corroborates his doctorate.",
                   "Academic attendance and degree, not employment at the university.",
                   ("hess-degree","newschool"),start="1920-09",end="1921",location=("Königsberg","East Prussia","Germany")),
            result("dhfp","Deutsche Hochschule für Politik","Director of studies and professor of law","employment","high",B,
                   "Documented by 1924; New School gives combined director and teaching duties in 1925–1930",EARLY,
                   "The Federal Archives publication places him in the director-of-studies role in 1924. The New School history documents his directorship and teaching.",
                   "A scholarly review gives 1922 as the start of his directorship. Titles and dates may describe different stages; do not assign an exact appointment date.",
                   ("federal","newschool"),("nietzel",),end="1930",location=("Berlin",None,"Germany")),
            result("prussia","Prussian state government","Acting regional president, Stettin","government_assignment","high",C,
                   "Reported March 1930; predecessor role confirmed in July 1931",EARLY,
                   "The Darmstadt paper reports Ministerialrat Simons as the incoming Stettin official. The July 1931 Breslau report identifies him as the previous acting regional president.",
                   "March 1930 is the report date and July 1931 bounds the next assignment. Neither is assumed to be his exact effective date.",
                   ("darmstadt","schlesische","martiny"),start="1930",end="1931",location=("Stettin","Pomerania","Germany")),
            result("prussia","Prussian state government","Regional president, Liegnitz","government_assignment","high",C,
                   "Appointment reported July 1931; service ended in 1932 per institutional scholarship",EARLY,
                   "The July 1931 Schlesische Volkszeitung explicitly reports Simons's Liegnitz appointment after the acting Stettin post. Martiny dates the end of the two-post period to 1932.",
                   "The final calendar years are bounded; the exact first and last days in office are unverified.",
                   ("schlesische","martiny"),("nietzel",),start="1931-07",end="1932",location=("Liegnitz","Silesia","Germany")),
            result("newschool","Graduate Faculty of the New School for Social Research","Dean of the Graduate Faculty","employment","medium",B,
                   "Institutional biography dates appointment to 1943; sequence relative to OSS unresolved",OPEN,
                   "The New School places his Graduate Faculty deanship in 1943. The scholarly account places brief OSS work somewhere in his wartime academic career.",
                   HANS_TIMING,("newschool","nietzel"),("catalog",),start="1943",location=("New York","New York","United States")),
        ]
    if pos not in CARDS or pos==DANIEL:
        return []
    dt,_,layout,page,label,kind = CARDS[pos]
    date = historical_entry_date(dt)
    reserve = layout==RES
    basis = EARLY if pos==(429,12) else OPEN
    context = ("chronology",) if pos in {(428,44),(429,2),(429,9),(429,12)} else ()
    timing = ("This August 1940 intake predates COI and formal OSS. The first permanent posting is not documented."
              if basis==EARLY else "The reserve date does not establish first active duty or transfer to OSS."
              if reserve else "The card records an Army event, not the initial posting or individual OSS assignment.")
    out = [result("erc" if reserve else "army","Enlisted Reserve Corps" if reserve else "U.S. Army",
        "Enlisted Reserve Corps entry" if reserve else "Army intake; initial posting not established",
        "military_assignment","high",A,"Dated reserve event only" if reserve else "Dated Army event only",basis,
        f"The matching Army card dates its recorded event to {date}.",timing,("army","tech"),context,start=date)]
    if label:
        out.append(result(None,None,label,kind,"medium",A,"Civilian grouping on the dated card",basis,
            f"The Army manual records the civilian category as {label}.",
            "This is an unnamed student grouping, not proof of an employer or a degree." if kind=="student" else
            "This is a broad civilian category; the card does not identify a workplace, exact duties or military specialty.",
            ("army",f"code{page}")))
    return out


def docs(pg,p,old):
    idx,army,tech,code = official()
    first,last = (38,46) if pg==428 else (1,23)
    out = [dict(index_doc(idx,p,pg,first,BOX),locator=f"Printed p. {pg}, rows {first}–{last}; location 230/86/40/06"),
           dict(army,key=p+"army",locator="Protected Box 713 comparison; full service fields withheld"),
           dict(tech,key=p+"tech",locator="PDF images 44–46; historical Army event and reserve layouts; civilian occupation field")]
    for page in ((174,175,304) if pg==428 else (171,173,174,175)):
        out.append(dict(code,key=p+f"code{page}",stable_url=code["stable_url"]+f"#page={page}",
                        locator=f"PDF image {page}; wartime civilian occupation code table"))
    out.append(source(p+"chronology","https://www.archives.gov/research/military/ww2/oss","OSS Records",
        "National Archives","National Archives",None,"History section: formation dates of COI and formal OSS",A))
    prior = {s["key"]:s for b in old for s in b["sources"]}
    if pg==428:
        return out+[dict(prior["bessie-simon-tricollege-rejected-b877"],key=p+"bessie")]
    for alias,key in (
        ("commendation","joseph-simon-commendation-b878"),("newschool","hans-simons-new-school-b878"),
        ("nietzel","hans-simons-hsozkult-b878"),("pierre-company","pierre-simon-multiparts-b878"),
        ("pierre-report","pierre-simon-mansion-global-b878"),("theodore","theodore-simon-oss-chart-b878"),
        ("martin","martin-simon-obituary-rejected-b878"),("julius","julius-simon-obituary-rejected-b878"),
    ):
        item = dict(prior[key],key=p+alias)
        if alias=="commendation":
            item["stable_url"] += "#page=80"
        if alias=="pierre-report":
            item["title"] = "Mansion Global biographical account of Pierre Simon's wartime service"
            item["locator"] = "Opening biographical paragraph only; details about property and other persons are excluded."
        out.append(item)
    base = "https://api.pageplace.de/preview/DT0400.9783835340848_A33579148/preview-9783835340848_A33579148.pdf"
    for alias,url,title,creator,publisher,dt,locator,quality in (
        ("dissolution","https://history.state.gov/historicaldocuments/frus1945-50Intel/d15",
         "President Truman to the Secretary of State","Harry S. Truman","Office of the Historian, Department of State","1945-09-20",
         "Document 15 and note; relevant OSS transfers took effect October 1, 1945",A),
        ("mistral","https://www.bibliotecanacionaldigital.gob.cl/bnd/623/w3-article-145696.html",
         "Catalog pointer: Gabriela Mistral to Yseulte Warre Simone","Gabriela Mistral","Biblioteca Nacional Digital de Chile","1946-09-17",
         "BND item 145696, archival identifier AE0012606; catalog metadata surfaced, letter not inspected.",B),
        ("federal","https://www.bundesarchiv.de/assets/bundesarchiv/de/Publikationen/BArch/Publikation_Sonderreihe_Prediger-Demokratie.pdf#page=39",
         "Prediger der Demokratie: Die Deutsche Hochschule für Politik und die politische Bildung in West-Berlin",
         "Felix Ludwig","Gebr. Mann Verlag / Bundesarchiv","2023","PDF image 39; identifies Hans Simons as Studienleiter from 1924.",B),
        ("martiny","https://www.ifz-muenchen.de/heftarchiv/1977_3_4_martiny.pdf#page=18",
         "Die Entstehung und politische Bedeutung der Neuen Blätter für den Sozialismus und ihres Freundeskreises",
         "Martin Martiny","Vierteljahrshefte für Zeitgeschichte / Institut für Zeitgeschichte","1977",
         "PDF image 18, footnote 100: Stettin and Liegnitz presidencies, 1930–1932.",C),
        ("darmstadt","https://exist.ulb.tu-darmstadt.de/3/v/pa000236-0084",
         "Darmstädter Tagblatt, March 26, 1930",None,"Universitäts- und Landesbibliothek Darmstadt","1930-03-26",
         "Report on Prussian appointments naming Ministerialrat Simons as incoming Stettin regional president.",C),
        ("schlesische","https://sbc.org.pl/Content/466296/PDF/iv4427-1931-313-0001.pdf#page=3",
         "Schlesische Volkszeitung, July 9, 1931",None,"Schlesische Volkszeitung / Silesian Digital Library","1931-07-09",
         "PDF image 3; appointment announcement identifies H. Simons as incoming Liegnitz president and previously acting in Stettin.",C),
        ("hess-league",base+"#page=26","Ein deutscher Amerikaner: Der kosmopolitische Demokrat Hans Simons 1893–1972",
         "Philipp Heß","Wallstein Verlag","2018","PDF images 25–28; executive organization of the German League and dated 1919 references to BA R 904 AN 478.",C),
        ("hess-degree",base+"#page=36","Ein deutscher Amerikaner: Der kosmopolitische Demokrat Hans Simons 1893–1972",
         "Philipp Heß","Wallstein Verlag","2018","PDF image 36, notes 43 and 46; matriculation register and 1921 Königsberg dissertation.",C),
        ("catalog","https://findingaids.archives.newschool.edu/repositories/3/resources/195","New School course catalog collection",
         "The New School Archives and Special Collections","The New School",None,"NS.05.01.01; period course catalogs finding aid, not inspected schedules.",B),
    ):
        out.append(source(p+alias,url,title,creator,publisher,dt,locator,quality))
    return out


def revise(b,pg,p,old):
    def add(kind,key,**edits):
        prev, = (x for bundle in old for x in bundle[kind] if x["key"]==key)
        item = dict(prev,**edits)
        b[kind].append(item)
        return item

    def links(*keys,context=(),contradicts=()):
        return ([dict(source_key=p+k) for k in keys]+[dict(source_key=p+k,support_type="context_only") for k in context]
                +[dict(source_key=p+k,support_type="contradicts") for k in contradicts])

    if pg==428:
        return
    add("affiliations","hans-simons-new-school-b878",organization_key=p+"newschool",
        role_title="Professor of political science and international relations",occupation="Political scientist",
        immediate_pre_oss=False,last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,
        date_precision="Joined the Graduate Faculty in 1935; no departure for OSS established",research_notes=HANS_TIMING)
    identity = add("claims","identity-hans-simons-b878",identity_match_assessment=HANS_ID,match_notes=HANS_ID,
        temporal_assessment=HANS_TIMING,sources=links("index","newschool","nietzel",context=("federal","schlesische")))
    add("claims","immediate-new-school-hans-simons-b878",claim_type="other_pre_oss_affiliation",
        claim_text="Hans Simons joined the New School's Graduate Faculty in 1935 and taught political science and international relations.",
        evidence_excerpt=None,evidence_paraphrase="The New School dates the start of his academic appointment to 1935. The published biography corroborates New School employment before wartime OSS work.",
        identity_match_assessment=HANS_ID,match_notes=HANS_ID,temporal_assessment=HANS_TIMING,
        sources=links("newschool","nietzel",context=("catalog",)))
    b["claims"].append(dict(key=p+"hans-berlin-chronology",person_id=identity["person_id"],
        claim_type="other_pre_oss_affiliation",claim_text="Sources describe different start dates for Hans Simons's directorship in Berlin.",
        evidence_paraphrase="The Federal Archives history puts his director-of-studies appointment in 1924; the New School gives 1924 for directorship and lists teaching and directing in 1925–1930. A scholarly review dates his directorship to 1922.",
        temporal_assessment="Keep the distinct titles and reported years; no employment start day is established.",
        identity_match_assessment=HANS_ID,match_notes="The conflict concerns precise timing and title, not the documented Berlin affiliation.",
        source_quality=B,claim_confidence="conflicting",publication_status="conflicting",sources=links("federal","newschool","nietzel")))
    add("affiliations","pierre-simon-us-army-b878",organization_key=p+"army",role_title="Reported U.S. Army service",
        claim_confidence="medium",publication_status="publish_qualified",research_notes=PIERRE_ID)
    add("claims","identity-army-1fedfd07-b878",claim_text="The indexed Pierre Simon has an exact protected-field lead with a damaged Army name field, and independent same-name Army and OSS accounts.",
        evidence_paraphrase=PIERRE_ID,identity_match_assessment=PIERRE_ID,match_notes=PIERRE_ID,
        sources=links("index","pierre-company","pierre-report",context=("army",)))
    add("claims","wartime-army-pierre-simon-b878",claim_text="The company's account describes Army service for Pierre Simon. Independent reporting describes OSS liaison work.",
        evidence_excerpt=None,evidence_paraphrase=PIERRE_ID,identity_match_assessment=PIERRE_ID,match_notes=PIERRE_ID,
        temporal_assessment="No dates, orders or prior Army unit are assigned. The 1948 company is not a pre-OSS employer.",
        claim_confidence="medium",publication_status="publish_qualified",sources=links("pierre-company","pierre-report",context=("index","army")))
    add("claims","identity-army-92eaa7a4-b878",temporal_assessment="The matching Army card records January 1946, after formal OSS dissolved. No earlier work or first assignment is inferred.",
        match_notes="Use the exact Army record for identity only, not its civilian field as a pre-OSS occupation.",
        sources=links("index","army",context=("dissolution",)))
    for r in (4,5,6):
        add("claims",f"conflict-joseph-simon-row-{r}-b878",identity_match_assessment=JOSEPH,match_notes=JOSEPH,
            sources=links("index","commendation"))
    add("claims","candidate-major-theodore-simon-b878",sources=links("theodore",context=("index",)))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes its start.")
    db.row_factory = sqlite3.Row
    verify(db,archive)
    old = [load_old(name) for name in (
        "evidence-page428-simion-simon-review_batch-877_2026-10-17.json",
        "evidence-page429-simon-simons-review_batch-878_2026-10-17.json")]
    fields = ("sources","organizations","affiliations","claims","person_updates","research_attempts")
    reviewer = "Before OSS: Box 713 documentary review"
    out = dict(bundle_version=PREFIX+"v1",reviewer=reviewer,**{k:[] for k in fields})
    for pg in (428,429):
        p = PREFIX+f"p{pg}-"
        orgs = [existing_org(db,p+key,oid) for key,oid in (("army",ARMY_ID),("erc",RESERVE_ID))]
        if pg==429:
            orgs.extend([
                existing_org(db,p+"newschool","5cbf2d4f-39f8-51e5-8e1c-5b7a61682346"),
                existing_org(db,p+"dhfp","6e1242da-34a8-5fc3-8304-89feff0c9079"),
                dict(key=p+"league",canonical_name="Deutsche Liga für den Völkerbund",historical_name="Deutsche Liga für den Völkerbund",
                     sector="labor_nonprofit_and_religion",organization_type="political association",city="Berlin",country="Germany",
                     normalization_notes="German domestic League of Nations association, not the Geneva-based League itself."),
                dict(key=p+"koenigsberg",canonical_name="Albertus-Universität Königsberg",historical_name="Albertus-Universität Königsberg",
                     sector="academia_and_research",organization_type="university",city="Königsberg",state_or_region="East Prussia",country="Germany"),
                dict(key=p+"prussia",canonical_name="Prussian state government",historical_name="Preußische Staatsregierung",
                     sector="state_or_local_government",organization_type="state government",country="Germany",
                     normalization_notes="Prewar state government; regional appointments are recorded as separate postings, not separate employers."),
            ])
        cases = {r:(name,BOX,prior,n,identity,status,None,why,f"Box {BOX}: {follow}",(*refs,"army"),roles((pg,r)))
                 for (g,r),(name,n,identity,prior,status,why,follow,refs) in ROWS.items() if g==pg}
        b = assemble(db,started,completed,docs(pg,p,old),orgs,cases,prefix=p,reviewer=reviewer,page=pg,access_date=DATE)
        for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
            pos = (pg,r)
            name,_,_,_,_,why,_,refs = ROWS[pos]
            a.update(query_variant_type="box713_documentary_review",
                     query_text=f'"{name}" ("Office of Strategic Services" OR "OSS" OR "Army") wartime occupation OR employer; '
                     "printed index, protected Army comparison and bounded literal-name review."
                     +(" Documentary references: "+", ".join(refs)+"." if refs else ""),
                     rejection_reasons=why,candidate_sources_rejected=LITERALS.get(pos,0)-int(pos in CARDS)
                     +int(pos in {(428,43),PIERRE,(429,8)}))
            priority, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"] = priority
        revise(b,pg,p,old)
        for key in fields:
            out[key].extend(b[key])
    return out


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+name,type=kind,required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
