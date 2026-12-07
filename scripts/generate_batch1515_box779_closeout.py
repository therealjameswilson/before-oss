"""Audit 32 Box 779 filings and distinguish civilian work from the timing of OSS entry."""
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
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOCATION, DATE, P = 779, "230/86/42/02", "2026-12-07", "b1515-box779-"
OUT = ROOT / f"research/evidence-box779-closeout_batch-1515_{DATE}.json"
OLD = (
    "evidence-page468-francis-e-tifft-to-paul-tinken-review_batch-956_2026-10-29.json",
    "evidence-page469-george-s-tinlakos-to-bentley-tobin-review_batch-957_2026-10-29.json",
    "evidence-page469-gordon-r-tobin-to-page470-n-s-tokutaro-review_batch-958_2026-10-29.json",
)
F, FULL, TEMP, VERIFIED = "confirmed", "completed", "needs_temporal_review", "verified_employer_found"
PIN = {
    (468,40):("name_agrees","1943-03-20","068",ENTRY),
    (468,42):("name_agrees","1942-11-16","992",ENTRY),
    (468,45):("name_agrees","1943-03-16","992",ENTRY),
    (469,1):("name_conflict","1943-01-22","226",ENTRY),
    (469,5):("name_agrees","1943-09-07","006",ENTRY),
    (469,6):("name_agrees","1942-08-14","003",ENTRY),
    (469,11):("name_conflict","1942-12-10","992",RES),
    (469,17):("name_agrees","1942-10-01","097",RES),
    (469,18):("name_conflict","1946-02-25","480",ENTRY),
    (469,19):("name_conflict","1944-07-17","039",ENTRY),
    (469,21):("name_agrees","1943-05-05","992",ENTRY),
    (469,23):("name_agrees","1942-08-07","002",RES),
}
HITS = {(468,40):1,(468,42):1,(468,45):1,**{(469,r):n for r,n in {
    5:1,6:1,9:2,10:1,16:1,21:1,22:1,23:1,26:1,
}.items()}}
OCCS = {
    (468,40):("Semiprofessional occupations, not elsewhere classified","unknown"),
    (468,42):("Student; school not identified on the Army card","student"),
    (468,45):("Student; school not identified on the Army card","student"),
    (469,1):("Cooks, except private family","unknown"),
    (469,5):("Authors, editors and reporters","unknown"),
    (469,6):("Architects","unknown"),
    (469,11):("Student; school not identified on the Army card","student"),
    (469,17):("Managers and officials, not elsewhere classified","unknown"),
    (469,19):("Professional occupations, not elsewhere classified","unknown"),
    (469,21):("Student; school not identified on the Army card","student"),
    (469,23):("Actors and actresses","unknown"),
}

GREEK = ("The exact protected-field card reads George S Tiniakos; name variant, middle initial, January 1943 Army entry "
         "and documented service in the named OSS Greek group corroborate the indexed Tinlakos. The published chronology "
         "documents Greek Army service from October 1938 to January 1940 between two periods in the Greek merchant marine. "
         "It identifies no shipowner and does not link the Army cook classification to a ship or other employer.")
RADIO = ("The protected field and full name align for Calvin L Tinney. Two contemporary trade journals describe his "
         "withdrawal from the Bayuk-sponsored Mutual program by early August 1943. The Billboard reports a pay dispute "
         "with the agency and his reported independent-contractor status; the sponsor, network and agency are not interchangeable. "
         "The announced Blue Network program is not documented as broadcast by these reports. September 7 dates the Army "
         "card; contemporary trade coverage separately dates his reporting for active Army Air Forces duty to September 27.")
TISCH = ("The exact protected-field reserve card spells the given name Lawrence and agrees on surname and middle initial. "
         "Wharton and the broadcasting museum document Laurence A Tisch's 1943 graduate degree, after the December 1942 "
         "reserve card. The museum also documents his 1942 NYU degree and wartime Army OSS service. Neither school is "
         "shown to employ him. The reserve date establishes neither activation nor the immediate OSS predecessor.")
TITIEV = ("ANU's 1954 biographical introduction dates Titiev's Harvard doctorate to 1935, describes a year of National Park "
          "Service work before Michigan, and places the 1942 Michigan training-program appointment before 1943 OSS entry. "
          "The source establishes that order, not the exact handoff or whether the faculty appointment ended; contemporary "
          "Michigan Academy publications still identify him with the university.")
TITUS = ("The exact Army card and MoMA chronology support the Roy Titus identity. MoMA separates his earlier London work "
         "for the British affiliate from the later American company and identifies OSS as the interruption in his U.S. career. "
         "This supports the named last civilian employer but the 1942 reserve accession does not date active duty or OSS entry.")
CARL = ("The protected field on 469/19 points to the truncated Army name Carl Tjerandse and July 1944 entry. WSU's "
        "chronology and federal personnel directories establish the distinctive name and separate appointments. The May 1943 "
        "register locates him at USDA's Office of Land Use Coordination, and the May 1944 register lists another person in "
        "charge of land-policy coordination. Neither supplies Tjerandsen's departure date, a later employer, or an OSS handoff. "
        "The other printed filing has a different protected field and does not inherit this career.")
TOBARI = ("The exact Army card and wartime student list document the name and University of Utah study. The university's "
          "oral-history account documents 1943 Army entry and service with the 442nd Regimental Combat Team. The reviewed "
          "sources do not date an OSS transfer or establish that the unit or student affiliation directly preceded OSS.")
TIVEY = ("The padded comparison selects Kenneth D Tivy on a February 1946 card, after OSS dissolution. The 1940 Texas "
         "National Guard pictorial roster supplies a prewar Kenneth D Tivy, a plausible lead but not a direct link to the "
         "different indexed spelling. The 1946 record cannot date first entry or transfer to OSS.")
TOBIN = ("The contemporary political science journal names Irwin M Tobin on leave from Rhode Island State College "
         "while working in England for the Office of War Information. A 1946 notice records subsequent OSS service. "
         "Keep the historical college and intervening federal assignment separate; no exact resignation or transfer date is supplied.")
TIRPIK = ("The secondary roster has a Tirpik with different initials; the one literal Army candidate does not agree on "
          "a directly comparable protected field. Neither source is a sufficient bridge to the indexed Joseph Tirpik.")
THAI = ("The index to E Bruce Reynolds's scholarly book cross-references Chamrun Disayanon and Chamroon Tishyananda. "
        "This is a useful transliteration lead for the printed Chamroon Tishyarandara, but the index entry alone does not "
        "resolve the filing or establish a pre-OSS occupation. Seek the body pages and independently linked Thai records.")

# Printed name, prior identity/status, reviewed identity/status, evidence and follow-up.
ROWS = {
    (468,40):("Richard W Tims",H,OCC,H,OCC,None,"Find the named earlier occupation or employer; do not assign to Richard Tims."),
    (468,41):("Richard Tims",U,ARCHIVE,U,ARCHIVE,"The separately indexed Richard W Tims has a concordant card, not a bridge between filings.","Seek original signature and the first named work or posting."),
    (468,42):("Charles P Tindall",H,OCC,H,OCC,None,"Find a dated school record; the Army category names no school."),
    (468,43):("Francis S Tindall",U,ARCHIVE,U,ARCHIVE,"No dated work independently tied to the initialized filing.","Seek full middle name and prior work on a signed document."),
    (468,44):("Edgar J Tingle",U,ARCHIVE,U,ARCHIVE,"No independently linked appointment or employer established.","Seek first assignment and full signed name."),
    (468,45):("Joseph Tinkelman",H,OCC,H,OCC,None,"Find the school, any civilian work, and the transfer sequence."),
    (468,46):("Paul Tinken",U,ARCHIVE,U,ARCHIVE,"No independently verified earlier employer under the indexed spelling.","Find the original form before adding a spelling alias."),
    (469,1):("George S Tinlakos",H,FULL,H,FULL,GREEK,"Seek Greek Army and merchant shipping records and a precise U.S. OSS transfer."),
    (469,3):("Gerhard Tinner",U,ARCHIVE,U,ARCHIVE,"A later namesake mentioned in economic research does not establish an OSS bridge.","Check the signed file and original language form."),
    (469,5):("Calvin L Tinney",F,VERIFIED,F,TEMP,RADIO,"Seek the agency contract, any performed Blue program, and the first OSS assignment."),
    (469,6):("Paul Tinney",F,OCC,F,OCC,None,"Seek a dated architecture directory or licensing record naming the practice."),
    (469,7):("Louise H Tipp",U,ARCHIVE,U,ARCHIVE,"Loose same-name directory leads do not connect the filing to a dated civilian workplace.","Verify complete signed name and relevant wartime location."),
    (469,8):("Timonthy L Tippit",U,ARCHIVE,U,ARCHIVE,"Preserve printed Timonthy. Timothy and Tippett search variants did not resolve the filing.","Verify spelling from the signed original before attributing a job."),
    (469,9):("Lloyd R Tipton",U,ARCHIVE,U,ID,"Two literal Army leads remain unrelated without a direct protected-field match or other corroboration.","Check the signed name, service record and earliest posting."),
    (469,10):("Joseph Tirpik",U,ARCHIVE,U,ID,TIRPIK,"Find a roster with full name, compatible field and wartime assignment."),
    (469,11):("Laurence A Tisch",H,OCC,H,TEMP,TISCH,"Find reserve activation, the degree date and first OSS assignment; no immediate student or payroll attribution."),
    (469,12):("Chamroon Tishyarandara",U,ARCHIVE,U,ID,THAI,"Examine Reynolds printed pages 114 and 269 and Thai-language personnel and education records."),
    (469,13):("Paul Tison",U,ARCHIVE,U,ARCHIVE,"No pre-OSS record was linked safely to this name, including French-language leads.","Seek full signed name and nationality or a first posting."),
    (469,14):("Mischa Titiev",F,VERIFIED,F,VERIFIED,TITIEV,"Seek the National Park Service appointment and the end dates of the university training assignment."),
    (469,15):("Austin E Titus",U,ARCHIVE,U,ARCHIVE,"No supported pre-OSS employer for this initialized filing.","Check the signature and agency, branch or prior employment."),
    (469,16):("Gerald Titus",U,ARCHIVE,U,ID,"A literal Army card has no direct protected-field match and no independent wartime bridge.","Find a second identifier before attribution."),
    (469,17):("Roy Titus",F,VERIFIED,F,VERIFIED,TITUS,"Find the British employer's legal name and the effective military or OSS appointment date."),
    (469,18):("Kenneth D Tivey",U,ARCHIVE,"probable",ID,TIVEY,"Verify the shortened protected field, signed surname and any continuation from the Texas National Guard."),
    (469,19):("Carl Tjerandsen",H,FULL,H,VERIFIED,CARL,"Seek duty changes after May 1943 and the Army and OSS entry documents."),
    (469,20):("Carl Tjerandsen","ambiguous",ARCHIVE,"ambiguous",ID,"The two names coincide but the protected fields differ; only 469/19 is linked to the university and federal chronology.","Compare both folders and preserve separate records and profiles."),
    (469,21):("Joseph M Tobari",F,FULL,F,TEMP,TOBARI,"Find the original first OSS status and determine whether 442nd service preceded it."),
    (469,22):("Abraham J Tobias",H,FULL,H,FULL,"The Smithsonian finding aid documents prewar Federal Arts Project work and Army Air Forces design before OSS. The literal reserve candidate does not independently date either.","Seek the original Army and OSS assignments; do not infer activation from a literal name."),
    (469,23):("Bentley Tobin",F,OCC,F,OCC,None,"Seek a dated acting program or employer. The 1948 law-school class does not establish pre-OSS law work."),
    (469,24):("Gordon R Tobin",U,ARCHIVE,U,ID,"The short-field comparison missed and no literal lead corroborates the filing.","Verify the signed original and the type of the protected field."),
    (469,25):("Irwin M Tobin",F,VERIFIED,F,VERIFIED,TOBIN,"Find the notices of entry, leave and transfer, with the 1944 observation separate from exact start."),
    (469,26):("John D Tobin",U,ARCHIVE,U,ID,"One Army literal lead lacks independent identification; common-name records remain separate.","Require two identifying details beyond the printed name."),
    (469,27):("Robert P Tobin",U,ARCHIVE,U,ARCHIVE,"Searches did not link the initialized filing to a dated pre-OSS employer.","Check original signature and service chronology."),
}


def army_note(pos):
    _, date, _, layout = PIN[pos]
    event = "Army reserve accession, not activation" if layout == RES else "Army accession"
    return (f"The Army card records {event} on {date}. Its civilian category is {OCCS[pos][0]}. "
            "The card does not name an employing organization, date civilian work or establish the OSS transfer.")


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old=[load_old(f) for f in OLD]
    idx,army,tech,codes=official()
    old_docs={
        "greek":"after-battle-tiniakos-b957","monument":"us-war-memorials-tiniakos-b957",
        "mbc":"mbc-tisch-b957","wsu":"wsu-tjerandsen-b957","tobari-utah":"utah-tobari-b957",
        "tobias":"smithsonian-tobias-b957","apsr44":"apsr-irwin-tobin-owi-b958",
        "apsr46":"apsr-irwin-tobin-postwar-b958",
    }
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=468",
             archival_identifier="RG 226, Entry A1-224, Box 779",locator="Printed p. 468 rows 40–46."),
        dict(idx,key=P+"index469",stable_url=idx["stable_url"]+"#page=469",
             archival_identifier="RG 226, Entry A1-224, Box 779",locator="Printed p. 469 rows 1, 3 and 5–27; distinct Tjerandsen filings."),
        dict(army,key=P+"army",locator="Box 779 protected-field and bounded literal comparisons; identifiers withheld."),
        dict(tech,key=P+"tech",locator="Physical pp. 44–46; accession and reserve layout; name-field limitations."),
        dict(codes,key=P+"codes",locator="Historical civilian categories, not named employers."),
        *(dict(prior_item(old,"sources",key),key=P+local) for local,key in old_docs.items()),
        source(P+"radio-start","https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1941/1941-07-28-BC.pdf#page=12",
               "Bayuk Expanding",None,"Broadcasting","1941-07-28","Printed p. 12; announces August program launch and names network and production station.",C),
        source(P+"radio-end","https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1943/1943-08-09-BC.pdf#page=28",
               "Broadcasting: Mutual program change",None,"Broadcasting","1943-08-09","Printed p. 28; Tinney withdrew and Sam Balter replaced him.",C),
        source(P+"contract","https://www.worldradiohistory.com/Archive-All-Music/Billboard/40s/1943/Billboard%201943-08-14.pdf#page=11",
               "Cal Tinney, Ex-Bayuk-Mutual, Set for Blue Net Sustainer",None,"The Billboard","1943-08-14",
               "Printed p. 11; separation, reported contractor classification, pay dispute and prospective Blue program.",C),
        source(P+"active-duty","https://www.worldradiohistory.com/Archive-All-Music/Billboard/40s/1943/Billboard%201943-10-09.pdf#page=9",
               "Tinney Can't Talk Back; He's in Army",None,"The Billboard","1943-10-09",
               "Printed p. 9; retrospective confirmation of reporting on September 27 and prospective Blue plans.",C),
        source(P+"wharton","https://magazine.wharton.upenn.edu/issues/anniversary-issue/dreamer-behind-a-born-in-brooklyn-empire-laurence-a-tisch-wg-43/",
               "Dreamer Behind A ‘Born-In-Brooklyn’ Empire: Laurence A. Tisch, WG '43",None,"Wharton Magazine",None,"Title and alumni class year; degree rather than appointment.",B),
        source(P+"titiev-anu","https://openresearch-repository.anu.edu.au/server/api/core/bitstreams/97d1413e-cddf-4d92-b5cd-e1bd6a8de5f9/content#page=2",
               "Chinese Elements in Japanese Culture: biographical introduction",None,"Australian National University",
               "1954-07-27","PDF image 2; biographical introduction to the sixteenth George Ernest Morrison Lecture.",B),
        source(P+"titiev-mas","https://www.michigan.gov/-/media/Project/Websites/egle/Documents/Programs/GRMD/Catalog/06/GIMDL-MASALV29.PDF?rev=d107a57d413e46eda7b722755e80d997#page=1",
               "Papers of the Michigan Academy of Science, Arts and Letters, vol. XXIX",None,"Michigan Academy of Science, Arts and Letters",
               "1944-05","Front matter, officers for 1943; Titiev listed with the University of Michigan; not payroll evidence.",A),
        source(P+"titiev-judaica","https://www.encyclopedia.com/religion/encyclopedias-almanacs-transcripts-and-maps/titiev-mischa",
               "Titiev, Mischa","Ephraim Fischoff and Ruth Beloff","Encyclopaedia Judaica",None,"Biographical entry; titles and dates of NPS work and 1936 Michigan hire.",C),
        dict(prior_item(old,"sources","moma-roy-titus-b957"),key=P+"moma",
             stable_url="https://www.moma.org/momaorg/shared/pdfs/docs/press_archives/5442/releases/MOMA_1976_0102_89a.pdf#page=1"),
        source(P+"titus-obit","https://www.latimes.com/archives/la-xpm-1989-04-20-mn-2093-story.html",
               "Roy Titus; Philanthropist, Executive",None,"Los Angeles Times","1989-04-20","Full name and British affiliate followed by U.S. company.",C),
        source(P+"usda39","https://upload.wikimedia.org/wikipedia/commons/1/1a/Directory_of_organization_and_field_activities_of_the_Department_of_Agriculture%2C_1939_%28IA_directoryoforgan376step%29.pdf#page=32",
               "Directory of Organization and Field Activities of the Department of Agriculture, 1939","U.S. Department of Agriculture",
               "U.S. Government Printing Office","1939","Printed p. 26, Western Region; Idaho State Representative in Moscow.",A),
        source(P+"usda41","https://upload.wikimedia.org/wikipedia/commons/4/44/Directory_of_organization_and_field_activities_of_the_Department_of_Agriculture%2C_1941_%28IA_directoryoforgan431step%29.pdf",
               "Directory of Organization and Field Activities of the Department of Agriculture, 1941","U.S. Department of Agriculture",
               "U.S. Government Printing Office","1941","Printed p. 32, Division of State and Local Planning; Idaho State BAE representative.",A),
        source(P+"usda42","https://upload.wikimedia.org/wikipedia/commons/3/37/USDA_%28IA_usda01unit%29.pdf#page=80",
               "USDA staff bulletin, vol. 1 no. 18","U.S. Department of Agriculture","U.S. Department of Agriculture",
               "1942-11-05","PDF image 80; identifies Tjerandsen with the Office of Land Use Coordination.",A),
        source(P+"usda43","https://www.govinfo.gov/content/pkg/GOVPUB-CS1-c8a32080209c260c6988fbc61590627a/pdf/GOVPUB-CS1-c8a32080209c260c6988fbc61590627a.pdf#page=206",
               "Official Register of the United States, 1943","U.S. Civil Service Commission","GovInfo / U.S. Government Printing Office",
               "1943","Printed p. 188, positions as of May 1; Carl Tjerandsen in charge of land-policy coordination, USDA.",A),
        source(P+"usda44","https://www.govinfo.gov/content/pkg/GOVPUB-CS1-21a6d72d00265a500a9c6f79417ac800/pdf/GOVPUB-CS1-21a6d72d00265a500a9c6f79417ac800.pdf#page=212",
               "Official Register of the United States, 1944","U.S. Civil Service Commission","GovInfo / U.S. Government Printing Office",
               "1944","PDF image 212, positions as of May 1; lists a different holder of the land-policy position.",A),
        source(P+"oluc","https://www.archives.gov/fort-worth/finding-aids/rg016-secretary-agriculture.html",
               "Records of the Office of the Secretary of Agriculture","National Archives","National Archives",None,
               "Records of the Land Use Coordinator; January 1944 office reorganization, not a personal separation record.",A),
        source(P+"utah-student","https://digicoll.lib.berkeley.edu/record/176281/files/cubanc_35_1_00263103ta.pdf#page=35",
               "Wartime Japanese American student record",None,"Bancroft Library, University of California, Berkeley",
               None,"PDF image 35; Joseph Mamoru Tobari at University of Utah.",A),
        source(P+"texas-guard","https://texashistory.unt.edu/ark:/67531/metapth833790/m1/107/",
               "Historical and Pictorial Review: National Guard of the State of Texas, 1940",None,"Portal to Texas History / Boyce Ditto Public Library",
               "1940","Image 107; roster names Kenneth D. Tivy, not Tivey.",A),
        source(P+"thai","https://assets.cambridge.org/97805218/36012/index/9780521836012_index.pdf#page=2",
               "Thailand's Secret War: The Free Thai, OSS, and SOE During World War II: index","E. Bruce Reynolds","Cambridge University Press",
               "2005","Index cross-reference for Chamrun Disayanon and Chamroon Tishyananda; body pp. 114 and 269 are leads only.",C),
        source(P+"tirpik","https://hellenicnews.com/2020/01/23/the-us-greek-battalion-wwii/",
               "The Greek-American Volunteers of the Greek Battalion, WWII",None,"Hellenic News of America",
               "2020-01-23","Wartime roster uses different initials; not an accepted identity match.",C),
    ]
    ids={
        "army":"0c4e35ec-7297-5e38-a871-3742b6eac546","greek-army":"6cb219a8-d038-5df4-b023-14fe8bd65d8b",
        "penn":"40f6dffe-883f-58ac-8fd0-3f769bfd06fa","harvard":"2566673f-b5f3-5264-bbcf-482524c1e77e",
        "nps":"46c9e5c6-dd04-5ab8-ba4d-b4c9f4aa6165","bae":"fa4fd659-a4df-5b5e-954b-66e205ffe1b5",
        "usda":"309ca729-5942-5834-b601-7d25f4000e84",
        "mutual":"9dce34b6-35f0-5686-b3e8-847601bf60fd","nyu":"54f70fa3-cf82-5149-84fb-72372b2e348a",
        "michigan":"4ee8a858-3cd1-5a2d-94a7-0d3c7a3fdb3a","rubinstein":"a0f80f25-4c74-560a-bfba-cf6d971db419",
        "utah":"becaca99-2c02-5d1a-85c5-8807fe4739e1",
    }
    orgs=[existing_org(db,P+k,id_) for k,id_ in ids.items()]
    for k,n,kind,sector,country,parent,note in (
        ("oluc","Office of Land Use Coordination","federal office","federal_government","United States",ids["usda"],"USDA staff office; keep separate from the Bureau of Agricultural Economics and successor functions."),
        ("uk-rubinstein","Helena Rubinstein (British affiliate)","cosmetics company affiliate","business_and_industry","United Kingdom",None,"Descriptive historical label; legal name and exact corporate relationship have not been established."),
        ("guard","Texas National Guard","state military organization","military","United States",None,"Roster affiliation for a candidate, not a verified match to the OSS filing."),
    ):
        orgs.append(dict(key=P+k,canonical_name=n,historical_name=n,organization_type=kind,sector=sector,
                         country=country,parent_organization_id=parent,normalization_notes=note))

    contexts={
        (469,1):("greek","monument"),(469,3):(),(469,5):("radio-start","radio-end","contract","active-duty"),
        (469,10):("tirpik",),(469,11):("mbc","wharton"),(469,12):("thai",),
        (469,14):("titiev-anu","titiev-mas","titiev-judaica"),(469,17):("moma","titus-obit"),
        (469,18):("texas-guard",),(469,19):("wsu","usda39","usda41","usda42","usda43","usda44","oluc"),
        (469,20):("wsu",),(469,21):("utah-student","tobari-utah"),(469,22):("tobias",),
        (469,25):("apsr44","apsr46"),
    }
    new_roles={
        (469,1):[result("greek-army","Greek Army","Military service; posting not identified","military_assignment","high",C,
                        "October 1938 to January 1940, months as reported",EARLY,
                        "The historical account places George Tiniakos in the Greek Army from October 1938 to January 1940.",
                        "The account places this service between merchant voyages, not immediately before OSS.",
                        ("greek",),("army","monument"),start="1938-10",end="1940-01")],
        (469,11):[result("penn","Wharton School, University of Pennsylvania","Graduate study in industrial engineering","student","high",B,
                         "Graduate class of 1943; enrollment date and relation to active duty unknown",OPEN,
                         "Wharton identifies Laurence A. Tisch as a 1943 graduate; the broadcasting museum records the industrial-engineering degree.",
                         "This documents study, not employment. It postdates the reserve card and does not establish the immediate predecessor.",
                         ("wharton","mbc"),end="1943",location=("Philadelphia","Pennsylvania","United States"))],
        (469,14):[
            result("harvard","Harvard University","Doctoral student in anthropology","student","high",B,"Doctorate dated 1935",EARLY,
                   "The ANU lecture introduction records Mischa Titiev's 1935 Harvard doctorate in anthropology.",
                   "The degree precedes National Park Service work and does not establish Harvard employment.",
                   ("titiev-anu","titiev-judaica"),end="1935",location=("Cambridge","Massachusetts","United States")),
            result("nps","National Park Service","Assistant museum curator and junior archaeologist","employment","high",B,
                   "1935–36, approximate year based on adjacent documented appointments",EARLY,
                   "The ANU introduction puts a year of National Park Service work before Michigan; Encyclopaedia Judaica supplies the titles and dates.",
                   "The NPS appointment is earlier federal employment, not the last documented employer or an immediate OSS predecessor.",
                   ("titiev-anu","titiev-judaica"),start="1935",end="1936",field="named"),
        ],
        (469,17):[result("uk-rubinstein","British affiliate of Helena Rubinstein Inc.","Work for London cosmetics affiliate","employment","high",B,
                         "About two years; exact dates and title unknown",EARLY,
                         "MoMA and the Los Angeles Times record Roy Titus's London work before his American company appointment.",
                         "Keep the British affiliate separate from the U.S. employer. The legal name is not identified.",
                         ("moma","titus-obit"),location=("London","England","United Kingdom"),field="named")],
        (469,18):[result("guard","National Guard of the State of Texas","Listed in prewar guard roster","military_assignment","medium",A,
                         "1940 roster observation only; index match probable",EARLY,
                         "The 1940 Texas National Guard roster lists Kenneth D. Tivy.",
                         "The roster does not link the OSS filing. A later, padded Army lead cannot establish an immediate wartime predecessor.",
                         ("texas-guard",),("army",),location=(None,"Texas","United States"))],
    }

    b=None
    for page in (468,469):
        cases={}
        for pos,(name,prior,old_status,identity,status,match,follow) in ROWS.items():
            if pos[0]!=page:
                continue
            refs=("army","tech")+contexts.get(pos,())+(("index469",) if page==469 else ())
            roles=list(new_roles.get(pos,[]))
            if pos in OCCS:
                point = army_note(pos)
                if not match:
                    match=point
                _,date,_,layout=PIN[pos]
                if pos not in {(469,1),(469,5)}:
                    title="Army reserve accession; activation unknown" if layout==RES else "Army accession; first posting unknown"
                    roles.append(result("army","U.S. Army",title,"military_assignment","medium",A,
                        "Date of accession only; first posting and OSS transfer not established",OPEN,
                        f"The reviewed Army comparison dates the {title.lower().split(';')[0]} to {date}.",
                        match,("army","tech"),start=date))
            if pos == (469,5):
                roles.append(result("army","Army Air Forces","Reported for active duty as an enlisted private","military_assignment","high",C,
                                    "Reported for active duty September 27, 1943; OSS transfer date unknown",OPEN,
                                    "The Billboard reports Tinney began active Army Air Forces duty on September 27, 1943.",
                                    "The early September Army card dates a separate entry observation. Neither supplies a first OSS date.",
                                    ("active-duty",),("army",),start="1943-09-27"))
            variants={
                (469,1):["George S. Tiniakos","George Tiniakos"],(469,5):["Cal Tinney"],(469,11):["Laurence Alan Tisch","Lawrence A Tisch"],
                (469,17):["Roy V. Titus","Roy Valentine Titus"],(469,21):["Joseph Mamoru Tobari"],
            }.get(pos)
            cases[pos[1]]=(name,BOX,old_status,1,identity,status,variants,match,f"Box 779: {follow}",refs,roles)
        part=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=page,
                      reviewer="Before OSS: Box 779 documentary review of federal, civilian and military timelines")
        if b is None:
            b=part
        else:
            for table in ("affiliations","claims","person_updates","research_attempts"):
                b[table].extend(part[table])

    def amend(table,key,**values):
        b[table].append(dict(prior_item(old,table,key),**values))

    def recite(key,statement,sequence,support,context=(),**values):
        amend("claims",key,claim_text=statement,evidence_excerpt=None,evidence_paraphrase=statement,match_notes=statement,
              identity_match_assessment=statement,temporal_assessment=sequence,
              sources=[dict(source_key=P+k) for k in support]+[
                  dict(source_key=P+k,support_type="context_only") for k in context],**values)

    for pos,(title,kind) in OCCS.items():
        page,row=pos
        batch=956 if page==468 else 957
        note=army_note(pos)
        amend("affiliations",f"army-category-row{row}-b{batch}",role_title=title,relationship_type=kind,
              employer_name_status=None,start_date=None,end_date=None,immediate_pre_oss=False,last_civilian_pre_service=False,
              pre_oss_temporal_basis=OPEN,date_precision="Category on the Army card; actual civilian dates unknown.",research_notes=note)
        recite(f"category-row{row}-army-b{batch}",note,"The Army date does not date civilian work.",("army","codes"),("tech",))

    amend("affiliations","mutual-calvin-tinney-b957",organization_key=P+"mutual",relationship_type="professional_affiliation",
          employer_name_status=None,immediate_pre_oss=False,last_civilian_pre_service=False,start_date="1941-08",
          end_date="1943-08",pre_oss_temporal_basis=EARLY,date_precision="Launched August 1941; departure reported by August 9, 1943.",
          research_notes=RADIO)
    recite("mutual-immediate-calvin-tinney-b957",
           "Cal Tinney presented a Bayuk-sponsored radio commentary over Mutual from August 1941 until he withdrew by early August 1943.",
           "Trade accounts date the program and departure; neither proves Mutual was his payroll employer or immediate predecessor.",
           ("radio-start","radio-end","contract"),("active-duty","army"),claim_type="other_pre_oss_affiliation")
    recite("mutual-last-civilian-calvin-tinney-b957",RADIO,"Network carriage and the program sponsorship are not employer proof.",
           ("radio-end","contract","active-duty"),claim_confidence="low",publication_status="rejected")

    amend("affiliations","nyu-laurence-tisch-b957",organization_key=P+"nyu",immediate_pre_oss=False,pre_oss_temporal_basis=EARLY,research_notes=TISCH)
    recite("student-laurence-tisch-b957","Laurence A. Tisch completed a New York University degree in 1942.",
           "NYU attendance predates the later course at Wharton; neither attendance nor the reserve date establishes an OSS predecessor.",
           ("mbc",),("wharton","army"),claim_type="other_pre_oss_affiliation")
    recite("identity-row11-army-b957",TISCH,"December 10, 1942 dates a reserve accession, not active duty or OSS.",
           ("index469","army","mbc","wharton"),("tech",))

    amend("affiliations","umich-mischa-titiev-b957",organization_key=P+"michigan",role_title="Anthropology faculty; 1942 supervisor of the Far East training program",
          end_date=None,immediate_pre_oss=False,last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,
          date_precision="Faculty appointment from 1936; program in 1942; exact OSS handoff and university end date are not established.",
          research_notes=TITIEV)
    recite("identity-mischa-titiev-b957",TITIEV,"The ANU chronology establishes 1943 OSS entry, not a dated resignation.",
           ("index469","titiev-anu","titiev-judaica"),("titiev-mas",))
    recite("umich-immediate-mischa-titiev-b957","Mischa Titiev served on Michigan's anthropology faculty and was appointed university supervisor of its Far East Army training program in 1942.",
           "The 1942 role preceded 1943 OSS entry, but continuity and any intervening duties are not established.",
           ("titiev-anu","titiev-judaica"),("titiev-mas",),claim_type="other_pre_oss_affiliation")
    recite("umich-last-civilian-mischa-titiev-b957",TITIEV,"Last civilian status is not established by an ongoing institutional affiliation.",
           ("titiev-anu","titiev-mas"),claim_confidence="low",publication_status="rejected")

    amend("affiliations","helena-rubinstein-roy-titus-b957",organization_key=P+"rubinstein",end_date=None,immediate_pre_oss=False,
          last_civilian_pre_service=True,pre_oss_temporal_basis=EARLY,
          date_precision="Pre-OSS American company employment; no exact start or end date.",research_notes=TITUS)
    recite("helena-immediate-roy-titus-b957",TITUS,"Military reserve entry is separate. No direct company-to-OSS transfer is dated.",
           ("moma","titus-obit"),("army",),claim_confidence="low",publication_status="rejected")
    recite("helena-last-civilian-roy-titus-b957","Helena Rubinstein Inc. is the last documented civilian employer before Roy Titus's wartime service.",
           "MoMA gives the U.S. company and OSS interruption; October 1942 reserve accession does not establish activation or a departure date.",
           ("moma","titus-obit"),("army",))

    amend("affiliations","federal-land-use-carl-tjerandsen-b957",organization_key=P+"bae",
          organization_name_as_found="Bureau of Agricultural Economics",role_title="Idaho representative, State and Local Planning",
          relationship_type="employment",employer_name_status="named",start_date=None,end_date=None,city="Moscow",
          state_or_region="Idaho",country="United States",claim_confidence="high",source_quality=A,publication_status="published",
          date_precision="Documented in the 1939 and 1941 USDA directories; precise appointment dates unknown.",research_notes=CARL)
    recite("federal-planning-carl-tjerandsen-b957",
           "Carl Tjerandsen represented the Bureau of Agricultural Economics in Idaho in the 1939 and 1941 USDA directories.",
           "The directory entries bracket two observations only. The later USDA staff office is a separate role.",
           ("usda39","usda41"),("wsu",),claim_confidence="high",source_quality=A,publication_status="published")
    amend("affiliations","food-research-carl-tjerandsen-b957",organization_key=None,
          organization_name_as_found=None,role_title="Food and agriculture research; employer not identified",
          immediate_pre_oss=False,pre_oss_temporal_basis=OPEN,
          date_precision="Retrospective account gives 1942–44; exact order and institution unknown.",research_notes=CARL)
    recite("food-research-immediate-carl-tjerandsen-b957",
           "WSU describes food and agriculture research in 1942–44 without naming a separate employer.",
           "Official 1942 and 1943 records document USDA land-policy work during this broad interval. It is not a verified direct OSS predecessor.",
           ("wsu",),("usda42","usda43","usda44"),claim_type="other_pre_oss_affiliation")
    recite("identity-row19-army-b957",CARL,"Only the distinct row 19 is associated; neither the reserve nor transfer relationship is inferred.",
           ("index469","army","wsu","usda41","usda43"))
    carl_id=b["person_updates"][list(ROWS).index((469,19))]["person_id"]
    k=P+"land-policy-role"
    b["affiliations"].append(dict(key=k,person_id=carl_id,organization_key=P+"oluc",
        organization_name_as_found="Office of Land Use Coordination",role_title="In charge of land-policy coordination",
        relationship_type="employment",employer_name_status="named",city="Washington",state_or_region="District of Columbia",
        country="United States",date_precision="Office affiliation by November 1942; role listed as of May 1, 1943; May 1944 lists a different holder.",
        pre_oss_temporal_basis=EARLY,identity_confidence=H,claim_confidence="high",source_quality=A,
        publication_status="published",research_notes=CARL))
    b["claims"].append(dict(key=k+"-claim",person_id=carl_id,affiliation_key=k,claim_type="other_pre_oss_affiliation",
        claim_text="The 1943 Official Register places Carl Tjerandsen in charge of land-policy coordination in USDA's Office of Land Use Coordination.",
        evidence_paraphrase="The 1942 bulletin identifies the office. The May 1943 register records his title and the May 1944 register names a different holder.",
        identity_match_assessment=CARL,temporal_assessment="Earlier government employment; the observations do not establish duration or the immediate or last civilian role.",
        source_quality=A,claim_confidence="high",publication_status="published",match_notes=CARL,
        sources=[dict(source_key=P+x) for x in ("usda42","usda43","usda44")]+[dict(source_key=P+"oluc",support_type="context_only")]))

    amend("affiliations","university-utah-joseph-tobari-b957",organization_key=P+"utah",immediate_pre_oss=False,pre_oss_temporal_basis=EARLY,research_notes=TOBARI)
    recite("student-joseph-tobari-b957","The wartime student list places Joseph Mamoru Tobari at the University of Utah before Army service.",
           "The university documents a 1943 enlistment and 442nd service. The exact OSS sequence is not established.",
           ("utah-student","tobari-utah","army"),claim_type="other_pre_oss_affiliation")

    for pos,u,a in zip(ROWS,b["person_updates"],b["research_attempts"],strict=True):
        pg,row=pos
        name,_,_,_,_,match,_=ROWS[pos]
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"]="high" if pos in {(469,5),(469,10),(469,12),(469,18),(469,20)} else priority
        a.update(query_text=f'"{name}": Box 779 p. {pg}/{row}; index, protected-field comparisons and cited historical sources.',
                 query_variant_type="box779_documentary_review",rejection_reasons=match or army_note(pos),
                 candidate_sources_rejected=int(pos in {(468,41),(469,3),(469,9),(469,10),(469,12),(469,16),(469,18),(469,20),(469,24),(469,26)}))

    EvidenceBundle.model_validate(b)
    verify_cohort(db,archive,box=BOX,location=LOCATION,
        printed={pos:PrintedRow(v[0],v[1]) for pos,v in ROWS.items()},pinned=PIN,literal=HITS,
        padded_misses=frozenset({(469,24)}),padded_matches=frozenset({(469,18)}),
        spelling_checks={(469,1):("TINIAKOS","GEORGE","S"),(469,11):("TISCH","LAWRENCE","A"),
                         (469,18):("TIVY","KENNETH","D"),(469,19):("TJERANDSE","CARL")})
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-archive",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data=build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
