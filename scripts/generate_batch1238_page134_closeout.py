"""Adjudicate the remaining page 134 source inspections and archival holds."""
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

P = "b1238-p134-close-"
PAGE = 134
DATE = "2026-12-01"
OUT = ROOT / "research/evidence-page134-closeout_batch-1238_2026-12-01.json"
REVIEWER = "Before OSS: page 134 archive reconciliation and wartime pathways"
I, R, W, F = "needs_identity_review", "requires_archival_review", "in_progress", "candidate_found"
CENSUS = {
    3:(0,0,0),6:(0,0,0),8:(1,0,0),11:(2,0,0),12:(1,1,0),14:(0,0,0),15:(0,0,0),16:(0,0,0),
    20:(0,0,0),21:(0,0,0),22:(0,0,0),23:(1,1,0),25:(0,0,0),26:(0,0,0),27:(1,1,0),28:(4,0,0),
    29:(14,1,0),30:(18,0,0),31:(0,0,0),33:(266,0,0),34:(2,0,0),38:(100,0,0),
    43:(1,1,0),44:(207,26,18),45:(207,12,18),46:(6,0,0),
}
PRESS = {
    28: "sn78002169/1940-01-21/ed-1/?sp=20 sn84020422/1943-07-22/ed-1/?sp=1 sn86063730/1936-10-08/ed-1/?sp=2 sn86075189/1942-01-23/ed-1/?sp=4 sn95047217/1939-03-09/ed-1/?sp=1",
    29: "sn78002169/1940-06-28/ed-1/?sp=12 sn84023142/1874-03-05/ed-1/?sp=4",
    30: "sn82014248/1918-10-26/ed-1/?sp=7 sn85040749/1914-04-14/ed-1/?sp=2 sn93065779/1943-05-20/ed-1/?sp=1 sn93065779/1943-05-31/ed-1/?sp=1",
    31: "sn78000533/1940-10-03/ed-1/?sp=4",
    33: "sn78000533/1939-04-06/ed-1/?sp=1 sn83045462/1941-03-28/ed-1/?sp=26 sn83045462/1944-05-28/ed-1/?sp=55 sn93062828/1939-12-30/ed-1/?sp=4 sn95047217/1947-05-29/ed-1/?sp=1",
    38: "sn85040749/1902-09-16/ed-1/?sp=7 sn96077289/1944-07-11/ed-1/?sp=12",
    44: "sn83045462/1946-10-22/ed-1/?sp=10 sn85066387/1905-09-07/ed-1/?sp=4 sn86092084/1942-09-17/ed-1/?sp=4 sn86092084/1944-03-02/ed-1/?sp=3 sn86092084/1944-06-15/ed-1/?sp=1",
    45: "sn83045462/1946-10-22/ed-1/?sp=10 sn85066387/1905-09-07/ed-1/?sp=4 sn86092084/1942-09-17/ed-1/?sp=4 sn86092084/1944-03-02/ed-1/?sp=3 sn86092084/1944-06-15/ed-1/?sp=1",
    46: "sn83045462/1941-01-28/ed-1/?sp=19 sn87093044/1944-08-03/ed-1/?sp=1",
}
HOLDS = {
    6: ("Ruth M Eliot",216,W,R,"Ruth M./Ruth Eliot, federal and wartime appointment, work and period directory searches.",
        "No literal Army comparison, and no career or locality independently joins a same-name hit to this original. Do not infer a connection to Thomas H. Eliot.",
        "Recover the signed full middle name, place and original appointment; check institutional and payroll records for the confirmed locality.",()),
    11: ("Henry Elkin",216,W,I,"Henry Elkin, printed second lieutenant, military and civilian work searches; compare the padded field.",
         "Two literal Army names and no comparison-only padded result supply neither an officer crosswalk nor a workplace. A military grade does not identify a civilian profession.",
         "Verify full name, field type, dated commission and branch before attaching work or an Army record.",()),
    12: ("Priscilla R Elkind",216,W,I,"Priscilla R./Priscilla Elkind and first appointment; compare dated civil and military evidence.",
         "One literal Army name agrees on R.; there is no comparable exact field or independent wartime locality or posting. No job can be assigned from that search hit.",
         "Compare full signed R., the short field’s meaning, and initial duty with dated civil employment and service records.",()),
    15: ("Edward G Elko",216,W,R,"Edward G./Edward Elko, period employer, military roster and exact name searches.",
         "No literal Army name; the short protected field is outside the compared formats. No independently corroborated military assignment or workplace was found.",
         "Request signed full G., field type, dated location and initial posting; search for period work using those identifying facts.",()),
    16: ("Eva C Elledge",216,W,R,"Eva C./Eva Elledge; federal appointments, wartime service and occupational records.",
         "No literal Army name. A surname entry or uninitialized namesake without a documented wartime connection does not establish an earlier role.",
         "Request full signed C., period locality and first appointment, then compare government civilian and local employment records.",()),
    20: ("Mondia Eller",216,W,R,"Mondia Eller, wartime institutional, local and civilian job searches.",
         "No literal Army name or independently attributable appointment. Query variants of an unusual given name are not corrections without the original signature.",
         "Verify signed given name and earliest duty; seek dated employer evidence in the confirmed place.",()),
    21: ("Elise D Elles",216,W,R,"Elise D./Elise Elles and punctuation variants; earlier employment and wartime institutional searches.",
         "No literal Army name or verified date and place for the exact original. Similar spellings in different countries do not establish nationality, occupation or employer.",
         "Recover signed name, full D., dated locality and OSS affiliation before pursuing the employer.",()),
    22: ("Mary M Ellett",216,W,R,"Mary M./Mary Ellett and dated government, directory and civilian occupations searches.",
         "No literal Army name. Earlier directory and namesake hits lack an independent identity or wartime link; do not attach a household or workplace by association.",
         "Request full M., early appointment and verified locality. Compare the candidate records only after two corroborating identifiers.",()),
    23: ("Jack S Elliget",216,W,I,"Jack S./Jack Elliget and military or directory variants; compare the short index field.",
         "One literal name agrees on S., but the field is not in the compared formats and there is no independent rank or first posting. Initial agreement does not establish a civilian job.",
         "Compare the signed full S., original field and date or locality; confirm any service branch before accepting the Army candidate.",()),
    25: ("Mary E Ellinghausen",216,W,R,"Mary E./Mary Ellinghausen, wartime employment and period directory checks.",
         "No literal Army hit and no dated employment or named institution securely tied to this unnumbered row. Similar names or a modern occupation are not evidence.",
         "Verify full E., wartime locality and first appointment before consulting the corresponding employer or institutional records.",()),
    27: ("Warner G Ellinwood",217,W,I,"Warner G./Warner Ellinwood, variant spelling, period military and occupational searches.",
         "One literal Army name gives G.; the original has no comparable field and no second external identifier. Surname-only and later sources lack an OSS crosswalk.",
         "Verify signed full G., dates and first unit before using the Army lead or assigning a workplace.",()),
    28: ("J. N.R. Elliot",217,F,I,"British Army major, J. N. R. Elliot and Elliott variants, London Gazette and wartime appointment searches.",
         "Four literal Army prefix results beginning with J. do not expand the given name or corroborate N.R. The OSS row is unnumbered; none of five saved newspaper pages opened.",
         "Obtain the signed full name, military branch, commission date and dated posting; require independent evidence before interpreting the initials.",()),
    29: ("Robert M Elliot",217,F,I,"Robert M. Elliot, one-t spelling; exact name, wartime records and civilian work.",
         "One of fourteen literal Army names gives M., but this original lacks a field. The separate Robert M. Elliott filing has different spelling and an exact-field lead held in Batch 1237. Two newspaper pages did not open.",
         "Order the original separately, establish signed full M., dates and service identifiers, then compare the paired spelling without sharing either person's employment.",()),
    30: ("Fred Elliott",217,F,I,"Fred and Frederick Elliott variants, military directories and period occupation searches.",
         "Eighteen literal Army names and no field or independently matching identity fact do not identify an employer. Four saved newspaper pages were inaccessible.",
         "Verify signed full name, dated locality and first posting before attributing any named employer.",()),
    31: ("Harriett P Elliott",217,F,R,"Harriett P./Harriet P. Elliott; wartime civilian records and 1940 press pointer.",
         "No literal Army match. The unnumbered record, spelling-variant searches and inaccessible 1940 press page do not identify the person or an earlier occupation.",
         "Request the signed full P., confirm the spelling, and pin down location and first appointment for a local or institutional search.",()),
    33: ("John Elliott",217,F,I,"John Elliott, indexed major, military role and period work; compare earlier and wartime press pointers.",
         "There are 266 literal Army names. The printed grade and short field do not identify a specific major or rank date. None of five newspaper pages was accessible.",
         "Require two independent dated identifiers beyond the name, including full signed name, rank and where or when he served.",()),
    34: ("Margaret F Elliott",217,W,I,"Margaret F./Margaret Elliott, civilian OSS filing and dated federal and institutional work.",
         "Neither of two literal Army candidates agrees on F.; the index marks civilian status, not a pre-OSS employer. No source establishes a uniquely matching earlier civilian appointment.",
         "Find full F., first posting and dated place, then compare independent wartime appointment and work records.",()),
    38: ("Thomas Elliott",217,F,I,"Thomas Elliott, Army exact comparison, wartime dates and earlier occupation.",
         "One hundred literal Army names and no hit on the exact protected field do not identify a person or employer. Neither saved newspaper page opened.",
         "Compare signed full name, protected field and dated postings; require independent locality or work corroboration.",()),
    43: ("Alger C Ellis Jr.",217,W,I,"Alger C. Ellis Jr., military lieutenant, suffix variants and earlier occupational checks.",
         "One literal Army name gives C. but the short index field is outside this comparison. Without signed suffixed name and dated posting, it cannot establish the exact person or job.",
         "Verify Jr., full C., branch and dates of commission; check contemporaneous duty records before using the occupational candidate.",()),
    44: ("Charles E Ellis",217,F,I,"Charles E./Charles Ellis, authenticated wartime military and civilian work records; distinct from Charles H.",
         "Twenty-six of 207 literal Army names give E., and eighteen omit the middle. The exact linked search field returned no hit. The five press pointers are shared with Charles H. and none opened.",
         "Request the signed E. file and verify the field, branch, dated locality and one more work identifier; do not merge the similarly named originals.",()),
    46: ("Dorothy Ellis",217,F,I,"Dorothy Ellis, wartime appointment, employer and early press references.",
         "Six literal Army names supply no identity across this unnumbered original. Two saved newspaper pages were inaccessible, and namesake leads do not identify a workplace.",
         "Acquire full signed name, dated place and earliest documented posting or employer before attributing a match.",()),
}


def build(db, comparison, census, started, completed):
    pin = (ARMY_BULK_SHA256, ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    )!=(*pin,PAGE) or datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Use the pinned sources and ordered research interval.")
    pending = select_gaps(db,page=PAGE,limit=46)
    if pending["people_matching"]!=26 or {r["row_in_page"] for r in pending["people"]}!=CENSUS.keys():
        raise ValueError("Recheck the 26 first-inspection gaps on page 134.")
    prior = db.execute("""SELECT s.source_row_number,a.source_adapter,a.outcome,a.sources_reviewed
        FROM source_records s JOIN person_source_links USING(source_record_id)
        JOIN research_attempts a USING(person_id) WHERE s.source_page=?""",(PAGE,)).fetchall()
    for r, expected in CENSUS.items():
        d = census["counts_by_printed_row"][str(r)]
        if (sum(d.values()),d.get("middle_agrees",0),d.get("middle_absent",0))!=expected or [
            (a,b,c) for j,a,b,c in prior if j==r
        ]!=[("loc","candidate_found" if r in PRESS else "no_result",0)]:
            raise ValueError(f"Recheck the literal census and original discovery at {PAGE}/{r}.")
    compared = {r["row"]:(r["comparison_basis"],r["shared_identifier"],len(r["matches"]))
        for r in comparison["rows"] if r["page"]==PAGE and r["row"] in CENSUS}
    if compared!={11:("seven_digit_zero_padded_lead",False,0),38:("exact_eight_digit",False,0),
                  44:("exact_eight_digit",False,0)}:
        raise ValueError("Recheck page 134's exact and padded nonmatches.")
    for row,paths in PRESS.items():
        found = db.execute("""SELECT c.candidate_url,c.match_assessment FROM source_records s
            JOIN person_source_links USING(source_record_id) JOIN candidate_matches c USING(person_id)
            WHERE s.source_page=? AND s.source_row_number=? AND c.candidate_type='source'""",(PAGE,row)).fetchall()
        if sorted(found)!=sorted(("http://www.loc.gov/resource/"+p,"unreviewed") for p in paths.split()):
            raise ValueError(f"Recheck the inaccessible saved newspaper pointers at {PAGE}/{row}.")
    return document(db,started,completed)


def document(db,started,completed):
    pair=db.execute("""SELECT s.source_page,s.source_row_number,p.display_name,p.person_id,
            p.possible_duplicate_group,length(s.serial_number_normalized),p.research_status
        FROM source_records s JOIN person_source_links USING(source_record_id)
        JOIN person_entities p USING(person_id)
        WHERE (s.source_page,s.source_row_number) IN ((134,14),(499,2)) ORDER BY s.source_page""").fetchall()
    if ([(p,r,n,length,state) for p,r,n,_,_,length,state in pair]!=[
            (134,14,"Wetherill Elkins",None,I),(499,2,"Elkins Wetherill",7,"completed")]
        or pair[0][3]==pair[1][3] or not pair[0][4] or pair[0][4]!=pair[1][4]):
        raise ValueError("Recheck the separately preserved transposed-name originals.")
    idx,army,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=134",archival_identifier="RG 226, Entry A1-224, boxes 216–217",
             locator="Printed p. 134; protected fields withheld"),
        dict(army,key=P+"army",locator="Pinned suffix-aware literal name census and separate exact and padded field comparisons"),
    ]
    for k,url,title,author,repo,date,loc,quality,archive in (
        ("weth-index",idx["stable_url"]+"#page=499","OSS personnel index: Elkins Wetherill, Captain",
         "National Archives and Records Administration","National Archives and Records Administration","2010-12-23",
         "Printed p. 499, row 2, Box 829; identifying field withheld",A,"RG 226, Entry A1-224, Box 829"),
        ("weth-lcn","https://lcnme.com/obituaries/elkins-wetherill/","Elkins Wetherill obituary",None,"The Lincoln County News",
         "2011","Early career paragraph: University of Pennsylvania, February 1941 cavalry activation, Signal Corps and OSS",C,None),
        ("weth-penn","https://www.law.upenn.edu/alumni/journal_archive/PLJ2012summer.pdf#page=69",
         "Penn Law Journal: In Memoriam",None,"University of Pennsylvania Law School","2012",
         "PDF image 69, Elkins Wetherill C’42, L’48; Penn study interrupted by wartime service",B,None),
        ("eliscu-afi","https://catalog.afi.com/moviedetails/52507","Count Five and Die",
         None,"American Film Institute Catalog",None,"History notes from the Fox legal records identify William Kane Eliscu as a former OSS officer; the later screen credit is not pre-OSS",B,None),
        ("eliscu-nara","https://www.archives.gov/files/iwg/declassified-records/rgs-60-131-204-justice/icardi-folder-list.pdf#page=9",
         "Icardi folder list",None,"National Archives and Records Administration",None,
         "PDF image 9, names William Eliscu in OSS-related records; contextual identity only",A,None),
        ("ellingsen-borg","https://larsborgersrud.no/boker/ryghkollen.pdf#page=71","Ryghkollen – et øyeblikk av krigen",
         "Lars Borgersrud","Author’s published historical text",None,
         "PDF image 71; names the master builder, 2A participation and Stockholm affiliation; cites underlying Norwegian and British records",C,None),
        ("ellingsen-lind","https://gjefsjo.no/2015/03/artikkel-om-operasjon-rype-i-tidsskriftet-milit%C3%A6rhistorie/",
         "Artikkel om Operasjon Rype i tidsskriftet Militærhistorie nr 3 – 2015","Frode Lindgjerdet","Gjefsjøen Fjellgård / Militærhistorie",
         "2015","Names Sverre Ellingsen as Norwegian contact in Stockholm for both OSS and SOE; no OSS employee appointment",C,None),
        ("ellingsen-2a","https://lokalhistoriewiki.no/index.php?mobileaction=toggle_view_mobile&title=2A",
         "2A",None,"Lokalhistoriewiki, Norwegian Institute of Local History",None,
         "History identifies 2A, lists Ellingsen among central members and dates the group's early wartime activity",B,None),
        ("ellingsen-mariner","https://krigsseilerregisteret.no/en/sjofolk/707863","Sverre Johan Ellingsen (maritime register entry)",None,
         "Krigsseilerregisteret",None,"Bergen mariner and engineering appointments; excluded as an uncorroborated occupational comparison",B,None),
        ("ellis-cia","https://www.cia.gov/resources/csi/static/79e782d89c68d0827905b742d4892109/Unclassified-Extracts-Studies-68-3-September-2024.pdf#page=86",
         "Studies in Intelligence: review of The Eagle in the Mirror",None,"CIA Center for the Study of Intelligence",
         "2024-09","PDF image 86, paragraphs on interwar MI6 service, 1941 U.S. posting and British Security Coordination liaison to OSS",C,None),
        ("ellis-intrepid","https://intrepid-society.org/personal-history/","Personal History: Sir William Stephenson",None,
         "The Intrepid Society",None,"British Security Coordination career paragraphs identify Ellis as assistant director and reproduce the British Army recognition citation",C,None),
        ("ellis-awake","https://www.awm.gov.au/collection/C1256478","Studio portrait of Charles Howard Ellis, 27th Battalion",None,
         "Australian War Memorial",None,"Catalog description distinguishes an Australian accountant and soldier killed in 1918; not the British Army OSS counterpart",
         A,"C1256478"),
        ("ellis-adb","https://adb.anu.edu.au/biography/ellis-charles-howard-dick-10113",
         "Ellis, Charles Howard (Dick) (1895–1975)","Frank Cain","Australian Dictionary of Biography, Australian National University",
         "1996","Early and interwar career paragraphs; bookseller, Vienna chamber, Morning Post, and the BSC assignments",B,None),
    ):
        d=dict(source(P+k,url,title,author,repo,date,loc,quality),access_date=DATE)
        if archive:
            d["archival_identifier"]=archive
        docs.append(d)
    orgs=[dict(supplied_organization(db,k,oid,name),key=P+k) for k,oid,name in (
        ("soe","15cd00a2-f691-5c45-8ae4-b1a9b3cf1a2e","Special Operations Executive"),
        ("bsc","359d5eb3-0003-5f04-a516-3bb17f89944e","British Security Coordination"),
        ("sis","cb920f5d-1f16-5c8f-8ce5-31a2e6f067f6","Secret Intelligence Service"),
    )]
    orgs.extend([
        dict(key=P+"2a",canonical_name="2A (Norwegian resistance organization)",historical_name="2A",
             organization_type="resistance organization",sector="unknown",country="Norway",
             normalization_notes="Documented affiliation; no legal employer, salary or contract inferred."),
        dict(key=P+"melville-mullen",canonical_name="Melville & Mullen Pty Ltd",historical_name="Melville & Mullen Pty Ltd",
             organization_type="bookseller",sector="business_and_industry",country="Australia",
             normalization_notes="The biographical source uses the historical business name as recorded here; no successor inferred."),
        dict(key=P+"vienna-chamber",canonical_name="British Chamber of Commerce in Vienna",
             historical_name="British Chamber of Commerce in Vienna",organization_type="chamber of commerce",
             sector="business_and_industry",city="Vienna",country="Austria",
             normalization_notes="The documented Vienna organization is not a diplomatic mission or a modern chamber without continuity evidence."),
        dict(key=P+"morning-post",canonical_name="The Morning Post (London)",historical_name="The Morning Post",
             organization_type="newspaper",sector="journalism_and_media",city="London",country="United Kingdom",
             normalization_notes="Use the historical London newspaper title; Geneva is the correspondent posting, not the publisher’s location."),
    ])
    cases={r:(name,box,old,1,"ambiguous" if state==I else "unresolved",state,None,reason,
               f"Box {box}: {action}",("army",)+context,[])
           for r,(name,box,old,state,query,reason,action,context) in HOLDS.items()}
    cases.update({
        3: ("Ward E Elien",216,W,1,"unresolved",R,None,
            "The indexed lieutenant is marked USNR, but neither a literal Army entry nor an independently connected Navy appointment or period work record identifies his earlier employer. The 1951 Foreign Service lead did not supply an identity crosswalk.",
            "Box 216: check the signed name, full E., dates, Navy Reserve orders and prior civilian employer; keep the printed USNR label separate from chronology.",
            ("army",),[]),
        8: ("William Eliscu",216,W,1,"high_confidence",R,["William Kane Eliscu"],
            "NARA’s Icardi inventory names William Eliscu in OSS-related records and AFI identifies the exact distinctive name, expanding Kane and confirming OSS service. Neither the later film credit nor other Eliscu careers establish his civilian work before OSS.",
            "Box 216: request earliest Army commission, pre-OSS assignment and signed employment page. Compare the specific William Kane material, not the civilian work of similarly named men.",
            ("army","eliscu-afi","eliscu-nara"),[]),
        14: ("Wetherill Elkins",216,I,1,"ambiguous",I,None,
            "The candidate Elkins Wetherill's Penn study and wartime OSS career are supported by his newspaper obituary and the Penn Law memorial. Those agree with the separate named and ranked Box 829 original. The unnumbered reversed-name Box 216 filing has no independently corroborating identifier; keep both originals and the possible duplicate group.",
            "Box 216 and Box 829: compare signed legal name, rank or dates and service field. Do not repeat the confirmed candidate's education and military history on this distinct profile until linked.",
            ("army","weth-index","weth-lcn","weth-penn"),[]),
        26: ("Sverre Ellingsen",217,W,1,"high_confidence","occupation_only_found",None,
            "Lindgjerdet names the distinctive indexed name as a Norwegian civilian-side contact for OSS in Stockholm and also for SOE. The independent history names him with the 2A organization and the Stockholm group. Do not assign a maritime namesake’s employment or expand the indexed name on that basis.",
            "Box 217: seek dated liaison correspondence to identify the first OSS association and compare 1939–1942 Norwegian trade or contractor records for the employing firm.",
            ("army","ellingsen-mariner"),[
            result(None,None,"Master builder or master mason","unknown","high",C,
                "Trade identified in the account of the early-1940s 2A period; practice dates unknown","documented_prewar",
                "Borgersrud identifies the resistance member Sverre Ellingsen as a master builder in the narrative of his earlier work and wartime transition.",
                "The occupational description is distinct from SOE service, names no firm, and does not establish self-employment or the last civilian job.",
                ("ellingsen-borg",),("ellingsen-lind",)),
            result("2a","2A","Member of the Norwegian resistance organization",
                "professional_affiliation","high",C,"Early wartime affiliation before relocation to Sweden","documented_prewar",
                "The Norwegian historical sources identify Ellingsen as a central member of 2A before the later Stockholm work.",
                "This is an affiliation, not a salary, civilian employer or the officer grade. No precise start date is inferred from the date of formation.",
                ("ellingsen-borg","ellingsen-2a"),("ellingsen-lind",)),
            result("soe","SOE Stockholm office","Norwegian liaison in Stockholm",
                "government_assignment","medium",C,"Stockholm wartime service, with concurrently reported OSS liaison",
                "temporal_relation_uncertain",
                "Borgersrud places Ellingsen with SOE's Stockholm office; Lindgjerdet identifies him as a Norwegian contact in Stockholm for both SOE and OSS.",
                "The records describe wartime cooperation. The first precise association date and whether one post directly preceded the other are not established.",
                ("ellingsen-borg","ellingsen-lind"),("ellingsen-2a",),location=("Stockholm",None,"Sweden")),
        ]),
        45: ("Charles H Ellis",217,F,1,"high_confidence","documented_prewar_employer_found",["Charles Howard Ellis","Dick Ellis"],
            "The initial and surname, specific British Army designation, and independently documented OSS-facing British staff role distinguish Charles Howard Ellis. The British Army citation identifies the full name and his contributions to U.S. wartime intelligence. The Australian War Memorial's accountant is an exact-name namesake who died in 1918.",
            "Box 217: confirm the file's first liaison date and capacity; check original British assignment orders and any civilian employer dates. Five saved press images were inaccessible.",
            ("army","ellis-awake"),[
            result("bsc","British Security Coordination","Assistant director and British liaison to OSS",
                "government_assignment","high",B,"Australian biography gives BSC appointment in 1940; CIA review dates the U.S. posting to mid-1941",
                "documented_prewar",
                "The Australian biography places Ellis as BSC assistant director in 1940 and as head of its Washington office in 1941. The CIA publication dates his U.S. posting to mid-1941 and places his New York BSC role as liaison to OSS after Pearl Harbor.",
                "The sources may date different roles or stages of the posting; no single exact start, immediate transfer or OSS employment is established. The Intrepid Society independently reproduces the British Army recognition citation.",
                ("ellis-adb","ellis-cia","ellis-intrepid")),
            result("sis","MI6","Interwar assignment in Geneva",
                "government_assignment","high",C,"Interwar, before the 1941 U.S. assignment","documented_prewar",
                "The CIA's published review places Ellis with MI6 at Geneva during the interwar period.",
                "The CIA account describes journalism overlapping with this assignment. The separate newsroom affiliation does not settle dates, payroll or whether some work served as cover.",
                ("ellis-cia",),("ellis-intrepid","ellis-adb"),location=("Geneva",None,"Switzerland")),
            result("morning-post","London Morning Post","Journalist reporting on the League of Nations",
                "employment","high",B,"Interwar Geneva reporting documented in the biography; exact contract dates unknown",
                "documented_prewar",
                "The Australian Dictionary of Biography names the London Morning Post as the paper for which Ellis covered League of Nations Assembly sessions from Geneva.",
                "The paper and reported work are documented. The sources do not establish a separate salary, how coverage related to his intelligence assignment, or that this was his final civilian job.",
                ("ellis-adb",),("ellis-cia",),field="named",location=("Geneva",None,"Switzerland")),
            result("vienna-chamber","British Chamber of Commerce in Vienna","Chamber of commerce employee (position unspecified)",
                "employment","high",B,"In that employment by 1926; exact start and end unknown",
                "documented_prewar",
                "The Australian Dictionary of Biography records Ellis working for the British Chamber of Commerce in Vienna by 1926.",
                "The source does not give a title, duration, or direct relationship between this job and his later North American assignment.",
                ("ellis-adb",),field="named",location=("Vienna",None,"Austria")),
            result("melville-mullen","Melville & Mullen Pty Ltd","Bookseller employee (position not specified)",
                "employment","high",B,"After business college and before departure for Britain in June 1914",
                "documented_prewar",
                "The Australian Dictionary of Biography identifies Melville & Mullen as Ellis's employer after business college and before he left Australia for Britain in June 1914.",
                "The biography names the employer, not an exact job title or dates. This much earlier job is not claimed as the last civilian employer before wartime service.",
                ("ellis-adb",),("ellis-cia","ellis-intrepid"),field="named"),
        ]),
    })
    if set(cases)!=CENSUS.keys():
        raise ValueError("Provide a tailored, source-inspected outcome for every remaining profile.")
    b=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    extra_queries={
        3:"Ward E. Elien, Naval Reserve lieutenant, Navy records and earlier employment.",
        8:"William and William Kane Eliscu; NARA Icardi inventory, early appointment and film archive chronologies.",
        14:"Compare the reversed name with the Box 829 original, Penn memorial and dated career account without merging.",
        26:"Sverre Ellingsen, Norwegian trade, early resistance, Stockholm and Allied correspondence; reject unlinked maritime namesake.",
        45:"Charles H./Charles Howard Ellis, British Army, official OSS liaison history, and Australian namesake records.",
    }
    for a in b["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        a.update(query_text=f"p. {PAGE}/{r}, {cases[r][0]}: "+(HOLDS[r][4] if r in HOLDS else extra_queries[r]),
                 query_variant_type="archival_and_identity_followup",rejection_reasons=cases[r][7])
        if r in PRESS:
            a["last_error_redacted"]=f"{len(PRESS[r].split())} saved newspaper page request(s) inaccessible; not counted as inspected."
        if r==3:
            a["last_error_redacted"]="1943 broadcasting trade paper request returned access denial; not counted as inspected."
    if (len(b["research_attempts"]),len(b["claims"]))!=(26,8):
        raise ValueError("Recheck first inspections and cited findings.")
    return b


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
