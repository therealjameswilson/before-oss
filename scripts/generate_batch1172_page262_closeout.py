"""Record reviewed documentary outcomes for the remaining page 262 rows."""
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

P = "b1172-p262-close-"
OUT = ROOT / "research/evidence-page262-closeout_batch-1172_2026-11-30.json"
R, I = "requires_archival_review", "needs_identity_review"

# name, box, matching literal-name Army initials / total, status, conducted
# searches, rejected or held evidence, and next archival action.
HELD = {
    2: ("Walter L Kyle",425,(0,13),I,"Walter L. Kyle, Walter Kyle, Kyle and Kile, wartime work",
        "None of thirteen literal Army names agrees on L.; one omits the middle. The printed field was outside the ordinary bounded comparison and biographical notices do not provide another match.",
        "Determine identifier type and signed full name, then locate a dated appointment or employer.",()),
    6: ("Chris Kyriakos",425,(0,0),R,"Chris, Christos, and Christophoros Kyriakos; Greek WWII and employer",
        "Neither the bounded Army field nor the exact literal name matched. Greek records for differently named people do not tie this row to a Greek army unit, nationality, or occupation.",
        "Recover signed original spelling, region and wartime branch; compare original military assignment and civilian history.",()),
    7: ("Vangjel N Kyrias",425,(0,0),R,"Vangjel N. Kyrias, Kirias and Albanian name forms, military and publications",
        "The contemporaneous OSS personnel report agrees on the unusual given name, surname and exact protected field, verified without reproducing it. It supplies wartime OSS duty rather than an earlier assignment. An Albanian bibliography indexes the name without a second identifier; neither item independently dates a civilian job.",
        "Obtain the signed Army accession/OSS paperwork, and retrieve the underlying publication records before attaching an older occupation.",("kyrias-oss","kyrias-bib")),
    13: ("Michael R Labasco",426,(0,0),R,"Michael R. Labasco, Labasco, La Basco and Lobasco; military and work",
         "Neither the exact Army field nor the literal name corroborates this private. Family and obituary indexes have differently initialized or uninitialized names, not an independently matched job.",
         "Verify the spelling, protected field, accession date and civilian history against original forms.",()),
    21: ("Robert C Lacadie",426,(1,1),I,"Robert C. Lacadie, LaCadie and other spelling variants; Army captain, wartime and institutional sources",
         "The shortened Army comparison found no match; a literal initialized Army name lacks this filing's independent service field. A public FOIA request log repeats the OSS name but does not establish the contents of the dossier or an earlier role.",
         "Check the original officer appointment, full C. and earlier work. Use the request number as a research pointer, not evidence of employment.",("lacadie-log",)),
    22: ("Leonie T Lacasse",426,(0,0),R,"Leonie T. Lacasse, Léonie Lacasse, French-language variants and civilian work",
         "No literal Army result and no contemporary civilian personnel evidence tied to this CAF-2 entry. Uninitialized Québec namesakes cannot supply nationality or an earlier employer.",
         "Seek the signed appointment, prior surname and archival work history before testing local directory matches.",()),
    24: ("Simone J Lachaussee",426,(0,0),R,"Simone J. Lachaussee, Lachausse and Lachaussée, French and U.S. wartime archives",
         "No literal Army candidate, and similarly spelled French names are not an independent bridge. No dated employment or transfer record identifies J.",
         "Recover original typography, full names, wartime locality and a dated civilian or Allied assignment.",()),
    26: ("Mahmut N Lacin",426,(1,1),I,"Mahmut N. Lacin, Laçin and older Turkish spelling, lieutenant and earlier institutional records",
         "The shortened field did not match the Army file. One Army name agrees on N. without the paired field needed to establish identity. Other Ottoman or modern Turkish records sharing just the forename or surname do not corroborate this lieutenant.",
         "Confirm the commission, full middle name and protected field from the signed records; do not assign later same-name biographies.",()),
    29: ("Robert B Lacoste",426,(1,1),I,"Robert B. Lacoste, LaCoste, captain and earlier military or civilian assignment",
         "One literal Army name agrees on B., but the shortened field did not produce a comparison. French public officials named Robert Lacoste and later service namesakes have no independent link to the index row.",
         "Verify rank, first posting, locality and original accession field before assigning work or employment.",()),
    31: ("Henry A Lacy",426,(0,3),I,"Henry A. Lacy, Henry Lacy, civilian grade, period records and work",
         "None of three literal Army results agrees on A. The Pennsylvania death index documents a same-initial namesake who died before OSS, not this civilian filing.",
         "Verify full A., locality and signed civilian appointment before searching earliest job records.",("lacy-namesake",)),
    33: ("Louis J Ladabanne",426,(0,0),I,"Louis J. Ladabanne and separate Lacabanne filing; exact spelling and regional workplace",
         "The original distinctly reads Ladabanne. No literal Army name or additional identifying field ties this row to Louis J. Lacabanne. The other filing's directory occupation is not transferred.",
         "Compare both Box 426 dossiers and original signatures before merging or assigning a civilian occupation.",("lacabanne39",)),
    34: ("Helen Ladago",426,(0,0),R,"Helen Ladago, La Dago and related spelling, CAF-3 and civilian work",
         "No literal Army match, and military records naming different Ladago personnel supply no wartime identity or pre-OSS job for Helen.",
         "Obtain the civilian application, initial location and any former name before reviewing employers.",()),
    36: ("Merrill Ladd",426,(0,0),R,"Merrill Ladd, Merrell, M. Ladd and 1940s civilian records",
         "No literal Army match. An identically named nineteenth-century banker is too early; later legal and military namesakes do not substantiate this civilian identity.",
         "Check full name, age, locality and initial appointment; only then compare dated commercial records.",()),
    38: ("Edward Ladue",426,(0,2),I,"Edward Ladue, La Due and LaDue, CPC-4, civilian work",
         "Two literal Army names have middle information not present in the unnumbered CPC-4 index row. Neither candidate or later directory name establishes an earlier civil-service employer.",
         "Obtain the Civil Service appointment, full middle name and signed earlier work record.",()),
    40: ("Thomas A Lafargue",427,(0,0),I,"Thomas A. Lafargue, La Fargue, reference-history and wartime government sources",
         "Washington State University identifies its wartime-era historian as Thomas Edward La Fargue, not Thomas A. No independent OSS bridge establishes that the printed A. is an error or that this biography belongs to the indexed civilian.",
         "Verify the original signature and civilian duty statement before assigning the historian's research or educational posts.",("lafargue",)),
    41: ("Michael J Laffan",427,(1,1),I,"Michael J. Laffan, Laffan and Laffin, wartime Army and city directories",
         "The exact Army field did not agree. One literal initialized candidate lacks a field link. A 1906–07 Hoboken directory’s identically named motorman has no securely established relation to the wartime filing.",
         "Check protected field type, service history and full middle name before assigning any earlier directory occupation.",("laffan",)),
    42: ("Bruce R Lafferty",427,(1,1),I,"Bruce R. Lafferty, Bruce Lafferty, World War service and institutional records",
         "One Army initial/name agreement lacks evidence linking it to the index. A county memorial name without verified individual details is a lead, and other wartime Lafferty notices do not name the indexed person.",
         "Retrieve the original identity and first duty, then compare the actual service record behind the memorial entry.",()),
    44: ("Paul Laffont",427,(0,0),I,"Paul Laffont, Lafont and de Laffont; French Assembly and Allied wartime sources",
         "The French Assembly documents a same-name legislator but no independent source ties that official to this unnumbered listing. No literal Army name or corroborating occupation supports a match.",
         "Confirm the full identity, age, country or locality and earliest Allied duty before adopting a French biography.",("laffont",)),
    45: ("John J. A. Lafia",427,(0,0),R,"John J. A. Lafia, multiple initials, La Fia and Laffia, civilian work",
         "No literal Army result or independently matched period source. Uninitialized and recent personal references do not establish the wartime civilian or an earlier employer.",
         "Check original initials, full given names, locality and employment application.",()),
}


def build(db, comparison, census, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pin = ARMY_BULK_SHA256, ARMY_BULK_RECORDS
    if (comparison["payload_sha256"], comparison["source_records_scanned"]) != pin or (
        census["payload_sha256"], census["army_records_audited"], census["source_page"]
    ) != (*pin,262):
        raise ValueError("Use the pinned page 262 comparison and name census.")
    compared = {r["row"]:r for r in comparison["rows"] if r["page"]==262}
    for r in (1,4,6,7,13,21,26,29,41):
        basis = "seven_digit_zero_padded_lead" if r in (1,21,26,29) else "exact_eight_digit"
        if (compared[r]["comparison_basis"],compared[r]["matches"],compared[r]["shared_identifier"]) != (basis,[],False):
            raise ValueError(f"Recheck the no-match comparison at 262/{r}.")
    for r, expected in {1:(1,1),4:(0,0),10:(0,0),20:(1,1),32:(0,45),37:(0,0)}.items():
        count = census["counts_by_printed_row"][str(r)]
        if (count.get("middle_agrees",0),sum(count.values())) != expected:
            raise ValueError(f"Recheck the literal Army census at 262/{r}.")
    pair = db.execute("""
        SELECT s.source_row_number,p.person_id,p.possible_duplicate_group
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        WHERE s.source_page=262 AND s.source_row_number IN (20,33) ORDER BY 1
    """).fetchall()
    if len(pair)!=2 or pair[0][1]==pair[1][1] or not pair[0][2] or pair[0][2]!=pair[1][2]:
        raise ValueError("Recheck the two distinct Lacabanne/Ladabanne filings.")
    remaining = db.execute("""
        SELECT s.source_row_number FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=262 AND p.research_status='not_started'
    """).fetchall()
    if {r for (r,) in remaining} != {*HELD,1,4,10,20,32,37}:
        raise ValueError("Recheck the outstanding page 262 cohort.")
    idx,army,*_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=262",
             archival_identifier="RG 226, Entry A1-224, Boxes 425–427",locator="Printed p. 262; protected fields withheld"),
        dict(army,key=P+"army",locator="Pinned exact and shorter comparisons plus literal-name census"),
        source(P+"kwock-guard","https://dod.hawaii.gov/wp-content/uploads/2024/08/1931.Feb-The-Hawaii-Guardsman-Vol.V-No.2.pdf#page=12",
               "The Hawaii Guardsman, February 1931",None,"Hawaii National Guard / Hawaiʻi Department of Defense",
               "1931-02","Printed p. 11, length-of-service list, Pvt. John F. Kwock",A),
        source(P+"kwock-obit","https://library.byuh.edu/0000017b-3cf8-d95f-a1ff-7cff27ba0000/k-1992#page=92",
               "John Francis Kwock, Sr.: 1992 newspaper obituary clipping",None,"Brigham Young University–Hawaii Library",
               "1992","PDF image 92; war service, expanded name and later Army retirement",C),
        source(P+"kwock-medal","https://www.caww2.org/army-ghij","Chinese American World War II Congressional Gold Medal Army registration list",
               None,"Chinese American WWII Veterans Recognition Project",None,"Army veterans list, John Francis Kwock, Sr.",B),
        source(P+"kyllo-nd","https://www.veterans.nd.gov/sites/www/files/documents/resource/K.pdf#page=95",
               "North Dakota military service record compilation: K",
               None,"North Dakota Department of Veterans Affairs",None,
               "PDF image 95, Clifford G. Kyllo; exact protected field agrees. Service entry at Fort Snelling; no full service field retained",A),
        source(P+"kyllo-norway","https://historiefortelleren.no/wp-content/uploads/PDF/2.verdenskrig/1945-Et-sidespor-fra-Operasjon-Rype.pdf#page=17",
               "1945: Et sidespor fra Operasjon Rype",None,"Historiefortelleren",None,
               "PDF images 1 and 17; chronicle and corresponding Army memorial inscription identify the WWII participant",C),
        dict(source(P+"kyrias-oss","https://digitalcollections.hoover.org/internal/media/dispatcher/331577/full#page=19",
                    "OSS personnel report in the Millard Preston Goodfellow papers",None,"Hoover Institution Library & Archives",
                    None,"PDF image 19, Vangjel Kyrias; exact service field agrees. Describes a wartime role, not a pre-OSS appointment",A),
             archival_identifier="HIA-GOODFELLOW-4-A-9-13-4"),
        source(P+"kyrias-bib","https://www.bksh.al/uploads/_/originals/3cb6acb8-2405-4919-88df-d53cd44554c4.pdf#page=7",
               "Bibliografia 1928 (II): author index",None,"National Library of Albania",None,
               "PDF image 7, Vangjel Kyrias index reference 3746; does not establish identity or employment",B),
        source(P+"laas-ayer","https://www.worldradiohistory.com/Archive-Other-Documments/Ayer-Directory-of-Newspapers/1939/N-W-Ayer-1939-Intro-NE-INTL.pdf#page=107",
               "N. W. Ayer’s Directory of Newspapers and Periodicals, 1939",None,"N. W. Ayer & Son / World Radio History",
               "1939","PDF image 107, Comics on Parade entry: editor William Laas and publisher United Feature Syndicate",C),
        dict(source(P+"laas-pearson","https://lbj-discoverlbj-live.s3.amazonaws.com/2025-12/ftl-pp-pearsond-20251205.pdf#page=130",
                    "Drew Pearson papers finding aid",None,"Lyndon B. Johnson Presidential Library",
                    None,"G series Box 494, United Feature correspondence folders 2–3, William Laas, 1938–39",B),
             archival_identifier="Drew Pearson papers, G series, Box 494, folders 2–3"),
        source(P+"lacabanne39","https://library.sfgenealogy.org/directory/san-francisco-county-directory/1939/1939_735.pdf#page=1",
               "San Francisco city directory, 1939",None,"Polk's San Francisco directory / SFgenealogy",
               "1939","PDF image 1, Lacabanne family entry, Louis J. identified as ‘litho’; no firm on same line",C),
        source(P+"lacabanne44","https://library.sfgenealogy.org/directory/san-francisco-county-directory/1944/1944_885.pdf#page=1",
               "San Francisco city directory, 1944",None,"Polk's San Francisco directory / SFgenealogy",
               "1944","PDF image 1, separately dated Louis J. Lacabanne line with ‘USA’; no direct OSS link",C),
        dict(source(P+"lacadie-log","https://www.governmentattic.org/docs/FOIA_Logs_CIA_1999-2004.pdf#page=263",
                    "CIA Freedom of Information Act request logs, 1999–2004","Central Intelligence Agency","Government Attic, released CIA records",
                    None,"PDF image 263, request for Robert C. Lacadie, not a copy of the underlying file",A),
             archival_identifier="F-1999-01938"),
        source(P+"lacy-namesake","https://www.phmc.state.pa.us/bah/dam/rg/di/r11_090_DeathIndexes/Death_1939/D-39%20K-L.pdf#page=144",
               "Pennsylvania death index, 1939",None,"Pennsylvania Historical and Museum Commission",
               "1939","PDF image 144, Henry A. Lacy; chronologically excluded namesake",A),
        source(P+"lacy-aaa","https://www.govinfo.gov/content/pkg/GPO-CRECB-1935-pt4-v79/pdf/GPO-CRECB-1935-pt4-v79-5.pdf#page=63",
               "Congressional Record: list of Agricultural Adjustment Administration appointees","United States Senate","Government Publishing Office",
               "1935-03-18","Printed p. 3857, full name and economics degree in the continued list of paid AAA appointments",A),
        source(P+"lacy-melby","https://www.trumanlibrary.gov/library/oral-histories/melby3",
               "John F. Melby oral history, November 21, 1986","John F. Melby","Harry S. Truman Presidential Library",
               "1986-11-21","Printed pp. 247–48, colleague explicitly expands William Sterling Byrd Lacy",B),
        source(P+"lacy-fsj","https://afsa.org/sites/default/files/fsj-1955-12-december_0.pdf#page=36",
               "The Foreign Service Journal, December 1955",None,"American Foreign Service Association","1955-12",
               "PDF image 36; initialized diplomat had earlier government service, with no OSS link in this notice",C),
        source(P+"ladd-crimson","https://www.thecrimson.com/article/1994/6/7/away-from-college-vets-get-education/",
               "Away From College, Vets Get Education",None,"The Harvard Crimson","1994-06-07",
               "Section on Persis Ladd Herold, interview and transition from graduation to OSS",C),
        source(P+"ladd-post","https://www.washingtonpost.com/archive/local/1998/04/14/persis-ladd-herold-dies-at-74/dffbf263-7840-49ee-9a83-bcd1a046f6a1/",
               "Persis Ladd Herold Dies at 74",None,"The Washington Post","1998-04-14",
               "Career paragraph independently corroborates the 1944 Radcliffe degree and wartime OSS service",C),
        dict(source(P+"lafargue","https://content.libraries.wsu.edu/digital/collection/5983/id/98/",
                    "Dr. La Fargue On Way To China To Meet Men Who Made History",None,"Washington State University Libraries / Japan Times & Mail",
                    "1940-06-27","Item identifies associated Thomas Edward La Fargue; middle name does not support printed A.",B),
             archival_identifier="Cage 255, WSU MASC, digital item 98"),
        source(P+"laffan","https://www.digifind-it.com/hoboken/data/city-directories/1906-1907%20part%201%20Part_0003.pdf#page=25",
               "Hoboken city directory, 1906–1907",None,"Hoboken city directory / DigiFind-It",
               "1906","PDF image 25, initialized namesake identified as motorman; linkage not established",C),
        source(P+"laffont","https://www2.assemblee-nationale.fr/sycomore/fiche/4253?legislature=38",
               "Paul Laffont: parliamentary biography",None,"Assemblée nationale",None,
               "Member biography, exact bare name without evidence for this OSS row",A),
    ]
    orgs = [dict(supplied_organization(db,"army-org","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),key=P+"army-org")]
    for k,n,t,sector,city,region,note in (
        ("guard","Hawaii National Guard","territorial military organization","military",None,"Hawaii","Period territorial guard, not a later unit or a civilian employer."),
        ("united-feature","United Feature Syndicate","newspaper and publishing syndicate","journalism_and_media","New York","New York","Named as the publication’s publisher; no tenure beyond the dated directory and archival context."),
        ("aaa","Agricultural Adjustment Administration","federal agency","federal_government",None,None,"Historical New Deal agency, not its administrative successors."),
        ("colorado","University of Colorado","university","academia_and_research","Boulder","Colorado","University as found in the 1935 federal register. No employee relationship to the university."),
        ("radcliffe","Radcliffe College","college","academia_and_research","Cambridge","Massachusetts","Period institution, before the later merger with Harvard; not interchangeable with Harvard University payroll."),
    ):
        existing = db.execute("SELECT organization_id FROM organizations WHERE canonical_name=? ORDER BY organization_id LIMIT 2",(n,)).fetchall()
        if len(existing)==1:
            orgs.append(dict(supplied_organization(db,k,existing[0][0],n),key=P+k))
        else:
            orgs.append(dict(key=P+k,canonical_name=n,historical_name=n,organization_type=t,sector=sector,
                             city=city,state_or_region=region,country="United States",normalization_notes=note))
    cases = {}
    for r,(n,box,expected,stat,query,reason,follow,context) in HELD.items():
        count = census["counts_by_printed_row"][str(r)]
        if (count.get("middle_agrees",0),sum(count.values()))!=expected:
            raise ValueError(f"Recheck the literal Army count at 262/{r}.")
        conf = "high_confidence" if r==7 else "ambiguous" if stat==I else "unresolved"
        cases[r] = (n,box,"not_started",0,conf,stat,None,reason,f"Box {box}: {follow}",("army",*context),[])
    cases.update({
        1: ("John F Kwock",425,"not_started",0,"probable",I,None,
            "A period Guard publication gives the initialized name, and an obituary and veterans recognition register corroborate John Francis Kwock’s later WWII Army service. A shorter protected index field did not match; none of the reviewed records independently links the Guard veteran to this captain’s OSS filing.",
            "Box 425: compare the captain’s signed commission and enlistment history to the territorial Guard record before confirming the candidate.",
            ("army","kwock-medal"),[
                result("guard","Hawaii National Guard","Private (candidate)","military_assignment","medium",A,
                       "Named in a February 1931 length-of-service listing","documented_prewar",
                       "A Hawaii Guard bulletin names Pvt. John F. Kwock in its February 1931 length-of-service list.",
                       "The candidate’s Guard role is documented, but the OSS identity link is probable only. No later Guard tenure or civilian employer is inferred.",
                       ("kwock-guard",),("kwock-obit","kwock-medal"),location=(None,"Hawaii","United States")),
            ]),
        4: ("Clifford G Kyllo",425,"not_started",0,"high_confidence","completed",None,
            "The North Dakota service compilation matches the initialized name and exact protected field in memory. The separate record of the Norwegian wartime group and memorial inscription corroborates the full initialized name, full Army status and generation.",
            "Box 425: obtain first OSS reporting date, prior unit orders and civilian work question. Do not adopt a unit from an unverified article or import the other Clifford Kyllo’s later Army entry.",
            ("army","kyllo-norway"),[
                result("army-org","AUS","Army serviceman at entry","military_assignment","high",A,
                       "November 2, 1942 entry reported; unit and exact OSS transfer unknown","documented_prewar",
                       "The North Dakota military service compilation records Kyllo’s Army entry on November 2, 1942 at Fort Snelling.",
                       "The date predates his documented 1945 wartime OSS role. It does not identify his first unit, officer status at entry, civilian employment or the immediate transfer.",
                       ("kyllo-nd",),("kyllo-norway",),start="1942-11-02",location=("Fort Snelling","Minnesota","United States")),
            ]),
        10: ("William M Laas",426,"not_started",0,"probable",I,None,
             "A current-period press directory gives editor William Laas, and the Pearson finding aid independently dates correspondence under that name in the same publisher’s files. The printed middle initial is not verified in either source and no direct evidence connects the editor to this OSS civilian filing.",
             "Box 426: confirm full name, job application and chronology; obtain signed early publisher correspondence or personnel records to establish the match and employment form.",
             ("laas-pearson",),[
                 result("united-feature","United Feature Syndicate","Editor, Comics on Parade (candidate)","professional_affiliation","medium",C,
                        "Named in the 1939 directory; corroborating correspondence dated 1938–39","documented_prewar",
                        "The 1939 directory names William Laas as editor of Comics on Parade and identifies United Feature Syndicate as publisher.",
                        "The directory and finding aid document an editorial affiliation for the candidate, not proof of payroll, tenure or the indexed person’s identity.",
                        ("laas-ayer",),("laas-pearson",),location=("New York","New York","United States")),
             ]),
        20: ("Louis J Lacabanne",426,"not_started",0,"probable",I,None,
             "Two San Francisco directories reproduce the unusual initialized name. One documents a civilian occupation and the other a later service-style notation; one literal Army name also has J. The unnumbered OSS row lacks a separate military field, and the Ladabanne spelling remains independent.",
             "Box 426: examine signed originals for each spelling and identify a dated workplace. Do not adopt the neighboring directory firm or later business as employer.",
             ("army","lacabanne44"),[
                 result(None,None,"Lithographer (candidate)","unknown","medium",C,
                        "Recorded in the 1939 city directory","documented_prewar",
                        "The 1939 San Francisco directory lists Louis J. Lacabanne with an abbreviated lithography occupation.",
                        "No firm is named on his line. The nearby pharmacy employer belongs to another directory entry, and the OSS linkage remains probable only.",
                        ("lacabanne39",),("lacabanne44",),location=("San Francisco","California","United States")),
             ]),
        32: ("William S.B. Lacy",426,"not_started",0,"probable",I,None,
             "A Foreign Service notice uses the uncommon two-initial form and describes long government service; Melby independently gives the full expanded name. The 1935 appointment and education are direct evidence for that candidate. None of these documents establishes when or whether that candidate held the indexed OSS assignment.",
             "Box 426: obtain the signed OSS appointment and compare with the diplomat’s original service records. Do not adopt the chronology of Dan Mabry Lacy, a separate government employee.",
             ("army","lacy-fsj","lacy-melby"),[
                 result("aaa","Agricultural Adjustment Administration","Federal appointee (candidate)","employment","medium",A,
                        "Listed in the March 1935 Congressional Record","documented_prewar",
                        "The Congressional Record names William Sterling Byrd Lacy among appointees of the Agricultural Adjustment Administration.",
                        "The document establishes an earlier paid appointment for the candidate. It does not establish his start/end dates or the identity of the OSS filing.",
                        ("lacy-aaa",),("lacy-fsj","lacy-melby"),field="named"),
                 result("colorado","University of Colorado","Economics student (candidate)","student","medium",A,
                        "Bachelor’s degree reported by March 1935","documented_prewar",
                        "The same federal record identifies the candidate’s University of Colorado economics degree.",
                        "This supports earlier education but gives no exact graduation date or university job.",
                        ("lacy-aaa",),("lacy-melby",)),
             ]),
        37: ("Persis J Ladd",426,"not_started",0,"high_confidence","completed",["Persis Ladd Herold"],
             "An interview article uses her uncommon original name within the later married name and explicitly describes her direct recruitment pathway. An independently published obituary confirms the same college, degree year and wartime OSS service.",
             "Box 426: confirm the OSS civilian appointment’s effective date, full J. and any paid work while a student; college enrollment itself is not employment.",
             (),[
                 result("radcliffe","Radcliffe College","Undergraduate student","student","high",C,
                        "Graduated in 1944 and then joined OSS","explicit_immediate",
                        "A retrospective interview places Persis Ladd at Radcliffe College up to graduation in 1944, before leaving for OSS work.",
                        "A separate obituary confirms the degree year and OSS service. The immediately preceding status was student, not a job at Radcliffe.",
                        ("ladd-crimson","ladd-post"),end="1944",location=("Cambridge","Massachusetts","United States"),immediate=True),
             ]),
    })
    bundle = assemble(db,started,completed,docs,orgs,cases,prefix=P,page=262,
                      reviewer="Before OSS: period documentary review, namesake exclusions and targeted archival referrals")
    urls = {d["key"][len(P):]:d["stable_url"] for d in docs}
    for attempt in bundle["research_attempts"]:
        r = int(attempt["key"].rsplit("-",1)[1])
        if r in HELD:
            n,box,_,_,query,reason,_,_ = HELD[r]
            attempt.update(query_text=f"Printed p. 262/{r}, Box {box}: {query}; official index, Army name and protected-field comparison, exact variants and work/archival sources.",
                           query_variant_type="archival_research_and_disambiguation",rejection_reasons=reason)
        refs = [urls[k] for k in cases[r][9] if k!="army"]
        if refs:
            attempt["research_notes"] += " Reviewed context: " + "; ".join(refs) + "."
    return bundle


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("database","comparison","name-census"):
        parser.add_argument("--"+option,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
