"""Review Box 777's discontinuous cohort, civilian employers, and education."""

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

BOX, LOCATION, DATE, P = 777, "230/86/42/01", "2026-12-07", "b1513-box777-"
OUT = ROOT / f"research/evidence-box777-closeout_batch-1513_{DATE}.json"
OLD = (
    "evidence-page467-george-thornton-to-walter-h-thurn-review_batch-954_2026-10-28.json",
    "evidence-page468-arthur-m-thurston-to-aaron-l-tietelbaum-review_batch-955_2026-10-29.json",
)
AMB, PROB, VERIFIED = "ambiguous", "probable", "verified_employer_found"
PIN = {
    (467,41):("name_agrees","1943-06-15","022",ENTRY),
    (467,45):("name_agrees","1942-09-28","157",RES),
    (467,46):("name_agrees","1942-07-01","781",ENTRY),
    (468,2):("name_agrees","1941-05-02","003",ENTRY),
    (468,5):("name_agrees","1944-03-31","061",ENTRY),
    (468,7):("name_agrees","1943-05-04","446",ENTRY),
}
OCCS = {
    (467,41):"Lawyers and judges",
    (467,45):"Salesmen, insurance",
    (467,46):"Mechanics and repairmen, motor vehicle",
    (468,2):"Architects",
    (468,5):"Radio operators",
    (468,7):"Lithographers",
}
HITS = {(467,39):1,(467,41):1,(467,44):1,(467,45):1,(468,2):3,(468,5):1,(468,6):1,(468,7):1,(468,10):1}
ARTHUR = (
    "An August 1943 signed letter identifies Arthur M Thurston as the FBI legal attaché in London. "
    "FBI historians connect Arthur McCaslin Thurston's London assignment to his January 1944 resignation, Navy "
    "lieutenant's commission and entry into OSS. An independent historical roster places Arthur M Thurston "
    "with OSS in China in 1945. Its later rank is recorded as a separate description, not his January 1944 rank. "
    "The Navy commission is the immediate military predecessor; the FBI is the last documented civilian employer."
)
MARGARET = (
    "The exact initialized name and first-person account of joining OSS make Margaret Joy Tibbetts "
    "a probable candidate. The Bryn Mawr dean's report independently lists her 1944 doctorate, and the "
    "Massachusetts Wheaton catalog identifies her as class of 1941, correcting the obituary's campus location. "
    "The index lacks an additional identifier, so these affiliations remain qualified pending a signed personnel-file bridge."
)
FRED = (
    "The Mt. Soledad memorial identifies Frederick M Thrower II as a Navy officer who served with OSS. "
    "The index prints Fredrick M Thrower, without suffix, rank or protected field. No dated Navy orders "
    "or direct filing link were located, so the candidate remains unconfirmed and no earlier posting is assigned."
)
ROBERT = (
    "The OSS veterans' association roster lead has neither an exact nor a suffix match to the protected "
    "index field. Its lack of the middle initial is not the only problem; there is no signed record of "
    "the same person. The independent literal Army lead also does not establish identity or a prior employer."
)

# Printed display name, prior identity and status, proposed identity and status, evidence, next action.
ROWS = {
    (467,39):("Clellan C Thrower",U,ARCHIVE,U,ID,
              "The padded comparison missed; the literal lead is not independently linked.",
              "Verify the original protected field and earlier appointment without importing a namesake."),
    (467,40):("Fredrick M Thrower",U,ARCHIVE,AMB,ID,FRED,
              "Compare a signed wartime personnel document with the printed name, and verify any pre-OSS naval posting."),
    (467,41):("Robert Thrun",H,OCC,H,OCC,None,"Find a dated legal practice, court appointment or employer."),
    (467,42):("Paul H Thunnissen",U,ARCHIVE,U,ARCHIVE,
              "The printed spelling and Dutch-name variants did not yield an independently linked wartime appointment.",
              "Find the signed name and nationality or branch, and keep Thunissen variants provisional."),
    (467,43):("Francis B Thurber",U,ARCHIVE,U,ARCHIVE,
              "No verified earlier appointment or employer tied to this initialized filing.",
              "Find a full signed name and corroborated wartime chronology."),
    (467,44):("John W Thurlow",U,ARCHIVE,U,ID,
              "One literal candidate lacks a second identifying detail or an index-to-file bridge.",
              "Confirm the full middle name and service branch before accepting an occupation."),
    (467,45):("Edwin B Thurman",H,OCC,H,OCC,None,"Find the insurer or agency, and distinguish reserve accession from activation."),
    (467,46):("Walter H Thurn",H,OCC,H,OCC,None,"Locate a named auto shop or dated independent work; this is not Robert Thrun."),
    (468,1):("Arthur M Thurston",H,"completed",H,VERIFIED,ARTHUR,
             "Verify exact commission and reporting dates, and find the earlier Indianapolis bond employer if the file names it."),
    (468,2):("Charles A Thurston",H,OCC,H,OCC,None,"Identify a design office, practice or dated architect appointment; keep Arthur separate."),
    (468,3):("Lois L Tibben",U,ARCHIVE,U,ARCHIVE,
             "A 1940 school-news mention omits the middle initial and does not connect that student with the OSS filing.",
             "Compare the signed wartime name and earlier school or employer in the personnel file."),
    (468,4):("Margaret J Tibbetts",U,ARCHIVE,PROB,ID,MARGARET,
             "Seek a signed wartime application or appointment that links the historian to this unranked Box 777 filing."),
    (468,5):("Ralph F Tibbetts",H,OCC,H,OCC,None,"Find the organization that employed him as a radio operator, if any."),
    (468,6):("Robert W Tibbetts",U,ARCHIVE,U,ID,ROBERT,
             "Verify the original short field and two independent wartime identifiers before assigning a service branch or job."),
    (468,7):("Richard H Tibbs",H,OCC,H,OCC,None,"Find a named lithography employer or trade record."),
    (468,8):("Stafford Tibbs",U,ARCHIVE,U,ARCHIVE,
             "No corroborated earlier role; records with Stafford as a surname or a place reference are not matches.",
             "Establish a complete signed name and dated initial appointment."),
    (468,10):("Kenneth H Tichnell",U,ARCHIVE,U,ID,
              "A literal Army lead and later namesakes do not select the indexed person or date earlier employment.",
              "Locate corroborated wartime service and original signed occupation history."),
    (468,11):("William D Ticknor",U,ARCHIVE,U,ID,
              "The same initialized name occurs with different suffixes. The Commercial Solvents trade notice is postwar and is not assigned here.",
              "Check the signed middle name and suffix; find an appointment or prewar personnel record."),
    (468,25):("Howard Tige",U,ARCHIVE,U,ARCHIVE,
              "The index prints Box 777 and the annotation ? Move among nearby Box 778 rows. No evidence establishes a completed move or identified wartime namesake.",
              "Request the printed Box 777 location and verify any physical relocation with NARA before changing the pull request."),
}


def army_note(pos):
    _, date, _, layout = PIN[pos]
    point = "reserve accession, not activation" if layout == RES else "Army accession"
    return (
        f"The concordant Army card dates {point} to {date} and records the historical civilian category "
        f"{OCCS[pos]}. It does not name an employer, date civilian work or establish an OSS transfer."
    )


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old = [load_old(f) for f in OLD]
    idx, army, tech, codes = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=467",
             archival_identifier="RG 226, Entry A1-224, Box 777",
             locator="Printed p. 467 rows 39–46 and p. 468 rows 1–8, 10–11 and 25; visually checked."),
        dict(idx,key=P+"index468",stable_url=idx["stable_url"]+"#page=468",
             archival_identifier="RG 226, Entry A1-224, Box 777",
             locator="Printed p. 468 rows 1–8, 10–11 and 25; p. 468 row 25 retains ? Move."),
        dict(army,key=P+"army",locator="Box 777 exact, padded and bounded literal comparisons; protected fields withheld."),
        dict(tech,key=P+"tech",locator="Physical pp. 44–46; accession, civilian categories and reserve layout."),
        dict(codes,key=P+"codes",locator="Six checked civilian categories; no employer is encoded."),
        dict(prior_item(old,"sources","fbi-ostrich-b955"),key=P+"fbi-letter"),
        dict(prior_item(old,"sources","korean-history-db-b955"),key=P+"korean"),
        source(P+"batvinis","https://fbistudies.com/wp-content/uploads/2017/10/FBI-Grapeview-Thurston-OCT2017.pdf#page=6",
               "A Thoroughly Competent Operator: Former SA Arthur Thurston (1938–1944)",
               "Ray Batvinis","Society of Former Special Agents of the FBI","2017-10",
               "PDF images 2 and 6; Indiana study, unnamed bond work, and January 1944 FBI resignation, Navy commission and OSS appointment.",C),
        source(P+"fbi-story","https://www.fbi.gov/file-repository/reports-and-publications/stats-services-publications-fbi-story-fbistory2011.pdf#page=85",
               "The FBI Story 2011", "Federal Bureau of Investigation","Federal Bureau of Investigation","2011",
               "PDF image 85; caption identifying Thurston's wartime FBI London position.",A),
        source(P+"arbutus","https://upload.wikimedia.org/wikipedia/commons/6/6b/Arbutus_%28IA_arbutus1934indi%29.pdf#page=172",
               "Arbutus, 1934", "Indiana University students","Indiana University","1934",
               "PDF images 170–172; student yearbook staff and selection for future associate business-manager role.",C),
        dict(source(P+"tibbetts-interview","https://tile.loc.gov/storage-services/service/mss/mfdip/2004/2004tib01/2004tib01.pdf#page=61",
             "Interview with Margaret Joy Tibbetts","Margaret Joy Tibbetts; interviewed by Ann Miller Morin",
             "Association for Diplomatic Studies and Training / Library of Congress","1985-05-28",
             "Transcript pp. 58–61; recollection of graduate school, then entry into OSS.",A),archival_identifier="mfdipbib001179"),
        source(P+"bryn-mawr","https://core.ac.uk/download/214014186.pdf#page=28",
               "Bryn Mawr College Annual Report, 1944–45","Bryn Mawr College",
               "Bryn Mawr College","1945","Report of the Dean of the Graduate School, printed p. 23; history doctorate awarded at 1944 commencement.",A),
        source(P+"wheaton","https://wheatonma.s3.us-west-2.amazonaws.com/assets/catalogs/catalog_05-07.pdf#page=210",
               "Wheaton College Catalog, 2005–2007","Wheaton College (Massachusetts)",
               "Wheaton College (Massachusetts)","2005","PDF image 210; identifies Margaret Joy Tibbetts as class of 1941.",B),
        source(P+"fsj","https://afsa.org/sites/default/files/fsj-2011-04-april.pdf#page=72",
               "Margaret Joy Tibbetts, obituary",None,"The Foreign Service Journal","2011-04",
               "In Memory section; education dates and 1944 OSS work, but Wheaton campus identification differs from institutional records.",C),
        source(P+"soledad","https://soledadmemorial.org/plaques/lieutenant-frederick-m-thrower-ii/",
               "Frederick M Thrower II memorial plaque",None,"Mt. Soledad National Veterans Memorial",None,
               "Branch and biographical note; Navy and OSS service, no transfer order.",C),
        source(P+"roster","https://merrillsmarauderspd.org/passing.htm",
               "Merrill's Marauders: Pass in Review",None,"Merrill's Marauders veterans' roster",None,
               "Tibbetts entry; name lead checked privately and not accepted as a match.",C),
        source(P+"school","https://www.davidkusel.com/archive/eich1/eich.pdf#page=19",
               "M.H.S. News, September 19, 1940",None,"Manning High School news archive","1940-09-19",
               "PDF image 19; uninitialized Lois Tibben mention, not linked to the OSS filing.",C),
        source(P+"ticknor","https://pubs.acs.org/doi/pdf/10.1021/cen-v029n045.p4768#page=3",
               "People",None,"Chemical & Engineering News","1951",
               "Export-division notice for William D. Ticknor Jr.; postwar and not linked to the index filing.",C),
    ]
    org_ids = {
        "army":"0c4e35ec-7297-5e38-a871-3742b6eac546",
        "fbi":"e88a4c18-5e0d-58aa-9ed4-787529fac74f",
        "navy":"11ad9cdd-c81f-5475-92d2-ff277fc66c6d",
        "indiana":"ecd82ddd-7273-5a66-bce2-f0adbc172dd5",
        "bryn-mawr-org":"242079a5-4289-5105-83e6-51898d6cb032",
        "wheaton-org":"c6a4b8b6-8a4e-54fa-9d91-be34654e6b43",
    }
    orgs = [existing_org(db,P+k,id_) for k,id_ in org_ids.items()]
    contexts = {
        (467,40):("soledad",),
        (468,1):("fbi-letter","korean","batvinis","arbutus","fbi-story"),
        (468,3):("school",),
        (468,4):("tibbetts-interview","bryn-mawr","wheaton","fsj"),
        (468,6):("roster",), (468,11):("ticknor",),
    }
    variants = {(468,1):["Arthur McCaslin Thurston"],(468,4):["Margaret Joy Tibbetts"]}
    b = None
    for page in (467,468):
        cases = {}
        for pos,(name,_,oldstatus,identity,status,match,follow) in ROWS.items():
            if pos[0] != page:
                continue
            _,row = pos
            refs = ("army",)+contexts.get(pos,())
            roles = []
            if pos in OCCS:
                _,date,_,layout = PIN[pos]
                match = army_note(pos)
                refs += ("tech","codes")
                role = "Army reserve accession; activation unknown" if layout == RES else "Army accession; first posting unknown"
                roles.append(result("army","U.S. Army",role,"military_assignment","medium",A,
                    "Date of accession only; first posting, civilian dates and OSS transfer unknown",OPEN,
                    f"The concordant Army card records accession on {date}.",match,("army","tech"),start=date))
            if pos == (468,1):
                roles.extend([
                    result("navy","U.S. Navy","Lieutenant; commissioned before entering OSS","military_assignment","high",C,
                        "January 1944 sequence; exact commission and reporting days not supplied","explicit_immediate",
                        "Thurston accepted a Navy lieutenant's commission in January 1944 and joined OSS.",
                        "The biography places his Navy commission between his FBI resignation and his OSS entry.",
                        ("batvinis",),("fbi-letter","fbi-story","korean"),start="1944-01",immediate=True),
                    result("indiana","Indiana University","Business administration student","student","high",C,
                        "Student context documented in 1934; exact enrollment and degree dates not supplied",EARLY,
                        "The FBI history identifies Thurston as an Indiana University business administration graduate; the yearbook documents his campus role.",
                        "Yearbook work and study do not establish a paid position.",("batvinis","arbutus"),
                        location=("Bloomington","Indiana","United States")),
                    result(None,None,"Work in the Indianapolis bond business","unknown","medium",C,
                        "Between university and FBI employment, with no documented named firm or appointment dates",EARLY,
                        "The FBI history records brief work in the Indianapolis bond business before his appointment to the FBI.",
                        "The firm and employment terms are unspecified; later banking work is not evidence of the earlier firm.",
                        ("batvinis",),location=("Indianapolis","Indiana","United States")),
                ])
            if pos == (468,4):
                roles.extend([
                    result("bryn-mawr-org","Bryn Mawr College","Graduate student in history","student","medium",B,
                        "1944 doctorate; retrospective interview explicitly records school followed by OSS", "explicit_immediate",
                        "The probable match recalls going from graduate study at Bryn Mawr into OSS; the dean's report documents her 1944 doctorate.",
                        "The candidate's study was not employment. The Box 777 filing and exact OSS start date remain unconfirmed.",
                        ("tibbetts-interview","bryn-mawr"),("fsj",),end="1944",immediate=True,
                        location=("Bryn Mawr","Pennsylvania","United States")),
                    result("wheaton-org","Wheaton College","Undergraduate student, class of 1941","student","medium",B,
                        "Degree class year; first enrollment date not supplied",EARLY,
                        "Wheaton College in Massachusetts identifies the probable match as a member of its class of 1941.",
                        "The institution's own record corrects the later obituary's campus identification; it does not document employment.",
                        ("wheaton",),("tibbetts-interview","fsj"),end="1941",
                        location=("Norton","Massachusetts","United States")),
                ])
            cases[row]=(name,BOX,oldstatus,1,identity,status,variants.get(pos),match,f"Box 777: {follow}",refs,roles)
        part=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=page,
                      reviewer="Before OSS: Box 777 civilian employment, education and source-row identity review")
        if b is None:
            b=part
        else:
            for table in ("affiliations","claims","person_updates","research_attempts"):
                b[table].extend(part[table])

    def amend(table,key,**values):
        b[table].append(dict(prior_item(old,table,key),**values))

    def recite(key,match,sequence,support,context=(),**values):
        amend("claims",key,evidence_excerpt=None,evidence_paraphrase=match,match_notes=match,
              identity_match_assessment=match,temporal_assessment=sequence,
              sources=[dict(source_key=P+k) for k in support]+[
                  dict(source_key=P+k,support_type="context_only") for k in context],**values)

    for (page,row), label in OCCS.items():
        group=954 if page==467 else 955
        note=army_note((page,row))
        amend("affiliations",f"army-category-row{row}-b{group}",role_title=label,relationship_type="unknown",
              start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,
              date_precision="Civilian category on accession; actual dates of work are unknown.",research_notes=note)
        recite(f"category-row{row}-army-b{group}",note,"The date is military accession, not the end of civilian work.",
               ("army","codes"),("tech",),claim_text=note)
        recite(f"identity-row{row}-army-b{group}",note,"The first Army posting and exact OSS transfer date remain unknown.",
               ("index" if page==467 else "index468","army"),("tech",))

    amend("affiliations","fbi-legal-attache-arthur-thurston-b955",organization_key=P+"fbi",
          relationship_type="employment",employer_name_status="named",start_date="1942-11",end_date="1944-01",
          last_civilian_pre_service=True,pre_oss_temporal_basis="strongly_date_bounded",
          date_precision="London assignment begins November 1942; left the Bureau by the January 1944 Navy commission.",
          research_notes=ARTHUR)
    recite("fbi-legal-attache-arthur-thurston-claim-b955",ARTHUR,
           "The signed August 1943 letter is a dated observation, not the end of FBI employment. The biography dates the change in January 1944.",
           ("fbi-letter","batvinis","fbi-story"),("korean",),claim_type="last_civilian_pre_service",
           claim_text="The FBI was Thurston's last documented civilian employer. He served as legal attaché in London before his January 1944 Navy commission.")
    recite("identity-arthur-thurston-b955",ARTHUR,
           "The sources describe January 1944 and July 1945 separately; the later rank is not applied to the earlier commission.",
           ("index468","fbi-letter","batvinis","korean"),("fbi-story","arbutus"))

    for pos,u,a in zip(ROWS,b["person_updates"],b["research_attempts"],strict=True):
        pg,row=pos
        name,_,_,_,_,match,_=ROWS[pos]
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"]="high" if pos in {(467,40),(468,4),(468,6),(468,25)} else priority
        a.update(query_text=f'"{name}": Box 777 p. {pg}/{row}; index, Army checks, and targeted historical sources.',
                 query_variant_type="box777_documentary_review",rejection_reasons=match or army_note(pos),
                 candidate_sources_rejected=int(pos in {(468,3),(468,6),(468,11)}))
        if pos in {(467,40),(468,6)}:
            withheld=pos==(467,40)
            b["claims"].append(dict(
                key=P+("thrower-memorial-lead" if withheld else "tibbetts-roster-rejection"),
                person_id=u["person_id"],claim_type="identity",
                claim_text=("A distinctive memorial names a possible wartime match; the filing is not linked."
                            if withheld else "The veterans' roster lead does not match the index's protected field."),
                evidence_paraphrase=match,identity_match_assessment=match,match_notes=match,
                temporal_assessment="No verified pre-OSS employment or predecessor can be assigned from this lead.",
                source_quality=C,claim_confidence="low",publication_status="withheld_low_confidence" if withheld else "rejected",
                sources=[dict(source_key=P+k) for k in (("index","soledad") if withheld else ("index468","roster"))]))
            if withheld:
                u["identity_evidence"]="A possible Navy and OSS namesake needs a signed link to the indexed spelling and filing."
    verify_cohort(db,archive,box=BOX,location=LOCATION,
        printed={pos:PrintedRow(v[0],v[1],notes="? Move" if pos==(468,25) else "") for pos,v in ROWS.items()},
        pinned=PIN,literal=HITS,padded_misses=frozenset({(467,39)}))
    EvidenceBundle.model_validate(b)
    return b


if __name__ == "__main__":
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
