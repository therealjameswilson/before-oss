"""Review all Box 822 filings, from civilian intelligence work to ambiguous repeat rows."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import F, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOC, DATE, P = 822, "230/86/43/01", "2026-12-07", "b1559-box822-"
OUT = ROOT / f"research/evidence-box822-closeout_batch-1559_{DATE}.json"
OLD = "evidence-page494-weber-to-weible-review_batch-1004_2026-11-03.json"
Q, AMB, BOUNDED = "probable", "ambiguous", "strongly_date_bounded"
WEEMS = ("The Korean national sources and 1945 U.S. diplomatic report agree on the officer and his "
         "OSS Korea work. The reproduced 1942 letter gives B. rather than N. but the work, office and "
         "dates align with Kim's account of civilian Army intelligence from February 1942, commission "
         "in July and OSS entry in March 1943. The 1945 embassy memorandum calls him a Navy officer; "
         "it does not resolve his branch or billet at the 1943 transfer. Earlier Vanderbilt chapter notices link the 1931 "
         "Congressional Library work to the Vanderbilt student, independently documented by Lee. "
         "No MIS transfer order or reliable inspectable source for the Beaird lead was located.")
WEEKS = ("Cal State Fullerton's finding aid for Weeks's oral history documents Disney animation, "
         "Signal Corps service and later OSS. One Army literal gives an artist category, but it "
         "does not match the numbered index field; the other filing has no field to compare. "
         "The interview cannot select either filing. The two rows remain separate with no employer added to either.")
WEHRLE = ("Grillo's prosopography describes Andre Numa Wehrle's Paris music study, American Volunteer "
           "Ambulance Corps service in France and later OSS association. The unusual reversed names "
           "agree, but the exact Army field misses and the related narrative is not independent. "
           "The volunteer role is a qualified case, not pay, a named school, or a direct transfer to OSS.")
WECKLER = ("The government report records the anthropologist Joseph E. Weckler Jr.'s March 1941 Smithsonian "
           "appointment; the scholarly obituary also documents his 1943 inter-American affairs work. "
           "Neither identifies OSS or links his suffix and career to the unnumbered Box 822 filing.")
WEDLER = ("The Army intake record, printed sergeant grade and matching protected field in a War "
          "Department award order establish Wedler's wartime Army service. The obituary corroborates "
          "Army service, but its engineering-school mention is undated, and the award period does "
          "not identify his earlier unit or the effective date of an OSS assignment.")
ROWS = {
    (494,18):coded("Richard J Weckesser","The July 1942 concordant intake records a chauffeur or driver category. No vehicle operation employer or later assignment follows from the category.",
                  "Find the signed employer and prior assignment; do not assign namesake service records.",prior=F),
    (494,19):row("Joseph E Weckler",WECKLER,"Find a signed OSS bridge before assigning Smithsonian or inter-American affairs work to this filing.",identity=Q,status=ID),
    (494,20):row("Margaret E Weddell","Initialized name and variant searches did not independently link a dated earlier role to the unnumbered filing.",
                 "Recover the signed middle name and earlier work or recruiting statement."),
    (494,21):coded("Arthur J Wedler",WEDLER,"Find first unit orders, initial OSS assignment and a named machine shop before drawing a handoff chronology.",prior=F),
    (494,22):row("Edna Weed","No independently linked dated workplace or assignment is established. Same-surname local notices do not give a wartime bridge.",
                 "Check the signed index jacket for earlier appointments and full name."),
    (494,23):row("Elizabeth J Weed","No dated workplace is independently linked to this unnumbered row. A near-exact name with a different initial is not a match.",
                 "Seek signed full name and two corroborators. Keep Elizabeth R Weed separate."),
    (494,24):row("Elizabeth R Weed","No dated pre-OSS employment is substantiated. The adjacent Elizabeth J entry cannot supply missing identifiers.",
                 "Verify the middle name and earlier work directly from the personnel file."),
    (494,25):row("J M Weed","Initials alone are insufficient to identify a named person from the directory and wartime-source leads.",
                 "Recover the original expanded name before choosing an occupation or prior employer.",status=ID),
    (494,26):row("Ruth E Weed","Genealogy and similar initialized records did not provide an independent wartime identity marker or dated work.",
                 "Seek a signed early work statement and another identifying record."),
    (494,27):coded("John W Weeden","The May 1942 concordant intake predates the OSS. The pattern or model maker code does not name a shop; a separate literal is not interchangeable.",
                  "Find named shop and first assignment; do not adopt an unlinked same-name census record.",prior=F),
    (494,28):row("George W Weege","One initialized Army literal and later same-name notices do not identify a dated earlier role for this unnumbered filing.",
                 "Compare signed middle name and an independent wartime assignment; exclude unrelated later notices.",status=ID),
    (494,29):row("Clair H Weeks",WEEKS,"Compare the unnumbered jacket with the numbered filing and Fullerton OH 2536, retaining both printed rows.",identity=AMB,status=ID),
    (494,30):row("Clair H Weeks",WEEKS,"Verify the numbered jacket and the 1942 intake with the oral history; do not replace the printed value with a literal search hit.",identity=AMB,status=ID),
    (494,31):row("Grohl H Weeks","No inspectable earlier-work source under the unusual spelling or its variants independently links to this filing.",
                 "Recover the signed given name and dated employment or unit before assigning a similar spelling."),
    (494,32):row("Robert O Weeks","One literal Army observation is not independently linked to the unnumbered filing; the common surname is not corroboration.",
                 "Use signed middle name and two independent identity markers before assigning a job.",status=ID),
    (494,33):row("Clarence Weems Jr.",WEEMS,"Seek the signed Army commission/transfer and Kim's Project Eagle pp. 67–68 or a 1941 Shreveport directory entry to check Beaird.",prior=H,old="completed",status="verified_employer_found"),
    (494,34):coded("Michael K Weese","The concordant January 1942 intake records unskilled printing or publishing work without naming a firm. The Army entry predates the OSS.",
                  "Find the named printer or publisher and first military unit.",prior=F),
    (494,35):coded("Walter E Weese","The July 1942 Army entry groups college presidents, professors and instructors. It identifies neither a school nor his exact role.",
                  "Seek a dated college directory or signed work statement before assigning a teaching title.",prior=F),
    (494,36):row("Betty E Weethee","Exact and variant name searches did not substantiate a dated earlier job or an independent appointment link.",
                 "Verify original spelling and signed civilian work record."),
    (494,37):row("Theodore G Wege","Searches by Wege and related spellings did not bridge this unnumbered record to a dated employer.",
                 "Recover signed middle name and an earlier dated paper in the original jacket."),
    (494,38):row("Herbert A Weger","The padded protected name agrees with a November 1945 Army observation, after OSS dissolution. This is a candidate identity, not pre-OSS work.",
                 "Confirm the unpadded form and find an earlier record. Do not backdate the 1945 observation.",identity=Q,status=ID),
    (494,39):row("Alice E Wegner","No independent pre-OSS job or wartime appointment is supported by the unnumbered initialized name.",
                 "Verify signed name and workplace without adopting a family or same-surname record."),
    (494,40):row("Alfred P Wehren","The Bowdoin student material offers inconsistent middle initials and postwar class context. It does not independently link or date an earlier role for this person.",
                 "Compare signatures, wartime identity and dates; do not infer a pre-OSS post from a postwar class year.",status=ID),
    (494,41):row("Numa A Wehrle",WEHRLE,"Check the original signed name order and U.S. enlistment and AVAC lists; keep Louis Wehrle's separate career out of this profile.",identity=Q,status=ID),
    (494,42):coded("John E Wehrum","The concordant January 1941 Army date predates OSS. The clerk/checker category does not name a firm; the matching grade in a cemetery transcription corroborates only general service.",
                  "Find a signed named employer and pre-OSS unit; do not assign postwar legal references to this first sergeant.",prior=F),
    (494,43):coded("Arthur H Wehry","The concordant February 1945 Army record gives photographer without a studio, dates or specific OSS transfer.",
                  "Find signed civilian assignment and earlier military orders before supplying a studio or assignment.",prior=F),
    (494,44):row("Cheng S Wei","The word Chinese is printed in the rank column; it is not a military grade or proof of a particular unit. Variant searches did not substantiate a dated earlier affiliation.",
                 "Obtain the original Chinese characters and a dated assignment. Do not expand the initial or merge Wen Yuan Wei.",status=ID),
    (494,45):row("Wen Yuan Wei","No unambiguous date and identity bridge was found across romanization or name-order variants.",
                 "Seek the signed character form and recruitment or earlier appointment. Keep Cheng S Wei separate.",status=ID),
    (494,46):row("Charles F Weible","The Pennsylvania official death index gives a same-name candidate who died in 1926; that person cannot be the wartime filing. Other spellings remain unbridged.",
                 "Recover a signed full name, age marker, and pre-OSS work statement.",status=ID),
    (495,1):row("Ray J Weichbrodt","A padded miss and one earlier Army literal do not distinguish the indexed person from exact-name generations in local listings.",
                "Find original middle name and dated protected bridge; do not borrow the Rochester directory occupation.",status=ID),
    (495,2):row("William H Weick","The padded Army lead agrees on name and July 1941 record. This one lead is not corroborated by a second independent source, and a technical code is not a named shop.",
                "Verify the original protected field and the dated service bridge before assigning the military entry or occupation.",identity=Q,status=ID),
}
PINS={pos:("name_agrees",date,code,ENTRY) for pos,date,code in (
    ((494,18),"1942-07-14","736"),((494,21),"1943-07-22","794"),((494,27),"1942-05-04","517"),
    ((494,34),"1942-01-28","849"),((494,35),"1942-07-22","011"),((494,38),"1945-11-02","499"),
    ((494,42),"1941-01-27","103"),((494,43),"1945-02-08","056"),((495,2),"1941-07-08","781"),
)}
LITERAL={**{(494,r):n for r,n in ((18,1),(21,1),(27,2),(28,1),(29,1),(30,1),(32,1),(33,1),(34,1),
                                  (35,1),(38,1),(42,1),(43,1))},(495,1):1,(495,2):1}
FIELDS={(494,21):("Sgt.",""),(494,35):("T/Sgt.",""),(494,42):("1/Sgt.",""),(494,44):("Chinese","")}


def verify_weeks_pair(db):
    rows=db.execute("""
        SELECT source_row_number, s.display_name, person_id, coalesce(serial_number_normalized,'') <> ''
        FROM source_records s JOIN person_source_links USING(source_record_id)
        WHERE source_page=494 AND source_row_number IN (29,30) AND box_number=822 ORDER BY 1
    """).fetchall()
    if (len(rows)!=2 or rows[0][2]==rows[1][2] or [r[:2]+r[3:] for r in rows]!=[
            (29,"Clair H Weeks",0),(30,"Clair H Weeks",1)]):
        raise ValueError("Retain both independent Clair H Weeks filings and their protected-field distinction.")


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    verify_weeks_pair(db)
    verify_cohort(db,archive,box=BOX,location=LOC,
        printed={pos:PrintedRow(v[0],v[1],*FIELDS.get(pos,("",""))) for pos,v in ROWS.items()},
        pinned=PINS,literal=LITERAL,exact_misses=frozenset({(494,30),(494,41)}),
        padded_misses=frozenset({(495,1)}),padded_matches=frozenset({(494,38),(495,2)}))
    old=[load_old(OLD)]
    idx,army,tech,codes=official()
    docs=[dict(army,key=P+"army",locator="Protected Box 822 comparisons; no service identifiers published."),
          dict(tech,key=P+"tech",locator="Army entry layouts and coding."),
          dict(codes,key=P+"codes",locator="Civilian occupational categories, not named employers.")]
    for key,old_key in (("coi","nlk-clarence-weems-b1004"),("kunming","nikh-clarence-weems-photo-b1004")):
        docs.append(dict(prior_item(old,"sources",old_key),key=P+key))
    for k,url,title,creator,publisher,date,locator,quality in (
        ("kim","https://providencemag.com/2016/10/lost-cause-the-american-christians-of-north-korea-in-the-second-world-war/",
         "Lost Cause: The American Christians of North Korea in the Second World War","Robert S. Kim",
         "Providence","2016-10-11","Clarence Weems Jr. paragraph: civilian Army intelligence, July commission and March OSS start.",C),
        ("frus","https://history.state.gov/historicaldocuments/frus1945v07/d21",
         "Memorandum by the Second Secretary of Embassy in China (Boehringer)","Boehringer",
         "Office of the Historian, U.S. Department of State","1945-02-06",
         "FRUS 1945, vol. VII, China, document 21, p. 46; identifies Captain Weems in OSS work and describes him as a Navy officer.",A),
        ("lee","https://www.riss.or.kr/search/detail/DetailView.do?control_no=0033c92bfa8c547b47de9c1710b0298d",
         "Korean Studies by American Missionary Kids: Focusing on Clarence N. Weems Jr.","Lee Young-mi",
         "Inha University Institute of Korean Studies / RISS","2024","English abstract: Weems Jr.'s Vanderbilt degrees and Harvard study.",C),
        ("sigma1931","https://www.pikearchive.org/wp-content/uploads/2017/11/PKA_SD_1931_DEC.pdf#page=48",
         "The Shield and Diamond, December 1931",None,"Pi Kappa Alpha","1931-12",
         "Vanderbilt Sigma Alumni News; Clarence Weems working in the Congressional Library.",C),
        ("sigma1930","https://www.pikearchive.org/wp-content/uploads/2017/11/PKA_SD_1930_DEC.pdf#page=64",
         "The Shield and Diamond, December 1930",None,"Pi Kappa Alpha","1930-12",
         "Vanderbilt chapter report identifies Clarence Weems as its president.",C),
        ("weeks","https://coph.fullerton.edu/collections/OHP_18_OSS%20Finding%20Aid.pdf#page=9",
         "Office of Strategic Services in World War II Oral History Project: finding aid","Heidi Vion, interviewer",
         "California State University, Fullerton, Center for Oral and Public History","1996-02-22",
         "OHP 18, OH 2536, Clair Weeks interview abstract; Disney, Signal Corps and subsequent OSS service.",B),
        ("disney","https://www.latimes.com/archives/la-xpm-1996-09-05-mn-40834-story.html",
         "Clair Weeks; Longtime Disney Animator",None,"Los Angeles Times","1996-09-05",
         "Obituary: animation employment and military interruption.",C),
        ("wehrle","https://www.researchgate.net/publication/408305605_Database_for_Volunteer_Ambulance_Units_in_the_Battle_of_France_1940",
         "Database for Volunteer Ambulance Units in the Battle of France 1940","Ralph Grillo",
         "Author's research compilation / ResearchGate","2026-07","Printed p. 471, Andre Numa Wehrle entry; earlier AVAC service and later OSS lead.",
         "D_correlative_or_secondary"),
        ("grillo","https://www.academia.edu/173753444/American_and_British_Volunteer_Ambulance_Drivers_and_Their_Units_Battle_of_France_1940",
         "American and British Volunteer Ambulance Drivers and Their Units, Battle of France 1940","Ralph Grillo",
         "Author's research compilation / Academia.edu",None,"Volunteer occupations section, Andre Wehrle; same author as the database.",
         "D_correlative_or_secondary"),
        ("smithsonian","https://www.govinfo.gov/content/pkg/SERIALSET-10743_00_00-002-0513-0002/pdf/SERIALSET-10743_00_00-002-0513-0002.pdf#page=23",
         "Annual Report of the Smithsonian Institution, 1941","Smithsonian Institution",
         "U.S. Government Publishing Office","1941","PDF image 23: Joseph E. Weckler Jr. appointment on March 1, 1941; candidate only.",A),
        ("weckler","https://www.publicanthropology.org/american-anthropologist-1964/",
         "Joseph E. Weckler Jr. 1906–1963: abstract of obituary","Harry Hoijer",
         "American Anthropologist / Center for a Public Anthropology","1964",
         "Biographical entry describing the 1943 inter-American affairs role; candidate only.",C),
        ("wedler-order","https://www.6thinfantry.com/wp-content/uploads/2020/06/medal-of-honor-awards-posthumously-WWII_Part1.pdf#page=49",
         "War Department General Orders: awards","War Department",
         "6th Infantry Division Association, digitized copy",None,
         "PDF image 49, p. 9 of the order; Army service award for Sgt. Arthur J. Wedler with protected field withheld.",A),
        ("wedler-obit","https://www.washingtonpost.com/archive/local/1989/06/02/audrey-mars-dies/5b3c7176-ce71-4399-a401-819ea4f01f38/",
         "Arthur J. Wedler: CIA Communications Officer",None,"The Washington Post","1989-06-02",
         "Named obituary entry; engineering-school dates unspecified and postwar CIA service only.",C),
        ("wehrum","https://www.interment.net/data/us/ny/suffolk/national/records-wat-weh.htm",
         "Long Island National Cemetery: Wat–Weh",None,"Interment.net",None,
         "John E. Wehrum entry; WWII Army first sergeant.", "D_correlative_or_secondary"),
        ("wehren","https://core.ac.uk/download/214026453.pdf#page=3",
         "The Bowdoin Orient",None,"Bowdoin College / CORE",None,
         "PDF image 3 and college-year references; Alfred Wehren class-year lead, not an earlier job.",C),
        ("weible","https://www.phmc.state.pa.us/bah/dam/rg/di/r11_090_DeathIndexes/Death_1926/D-26%20W-X-Y-Z.pdf#page=54",
         "Pennsylvania Death Index, 1926",None,"Pennsylvania State Archives","1926",
         "PDF image 54; namesake death excludes this candidate from WWII service.",A),
        ("shreveport","https://shreve-lib.org/385/Special-Collections",
         "Special Collections: Shreveport City Directories",None,"Shreve Memorial Library",None,
         "Directory finding aid only, a route to verify the unaccepted 1941 Beaird lead.",B),
    ):
        docs.append(source(P+k,url,title,creator,publisher,date,locator,quality))
    orgs=[existing_org(db,key,oid) for key,oid in (
        (P+"army-org","28a26f92-78af-5a1a-9c09-a843eb5975b4"),
        (P+"loc","11a2ad2b-e917-5a2a-abe3-9c391b43a51a"),
        (P+"vanderbilt","b80a1725-aae0-5e08-8125-ce629dd89a60"),
        (P+"harvard","45ddf347-21c6-59f5-a8ae-517418adf941"),
        (P+"mis","cd1ea3ba-8a00-5c7b-8df9-9642abd73371"),
        ("military-intelligence-service-b1004","cd1ea3ba-8a00-5c7b-8df9-9642abd73371"),
        (P+"avac","1c73d991-fff1-5478-87a8-80e56e16addf"),
    )]
    refs={(494,19):("smithsonian","weckler"),(494,21):("wedler-order","wedler-obit"),
          (494,29):("weeks","disney"),(494,30):("weeks","disney"),(494,33):("coi","kunming","frus","shreveport"),
          (494,40):("wehren",),(494,41):("wehrle","grillo"),(494,42):("wehrum",),(494,46):("weible",)}
    career={
        (494,33):[
            result("mis","M.I.S. Far East Branch","Civilian Korea specialist","government_assignment","high",C,
                "February 1942 civilian entry to July 1942 commission, month precision.",BOUNDED,
                "Kim reports that Weems joined Army intelligence as a civilian in early 1942 before his July commission; a May letter locates the pre-commission work in the MIS Far East Branch.",
                "This is his last documented civilian government role before military service, separate from later uniformed intelligence work. The appointment day and pay record are not verified.",
                ("kim","coi"),("frus",),start="1942-02",end="1942-07",last=True,location=("Washington","District of Columbia","United States")),
            result("loc","Congressional Library","Library worker; title not stated","employment","high",C,
                "Reported in December 1931, not a hire or separation date.",EARLY,
                "The December 1931 Vanderbilt alumni report says Clarence Weems was working in the Congressional Library in Washington.",
                "The prior chapter report identifies him at Vanderbilt, corroborated by Lee's academic biography. No department, job title, duration or claim of last pre-service employer is made.",
                ("sigma1931",),("sigma1930","lee"),field="named",location=("Washington","District of Columbia","United States")),
            result("vanderbilt","Vanderbilt University","History student; bachelor's and master's degrees reported","student","high",C,
                "Named in the 1930 Vanderbilt chapter report; precise attendance span not established.",EARLY,
                "Lee's study describes Weems's Vanderbilt history degrees; the 1930 chapter report independently identifies him at Vanderbilt.",
                "This is study evidence, not employment by Vanderbilt.",
                ("lee","sigma1930"),location=("Nashville","Tennessee","United States")),
            result("harvard","Harvard University","Student","student","high",C,
                "Study after Vanderbilt, prior to wartime intelligence service; exact attendance dates not established.",EARLY,
                "Lee's biography identifies Weems as having studied at Harvard after Vanderbilt.",
                "No Harvard degree or employment inferred.",
                ("lee",),location=("Cambridge","Massachusetts","United States")),
        ],
        (494,41):[result("avac","American Volunteer Ambulance Corps","Ambulance volunteer, proposed identity","volunteer","medium",
            "D_correlative_or_secondary","Reported during the 1940 campaign in France.",EARLY,
            "Grillo records Andre Numa Wehrle as an American Volunteer Ambulance Corps participant in France before his later OSS association.",
            "Qualified identity: the unusual reversed names fit, but the protected comparison did not confirm the match. No pay, exact role or handoff is established.",
            ("wehrle",),("grillo",),start="1940",location=(None,None,"France"))],
    }
    for pos in ((494,21),(494,27),(494,34),(494,42)):
        date=PINS[pos][1]
        timing="Earlier Army entry predates the creation of the OSS." if pos!=(494,21) else (
            "The award covers 1944–45, but the original appointment has not been found; the card supplies branch entry only.")
        career[pos]=[result("army-org","U.S. Army","Enlisted Army service","military_assignment","high",A,
            f"Army entry on {date}; first unit and exact handoff not known.",EARLY if pos!=(494,21) else OPEN,
            f"The concordant Army intake record dates entry to {date}.",timing,("army",),
            ("tech",)+refs.get(pos,()),start=date,location=(None,None,"United States"))]
    scope=PINS.keys()|LITERAL.keys()|{(494,41),(495,1)}
    aliases={(494,33):["Clarence N. Weems Jr.","Clarence Norwood Weems Jr."],(494,41):["Andre Numa Wehrle"]}
    batch=None
    for page in (494,495):
        index=dict(idx,key=P+("index" if page==494 else "index-495"),stable_url=idx["stable_url"]+f"#page={page}",
                   locator=f"Box 822 filings on printed p. {page}; protected fields withheld.")
        cases={pos[1]:(v[0],BOX,v[2],1,v[3],v[4],aliases.get(pos),v[5],v[6],
               (("army","tech","codes") if pos in scope else ())+refs.get(pos,()),career.get(pos,[]))
               for pos,v in ROWS.items() if pos[0]==page}
        part=assemble(db,started,completed,[index,*docs],orgs,cases,prefix=P,page=page,access_date=DATE,
            reviewer="Before OSS: Box 822 civilian and commissioned roles, an unresolved pair and earlier Army work")
        for r,u,a in zip(cases,part["person_updates"],part["research_attempts"],strict=True):
            if cases[r][5] in {ARCHIVE,ID}:
                u["archival_review_priority"]="high"
            a.update(query_variant_type="box822_documentary_review",
                query_text=f'"{cases[r][0]}": p. {page}/{r}; exact and variant names; earlier-work and wartime records.',
                rejection_reasons=cases[r][7],candidate_sources_rejected=int(cases[r][5]==ID or (page,r)==(494,33)))
        if batch is None:
            batch=part
        else:
            batch["sources"].append(dict(index,access_date=DATE))
            for k in ("affiliations","claims","person_updates","research_attempts"):
                batch[k].extend(part[k])

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def links(primary,context):
        return [dict(source_key=P+k) for k in primary]+[
            dict(source_key=P+k,support_type="context_only") for k in context]

    def revise(key,statement,note,timing,primary,context=(),**fields):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
            identity_match_assessment=note,match_notes=note,temporal_assessment=timing,
            sources=links(primary,context),**fields)

    for r,slug,category in (
        (18,"richard-j-weckesser","chauffeur or driver"),(21,"arthur-j-wedler","machinist apprentice"),
        (27,"john-w-weeden","pattern or model maker, except paper"),(34,"michael-k-weese","unskilled printing or publishing worker"),
        (35,"walter-e-weese","college president, professor or instructor"),(42,"john-e-wehrum","checker"),
        (43,"arthur-h-wehry","photographer"),
    ):
        pos=(494,r)
        timing="An Army intake observation is not a civilian end date, a named workplace, or an OSS transfer."
        amend("affiliations",f"{slug}-army-occupation-b1004",end_date=None,date_precision=timing,
              pre_oss_temporal_basis=EARLY if r in {27,34,42} else OPEN,research_notes=ROWS[pos][5])
        revise(f"occupation-{slug}-b1004",f"The Army observation dated {PINS[pos][1]} records the category: {category}.",
               ROWS[pos][5],timing,("army","codes"),("tech",))
    revise("identity-arthur-j-wedler-b1004","The Army entry and later War Department award agree with the indexed Arthur J. Wedler and his protected identifier.",
           WEDLER,"The award period documents wartime service, not a dated job or prior unit.",
           ("index","army","wedler-order"),("wedler-obit",))
    amend("affiliations","clarence-weems-mis-b1004",role_title="Commissioned Army intelligence officer (Korea specialist)",
          organization_name_as_found="Army intelligence",occupation="military intelligence officer",
          relationship_type="military_assignment",start_date="1942-07",end_date=None,city=None,state_or_region=None,
          date_precision="Commission reported in July 1942; joined OSS in March 1943. Exact unit and transfer order missing.",
          research_notes=WEEMS)
    revise("immediate-clarence-weems-mis-b1004","Commissioned Army intelligence service probably preceded Weems's March 1943 OSS appointment.",
           WEEMS,"The May 1942 Far East Branch address predates the commission and does not establish the billet at transfer; the 1945 memo calls him a Navy officer.",
           ("kim",),("coi","frus","kunming"))
    revise("identity-clarence-n-weems-b1004","The uncommon name, junior suffix and Korean specialization link the indexed filing to Captain Clarence N. Weems of the OSS.",
           WEEMS,"The March 1943 OSS start and later deployment are distinct from his 1942 civilian entry and Army commission.",
           ("index","kim","frus","kunming"),("coi","lee"))
    for r,note,primary,context in (
        (19,WECKLER,("smithsonian",),("weckler","index")),
        (29,WEEKS,("weeks","disney"),("index","army")),
        (30,WEEKS,("weeks","disney"),("index","army")),
    ):
        pid,=db.execute("SELECT person_id FROM source_records JOIN person_source_links USING(source_record_id) "
                        "WHERE source_page=494 AND source_row_number=?",(r,)).fetchone()
        batch["claims"].append(dict(key=f"{P}candidate-{r}",person_id=pid,claim_type="identity",
            claim_text=note,evidence_paraphrase=note,identity_match_assessment=note,match_notes=note,
            temporal_assessment="Candidate chronology not attributed to this filing pending a person-specific bridge.",
            source_quality=A if r==19 else B,claim_confidence="low",publication_status="withheld_low_confidence",
            sources=links(primary,context)))
    EvidenceBundle.model_validate(batch)
    return batch


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-archive",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    cli.add_argument("--output",type=Path,default=OUT)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
