"""Box 643: identify Richter's station employer, training and earliest assignments."""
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
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, PAGE, BOX = "2026-12-05", 391, 643
P = "b1379-box643-391-"
OUT = ROOT / f"research/evidence-box643-closeout_batch-1379_{DATE}.json"
REVIEWER = "Before OSS: Box 643 documentary review"
H, U = "high_confidence", "unresolved"
EARLY, OPEN, BOUNDED = "documented_prewar", "temporal_relation_uncertain", "strongly_date_bounded"
EMP, OCC, CONFLICT = "verified_employer_found", "occupation_only_found", "conflicting_sources"
REG = "enlistment"
ALLEN, CAPT, MELVIN, ROY = 29, 30, 34, 39
NOTE = {8:"Record",22:"Danish",26:"photogra",27:"French c",28:"photogra",34:"photogra",36:"Charged"}
ALLEN_ID = ("The 1941 trade directory's Allen Richter in Davenport has the same locality and radio specialty as "
            "Allen Robert Richter in the obituary and military oral-history catalog. Sacquety's account cites the "
            "enlisted Richter himself as an original COI recruit. The NPS connects him to Detachment 101 and prior "
            "communications work. The adjacent captain's filing is not assigned this career.")
WOC_TIME = ("A directory updated January 1, 1941 lists the chief engineer and licensee. Richter entered the Army "
            "later in 1941 according to his obituary. This is the last civilian employer documented before that Army "
            "entry; continuity through enlistment or a precise payroll separation date is not shown.")
MEL_ID = ("The exact-field Army record and Army history identify Corporal Melvin Richter. His own profile, "
          "the Institute for Advanced Study and the contemporary Harvard notice corroborate his education; the "
          "profile establishes language study before his assignment to OSS in China, not the date of initial recruitment.")
ROY_ID = ("Both printed Roy K. filings are retained, sharing a protected identifier and one confirmed profile. "
          "The Army's published history and NPS account match the lieutenant and captain grades; LSUS's index "
          "gives his full name, Roy Kirby Rickerson. None gives a secure pre-OSS employer or prior unit.")

# Keep the old status and attempt number independently pinned below.
ROWS = {
    2:("Louise Richards","Caf-3",U,ARCHIVE,(),"The common name and civilian grade do not distinguish a preceding appointment or employer.","Locate the signed appointment and earlier work history."),
    3:("Richard K Richards","Tec-4",H,TEMPORAL,(),"The same-name exact Army card predates OSS and has a retail-management category, not a named business.","Identify the store and verify the later assignment chronology."),
    4:("Robert W Richards","",U,ARCHIVE,(),"The unranked filing does not attach a dated trade or job to an independently verified identity.","Find a signed career statement and a second identifying marker."),
    5:("Rudolph A Richards","",U,ARCHIVE,(),"A later same-name Canal Zone lead lacks a dated OSS or prewar employment bridge.","Check the original jacket before assigning nationality, place or work."),
    6:("William W Richards","S-Sgt",U,ARCHIVE,(),"A padded field reaches a same-name card, but the shortened field and ambiguous historical year codes do not authenticate the match.","Inspect the complete identifier and dated entry orders; withhold the occupation."),
    7:("Don C Richardson","T-3",H,TEMPORAL,(),"Exact Army intake in January 1941 lists a sales-clerk category, not a particular merchant.","Locate a named pre-service employer and first OSS orders."),
    8:("Earl E Richardson","Pfc",H,TEMPORAL,(),"The exact Army card identifies a construction/maintenance painting category, not a contractor; Record is only a printed note.","Obtain the indexed Record item and verify the earlier employer and first OSS duty."),
    9:("Evelyn R Richardson","SP-3",U,ARCHIVE,(),"The literal grade does not identify a previous technical specialty, agency or civilian employer.","Find exact identity and the signed appointment."),
    10:("Frank D Richardson","",U,ARCHIVE,(),"The unranked name cannot independently distinguish namesakes with different career histories.","Find a second corroborating identifier and prior employer."),
    11:("John H Richardson","Caf-11",U,ARCHIVE,(),"The shortened Army diagnostic gave no match. Later CIA references to a similar name do not corroborate the index identity or establish a pre-OSS job.","Locate the signed CAF appointment and two corroborating markers."),
    12:("John L Richardson","WO US",U,ARCHIVE,(),"The literal warrant grade and shortened printed field do not identify a prior branch assignment or civilian job.","Verify original field and warrant appointment."),
    13:("Joseph M Richardson","Maj",U,ARCHIVE,(),"Rank plus a common name does not distinguish a same-name officer's dated assignment.","Obtain original posting and an independent identifier."),
    14:("Reuben L Richardson","T-3",U,ARCHIVE,(),"The prefixed field is retained; neither it nor the grade establishes a named employer.","Verify the prefix and seek a signed service or career statement."),
    15:("Wayne H Richardson","P-7",U,ARCHIVE,(),"The civilian grade does not name an office, occupation, or employer.","Find a signed appointment and earlier institutional record."),
    16:("Wesley E Richardson","S/Sgt",U,ARCHIVE,(),"No exact field hit independently links a dated Army record or prewar employer.","Verify the original file identifier and branch."),
    17:("William Richardson","T-Sgt","conflicting",CONFLICT,(),"The exact field returns a different name on a post-OSS Army card; no occupational code is transferred.","Seek the original signed jacket and resolve the identifier conflict."),
    18:("Clayton H Richardson Jr.","Pfc",H,TEMPORAL,(),"The exact 1944 card records a broad student category. An older same-name individual's later enlistment is not this dated record. The printed suffix is preserved.","Verify school and attendance through a contemporary roster; date first OSS duty."),
    19:("Louis Richardson Jr.","T-5",H,TEMPORAL,(),"The same-name Army card records a glass-production category, not a named manufacturer; the suffix remains as printed.","Identify the actual workplace and first OSS date."),
    20:("William Richardson-Be","",U,ARCHIVE,(),"The printed compound surname may be incomplete. No different compound surname is assigned.","Read the original signed name and any alternate identity."),
    21:("Mark W Richcreek","Cpl",U,ARCHIVE,(),"The exact Army comparison produced no hit. Public local-history and burial leads do not establish which same-name entry or an earlier workplace.","Find dated orders or a work statement and retain any suffix only if independently documented."),
    22:("Donald H Richer","MM2/c",U,ARCHIVE,(),"A padded Army diagnostic yielded no hit. Navy rating and the literal Danish note do not by themselves date prior duty or establish nationality.","Verify Navy accession and read the complete original note."),
    23:("Edmond R Richer","Caf-11",U,ARCHIVE,(),"No independently corroborated earlier role or federal appointment for this filing.","Locate signed appointment and prior-employment record."),
    25:("August Richman","Cpc-4",U,ARCHIVE,(),"Civilian grade not expanded into a title; similar names do not name his earlier employer.","Inspect the original appointment and written work history."),
    26:("Bennett B Richman","P-3",U,ARCHIVE,(),"The clipped photogra note does not establish photography employment, a title, or a namesake match.","Read the full note and find documentary title and employer evidence."),
    27:("Nathan L Richman","T-5","probable",ARCHIVE,(),"Prior specialist roster candidate uses a different enlisted grade. No exact Army bulk match confirms the person. The clipped French c note is not expanded.","Check protected field and the original personnel file for an earlier named employer."),
    28:("G N Richmond","Col",U,ARCHIVE,(),"Initials and a clipped note cannot identify a photograph subject, photographer, or previous assignment.","Obtain expanded name and the full context of the indexed note."),
    ALLEN:("Allen R Richter","M/Sgt",H,EMP,("woc","obit","history","nps","eisenhower","radio-school","timeline"),ALLEN_ID,"Check WOC payroll and confirm any later civilian appointment before Army entry; seek signed orders for COI."),
    CAPT:("Allen R Richter","Capt","probable",ARCHIVE,("history","nps","obit"),"The named enlisted man later had a commission, but the two index identifiers are different. The available accounts do not directly connect this captain's protected field to that individual.","Compare both jackets and original commission; do not copy the listed WOC employer."),
    31:("Dorothy V Richter","Caf-3",U,ARCHIVE,(),"The civilian grade is not earlier employment and no exact namesake has a signed bridge to the row.","Verify signature, full name and previous employer."),
    32:("Frederick K Richter","",U,ARCHIVE,(),"No grade or independent wartime linkage for assigning a particular same-name career.","Find the original file and dates."),
    33:("Jon C Richter","Caf-4",U,ARCHIVE,(),"Preserve Jon rather than choosing John; the grade does not prove an earlier office.","Find signed name and employment history."),
    MELVIN:("Melvin Richter","Cpl",H,TEMPORAL,("profile","ias","crimson","usarmy","penn-archive"),MEL_ID,"Verify the University of Pennsylvania program and first OSS orders; no named civilian employer found."),
    35:("Leonal D Rickard","Cpl",H,TEMPORAL,(),"The exact Army entry records an automobile-manufacturing category, not a factory or a named company.","Find a named employer and exact first OSS orders."),
    36:("Mildred Ricker","",U,ARCHIVE,(),"Charged is an unexplained index notation, not an allegation or a career fact.","Check the original administrative context and verify identity."),
    37:("Robert R Ricker","Caf-2",U,ARCHIVE,(),"The civilian grade cannot be used to assign a particular worksite or early employer.","Inspect initial appointment and dated work history."),
    38:("Ethel A Rickers","Caf-2",U,ARCHIVE,(),"The adjacent singular surname does not establish a variant or a relationship. No corroborated earlier job.","Seek the signed name and former work record."),
    ROY:("Roy K Rickerson","1st Lt","confirmed",ARCHIVE,("roy-book","roy-nps","roy-army"),ROY_ID,"Consult The Fighting Men of Louisiana, p. 189, and the two original Box 643 filings for training, commissioning and work before service."),
}
ARMY = {
    3:("200241","072","Retail managers",171),
    7:("270141","170","Sales clerks",171),
    8:("270543","727","Construction and maintenance painters",174),
    18:("020844","992","Students",304),
    19:("311042","665","Semiskilled glass-products manufacturing occupations",173),
    34:("240243","992","Students",304),
    35:("161042","502","Automobile manufacturing occupations, not elsewhere classified",175),
}
OTHER = {6:("name_agrees","210439","566",REG),17:("name_conflict","301145","480",REG)}
NO_HIT = {11,16,21,22,24,27,29,39}
SHORT = {6,11,22,24,39}
PRIOR = {k:{7:3,18:4,22:3}.get(k,2) for k in range(2,24)}
OLD = {17:CONFLICT, ALLEN:OCC, MELVIN:OCC}


def verify(db,file):
    expected = [(r,*ROWS[r][:2],NOTE.get(r,""),"230/86/39/03") if r!=24 else
                (24,"Roy K Richerson","Capt","","230/86/39/03") for r in range(2,40)]
    rows = db.execute("""SELECT source_row_number,display_name,coalesce(rank_raw,''),
                         coalesce(notes_raw,''),archive_location FROM source_records WHERE box_number=? ORDER BY 1""",
                      (BOX,)).fetchall()
    assert rows == expected
    links = db.execute("""SELECT source_row_number,person_id FROM source_records JOIN person_source_links USING(source_record_id)
                          WHERE box_number=? ORDER BY 1""",(BOX,)).fetchall()
    byrow = dict(links)
    assert len(links)==38 and len(set(byrow.values()))==37
    assert byrow[24]==byrow[ROY] and byrow[ALLEN]!=byrow[CAPT]
    for a,b,n in ((24,ROY,1),(ALLEN,CAPT,2)):
        assert db.execute("""SELECT count(distinct nullif(trim(serial_number_normalized),''))
                             FROM source_records WHERE source_page=? AND source_row_number IN (?,?)""",
                          (PAGE,a,b)).fetchone()==(n,)
    cards = {r["row"]:r for r in compare(db,file,PAGE,PAGE,True,True)["rows"] if 2<=r["row"]<=39}
    expected_cards = dict(OTHER)
    expected_cards.update({k:("name_agrees",d,c,REG) for k,(d,c,_,_) in ARMY.items()})
    assert set(cards)==set(expected_cards)|NO_HIT
    for k,card in cards.items():
        hit = [(x["name_alignment"],x["army_entry_date_code"],x["civilian_occupation_code"],x["private_card_context"]["layout"])
               for x in card["matches"]]
        assert (card["comparison_basis"],card["shared_identifier"],hit)==(
            "seven_digit_zero_padded_lead" if k in SHORT else "exact_eight_digit",False,[expected_cards[k]] if k in expected_cards else []),k


def roles(k):
    if k==ALLEN:
        return [
            result("woc","Tri-City Broadcasting Co.","Chief engineer, radio station WOC","employment","high",C,
                   "Listed in the directory updated January 1, 1941; term dates unknown",BOUNDED,
                   "The Broadcasting yearbook lists Allen Richter as chief engineer of station WOC, licensed to Tri-City Broadcasting Co.",
                   WOC_TIME,("woc",),("obit","nps"),last=True,field="named",location=("Davenport","Iowa","United States")),
            result("coi","Coordinator of Information","Enlisted communications assignment with the original Eifler group",
                   "government_assignment","high",C,"Recruited in 1942 before the June OSS transition",BOUNDED,
                   "Richter recalled leaving Army officer training to report to the Coordinator of Information as an enlisted man.",
                   "Sacquety cites Richter directly for his recruitment. The NPS chronology places the same recruit in the original group before OSS was formally established; exact personnel orders were not inspected.",
                   ("history","nps"),("timeline","obit"),start="1942",end="1942-06",immediate=True),
            result("monmouth","Officer Candidate School, Fort Monmouth","Army Signal Corps officer candidate","military_assignment","high",C,
                   "By the 1942 recruitment; exact course and transfer dates unknown",EARLY,
                   "Sacquety’s account identifies Allen R. Richter at Fort Monmouth Officer Candidate School before he was recruited into COI.",
                   "The cited interview-based account describes leaving training, not graduating from the school. The archival finding aid independently links the man to Fort Monmouth and the Signal Corps.",
                   ("history",),("obit","eisenhower"),location=(None,"New Jersey","United States")),
            result("army","United States Army","Entered active Army service (1941)","military_assignment","medium",C,
                   "Reported entry in 1941; exact date and initial unit unknown",EARLY,
                   "Richter’s obituary places his active Army entry in 1941 before the 1942 assignment.",
                   "Original accession orders were not located and the enlisted protected field did not yield an Army bulk card.",
                   ("obit",),("history","eisenhower"),start="1941"),
            result("radio-school","First National Radio and Television Institute","Radio and television student","student","medium",C,
                   "After his 1935 high school graduation and before wartime service, as reported",EARLY,
                   "The obituary names a Kansas City radio and television institute that Richter attended after high school.",
                   "A period advertisement corroborates a similarly named Kansas City training school, not personal attendance or an exact legal-name match. No station job is inferred from matriculation.",
                   ("obit",),("radio-school",),location=("Kansas City","Missouri","United States")),
        ]
    out=[]
    if k in ARMY:
        raw,code,label,pg=ARMY[k]
        date=historical_entry_date(raw)
        before=k in (3,7,MELVIN)
        out.append(result("army","U.S. Army","Army intake (unit unknown)","military_assignment",
                          "high" if before else "medium",A,"Exact recorded date",EARLY if before else OPEN,
                          f"The exact-field, same-name Army card dates intake to {date}.",
                          "An Army intake record is not a posting order or the effective date of OSS duty.",
                          ("army","tech"),start=date))
        if k!=MELVIN:  # his named student history is better evidence than the redundant 992 code
            out.append(result(None,None,label+" (Army civilian category)","student" if code=="992" else "unknown",
                              "medium",A,"Broad category recorded on the intake card",EARLY if before else OPEN,
                              f"The Army intake records civilian category {code}: {label}.",
                              "This does not name an employer or school, or establish a particular wage, enrollment term or job title.",
                              ("army",f"code-{pg}")))
    if k==MELVIN:
        out.extend([
            result("penn","University of Pennsylvania","Chinese language trainee","student","high",B,
                   "Recorded in 1944; before documented assignment to OSS in China",BOUNDED,
                   "Richter describes learning Mandarin at the University of Pennsylvania before his China assignment. IAS lists the training in 1944.",
                   "The precise course, enrollment dates and first OSS enlistment or attachment are not established. This is training, not employment.",
                   ("profile","ias"),("usarmy","penn-archive"),
                   location=("Philadelphia","Pennsylvania","United States")),
            result("boston","Boston Latin School","Secondary school student","student","high",C,
                   "Before entering Harvard in 1939; dates of attendance not independently fixed",EARLY,
                   "Richter’s biographical profile identifies Boston Latin School before Harvard College.",
                   "No commencement date, paid role or employment is inferred.",("profile",),
                   location=("Boston","Massachusetts","United States")),
        ])
    return out


def documents():
    idx,army,tech,codebook=official()
    docs=[dict(index_doc(idx,P,PAGE,2,BOX),locator="Printed p. 391, rows 2–39; both Rickerson spellings retained"),
          dict(army,key=P+"army",locator="Box 643, p. 391; exact-name/date comparisons, protected fields withheld"),
          dict(tech,key=P+"tech",locator="Physical images 44–46; Army intake and Reserve data layouts")]
    for pg in sorted({p for _,_,_,p in ARMY.values()}):
        docs.append(dict(codebook,key=P+f"code-{pg}",stable_url=codebook["stable_url"]+f"#page={pg}",
                         locator=f"Physical image {pg}; Army civilian category table"))
    specs=(
        ("woc","https://www.worldradiohistory.com/Archive-BC-YB/1941/Radio-All-BC-YB-1941.pdf#page=20",
         "Broadcasting, 1941 Yearbook Number: Directory of Broadcasting Stations of the United States",None,
         "Broadcasting Publications; World Radio History facsimile","1941",
         "Numbered p. 122, Iowa, Davenport WOC. The licensee and the third station staff line were visually checked.",C),
        ("history","https://oaktrust.library.tamu.edu/server/api/core/bitstreams/b13e7264-3688-47ef-84eb-6cd0f833fb92/content#page=45",
         "The Organizational Evolution of OSS Detachment 101 in Burma, 1942–1945","Troy James Sacquety",
         "Texas A&M University Libraries","2008-05","Numbered p. 36, note 52; recruitment from Fort Monmouth and arrival at COI, citing Richter's 2006 recollection",C),
        ("nps","https://www.nps.gov/articles/oss-in-action-the-pacific-and-the-far-east.htm",
         "OSS in Action: The Pacific and the Far East","John Whiteclay Chambers II","National Park Service",
         None,"Detachment 101: formation and communications subsections; original Army member and previous industry experience",A),
        ("obit","https://www.dignitymemorial.com/obituaries/rogers-ar/allen-richter-8245542",
         "Allen Robert Richter obituary",None,"Rollins Funeral Home / Dignity Memorial","2019",
         "Opening career paragraphs; Davenport, trade training, 1941 Army and 1942 OSS",C),
        ("eisenhower","https://www.eisenhowerlibrary.gov/sites/default/files/finding-aid/Video%20Oral%20History%20WWII%20finding%20aid.pdf#page=65",
         "Video Oral History – WWII Collection: finding aid",None,"Dwight D. Eisenhower Presidential Library",
         None,"Image 65, EL-VOH-WWII-250, interview dated January 5, 2003; index subjects only, recording not reviewed",A),
        ("radio-school","https://www.worldradiohistory.com/Archive-Short-Wave-Television/30s/SW-TV-1937-01.pdf#page=54",
         "Short Wave & Television: Schools and Courses",None,"Short Wave & Television; World Radio History",
         "1937-01","Numbered p. 572; Kansas City resident courses under First National Television, Inc.; institutional context only",C),
        ("timeline","https://www.archives.gov/research/military/ww2/oss/timeline","OSS Timeline",None,
         "National Archives",None,"COI establishment and June 1942 OSS transition; not personnel orders",A),
        ("profile","https://www.melvinrichter.com/profile/","Profile","Melvin Richter","Melvin Richter personal site",
         None,"Opening chronological paragraph; Boston Latin, Harvard, Army, Penn and subsequent OSS assignment",C),
        ("ias","https://www.ias.edu/scholars/melvin-richter","Melvin Richter: Degrees",None,"Institute for Advanced Study",
         None,"Degrees section, Harvard B.A. 1943 and language study at the University of Pennsylvania in 1944",B),
        ("crimson","https://www.thecrimson.com/article/1943/3/25/40-made-members-of-phi-beta/","40 made members of Phi Beta Kappa",
         None,"The Harvard Crimson","1943-03-25","Graduates subsection names Melvin Richter",C),
        ("usarmy","https://www.dvidshub.net/news/451316/operation-magpie-liberates-allied-prisoners-china-17-aug-1945",
         "Operation MAGPIE Liberates Allied Prisoners in China","Lori S. Stewart","U.S. Army Intelligence Center of Excellence; DVIDS",
         "2023-08-14","Team roster; context identifies Corporal Melvin Richter, not early civilian work",A),
        ("penn-archive","https://archives.upenn.edu/collections/finding-aid/upf8_5/",
         "University Relations News and Public Affairs Records",None,"University of Pennsylvania Archives",
         None,"Box 32S, folder 2, wartime training papers; find-aid lead only, not confirmation of Richter’s specific program",B),
        ("roy-book","https://nwla-archives.org/indexes/fightingMenLaIndex.pdf#page=46",
         "Index to The Fighting Men of Louisiana","Shawn M. Bohannon","LSUS Northwest Louisiana Archives",
         None,"Index numbered p. 44, directs to printed book p. 189. Index inspected; book entry still to obtain.",B),
        ("roy-nps","https://www.nps.gov/parkhistory/online_books/oss/chap9.pdf#page=78",
         "OSS Training in the National Parks and Service Abroad in World War II, chapter 9","John Whiteclay Chambers II",
         "National Park Service",None,"Physical image 78; captain and Louisiana identification, wartime context only",A),
        ("roy-army","https://www.dvidshub.net/news/427311/pfc-weiss-begins-his-adventure-southern-france",
         "Pfc. Weiss Begins His Adventure in Southern France","Lori S. Stewart","U.S. Army Intelligence Center of Excellence; DVIDS",
         None,"Rickerson named as lieutenant in wartime OSS; not an earlier assignment",A),
    )
    docs.extend(source(P+k,*v) for k,*v in specs)
    return docs


def organizations(db):
    orgs=[existing_org(db,P+k,oid) for k,oid in (
        ("army",ARMY_ID),("coi","7717ee63-f94b-59b6-a06e-5b0f44350338"),
        ("monmouth","4aced972-87b5-536c-a226-fe83ccec715d"),("penn","bcdeff1b-eed3-546e-9cb6-3cc58f6e1e4c"),
        ("boston","65ab4faf-a9bc-5cae-b185-178bcedb8f9b"))]
    orgs.extend((
        dict(key=P+"woc",canonical_name="Tri-City Broadcasting Co.",historical_name="Tri-City Broadcasting Co.",
             aliases=["Station WOC (Davenport)"],organization_type="radio broadcasting company",sector="journalism_and_media",
             city="Davenport",state_or_region="Iowa",country="United States",
             normalization_notes="1941 WOC licensee named in station directory; not a later company with a similar name or an affiliated network."),
        dict(key=P+"radio-school",canonical_name="First National Radio and Television Institute",
             historical_name="First National Radio and Television Institute",organization_type="reported vocational school",
             sector="academia_and_research",city="Kansas City",state_or_region="Missouri",country="United States",
             normalization_notes="Obituary wording preserved. Period ads for First National Television, Inc. document radio training in Kansas City, but the legal-name equivalence has not been independently proved."),
    ))
    return orgs


def build(db,file,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes start.")
    verify(db,file)
    cases={}
    variants={ALLEN:["Allen Robert Richter"],ROY:["Roy K Richerson","Roy Kirby Rickerson"]}
    for k,(name,_,ident,status,refs,notes,action) in ROWS.items():
        checked=(*refs,"army") if k in ARMY or k in OTHER or k in NO_HIT else refs
        cases[k]=(name,BOX,OLD.get(k,ARCHIVE),PRIOR.get(k,1),ident,status,variants.get(k),notes,"Box 643: "+action,checked,roles(k))
    bundle=assemble(db,started,completed,documents(),organizations(db),cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    for d in bundle["sources"]:
        d["access_date"]=DATE
    # Promote the stable occupation observation to a named employer, retaining its ID.
    woc,=[a for a in bundle["affiliations"] if a["key"]==P+f"{ALLEN}-1"]
    claim,=[c for c in bundle["claims"] if c["affiliation_key"]==woc["key"]]
    woc["key"]="allen-r-richter-communications-b803"
    claim.update(key="occupation-allen-r-richter-b803",affiliation_key=woc["key"])
    for a in bundle["research_attempts"]:
        k=int(a["key"].rsplit("-",1)[1])
        name,_,_,_,refs,notes,_=ROWS[k]
        checked=cases[k][8]
        subject=name+" / Roy K Richerson (two filings, one entity)" if k==ROY else name
        a.update(query_text=f'Box 643 documentary review: "{subject}"; '+("; ".join(checked) if checked else
                 "printed index and prior candidate assessment"),
                 query_variant_type="box643_documentary_review",rejection_reasons=notes,
                 candidate_sources_rejected=int(k in (*OTHER,5,11,18,21,27,CAPT)))
    for u in bundle["person_updates"]:
        u["archival_review_priority"],u["manual_review_required"]=db.execute(
            "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
    return bundle


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(data)
    OUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
