"""Review Box 603 at the archival location change, with dated earlier evidence."""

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
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE,BOX,LOC="2026-12-03",603,"230/86/38/05"
OUT=ROOT/f"research/evidence-box603-closeout_batch-1339_{DATE}.json"
PRIOR=ROOT/"research/evidence-page368-phillips-piantadosi-review_batch-755_2026-10-12.json"
U,H,PR,AM,YES="unresolved","high_confidence","probable","ambiguous","confirmed"
ID,EMP="needs_identity_review","documented_prewar_employer_found"
HARRY,JOHN,PAUL,RO,WALLACE=36744,36745,36804,36807,36812
WAYMAN,WILLIAM,PHOTIS,PHYSIOC,ARTHUR,SANTO=36813,36815,36820,36821,36822,36826
ROBERT_ORDER="https://www.cia.gov/readingroom/docs/BISHOP%2C%20ROBERT_0060.pdf#page=1"
AMBULANCE="https://aagb.org.uk/the-organisation/"

CASES={
    HARRY:("Harry P Phillips","Sgt",AM,"French is the literal note; it does not identify nationality, branch or contact work. The exact Army comparison is empty.",
           "Resolve the French note and obtain signed service papers before selecting an earlier job.",()),
    JOHN:("John M Phillips","Sgt",H,"The exact nonshared Army card dates November 1942 entry and a residual professional occupation group. The extract note does not give its parent file.",
          "Locate the originating extract, specific profession or employer and earliest unit.",()),
    36746:("John S Phillips",None,U,"The padded Army comparison is empty. Identically or similarly named publishers and veterans are not tied to this filing.",
           "Find signed full identity and previous work before adopting any publisher biography.",()),
    36801:("Kenneth H Phillips",None,H,"The exact nonshared record dates November 1942 reserve entry and a payroll and timekeeping group, not a named employer or active-duty date.",
           "Find the civilian workplace and dates of activation and first OSS duty.",()),
    36802:("Margaret K Phillips",None,AM,"A common name with middle initial and no grade or independent wartime identifier cannot be separated from civilian namesakes.",
           "Find a signed original appointment and pre-appointment employer.",()),
    36803:("Marion E Phillips",None,AM,"The earlier federal newsletter lead has a compatible name but lacks a separate corroborating wartime identifier.",
           "Compare the signed OSS file with the earlier federal personnel record before attributing a government job.",()),
    PAUL:("Paul A Phillips",None,H,"The exact nonshared Army card dates June 1941 entry before COI was established. It gives a social and welfare workers group without an employer.",
          "Identify the employing organization and obtain service and OSS orders.",()),
    36805:("Perecles P Phillips","Cpl",H,"The exact name, nonshared Army field and Greek Operational Group memorial support the March 1943 entry and later wartime identity. A specific civilian job was not verified in the codebook.",
           "Check his signed civilian history and first orders; do not translate an unconfirmed occupation code.",("greek-memorial",)),
    36806:("Richard B Phillips","S/Sgt",AM,"A spreadsheet-like printed reference is not expanded into a number. Neither the staff-sergeant grade nor the common name selects a single wartime match.",
           "Recover the raw reference from the underlying file and then trace earlier service and work.",()),
    RO:("Robert S Phillips","Capt",YES,"The July 1, 1944 Army order agrees on exact name, captain grade and protected officer reference. It concerns dated OSS duty, not a documented earlier unit or civilian employer.",
        "Find the prior commissioning, posting and civilian employment records; do not turn the July OSS order into pre-OSS evidence.",("robert-order",)),
    36808:("Ruth M Phillips",None,AM,"The common name and middle initial do not independently establish any earlier civilian employer or known wartime identity.",
           "Find the signed wartime appointment and previous job.",()),
    36809:("Sally Phillips",None,AM,"No middle name, service field or grade distinguishes the indexed Sally Phillips from namesakes.",
           "Retrieve a signed fuller name and actual work history.",()),
    36810:("Sam B Phillips","1st Lt",AM,"The padded Army comparison is empty; the given name, middle initial and first lieutenant grade are not enough to establish an earlier career.",
           "Check the signed name, branch and posting orders.",()),
    36811:("Ulva J Phillips","Sgt",U,"The distinctive given name and grade did not yield an independently matched service or employer record. The protected reference is not repurposed as a civilian identifier.",
           "Verify the signed personnel record, original military posting and earlier employer.",()),
    WALLACE:("Wallace B Phillips",None,H,"The uncommon exact name and middle initial agree with the American Ambulance history naming Wallace Batna Phillips, Pyrene chairman and later OSS official. Archival scholarship independently identifies Wallace Phillips as the naval officer directing COI's Special Information Service. The printed Polish Ar is still unexpanded.",
             "Resolve the original Polish Ar note and obtain his exact COI-to-OSS appointment and documented end date at Pyrene.",("wallace-ambulance","wallace-khalil")),
    WAYMAN:("Wayman F Phillips","T/5",U,"The exact Army comparison is empty. Also 348 is preserved as a literal filing note and does not itself identify the destination.",
            "Trace the original cross-reference and recover a dated signed occupational statement.",()),
    36814:("William Phillips","CAF-5",AM,"The civilian grade is printed but a middle initial and corroborating appointment are absent. A trade or employer is not inferred from grade.",
           "Identify the signed full name and earlier employment.",()),
    WILLIAM:("William R Phillips",None,H,"The exact nonshared Army card dates December 1942 entry. The grade-less same name on the previous page lacks a shared reference. Its career and an uncertain civilian code are not inferred.",
             "Find the named employer, original posting and a direct relationship, if any, to the other filing.",("william-other",)),
    36816:("Robert L Philpot","Cpl",H,"The exact Army card dates September 1943 entry and a broad furnace, smelting and pouring category, not a plant or specific trade.",
           "Find the industry employer and verify his earliest military posting.",()),
    36817:("Charles H Phipps","Cpl",H,"The exact Army record dates September 1942 entry and the metal finishing occupational group, not a named factory.",
           "Find the worksite or employer and first military assignment.",()),
    36818:("Edward A Phipps",None,H,"The exact Army record dates May 1943 entry and the purchasing agents and buyers category; it does not name the purchasing organization.",
           "Locate the exact employer and initial unit orders.",()),
    36819:("Amnuay Phoonphiphut",None,U,"The printed romanization is clear, but English and Thai discovery work yielded no sound signed name or direct institutional bridge. An OSS index line alone does not prove Free Thai membership.",
           "Find the original-language name, wartime appointment and Thai archival corroboration before assigning nationality or work.",()),
    PHOTIS:("Peter C Photis",None,H,"The exact nonshared Army card dates February 1943 entry and food-service waiting work. An independent wartime OSS roster and memorial name him; later businesses do not identify the earlier employer.",
            "Find the specific employer and compare original pre-OSS military posting orders.",("greek-memorial","photis-roster","photis-obit")),
    PHYSIOC:("John U Physioc","Capt",PR,"The Stamford wartime roll names John U. Physioc in the Army. The 1936 UNC yearbook lists the uncommon full name John Underwood Physioc. Neither source provides the captain's officer reference or directly connects the college record to this OSS filing.",
             "Find official commissioning and original appointment records, then corroborate the student lead with the registrar.",("physioc-roll","physioc-yearbook")),
    ARTHUR:("Arthur R Piantadosi","Pvt",H,"The exact Army card dates June 1945 entry and a technicians group. Later film credits show the unusual full name but do not establish a particular studio or job before OSS.",
            "Locate original wartime orders and a dated studio payroll or production role from before enlistment.",("arthur-afi","arthur-trade")),
    36823:("Louis Piantadosi","Pvt",U,"The exact Army comparison is empty. Later namesakes and the adjacent Arthur row do not identify a prior workplace or family connection.",
           "Find the signed military identity and actual pre-service work.",()),
    36824:("Austin T Piazza","Sgt",H,"The exact nonshared Army card dates January 1944 entry and a machinists’ apprentices category, without a shop or employer.",
           "Find the apprenticeship contract, employer and first duty.",()),
    36825:("Jean Piazza",None,AM,"The ungraded filing lacks a separate corroborating marker for a same-name resistance or military biography.",
           "Obtain the signed name and nationality or branch only if documented; then verify the preceding work.",()),
    SANTO:("Santo Piazza","Y2c",PR,"A same-name obituary identifies Navy and OSS wartime service, compatible with the naval grade. The original jacket is still needed to resolve identity and the French note. The shipyard job in the obituary is explicitly after discharge.",
           "Compare original Navy muster or personnel orders and the OSS jacket; do not use the postwar shipyard job as a predecessor.",("santo-obit",)),
}
M,E,R="name_agrees","enlistment","enlisted_reserve_corps"
MATCHES={
    JOHN:(M,"121142","039",E),36801:(M,"181142","126",R),PAUL:(M,"180641","027",E),
    36805:(M,"290343","590",E),WILLIAM:(M,"191242","147",E),36816:(M,"020943","891",E),
    36817:(M,"230942","677",E),36818:(M,"190543","091",E),PHOTIS:(M,"110243","227",E),
    ARTHUR:(M,"270645","066",E),36824:(M,"200144","794",E),
}
PADDED={36746,36810,PHYSIOC,SANTO}
EMPTY=PADDED|{HARRY,WAYMAN,36823}
OCCS={
    JOHN:("Professional occupations, not elsewhere classified",171),36801:("Paymasters, payroll clerks and timekeepers",171),
    PAUL:("Social and welfare workers",171),36816:("Furnace workers, smelters and pourers",174),
    36817:("Metal filers, grinders, buffers and polishers",174),36818:("Purchasing agents and buyers, not elsewhere classified",171),
    PHOTIS:("Waiters and waitresses outside private households",172),ARTHUR:("Technicians, except laboratory",171),
    36824:("Machinists’ apprentices",175),
}
NOTES={HARRY:"French",JOHN:"Extract fr",WALLACE:"Polish Ar",WAYMAN:"Also 348",SANTO:"French"}
OLD=dict.fromkeys({HARRY,36802,36803,36806,36808,36809,36810,WALLACE,36814,36825,SANTO},ID)
NEW={**OLD,**dict.fromkeys(MATCHES.keys()-{PAUL},TEMPORAL),WALLACE:EMP,PHYSIOC:ID}


def validate(db,archive):
    rows={100*p+r:(grade,where,note) for p,r,grade,where,note in db.execute(
        "SELECT source_page,source_row_number,rank_raw,archive_location,notes_raw FROM source_records WHERE box_number=?",(BOX,))}
    if rows!={k:(d[1],LOC,NOTES.get(k)) for k,d in CASES.items()}:
        raise ValueError("Recheck Box 603 printed row boundaries, grade and routing.")
    if db.execute("""SELECT a.person_id<>b.person_id FROM person_source_links a JOIN source_records sa USING(source_record_id)
         CROSS JOIN person_source_links b JOIN source_records sb ON b.source_record_id=sb.source_record_id
         WHERE sa.source_page=367 AND sa.source_row_number=30 AND sb.source_page=368 AND sb.source_row_number=15""").fetchone()!=(1,):
        raise ValueError("Recheck the two William R. Phillips filings.")
    items={100*r["page"]+r["row"]:r for r in compare(db,archive,367,368,True,True)["rows"]
           if 100*r["page"]+r["row"] in CASES}
    if items.keys()!=MATCHES.keys()|EMPTY:
        raise ValueError("Recheck Army comparison scope for Box 603.")
    for k,row in items.items():
        cards=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
               for m in row["matches"]]
        if cards!=([MATCHES[k]] if k in MATCHES else []) or row["shared_identifier"] or (
            row["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit")
        ):
            raise ValueError(f"Recheck Army comparison at {k}.")


def findings(k):
    if k==WALLACE:
        return [
            result("pyrene","The Pyrene Company Limited","Founder and chairman","self_employment","high",C,
                   "Founded in 1914; listed as chairman in 1940; exact term and end date not given","documented_prewar",
                   "The American Ambulance history identifies Wallace Batna Phillips as founder of the British Pyrene Company and lists him as its chairman in 1940.",
                   "The British business is distinct from the earlier U.S. Pyrene firm. The record does not establish the final day of his active business role.",
                   ("wallace-ambulance",),("wallace-khalil",),start="1914",location=("London",None,"United Kingdom")),
            result("ambulance","American Ambulance, Great Britain","Co-founder and organizer","volunteer","medium",C,
                   "Organized in 1940; exact period of his duties undated","documented_prewar",
                   "The organization's history records Phillips and Gilbert Carr organizing the American Ambulance in Great Britain in 1940.",
                   "The history says its officers and executive committee served without pay. This voluntary role is distinct from Pyrene employment.",
                   ("wallace-ambulance",),start="1940",location=("London",None,"United Kingdom")),
            result("coi","Coordinator of Information","Director, Special Information Service","government_assignment","high",C,
                   "Documented by November 1941; first OSS effective date not fixed","documented_prewar",
                   "Khalil's archival study identifies Wallace Phillips as director of the Coordinator of Information's Special Information Service in November 1941.",
                   "The earlier government office is distinct from formal OSS. The sources do not establish his exact transfer or when any other affiliation ceased.",
                   ("wallace-khalil",),("wallace-ambulance","timeline")),
            result("academy","United States Naval Academy","Student and graduate (reported)","student","medium",C,
                   "Graduation reported in 1911; prior Navy assignments not dated","documented_prewar",
                   "The American Ambulance history reports that Phillips graduated from the United States Naval Academy in 1911.",
                   "Khalil independently describes his later Naval background. The school record does not establish military postings or civilian employment.",
                   ("wallace-ambulance",),("wallace-khalil",),end="1911",location=("Annapolis","Maryland","United States")),
        ]
    if k==PHYSIOC:
        return [result("unc","University of North Carolina","Student (identity candidate)","student","medium",B,
                "Named in the 1936 yearbook; no degree or exact enrolment dates established","documented_prewar",
                "The 1936 University of North Carolina yearbook lists John Underwood Physioc. A separate Stamford roll names John U. Physioc in the U.S. Army during WWII.",
                "The sources do not supply the OSS captain's protected identifier. This is a visibly qualified education lead, not an employer or confirmed immediate predecessor.",
                ("physioc-yearbook",),("physioc-roll",),location=("Chapel Hill","North Carolina","United States"))]
    if k not in MATCHES:
        return []
    _,raw,code,layout=MATCHES[k]
    day=historical_entry_date(raw)
    high=k==PAUL
    basis="documented_prewar" if high else "temporal_relation_uncertain"
    title="Enlisted Reserve Corps entry" if layout==R else "U.S. Army enlistment"
    out=[result("army","U.S. Army",title,"military_assignment","high" if high else "medium",A,
                f"Entry recorded {day}; first duty and individual transfer not fixed",basis,
                f"The exact nonshared Army card dates {title} to {day}.",
                "The date predates COI and formal OSS; no immediate transfer or particular unit is established." if high else
                "The reserve entry date does not establish activation, initial duty or first OSS assignment." if layout==R else
                "The Army card records entry; it does not establish the relationship to first OSS duty.",
                ("army-data","tech"),("timeline",),start=day)]
    if k in OCCS:
        label,img=OCCS[k]
        out.append(result(None,None,label+" (Army civilian category)","unknown","medium",A,
                    f"Recorded {day}; exact civilian job dates not known",basis,
                    f"The matched Army record gives civilian category {code}: {label.lower()}.",
                    "The group does not establish a named employer, a specific place of work or final civilian role.",
                    ("army-data",f"code-{img}"),("tech",)))
    return out


def additional_docs(p, idx, prev):
    return [
        dict(index_doc(idx,p,367,30,602),key=p+"william-other"),
        dict(prev["uswm-greek-og-b755"],key=p+"greek-memorial"),
        dict(prev["snyder-photis-b755"],key=p+"photis-obit"),
        source(p+"robert-order",ROBERT_ORDER,"Army personnel assignment order for an OSS parachute unit",
               "U.S. Army","CIA Reading Room","1944-07-01","PDF image 1; name and grade; protected field not transcribed",A),
        source(p+"wallace-ambulance",AMBULANCE,"The Organisation and the People",None,
               "The American Ambulance Great Britain research project",None,
               "Leadership and Wallace B. Phillips sections; company, volunteer organization and wartime chronology",C),
        source(p+"wallace-khalil","https://escholarship.org/content/qt0t00c8pw/qt0t00c8pw.pdf#page=91",
               "At the Crossroads of Empire: The United States, the Middle East, and the Politics of Knowledge, 1902–2002",
               "Osamah Feisal Khalil","University of California, Berkeley / eScholarship","2011",
               "PDF image 91, opening of chapter 3; November 1941 Special Information Service leadership",C),
        source(p+"photis-roster","https://www.elia.org.gr/userfiles/pdf_archieve/1944%209-1544%20Date%20Estimated%2C%20OSS%20Missions%2C%20SOE%2C%20Train%20Sabotage%2C%20Katerini%2C%20Tsirmulas%2C%20226-99-45-5%20%28Admin%29.pdf#page=16",
               "Wartime OSS personnel roster","Office of Strategic Services",
               "Hellenic Literary and Historical Archive",None,"PDF image 16; roster, identity context only",A),
        source(p+"physioc-roll","https://stamfordhistory.org/marcus-research-library/stamfords-world-war-ii-service-roll/ww-ii-p/",
               "Stamford’s World War II Service Roll: P",None,"Stamford History Center",None,
               "John U. Physioc entry; U.S. Army affiliation",B),
        source(p+"physioc-yearbook","https://upload.wikimedia.org/wikipedia/commons/a/a2/Yackety_yack_%28serial%29_%28IA_yacketyyackseria1936univ%29.pdf#page=141",
               "Yackety Yack: University of North Carolina yearbook","University of North Carolina yearbook staff",
               "University of North Carolina; digitized copy on Wikimedia Commons","1936",
               "PDF image 141; John Underwood Physioc entry",B),
        source(p+"arthur-afi","https://catalog.afi.com/Catalog/MovieDetails/54195","AFI Catalog: film credits",None,
               "American Film Institute",None,"Name in credits; later career context only",B),
        source(p+"arthur-trade","https://www.worldradiohistory.com/Archive-All-Audio/Archive-Recording-Engineer/70s/Recording-1970-12.pdf#page=25",
               "Recording Engineer/Producer: interview and industry history",None,"Recording Engineer/Producer","1970-12",
               "PDF image 25; later studio-industry context, not a pre-OSS appointment",C),
        source(p+"santo-obit","https://www.legacy.com/us/obituaries/bakersfield/name/santo-piazza-obituary?id=21037474",
               "Santo Piazza obituary",None,"The Bakersfield Californian / Legacy.com",None,
               "Military and civilian chronology; shipyard job follows discharge",C),
    ]


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate(db,archive)
    prev={s["key"]:s for s in json.loads(PRIOR.read_text(encoding="utf-8"))["sources"]}
    idx,army,tech,codes=official()
    bundle={k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    for page,first,last in ((367,44,46),(368,1,26)):
        p=f"b1339-p{page}-"
        docs=[
            dict(index_doc(idx,p,page,first,BOX),
                 locator=f"Printed p. {page}, rows {first}–{last}; location {LOC}; protected fields withheld"),
            dict(army,key=p+"army-data",locator="Exact and comparison-only padded Army field review; protected fields withheld"),
            dict(tech,key=p+"tech",locator="Wartime Army personnel formats and civilian categories"),
            source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
                   "COI and formal OSS establishment dates",A),
            *[dict(codes,key=p+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
                   locator=f"Army occupation classification, PDF image {im}")
              for im in sorted({v[1] for k,v in OCCS.items() if k//100==page})],
        ]
        orgs=[existing_org(db,p+"army",ARMY_ID)]
        if page==368:
            docs.extend(additional_docs(p,idx,prev))
            orgs.extend([
                existing_org(db,p+"coi","7717ee63-f94b-59b6-a06e-5b0f44350338"),
                existing_org(db,p+"academy","d1e7fccc-f680-5645-91ad-76f8cc53be0b"),
                existing_org(db,p+"unc","9cc015ac-3491-56a3-aa28-f56963885d3c"),
                dict(key=p+"pyrene",canonical_name="The Pyrene Company Limited",historical_name="The Pyrene Company Limited",
                     organization_type="fire-protection equipment company",sector="business_and_industry",
                     city="London",country="United Kingdom",
                     normalization_notes="London company founded in 1914; not collapsed into the earlier American Pyrene company or a modern successor."),
                dict(key=p+"ambulance",canonical_name="American Ambulance, Great Britain",historical_name="American Ambulance, Great Britain",
                     organization_type="volunteer wartime relief organization",sector="labor_nonprofit_and_religion",
                     city="London",country="United Kingdom",
                     normalization_notes="Wartime relief organization described in the AAGB history; distinct from the British American Ambulance Corps."),
            ])
        cases={}
        for k,(name,_,identity,match,follow,context) in CASES.items():
            if k//100!=page:
                continue
            old=OLD.get(k,ARCHIVE)
            cases[k%100]=(name,BOX,old,4 if k==ARTHUR else 2,identity,NEW.get(k,old),None,match,
                          f"Box {BOX}, {LOC}: {follow}",
                          context+(("army-data",) if k in MATCHES or k in EMPTY else ()),findings(k))
        part=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer="Before OSS: Box 603 documentary review")
        for d in part["sources"]:
            d["access_date"]=DATE
        for attempt in part["research_attempts"]:
            k=100*page+int(attempt["key"].rsplit("-",1)[-1])
            name,_,_,match,_,_=CASES[k]
            attempt.update(query_variant_type="box603_documentary_review",research_notes=match,rejection_reasons=match,
                           query_text=f"{name}: review the printed filing, eligible Army fields, dated roles and relevant archival sources.")
        for update in part["person_updates"]:
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",
                                 (update["person_id"],)).fetchone()
            update["archival_review_priority"]=priority
        for key in bundle:
            bundle[key].extend(part[key])
    return dict(bundle_version="b1339-box603-closeout-v1",reviewer="Before OSS: Box 603 documentary review",**bundle)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        payload=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(payload)
    OUT.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
