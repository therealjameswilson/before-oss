"""Review Box 637: preserve displaced grades and distinguish dated early work."""
from __future__ import annotations

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

P, DATE, BOX, LOC = "b1373-box637-", "2026-12-05", 637, "230/86/39/02"
OUT = ROOT / f"research/evidence-box637-closeout_batch-1373_{DATE}.json"
PRIOR = ROOT / "research/evidence-page387-regan-reid-review_batch-794_2026-10-14.json"
REVIEWER = "Before OSS: Box 637 documentary review"
H, U, CF = "high_confidence", "unresolved", "conflicting"
EMP, ROLE, CONFLICT = "documented_prewar_employer_found", "occupation_only_found", "conflicting_sources"
EARLY, OPEN = "documented_prewar", "temporal_relation_uncertain"
REEH, LEWIS, MERLIN, RAYMOND, HANS, REHM = 38635, 38638, 38643, 38703, 38710, 38713
HANS_MATCH = "The distinctive name and playwright career in the German institutional biography align with the London context and Diem's study of the cited OSS records. Those records establish wartime work, not the exact first appointment date."
BBC_TIME = "The biographical entry says he worked for the BBC while in British exile. It does not give dates of BBC service, a staff appointment or contract, or the sequence relative to the OSS. The earlier 1936–1944 range is not supported."
REHM_MATCH = "The 1916 class account and 1919 directory give the full name William Lane Rehm and the same university cohort. The National Park Service identifies W. Lane Rehm in OSS finance, consistent with the indexed colonel and the independent historical account."
BROWN_TIME = "The scholarly article names Brown Brothers Harriman and describes retirement before wartime work. Its accompanying sources are retrospective and do not establish the exact dates, job title, or whether this was the same entity as the unnamed investment trust."

CASES = {
    38635:("Clifford H Reeh","T-5",H,TEMPORAL,("army","code-172"),
           "The exact Army card is dated July 1945, when OSS already existed. Its general-farmers category does not establish earlier ownership, self-employment or first Army duty.",
           "Find the named farm or own-business evidence and dated earlier Army and OSS records."),
    38636:("Emory K Rees","Cpl",H,TEMPORAL,("army","code-171"),
           "The exact October 1942 card contains a combined secondary-school teachers and principals category. The grade and code do not identify his school or whether he was a principal.",
           "Use the original prior employment statement and independently corroborate a school appointment."),
    38637:("John E Rees","Maj",U,ARCHIVE,("army",),
           "No seven-digit padded Army entry appeared; similar officer names are not independently matched.",
           "Check his original commission, branch and signed previous-work statement."),
    LEWIS:("Lewis Y Rees","",H,TEMPORAL,("army","code-175"),
           "The exact December 1942 card is an Enlisted Reserve Corps record and a residual mechanics category. It does not date activation or identify a workplace.",
           "Read the full Extract fr reference and seek activation orders and the earlier employer."),
    38639:("Patricia A Rees","Caf-3",U,ARCHIVE,(),
           "A civilian grade supplies neither an occupation nor an independent bridge to similarly named workers.",
           "Find the signed appointment, another identifier and a dated employer record."),
    38640:("Burton E Reese","1st Lt",U,ARCHIVE,("army",),
           "The padded protected-field Army comparison yields no match. Nearby names or alternative spellings do not establish the officer's career.",
           "Check first commission, branch and original previous-employment declaration."),
    38641:("Charles T Reese","2nd Lt",U,ARCHIVE,("army",),
           "No padded Army match and no independent identification of this officer among same-name results.",
           "Locate original commissioning papers and corroborate a dated civilian position."),
    38642:("Donald Reese","Caf-4",U,ARCHIVE,(),
           "The clipped British A annotation and civilian grade do not establish a British Army posting, nationality, or employer.",
           "Read the unclipped note and signed employment or assignment paperwork."),
    MERLIN:("Merlin C Reese","T/Sgt",H,TEMPORAL,("army","code-174","timeline"),
            "Exact Army intake in March 1941 predates COI and OSS. The masonry group establishes no employer, and Italian Ar does not independently identify a branch or duty.",
            "Find an employing contractor, first unit, and the full annotation before interpreting the later assignment."),
    38644:("Thomas W Reese","P-6",U,ARCHIVE,(),
           "The clipped photograph note is not evidence of photography employment; common biographical candidates are not linked.",
           "Find the referenced photograph caption and signed prior appointment."),
    38645:("Dallas Reeves","Sgt",U,ARCHIVE,(),
           "No separate grade, branch, and earlier-employment evidence identifies a particular candidate.",
           "Retrieve original military documentation and a civilian employment statement."),
    38646:("Jack J Reeves","BM2/C T",U,ARCHIVE,(),
           "The literal designation is retained. The suffix is not expanded and no Navy namesake is accepted without a matching identifier.",
           "Seek the original branch, full rating, service chronology and signed prior work."),
    38701:("Harold J Regan","Maj",U,ARCHIVE,(),
           "The major's name and grade alone do not corroborate one of the same-name military or civilian histories.",
           "Obtain the original commission, branch and independent prior-employer evidence."),
    38702:("John Regan","",U,ARCHIVE,(),
           "P-5 is visibly printed in the middle-initial column and already interpreted as a grade in normalized data. It is not a name part or an employer.",
           "Check original personnel papers for the full identity and earlier appointment."),
    RAYMOND:("Raymond Regan","",CF,CONFLICT,("army",),
             "T-5 is printed in the middle-initial column. The Army record linked only by the protected field is under a substantively different name; no date, occupation or branch from that Army record is assigned.",
             "Compare the original protected fields and signed appointment before resolving identity or assigning the Army observation."),
    38704:("Thomas J Regan","Pvt",H,TEMPORAL,("army","code-175"),
           "The exact November 1942 record gives a broad warehousing and handling category, not a firm, job title or transfer sequence.",
           "Locate the named workplace and documented first Army and OSS duty."),
    38705:("William C Regan","Capt",U,ARCHIVE,(),
           "The Record annotation does not identify an employer or prior branch, and namesake records are not matched independently.",
           "Retrieve the referenced record and signed officer papers."),
    38706:("John G Regler","T-5",U,ARCHIVE,("army",),
           "No exact-field Army match appeared. The French note does not establish nationality, prior service or an employer.",
           "Verify the original field and meaning of the French note, then find the earlier assignment or employer."),
    38707:("Lucien J Rego","Pvt",H,TEMPORAL,("army","code-304"),
           "The exact July 1943 Army entry records the amended student category, not a named school, degree or OSS appointment.",
           "Find the signed education and first assignment papers."),
    38708:("Andrew J Regusis","T-3",H,TEMPORAL,("army","code-171","timeline"),
           "The exact April 1942 intake precedes formal OSS but not COI. The semiprofessional category gives no named employer, specific profession or first unit.",
           "Check the original signed employment statement and dated Army, COI or OSS orders."),
    38709:("Alexander S Rehak","Pfc",U,ARCHIVE,("army",),
           "The optional padded Army comparison did not corroborate a name. Nearby spellings are not corrections.",
           "Check the original recorded field, first service and earlier workplace."),
    HANS:("Hans J Rehfisch","",H,TEMPORAL,("ndb","theatre","metromod","adk","diem","bbc-history"),
          HANS_MATCH+" Earlier theatre direction, film law and writing are distinguished from the undated BBC relationship.",
          "Locate BBC programme or contract records, dated employment or commission papers and the earliest OSS appointment."),
    38711:("Louis S Rehm","Caf-7",U,ARCHIVE,(),
           "No independent match links the grade to prior work. The two other Rehm names in the box are distinct.",
           "Read the record noted in the index and retrieve the earlier civilian appointment."),
    38712:("Madison P Rehm","Maj",U,ARCHIVE,(),
           "The name and rank do not independently establish a previous branch or job. William Lane Rehm's evidence is not transferred.",
           "Check the original commission and named civilian employer."),
    REHM:("William L Rehm","Col",H,EMP,("roll-call","chicago","hibbard-archive","nps","kronos","bbh-archive"),
          REHM_MATCH+" The class account names Hibbard, Spencer, Bartlett & Co. Brown Brothers Harriman remains qualified and is not equated with the unnamed investment trust.",
          "Consult The New York Historical's Brown Brothers Harriman records, MS 78, offsite Box 63, Folder 5; verify the employer and dates against Box 637 and check any intervening retirement."),
    38714:("Harry V Rehmann","SP 1/C",U,ARCHIVE,("army",),
           "No padded Army hit. The rating and French note do not establish a particular branch, earlier workplace or nationality.",
           "Find original service papers, full specialty, and the complete notation."),
    38715:("Mildred F Rehn","Caf-3",U,ARCHIVE,(),
           "The Rehn spelling is retained. Rehm namesakes and the civilian grade do not establish her earlier work.",
           "Locate the signed full name, appointment and independent civilian employer evidence."),
}
NOTES={38638:"Extract fr",38642:"British A",38643:"Italian Ar",38644:"photogra",38705:"Record",38706:"French",38711:"Record",38714:"French"}
OLD={RAYMOND:CONFLICT,HANS:EMP,REHM:ROLE}
ARMY={
    REEH:("1945-07-24","306","General farmers",172,"enlistment"),
    38636:("1942-10-23","031","Teachers (secondary school) and principals",171,"enlistment"),
    LEWIS:("1942-12-14","583","Mechanics and repairmen, not elsewhere classified",175,"enlisted_reserve_corps"),
    MERLIN:("1941-03-14","724","Brick and stone masons, and tile setters",174,"enlistment"),
    38704:("1942-11-11","788","Warehousing, storekeeping, handling, loading, unloading, and related occupations, not elsewhere classified",175,"enlistment"),
    38707:("1943-07-16","992","Students",304,"enlistment"),
    38708:("1942-04-29","068","Semiprofessional occupations, not elsewhere classified",171,"enlistment"),
}
NO_HITS={38637,38640,38641,38706,38709,38714}
PAD=NO_HITS-{38706}


def verify_inputs(db, archive):
    listed=db.execute("""SELECT source_page*100+source_row_number,display_name,COALESCE(rank_raw,''),
                         COALESCE(notes_raw,''),archive_location FROM source_records WHERE box_number=? ORDER BY 1""",(BOX,)).fetchall()
    if listed != [(k,v[0],v[1],NOTES.get(k,""),LOC) for k,v in CASES.items()]:
        raise ValueError("Recheck the printed Box 637 rows.")
    displaced=db.execute("""SELECT middle_initial_raw,COALESCE(rank_raw,''),rank_normalized,
                             COALESCE(middle_name_or_initial,'') FROM source_records
                             WHERE source_page=387 AND source_row_number IN (2,3) ORDER BY source_row_number""").fetchall()
    if displaced!=[("P-5","","P-5",""),("T-5","","T-5","")]:
        raise ValueError("Preserve raw displaced grades and their reviewed interpretation.")
    matches={100*m["page"]+m["row"]:m for m in compare(db,archive,386,387,True,True)["rows"]
             if 100*m["page"]+m["row"] in CASES}
    expected={k:[("name_agrees",datetime.fromisoformat(day).strftime("%d%m%y"),code,layout)]
              for k,(day,code,_,_,layout) in ARMY.items()}
    expected[RAYMOND]=[("name_conflict","191142","115","enlistment")]
    if set(matches)!=set(expected)|NO_HITS:
        raise ValueError("Recheck which Box 637 fields can be compared.")
    for k,m in matches.items():
        actual=[(r["name_alignment"],r["army_entry_date_code"],r["civilian_occupation_code"],r["private_card_context"]["layout"])
                for r in m["matches"]]
        kind="seven_digit_zero_padded_lead" if k in PAD else "exact_eight_digit"
        if (m["comparison_basis"],m["shared_identifier"],actual)!=(kind,False,expected.get(k,[])):
            raise ValueError(f"Recheck Army comparison at {k//100}/{k%100}.")


def roles(k):
    if k==REHM:
        return [
            result("hibbard","Hibbard, Spencer, Bartlett & Co.","Wholesale hardware work","employment","high",C,
                   "Reported starting shortly after college; still there in the May 1916 alumni account",EARLY,
                   "In a 1916 alumni note, William Lane Rehm says he entered wholesale hardware work with Hibbard, Spencer, Bartlett & Co. after college and was still with the firm.",
                   "The firm and field are explicit. The exact title, workplace, hiring and departure dates, and transition to finance are not stated.",
                   ("roll-call",),("chicago","hibbard-archive"),field="named"),
            result("bbh","Brown Brothers Harriman","Finance work (specific position unverified)","employment","medium",C,
                   "Reported before wartime OSS finance work; exact employment dates unknown",EARLY,
                   "A scholarly account reports that William Lane Rehm worked in finance for Brown Brothers Harriman.",BROWN_TIME,
                   ("kronos",),("nps","bbh-archive"),field="named"),
            result("chicago","University of Chicago","Ph.B. student","student","high",B,
                   "Degree recorded in 1914",EARLY,"The University of Chicago's 1919 directory records Rehm's 1914 Ph.B.",
                   "This is education, not university employment.",("chicago",),("roll-call",),end="1914",
                   location=("Chicago","Illinois","United States")),
            result(None,None,"Retired from finance; painting","retired","medium",C,
                   "Reported before wartime finance work; no exact retirement date",EARLY,
                   "The same scholarly study describes a period of retirement and painting before his wartime duties.",
                   "This is a reported earlier status; the evidence does not establish an immediate predecessor or paid art work.",("kronos",)),
        ]
    if k==HANS:
        return [
            result("central","Central-Theater","Co-director","professional_affiliation","high",B,
                   "Joint takeover reported in 1922; end date uncertain",EARLY,
                   "Hans José Rehfisch and Erwin Piscator took over the Central-Theater in Berlin together.",
                   "This is documented theatre direction, not proof of a particular salary, corporation or employment contract.",
                   ("theatre","ndb"),start="1922",location=("Berlin",None,"Germany")),
            result("state-theatre","Berliner Staatsschauspiel","House playwright","professional_affiliation","high",B,
                   "Weimar-period role after the 1925 stage success; exact appointment dates unknown",EARLY,
                   "The Neue Deutsche Biographie names Rehfisch as a house playwright at the Berliner Staatsschauspiel.",
                   "The source distinguishes this role from the Berlin Volksbühne production. It does not establish a staff contract or exact term.",
                   ("ndb",),location=("Berlin",None,"Germany")),
            result(None,None,"In-house legal counsel for a film company","employment","high",B,
                   "Reported as counsel from 1923; employer name and exact end date unknown",EARLY,
                   "The institutional biography records Rehfisch as in-house counsel for an unnamed film company from 1923.",
                   "No particular studio or firm is assigned, and the legal role is distinct from later scriptwriting.",
                   ("ndb",),start="1923",field="unnamed"),
            result("league","Free German League of Culture","Lecturer and cultural participant","professional_affiliation","high",B,
                   "Named in the programme for a July–August 1942 exhibition",OPEN,
                   "The 1942 exhibition programme names Hans Rehfisch as a lecturer at a Free German League of Culture event.",
                   "This records cultural activity, not a paid job, completed lecture on a precise date or known relation to the first OSS appointment.",
                   ("metromod",),("ndb","diem"),location=("London",None,"United Kingdom")),
            result("drummond","Lindsay Drummond","Anthology editor","professional_affiliation","high",B,
                   "Title published in 1944; editing contract and OSS sequence unknown",OPEN,
                   "The Akademie der Künste item records Rehfisch as editor of the 1944 anthology In Tyrannos, published by Lindsay Drummond.",
                   "A named publisher and editorial credit do not establish a staff job, terms or a date before the first OSS appointment.",
                   ("adk","ndb"),("diem",),location=("London",None,"United Kingdom")),
        ]
    if k not in ARMY:
        return []
    day,code,label,image,layout=ARMY[k]
    early=k in (MERLIN,38708)
    reserve=k==LEWIS
    limit=("This is Enlisted Reserve Corps enrollment, not a confirmed active-duty start or transfer." if reserve else
           "This date predates COI and OSS, but the card supplies neither first unit nor transfer orders." if k==MERLIN else
           "This predates formal OSS, not COI. The source does not establish a unit or transfer." if early else
           "The dated Army entry is not a first OSS date or a confirmed indication of first active service.")
    return [
        result("reserve" if reserve else "army","Enlisted Reserve Corps" if reserve else "U.S. Army",
               "Army reserve enrollment (activation unknown)" if reserve else "Army intake (unit unknown)",
               "military_assignment","high" if early else "medium",A,"Exact recorded Army intake date",EARLY if early else OPEN,
               f"The matching Army card records {'reserve enrollment' if reserve else 'U.S. Army intake'} on {day}.",
               limit,("army","tech"),("timeline",) if early else (),start=day),
        result(None,None,label+" (Army civilian category)","student" if code=="992" else "unknown","medium",A,
               "Category recorded at Army intake",EARLY if early else OPEN,f"The matched record carries category {code}: {label}.",
               "This category gives no named employer, school, detailed duties or dates of earlier work.",
               ("army",f"code-{image}")),
    ]


def documents(p,page):
    idx,army,tech,codes=official()
    first,last=(35,46) if page==386 else (1,15)
    docs=[dict(index_doc(idx,p,page,first,BOX),locator=f"Printed p. {page}, rows {first}–{last}; Box 637; protected fields withheld"),
          dict(army,key=p+"army",locator=f"Printed p. {page}; Box 637 reviewed protected-field comparisons"),
          dict(tech,key=p+"tech",locator="Physical images 44–46; enlistment and Enlisted Reserve Corps layouts")]
    for image in sorted({v[3] for k,v in ARMY.items() if k//100==page}):
        docs.append(dict(codes,key=p+f"code-{image}",stable_url=codes["stable_url"]+f"#page={image}",locator=f"Physical Army civilian-codebook image {image}"))
    specs=[("timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
            "July 1941 COI; June 1942 OSS",A)]
    if page==387:
        specs += [
            ("ndb","https://www.deutsche-biographie.de/sfz104804.html","Rehfisch, Hans José","Daniel Fulda","Neue Deutsche Biographie","2003",
             "Vol. 21, pp. 280–281, biography; film counsel, Berlin theatre and London work",B),
            ("theatre","https://www.kulturvolk.de/erwin-piscator","Erwin Piscator: chronology",None,"Kulturvolk / Freie Volksbühne Berlin",None,
             "1922 entry: joint takeover of Berlin's Central-Theater",B),
            ("metromod","https://archive.metromod.net/viewer.p/69/1470/object/5141-11258777","Allies inside Germany",None,"METROMOD Archive",None,
             "July–August 1942 exhibition; accompanying programme and original leaflet",B),
            ("adk","https://heartfield.adk.de/node/1922","In Tyrannos: Four centuries of struggle against tyranny in Germany",None,"Akademie der Künste, Berlin",None,
             "Catalogue and digitized item; Lindsay Drummond, London, 1944; Rehfisch editorial credit",B),
            ("diem","https://edoc.ub.uni-muenchen.de/25439/2/Diem_Veronika.pdf#page=141","Die Freiheitsaktion Bayern","Veronika Diem","Ludwig-Maximilians-Universität München","2011",
             "Physical image 141, printed p. 133 and notes; cites wartime NARA records for the identity, not the BBC chronology",C),
            ("bbc-history","https://downloads.bbc.co.uk/historyofthebbc/1920s.pdf#page=1","The history of the BBC: 1920s","BBC","British Broadcasting Corporation",None,
             "1927 transition from the British Broadcasting Company to the Corporation; organizational naming only",B),
            ("roll-call","https://campub.lib.uchicago.edu/text/?docId=mvol-0002-0008-0007","The 1914 Roll-Call","Class of 1914; William Lane Rehm entry",
             "The University of Chicago Magazine","1916-05","Vol. 8, no. 7, 1914 class roll-call; Rehm's first-person report of wholesale hardware work",C),
            ("chicago","https://upload.wikimedia.org/wikipedia/commons/7/7b/Alumni_directory%2C_the_University_of_Chicago%2C_1919_%28IA_alumnidirectoryu00chic%29.pdf#page=310",
             "Alumni Directory, the University of Chicago, 1919","University of Chicago","University of Chicago; digitized copy","1919",
             "Physical image 310, alphabetic directory: William Lane Rehm, Ph.B. 1914",B),
            ("hibbard-archive","https://archives.newberry.org/agents/corporate_entities/138","Hibbard, Spencer, Bartlett & Co.",None,"Newberry Library Archives",None,
             "Corporate authority; historical name corroboration only, not a personnel record",B),
            ("nps","https://www.nps.gov/parkhistory/online_books/oss/chap1.pdf#page=21","Wild Bill Donovan and the Origins of the OSS",
             "John Whiteclay Chambers II","National Park Service",None,"Chapter 1, physical p. 21; financial background and unnamed investment trust context",A),
            ("kronos","https://scielo.org.za/pdf/kronos/v41n1/12.pdf#page=16","Marriage, Science, and Secret Intelligence in the Life of Rudyerd Boulton (1901–1983): An American in Africa",
             "Nancy J. Jacobs","Kronos","2015","Vol. 41, no. 1, PDF image 16; prior finance and reported retirement; note 33 cites retrospective interview",C),
            ("bbh-archive","https://findingaids.library.nyu.edu/nyhs/ms78_brown_brothers_harriman/all/","Brown Brothers Harriman records, MS 78",
             None,"The New York Historical, finding aid hosted by NYU",None,"Subseries C.iv, offsite Box 63, Folder 5; former employees, cross-reference sheets and announcements, M–Z; locator only",B),
        ]
    docs.extend(source(p+k,*args) for k,*args in specs)
    return docs


def correct_earlier(db,b):
    old=json.loads(PRIOR.read_text(encoding="utf-8"))
    part=P+"387-"
    aff=next(a for a in old["affiliations"] if a["key"]=="rehfisch-bbc-b794")
    org=existing_org(db,aff["organization_key"],"4ebe8ded-2fb7-5ed1-b800-dc93947aaf66")
    b["organizations"].append(dict(org,historical_name="British Broadcasting Corporation",
        normalization_notes="The Corporation succeeded the British Broadcasting Company in 1927; the latter is a separate predecessor, not the historical name for these later affiliations. See the BBC 1920s institutional history."))
    b["affiliations"].append(dict(aff,relationship_type="professional_affiliation",start_date=None,end_date=None,
            date_precision="Worked with the BBC in British exile; exact dates and hiring basis unknown",
            pre_oss_temporal_basis=OPEN,claim_confidence="medium",publication_status="publish_qualified",research_notes=BBC_TIME))
    c=next(c for c in old["claims"] if c.get("affiliation_key")==aff["key"])
    text="Hans José Rehfisch is described as having worked with the BBC while in British exile."
    b["claims"].append(dict(c,claim_text=text,evidence_excerpt=None,evidence_paraphrase=text,
        identity_match_assessment=HANS_MATCH,temporal_assessment=BBC_TIME,match_notes=BBC_TIME,
        claim_confidence="medium",publication_status="publish_qualified",
        sources=[dict(source_key=part+"ndb"),dict(source_key=part+"diem",support_type="context_only"),
                 dict(source_key=part+"bbc-history",support_type="context_only")]))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    verify_inputs(db,archive)
    b={k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    for page in (386,387):
        prefix=P+str(page)+"-"
        orgs=[existing_org(db,prefix+"army",ARMY_ID)]
        if page==386:
            orgs.append(existing_org(db,prefix+"reserve","22e40bd6-d828-55e5-a17b-ea489758709a"))
        else:
            for key,oid in (("chicago","f2c878b0-ee44-573d-ab30-7e4282bc85e5"),("bbh","6d517fb6-819d-5f8f-9833-b4a4ed84cec9")):
                orgs.append(existing_org(db,prefix+key,oid))
            for key,name,kind,sector,city,country,note in (
                ("hibbard","Hibbard, Spencer, Bartlett & Co.","wholesale hardware company","business_and_industry","Chicago","United States",
                 "Historical corporate name in the first-person alumni report and Newberry authority; no successor substituted."),
                ("central","Central-Theater (Berlin)","theatre","arts_and_culture","Berlin","Germany","Berlin venue jointly directed in 1922; distinct from Volksbühne."),
                ("state-theatre","Berliner Staatsschauspiel","state theatre","arts_and_culture","Berlin","Germany","Weimar-era Berliner Staatsschauspiel; not the Volksbühne or a modern company by inference."),
                ("league","Free German League of Culture","émigré cultural association","arts_and_culture","London","United Kingdom","British exile association; not a paid employer in this case."),
                ("drummond","Lindsay Drummond","publisher","journalism_and_media","London","United Kingdom","Named historical publisher on the 1944 title; editorial credit is not a staff job."),
            ):
                orgs.append(dict(key=prefix+key,canonical_name=name,
                    historical_name="Central-Theater" if key=="central" else name,
                    organization_type=kind,sector=sector,city=city,country=country,normalization_notes=note))
        cases={k%100:(name,BOX,OLD.get(k,ARCHIVE),5 if page==386 else 4 if k==REHM else 3,identity,status,None,note,
                      "Box 637: "+follow,refs,roles(k))
               for k,(name,_,identity,status,refs,note,follow) in CASES.items() if k//100==page}
        part=assemble(db,started,completed,documents(prefix,page),orgs,cases,prefix=prefix,reviewer=REVIEWER,page=page)
        for a in part["research_attempts"]:
            k=100*page+int(a["key"].rsplit("-",1)[1])
            name,_,_,_,refs,note,_=CASES[k]
            detail="; ".join(refs) if refs else "printed index and prior candidate assessment"
            a.update(query_text=f'Box 637 documentary review: "{name}"; {detail}',query_variant_type="box637_documentary_review",
                     rejection_reasons=note,candidate_sources_rejected=int(k==RAYMOND))
        for u in part["person_updates"]:
            u["archival_review_priority"],u["manual_review_required"]=db.execute(
                "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        for k in b:
            b[k].extend(part[k])
    correct_earlier(db,b)
    for d in b["sources"]:
        d["access_date"]=DATE
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,**b)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",required=True,type=Path)
    parser.add_argument("--army-zip",required=True,type=Path)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
