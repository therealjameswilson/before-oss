"""Source-guarded Box 641 review: earlier law, sport, school and military records."""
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

P, DATE, BOX = "b1377-box641-", "2026-12-05", 641
OUT = ROOT / f"research/evidence-box641-closeout_batch-1377_{DATE}.json"
REVIEWER = "Before OSS: Box 641 documentary review"
H, U, PROB, AMB, CF = "high_confidence", "unresolved", "probable", "ambiguous", "conflicting"
EMP, EARLIER, CONFLICT = "verified_employer_found", "documented_prewar_employer_found", "conflicting_sources"
EARLY, OPEN = "documented_prewar", "temporal_relation_uncertain"
REGULAR, RESERVE = "enlistment", "enlisted_reserve_corps"
RHETTS, RHULE, JACK, WIL, RIBARICH = 38946,39006,39010,39011,39013
N = {38936:"permane",38937:"photogra",38941:"photogra",38943:"middle in",39009:"extract fr"}
RHETTS_ID = "The U.S. official registers give the distinctive full name and associate solicitor title. The Truman Library chronology and Dartmouth's biographical record link the same lawyer to the wartime agencies, the Naval Reserve and OSS."
RIB_ID = "ABMC and the Watkinson Library independently identify the enlisted wartime Antonio or Anthony Ribarich. ABMC records former waiting work, while a declassified retrospective report mentions tailoring in 1941. Neither record independently assigns that career to one of the adjacent filings."

ROWS = {
    38931:("Henry D Reynolds","Lt Col",U,ARCHIVE,(),"Neither the name and rank nor an uncorroborated officer biography establishes the earlier branch or job.","Find a second identifier and signed career statement."),
    38932:("Hugh Reynolds","Capt",PROB,ARCHIVE,("army","hugh"),"The obituary's 1937 Army and wartime OSS biography remains qualified. The shortened field yielded no padded card; the postwar radio job cannot be backdated.","Find the original 1937 enlistment and dates from the personnel jacket."),
    38933:("Lucy A Reynolds","Caf-11",U,ARCHIVE,(),"The civilian grade does not establish a named preceding agency or an independently anchored identity.","Obtain exact signed preliminary appointment and prior work."),
    38934:("Mary D Reynolds","Caf-4",U,ARCHIVE,(),"The common name and grade cannot distinguish earlier employers from namesakes.","Find a dated appointment and independent locality or full name."),
    38935:("Myron P Reynolds","Cpl",U,ARCHIVE,("army",),"No exact Army card linked. The index does not establish a named workplace.","Check the original protected field, branch and work history."),
    38936:("Raymond E Reynolds","PhM 2/c",U,ARCHIVE,("army",),"The padded Army diagnostic found no card. The naval rating and clipped permane note do not establish prior civilian employment.","Review the complete note and Navy accession record."),
    38937:("Robert L Reynolds","P-6",U,ARCHIVE,(),"The grade and photogra note do not establish an employer, photographic training or identity among namesakes.","Locate the signed name, complete note and prior work."),
    38938:("Ted R Reynolds","Caf-2",U,ARCHIVE,(),"The name and grade do not establish a worksite or justify expanding Ted to a different legal given name.","Find the original appointment and prior work form."),
    38939:("Willard G Reynolds","Lt USNR",U,ARCHIVE,(),"The printed Reserve grade does not establish a dated posting or a civilian workplace.","Request Naval Reserve commissioning and civilian employment records."),
    38940:("William Reynolds","",U,ARCHIVE,(),"The unranked, common-name filing supplies no safe namesake bridge.","Find two corroborating identifiers and an earlier career statement."),
    38941:("Robert R Rhea","W/O",U,ARCHIVE,("army",),"The shortened Army diagnostic returned no card. Neither the warrant grade nor the clipped photo note separately identifies a job.","Verify the branch, original notes and earlier work."),
    38942:("Eward R Rhead","Maj",H,ARCHIVE,("rhead","gazette"),"The OSS wartime board record uses Edward for the distinctive name and identifies a British Army attachment. The printed Eward is preserved. The August 1942 Gazette result is Thomas Rhead, not evidence of Edward's earlier commission.","Find Edward's British service record and first appointment; distinguish documented liaison from a previous civilian job."),
    38943:("George L Rheims","2nd Lt",PROB,ARCHIVE,("rheims",),"The existing Ritchie and Army candidate remains qualified. A same-name older importer is not assigned to this filing. The clipped middle in note is unexpanded.","Find a protected-field bridge and actual employment or military transfer paperwork."),
    38944:("Marcella Rhein","Caf-3",U,ARCHIVE,(),"The grade does not resolve an exact civilian appointment or employer.","Request full identity and the earlier work section."),
    38945:("George D Rheinbold","Pfc",U,ARCHIVE,("army",),"No exact-field Army hit supports an occupational claim or a similar spelling.","Compare the signed protected field and initial orders."),
    RHETTS:("Charles E Rhetts","P-8 Lt J","confirmed",EARLIER,("truman","register39","register40","batashoe","dartbio","wpb","wpb-history"),RHETTS_ID+" The early NRA expansion and first OSS date need original records; later War Division work is not automatically earlier than OSS.","Confirm the 1934–35 counsel appointment, the employer during private practice, and the dated Justice to Navy to OSS sequence."),
    39001:("Larry A Rhine","",U,ARCHIVE,(),"No independently linked earlier occupation; similar spellings are not merged.","Find full signed name, employer or dated unit."),
    39002:("William L Rhoads","",U,ARCHIVE,(),"Neither a variant spelling nor a same-name career verifies the filing.","Retrieve independent identity and pre-OSS work."),
    39003:("Harold E Rhodes","Cpl",H,TEMPORAL,(),"The exact Army intake records a radio-operator category, not a named station or workplace.","Identify the employer and original Army/OSS dates."),
    39004:("Langdon Rhodes","Pvt",H,TEMPORAL,(),"An exact Army card documents a combined furnace, smelting and pouring category, not a foundry or a specific trade.","Seek named workplace and initial military assignment."),
    39005:("Ralph Rhodes","Pfc",U,ARCHIVE,(),"The common name and grade do not identify a particular enlisted man or named previous employer.","Find an independent service marker and earlier employer."),
    RHULE:("Meredith J Rhule","Lt",H,EMP,("sangamon","rosset","iowan"),"The distinctive full name, military grade and wartime organization are independently described. Rosset corroborates professional wrestling; the county society reports a later traveling basketball affiliation without documenting its contract.","Find contemporary sports pages or a team payroll; retain sheriff and Navy in their separate later slots."),
    39007:("Hazel M Rhymes","Caf-3",U,ARCHIVE,(),"No identified earlier office or independent identity match for this civilian grade.","Find a signed civilian appointment and employer."),
    39008:("Ledlie M Rial","Caf-5",U,ARCHIVE,(),"The distinctive literal name and grade do not establish pre-OSS work or a relationship to the adjacent filing.","Locate a signed statement and dated earlier employer."),
    39009:("Mary L Rial","Caf-5",U,ARCHIVE,(),"The clipped extract and matching adjacent surname do not establish occupation or shared identity.","Read the complete extract and named work history."),
    JACK:("Jack Riback","Pvt",H,TEMPORAL,("oregon42","oregon46","oregon-code"),"The rare exact name, June 1943 Army record and Oregon code support the 1942–43 Oregon student match. The postwar directory is corroboration only; postwar furniture work is not backdated. The civilian Army code is not turned into a job without a verified label.","Verify student term dates, employer if any and first OSS reporting orders."),
    WIL:("Willie Riback","Pfc",H,TEMPORAL,(),"The August 1942 card records Reserve enrollment, not activation. The actors category does not name a theater, and Jack Riback's school is not inherited.","Find a contemporary named theater or performance and exact later activation."),
    39012:("Anthony M Ribarich","",AMB,ARCHIVE,("abmc","watkinson","cia-ribarich"),RIB_ID+" The middle initial is not independently confirmed.","Find the original full name, grade history and signature; keep the filings distinct."),
    RIBARICH:("Anthony Ribarich","1st Sgt",PROB,"occupation_only_found",("army","abmc","watkinson","cia-ribarich"),RIB_ID+" There is no exact Army bulk hit. Earlier waiter and tailor occupations remain candidate-level pending the identity bridge; no named employer is found.","Compare both jackets, identify the employer and distinguish employment dates from later reports."),
    39014:("Leon Ricard","Pvt",CF,CONFLICT,("army",),"The exact protected field is attached to a materially different Army name. No date or occupation crosses that contradiction.","Check the protected field and original signed identity before assigning any career."),
    39015:("John A Ricca","Lt Col",PROB,ARCHIVE,("ricca",),"The published March 1944 wartime name lacks the indexed middle initial and does not document any earlier role.","Seek a signed commission and independent original identifier."),
}
ARMY = {
    39003:("240743","061","Radio operators",171,REGULAR),
    39004:("120243","691","Furnacemen, smelters, and pourers",174,REGULAR),
    JACK:("070643","547",None,None,REGULAR),
    WIL:("100842","002","Actors and actresses",170,RESERVE),
}
NO_HIT={38932,38935,38936,38941,38945,RIBARICH}
SHORT={38932,38936,38941}
OLD={RHULE:EMP,RIBARICH:"occupation_only_found",39014:CONFLICT}


def verify(db,file):
    rows=db.execute("""SELECT source_page*100+source_row_number,display_name,coalesce(rank_raw,''),
                      coalesce(notes_raw,''),archive_location FROM source_records WHERE box_number=? ORDER BY 1""",(BOX,)).fetchall()
    assert rows==[(k,v[0],v[1],N.get(k,""),"230/86/39/03") for k,v in ROWS.items()]
    cards={100*r["page"]+r["row"]:r for r in compare(db,file,389,390,True,True)["rows"]
           if 100*r["page"]+r["row"] in ROWS}
    expected={k:("name_agrees",d,c,lay) for k,(d,c,_,_,lay) in ARMY.items()}
    expected[39014]=("name_conflict","040942","768",REGULAR)
    assert set(cards)==set(expected)|NO_HIT
    for k,c in cards.items():
        matches=[(r["name_alignment"],r["army_entry_date_code"],r["civilian_occupation_code"],r["private_card_context"]["layout"])
                 for r in c["matches"]]
        assert (c["comparison_basis"],c["shared_identifier"],matches)==(
            "seven_digit_zero_padded_lead" if k in SHORT else "exact_eight_digit",False,[expected[k]] if k in expected else []), k
    assert cards[JACK]["matches"][0]["private_card_context"]["nativity_code"]=="95"


def roles(k):
    if k==RHETTS:
        return [
            result("labor","Department of Labor","Associate Solicitor of Labor","employment","high",A,
                   "Named in the 1939 and 1940 federal registers; chronology reports 1939–1941",EARLY,
                   "The U.S. Official Register names Charles Edward Rhetts as associate solicitor of labor. The 1940 Bata Shoe opinion names him in that role.",
                   "The two federal snapshots independently prove the post; 1941 is the year reported in the finding aid, not a dated separation order.",
                   ("register39","register40","batashoe","truman"),start="1939",end="1941",field="named"),
            result("pwa","Federal Emergency Administration, Public Works","Counsel, Power Division","employment","high",B,
                   "1938–1939 in the Truman Library chronology",EARLY,
                   "The Truman Library identifies Rhetts as counsel for the Power Division of the federal public works agency.",
                   "This earlier agency appointment is not a private power company's employment.",
                   ("truman",),start="1938",end="1939",field="named"),
            result("resettlement","Resettlement Administration","Staff member (exact title unverified)","employment","medium",B,
                   "1935–1937 in the Truman Library chronology",EARLY,
                   "The Truman Library lists Rhetts at the Resettlement Administration in 1935–1937.",
                   "The source does not give a position, salary or verified transition to a successor agency.",
                   ("truman",),start="1935",end="1937",field="named"),
            result(None,None,"Attorney in private practice (firm unverified)","unknown","medium",B,
                   "1937–1938 according to the Truman Library chronology",EARLY,
                   "The Truman Library identifies a period of private practice before Rhetts's later public works and Labor Department appointments.",
                   "This source neither names an employing firm nor proves that he was self-employed.",
                   ("truman",),start="1937",end="1938"),
            result("dartmouth","Dartmouth College","Undergraduate student","student","high",B,
                   "A.B. 1931",EARLY,"The Truman Library biography and Dartmouth alumni record identify him in the 1931 class.",
                   "This is education, not employment.",("truman","dartbio"),end="1931",location=("Hanover","New Hampshire","United States")),
            result("harvard","Harvard Law School","Law student","student","high",B,
                   "Law degree awarded in 1934",EARLY,"The Truman Library and Dartmouth identify his Harvard law degree in 1934.",
                   "This is education, not employment.",("truman","dartbio"),end="1934",location=("Cambridge","Massachusetts","United States")),
            result("reserve","U.S. Naval Reserve","Lieutenant, junior grade","military_assignment","medium",B,
                   "1944; first OSS and Navy duty effective dates unknown",OPEN,
                   "The Truman Library lists Rhetts as a lieutenant junior grade in the Naval Reserve in 1944, consistent with the contemporary indexed grade.",
                   "The available records establish wartime Navy service but not whether his Naval Reserve entry preceded, coincided with, or followed initial OSS duty.",
                   ("truman","dartbio"),start="1944"),
        ]
    if k==RHULE:
        return [
            result(None,None,"Professional wrestler","employment","high",C,"Earlier career; reported retirement in 1934",EARLY,
                   "The Sangamon County Historical Society documents professional wrestling before 1934, corroborated by Barney Rosset.",
                   "The named promoter's sponsorship does not identify a contractual employer or show self-employment.",
                   ("sangamon","rosset"),field="unnamed",end="1934"),
            result("shamrocks","New York Shamrocks","Business manager and player","professional_affiliation","medium",C,
                   "After wrestling, before wartime service; precise dates unknown",EARLY,
                   "The county historical society reports Rhule as both business manager and player with the traveling New York Shamrocks.",
                   "No payroll, contract or independent contemporary team roster has been checked. This is a qualified team affiliation.",
                   ("sangamon",)),
        ]
    if k not in ARMY:
        return []
    code_day,code,label,pg,layout=ARMY[k]
    day=historical_entry_date(code_day)
    reserve=layout==RESERVE
    roles_=[result("army","U.S. Army","Enlisted Reserve Corps enrollment (activation unknown)" if reserve else "Army intake (unit unknown)",
                   "military_assignment","high" if reserve else "medium",A,"Exact recorded date",OPEN,
                   f"The exact-name Army record dates {'Reserve enrollment' if reserve else 'intake'} to {day}.",
                   "This is not the initial OSS posting or, for Reserve cards, an activation date.",("army","tech"),start=day)]
    if k==JACK:
        roles_.append(result("oregon","University of Oregon","Student listed in business administration","student","medium",B,
                   "On the university's 1942–43 roster, before or close to June 1943 Army entry",OPEN,
                   "The University of Oregon lists Jack Riback of Portland among its 1942–43 students.",
                   "The uncommon exact name and Army Oregon code support the match but do not date the last class or establish a university job.",
                   ("oregon42",),("oregon46","army","oregon-code"),location=("Eugene","Oregon","United States")))
    if label:
        roles_.append(result(None,None,label+" (Army civilian category)","unknown","medium",A,
                             "Historical broad category recorded at Army intake or enrollment",OPEN,
                             f"The Army card records civilian code {code}: {label}.",
                             "The category does not name a workplace, title, date of work or wage source.",("army",f"code-{pg}")))
    return roles_


def sources(prefix,page):
    idx,army,tech,codebook=official()
    end="31–46" if page==389 else "1–15"
    docs=[dict(index_doc(idx,prefix,page,31 if page==389 else 1,BOX),locator=f"Printed p. {page}, rows {end}; Box 641"),
          dict(army,key=prefix+"army",locator=f"Printed p. {page}; Box 641 protected-field comparison, full identifiers withheld")]
    if page==389:
        specs=(
            ("truman","https://www.trumanlibrary.gov/library/personal-papers/john-stewart-service-and-charles-edward-rhetts-papers",
             "John Stewart Service and Charles Edward Rhetts Papers",None,"Harry S. Truman Presidential Library",None,
             "Biographical Sketch, Rhetts: schooling, 1935–1944 civilian and Reserve chronology; 1934–1935 expansion unverified",B),
            ("register39","https://www.govinfo.gov/content/pkg/GOVPUB-CS1-5ce4038d6a902a39b93e1d26dd99f860/pdf/GOVPUB-CS1-5ce4038d6a902a39b93e1d26dd99f860.pdf#page=159",
             "Official Register of the United States, 1939",None,"U.S. Civil Service Commission; GovInfo","1939",
             "Printed p. 143, Office of the Solicitor, Department of Labor",A),
            ("register40","https://upload.wikimedia.org/wikipedia/commons/0/05/Official_register_of_the_United_States_..._%281940%29_%28IA_officialregiste1940unit_0%29.pdf#page=173",
             "Official Register of the United States, 1940",None,"U.S. Civil Service Commission; digitized public-domain copy","1940",
             "Physical image 173, Office of the Solicitor, Department of Labor",A),
            ("batashoe","https://www.casemine.com/judgement/us/5914a354add7b049346a70c9","Bata Shoe Co. v. Perkins, 33 F. Supp. 508",
             "U.S. District Court for the District of Columbia","Federal Supplement; digital opinion copy","1940-06-11",
             "Attorney appearances; Rhetts as Associate Solicitor, Department of Labor",A),
            ("dartbio","https://archive.dartmouthalumnimagazine.com/article/1972/2/1/deaths","Deaths: Charles Edward Rhetts",None,
             "Dartmouth Alumni Magazine","1972-02","Class of 1931 section; Harvard degree, Naval rank, known wartime civilian and OSS service",B),
            ("wpb","https://archive.dartmouthalumnimagazine.com/article/1942/8/1/washington-war-work","Washington War Work",None,
             "Dartmouth Alumni Magazine","1942-08","Charles Edward Rhetts in the Requirements Committee; source used in Batch 799",C),
            ("wpb-history","https://www.archives.gov/research/guide-fed-records/groups/179.html","Records of the War Production Board",None,
             "National Archives",None,"RG 179.1; January 1942 creation and predecessor agencies; not Rhetts's appointment order",A),
            ("hugh","https://obituaries.normantranscript.com/obituary/lt-hugh-reynolds-744938522","Lt. Colonel Hugh Reynolds obituary",None,
             "The Norman Transcript","2007-10-10","Candidate's Army and OSS chronology; radio job after military retirement",C),
            ("rhead","https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=184","OSS Awards and Decorations Board",None,
             "National Archives",None,"Item 104-10165-10120, image 184; Edward R. Rhead, British Army",A),
            ("gazette","https://www.thegazette.co.uk/London/issue/35677/supplement/3704/data.pdf#page=1","London Gazette supplement 35677",None,
             "The London Gazette","1942-08-25","Printed p. 3704; explicitly Thomas Rhead; excluded as a different person",A),
            ("rheims","https://www.theritchieboys.com/complete-roster/p-r-surnames","The Ritchie Boys: roster P–R",None,
             "The Ritchie Boys roster project",None,"George L. Rheims; identity context, not an earlier civilian employer",C),
        )
    else:
        docs.append(dict(tech,key=prefix+"tech",locator="Physical images 44–46; regular and Reserve entry and nativity layouts"))
        docs.extend(dict(codebook,key=prefix+f"code-{p}",stable_url=codebook["stable_url"]+f"#page={p}",
                         locator=f"Physical Army civilian-codebook image {p}") for p in (170,171,174))
        docs.append(dict(codebook,key=prefix+"oregon-code",stable_url=codebook["stable_url"]+"#page=48",
                         locator="Physical image 48, Oregon state code; corroboration only"))
        specs=(
            ("sangamon","https://sangamoncountyhistory.org/meredith-rhule/","Meredith Rhule",None,"Sangamon County Historical Society","2014-06-08",
             "Sports careers, deputy appointment and Navy; no named wrestling payroll",C),
            ("rosset","https://www.miwsr.com/2010/downloads/20100808.pdf#page=4","Interview with Barney Rosset","Interviewer Bob Bergin",
             "Michigan War Studies Review","2010","Physical image 4; Rhule's name, WWII connection and earlier professional wrestling",C),
            ("iowan","https://dailyiowan.lib.uiowa.edu/DI/1945/di1945-12-07.pdf#page=2","The Daily Iowan, December 7, 1945",None,
             "The Daily Iowan; University of Iowa Libraries","1945-12-07","Printed p. 2; Meredith J. Rhule identity and wartime rank context",C),
            ("oregon42","https://scholarsbank.uoregon.edu/server/api/core/bitstreams/375d3ec8-e7e3-475a-9ee1-955354f13e1a/content#page=19",
             "University of Oregon students enrolled, 1942–43",None,"University of Oregon / Oregon State System of Higher Education",None,
             "Printed p. 19, exact student name and hometown",A),
            ("oregon46","https://scholarsbank.uoregon.edu/server/api/core/bitstreams/4f5bf897-4050-4a95-8c51-d57bc1584adc/content#page=32",
             "University of Oregon students enrolled, 1946–47",None,"University of Oregon / Oregon State System of Higher Education",None,
             "Printed p. 32, same student name after the war; corroboration only",A),
            ("abmc","https://www.abmc.gov/news-events/news/5-things-you-may-not-know-about-sicily-rome-american-cemetery/",
             "Sicily-Rome American Cemetery: historical background",None,"American Battle Monuments Commission","2025-01-17",
             "Pantaleoni section, Anthony Ribarich and former waiter; candidate context, not linked employment",A),
            ("watkinson","https://trinitywatkinson.libraryhost.com/repositories/3/archival_objects/2461","Girosi, Durante and Ribarich Report (finding aid)",
             None,"Watkinson Library, Trinity College","1943","Max Corvo papers WLM-2009-001, Box 1, Folder 22; report not read; finding aid identifies Antonio Ribarich",B),
            ("cia-ribarich","https://www.cia.gov/readingroom/docs/CIA-RDP78-00915R000200010003-5.pdf#page=116",
             "CIA-RDP78-00915R000200010003-5: archival name entry",None,"CIA FOIA Reading Room",None,
             "Physical image 116, reports an occupation in 1941; identity explicitly qualified, unrelated material excluded",C),
            ("ricca","https://www.tabedizioni.it/web/content/353584","L'Italia e l'impero su invito a ottant'anni dal governo di Salerno",None,
             "Tab Edizioni",None,"March 1944 John Ricca reference, same as Batch 800; not a documented first attachment or prior job",C),
        )
    docs.extend(source(prefix+k,*spec) for k,*spec in specs)
    return docs


def organizations(db,prefix,page):
    existing=([("labor","feacdeca-7391-5e30-a968-6c29d8b43039"),
               ("pwa","20a22de0-f313-50e1-9aea-6ac774c1791c"),
               ("resettlement","1e11b89c-e82c-5944-b850-4d82b04eb992"),
               ("dartmouth","876621b2-b018-55a7-800e-242fe98b2deb"),
               ("harvard","3d1888ab-d78e-5a6c-a6f9-b517448ae986"),
               ("reserve","1b90fcf6-604d-588b-8a30-7bb08c930c6f")] if page==389 else
              [("army",ARMY_ID),("oregon","e21c0239-53db-582a-b036-1ec043c0e8b2")])
    orgs=[existing_org(db,prefix+k,oid) for k,oid in existing]
    if page==390:
        orgs.append(dict(key=prefix+"shamrocks",canonical_name="New York Shamrocks (traveling basketball team)",
                         historical_name="New York Shamrocks",organization_type="basketball team",sector="arts_and_culture",
                         country="United States",normalization_notes="Retains the historical society's team name. No legal entity or payroll is established."))
    return orgs


def build(db,file,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes start.")
    verify(db,file)
    out={k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    for page in (389,390):
        prefix=P+f"{page}-"
        cases={}
        for k,(name,_,ident,status,refs,evidence,next_action) in ROWS.items():
            if k//100!=page:
                continue
            prev=6 if page==389 else 17 if k==39014 else 3
            cases[k%100]=(name,BOX,OLD.get(k,ARCHIVE),prev,ident,status,None,evidence,"Box 641: "+next_action,refs,roles(k))
        part=assemble(db,started,completed,sources(prefix,page),organizations(db,prefix,page),cases,
                      prefix=prefix,reviewer=REVIEWER,page=page)
        for a in part["research_attempts"]:
            k=100*page+int(a["key"].rsplit("-",1)[1])
            name,_,_,_,refs,notes,_=ROWS[k]
            checked=tuple(dict.fromkeys((*refs,*(("army",) if k in ARMY else ()))))
            a.update(query_text=f'Box 641 documentary review: "{name}"; '+("; ".join(checked) if checked else
                       "printed index and prior candidate assessment"),query_variant_type="box641_documentary_review",
                     rejection_reasons=notes,candidate_sources_rejected=int(k in (38942,38943,39012,RIBARICH,39014)))
        for u in part["person_updates"]:
            u["archival_review_priority"],u["manual_review_required"]=db.execute(
                "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        for k in out:
            out[k].extend(part[k])
    for d in out["sources"]:
        d["access_date"]=DATE
    return dict(out,reviewer=REVIEWER,bundle_version=P+"v1")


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
