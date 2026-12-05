"""Verify Box 635, including the return to Box 635 after two Box 636 rows."""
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

DATE, BOX, LOC = "2026-12-05", 635, "230/86/39/02"
P = "b1371-box635-"
OUT = ROOT / f"research/evidence-box635-closeout_batch-1371_{DATE}.json"
REVIEWER = "Before OSS: Box 635 documentary review"
H, U, CONF = "high_confidence", "unresolved", "confirmed"
EARLY, OPEN = "documented_prewar", "temporal_relation_uncertain"
EMP, ROLE = "documented_prewar_employer_found", "occupation_only_found"
REAM, REBOA, MARGOT, OLIVE, WILLIS = 38533, 38545, 38601, 38604, 38605
HOO = "Two contemporaneous Hood College yearbooks give the exact distinctive name Olive I. Reddick and the same faculty title. The Machlup finding aid independently identifies her with Hood in 1941–1944. The index grade is not used to infer an OSS job title."
HOOD_TIME = "The 1939 and 1942 listings verify teaching at Hood in those years, not a hire date, termination date, continuity throughout the war, or the exact sequence at OSS hiring."
MAR = "The wartime OSS interview matches the distinctive name, rank and nonshared protected field, and the exact Army name independently matches the field. The interview explicitly distinguishes civilian merchant service, internment at recruitment and August 1943 Army induction through OSS."
MAR_TIME = "The interview describes his civilian maritime work and last ship before his recruitment from internment. Italian Merchant Marine is the maritime service, not the employing company or vessel, neither of which is named."
OBIT = "The obituary gives the distinctive full name Margot Ford Reck and explicitly identifies OSS cartography. Its separate aviation chronology has not been reconciled with an original service file."
WILLIS_MATCH = "The historical account specifies the distinctive full name Willis Calhoun Reddick, the OSS assignment and the lieutenant-colonel rank. It reports an Army transfer but cites no signed pre-OSS orders or named civilian employer."

CASES = {
    38531:("Douglas K Reading","P-4",U,ARCHIVE,("army",),
           "No exact-field Army hit; the civilian grade and surname do not corroborate a prior assignment.",
           "Check his signed application, any full middle name and the original prior-employment section."),
    38532:("Betty B Ready","Caf-5",U,ARCHIVE,(),
           "The civilian grade does not identify a previous occupation, and no separate wartime name bridge was found.",
           "Find the signed appointment, locality and any documented alternate surname."),
    REAM:("Louis M Ream","Dpty Dir",H,ARCHIVE,("nps","frus","ream-jr"),
          "January 1945 OSS memoranda and a September 1945 government memorandum identify the deputy. The career of the younger Louis M. Ream Jr. is not assigned to this filing.",
          "Find the deputy's original appointment and a separate signed civilian résumé; do not backdate the 1945 duties."),
    38534:("Robert C Ream","2nd Lt",U,ARCHIVE,("army",),
           "Optional padding produces no Army card. The neighboring deputy is not interchangeable.",
           "Verify first commission, branch and original employer declaration."),
    38535:("Arthur A Reams","Capt",U,ARCHIVE,("army",),
           "No padded comparison hit. The clipped Name pl notation is not a former employer or corrected surname.",
           "Read the complete referenced note and date the commission and earlier work."),
    38536:("Elinor P Reams","Caf-7",U,ARCHIVE,(),
           "No independently corroborated early position is available; spelling variants are leads only.",
           "Check the civilian appointment and any signed alternate surname before using local sources."),
    38537:("Francis J Reardon","Capt",U,ARCHIVE,(),
           "The protected field is outside the bounded format comparison; the common name and rank alone do not resolve a career.",
           "Check original officer identification, branch and locality before assigning earlier work."),
    38538:("Hugh K Reardon","Pvt",U,ARCHIVE,("army",),
           "The exact-field Army comparison yields no hit. Record is a reference notation, not an affiliation.",
           "Retrieve the record referenced on the index and look for occupation and unit."),
    38539:("William A Reardon","2nd Lt",U,ARCHIVE,("army",),
           "Optional padding yields no Army card, and similarly named personnel are not connected independently.",
           "Find commissioning orders and another corroborating identifier before attributing a prior job."),
    38540:("Daniel R Reason","Pvt",H,TEMPORAL,("army",),
           "The exact April 1943 Army match dates entry. This entry precedes the verified wartime use of the amended student code, so the numeric category is not expanded here.",
           "Find the signed education or work declaration, first unit and OSS assignment date."),
    38541:("Bettie E Reasoner","Caf-4",U,ARCHIVE,(),
           "Common spelling variants and civilian grade do not establish the same person or a previous office.",
           "Seek full signed name, appointment and a second independent identifier."),
    38542:("Ellis R Reasor","Pfc",U,ARCHIVE,("army",),
           "No exact-field Army match; neither a namesake nor a variant surname is accepted from the grade alone.",
           "Find the original service papers and earlier employer statement."),
    38543:("Vincent Rebar","T-5",H,TEMPORAL,("army","code-304"),
           "The exact May 1943 card records Army intake and the amended student category, not a school, degree or OSS entry date.",
           "Check education and assignment papers and keep the nearby Reber filing separate."),
    38544:("Robert R Reber","T-5",U,ARCHIVE,("army",),
           "No exact-field match. Reber is kept separate from adjacent Rebar.",
           "Seek original assignment and prior employment papers for this row only."),
    REBOA:("Constantino Reboa","Cpl",CONF,ROLE,("army","code-171","hoover"),MAR,
           "Identify the employing shipowner or vessel in earlier maritime records and the exact recruitment date. The wartime interview does not identify the internment site."),
    38546:("Cornelia Reck","SP-5",U,ARCHIVE,(),
           "The clipped photogra note does not document paid photography or any connection with the separate Margot Reck filing.",
           "Read the original note, full appointment and earlier occupation; do not import Margot's work or education."),
    MARGOT:("Margot F Reck","SP-7",H,TEMPORAL,("margot","wasp"),OBIT,
            "Find a dated Smith degree record and compare official pilot and OSS records before assigning an immediate role."),
    38602:("Ann Reckas","",U,ARCHIVE,(),
           "The record notation and unranked name do not identify an employer or corroborate a particular namesake.",
           "Locate the referenced original and the signed appointment or employment declaration."),
    38603:("Gordon F Reckord","P-3",U,ARCHIVE,(),
           "The civilian grade does not independently corroborate similarly named civilian and military candidates.",
           "Use the original paperwork to verify the exact name, locality and earlier employer."),
    OLIVE:("Olive I Reddick","P-5",H,EMP,("hood39","hood42","machlup","brown"),HOO,
           "Inspect Hood appointment and leave records, the Machlup correspondence and the signed OSS hiring papers to verify the transition."),
    WILLIS:("Willis C Reddick","Lt. Col",H,ROLE,("willis",),WILLIS_MATCH,
            "Locate the original Army transfer order and Illinois trade listings for the named shop or documented independent practice."),
    38606:("James J Redding","T-5",H,TEMPORAL,("army","code-173"),
           "The exact Army card dates March 1943 entry and a bakery-production category, not a bakery name or baker title. The clipped photogra note is not a job.",
           "Find the named workplace and first unit; do not transfer the separate Box 636 Redding records."),
    38609:("Joseph F Reddish","Pvt",H,TEMPORAL,("army","code-171","timeline"),
           "The February 1942 Army card predates formal OSS but not COI. Its laboratory category does not name a lab, employer or qualified specialty.",
           "Locate the employing laboratory and Army-to-OSS or COI paperwork."),
}
NOTES = {38535:"Name pl",38538:"Record",REBOA:"photogra",38546:"photogra",38602:"Record",WILLIS:"Extract fr",38606:"photogra"}
OLD_STATUS = {REBOA:"verified_employer_found",WILLIS:ROLE}
OLD_N = {38535:5,38606:4}
ARMY = {
    38540:("1943-04-22","992",None,None),
    38543:("1943-05-19","992","Students",304),
    REBOA:("1943-08-06","061","Radio operators",171),
    38606:("1943-03-17","402","Occupations in production of bakery products, not elsewhere classified",173),
    38609:("1942-02-11","050","Laboratory technicians and assistants",171),
}
NO_HITS = {38531,38534,38535,38538,38539,38542,38544}
PAD = {38534,38535,38539}


def verify_inputs(db, archive):
    rows=db.execute("""SELECT source_page*100+source_row_number,display_name,COALESCE(rank_raw,''),
       COALESCE(notes_raw,''),archive_location FROM source_records WHERE box_number=? ORDER BY 1""",(BOX,)).fetchall()
    if rows != [(k,v[0],v[1],NOTES.get(k,""),LOC) for k,v in CASES.items()]:
        raise ValueError("Recheck Box 635 printed names, notes and bounds.")
    if db.execute("SELECT box_number FROM source_records WHERE source_page=386 AND source_row_number IN (7,8) ORDER BY source_row_number").fetchall()!=[(636,),(636,)]:
        raise ValueError("Recheck the Box 636 interruption.")
    matches={100*m["page"]+m["row"]:m for m in compare(db,archive,385,386,True,True)["rows"]
             if 100*m["page"]+m["row"] in CASES}
    if set(matches)!=set(ARMY)|NO_HITS:
        raise ValueError("Recheck which Box 635 fields can be compared.")
    for k,m in matches.items():
        actual=[(r["name_alignment"],r["army_entry_date_code"],r["civilian_occupation_code"],
                 r["private_card_context"]["layout"]) for r in m["matches"]]
        expected=[]
        if k in ARMY:
            day,code,*_=ARMY[k]
            expected=[("name_agrees",datetime.fromisoformat(day).strftime("%d%m%y"),code,"enlistment")]
        kind="seven_digit_zero_padded_lead" if k in PAD else "exact_eight_digit"
        if (m["comparison_basis"],m["shared_identifier"],actual)!=(kind,False,expected):
            raise ValueError(f"Recheck Army comparison at {k//100}/{k%100}.")


def roles(k):
    if k==REBOA:
        return [result(None,None,"Interned in the United States at OSS recruitment","unknown","confirmed",A,
                       "At recruitment; inducted through OSS into the Army in August 1943","explicit_immediate",
                       "The wartime OSS interview records that Reboa was in a U.S. internment camp when OSS recruited him.",
                       "This was his documented status at recruitment, not employment. The source does not name the site or date his arrival there; the Army card gives August 1943 induction, not a preceding U.S. Army assignment.",
                       ("hoover",),("army","code-171"),immediate=True,location=(None,None,"United States"))]
    if k==MARGOT:
        return [result("smith","Smith College","Student in architectural design","student","medium",C,
                       "Degree reported; date and exact sequence not yet independently verified",OPEN,
                       "Margot Ford Reck's obituary reports a Smith College degree in architectural design.",
                       "This is reported earlier education, not paid college employment. The obituary alone cannot establish the immediate sequence of her education, OSS work and aviation service.",
                       ("margot",),location=("Northampton","Massachusetts","United States"))]
    if k==OLIVE:
        values=[]
        for short,name,role,city,state in (
            ("owu","Ohio Wesleyan University","Undergraduate degree","Delaware","Ohio"),
            ("columbia","Columbia University","Master's degree","New York","New York"),
            ("radcliffe","Radcliffe College","Master's and doctoral degrees","Cambridge","Massachusetts"),
        ):
            values.append(result(short,name,role,"student","high",B,"Degree(s) recorded by 1939; attendance dates unknown",EARLY,
               f"The 1939 Hood College faculty listing records Olive I. Reddick's credentials from {name}.",
               "This is earlier education, not an employing organization. The listing gives neither enrollment nor graduation dates.",
               ("hood39","hood42"),location=(city,state,"United States")))
        return values
    if k==WILLIS:
        return [result("army","U.S. Army","Army service before OSS (assignment unknown)","military_assignment","medium",
                       "D_correlative_or_secondary","Secondary account describes Army-to-OSS sequence; dates unknown",EARLY,
                       "The historical account reports that Willis C. Reddick came to OSS from the Army.",
                       "Original service and transfer orders were not reviewed. This does not establish the Army unit, Army entry date, exact transfer date or a civilian employer.",
                       ("willis",))]
    if k not in ARMY:
        return []
    day,code,label,image=ARMY[k]
    early=k==38609
    values=[result("army","U.S. Army","Army enlistment (unit unknown)","military_assignment","high" if early else "medium",A,
                   "Exact Army intake date",EARLY if early else OPEN,f"The Army name and protected field match entry on {day}.",
                   "This predates formal OSS, not COI; no transfer or first unit is established." if early else
                   "The Army card does not give first OSS duty or show a direct transfer.",
                   ("army","tech"),("timeline",) if early else (),start=day)]
    if label:
        values.append(result(None,None,label+" (Army civilian category)","student" if code=="992" else "unknown","medium",A,
                             "Category at Army intake; earlier dates unknown",EARLY if early else OPEN,
                             f"The matched Army record carries category {code}: {label}.",
                             "This category does not establish a named employer, school, work dates or specific duties.",
                             ("army",f"code-{image}")))
    return values


def documents(p,page):
    idx,army,tech,codes=official()
    rows="31–46" if page==385 else "1–6 and 9"
    docs=[dict(index_doc(idx,p,page,31 if page==385 else 1,BOX),
               locator=f"Printed p. {page}, rows {rows}; Box 635; protected fields withheld"),
          dict(army,key=p+"army",locator=f"Box 635, printed p. {page}; protected Army comparison"),
          dict(tech,key=p+"tech",locator="Physical images 44–46; standard Army enlistment layout")]
    for image in sorted({v[3] for k,v in ARMY.items() if k//100==page and v[3]}):
        docs.append(dict(codes,key=p+f"code-{image}",stable_url=codes["stable_url"]+f"#page={image}",locator=f"Physical codebook image {image}"))
    if page==385:
        specs=[
            ("nps","https://home.nps.gov/articles/summary-and-conclusion.htm","OSS training in WWII: Summary and Conclusion","John Whiteclay Chambers II","National Park Service",None,"Notes 41–42; January 1945 memoranda by Louis M. Ream",B),
            ("frus","https://history.state.gov/historicaldocuments/frus1945-50Intel/d16","Memorandum from Stone to Smith on the OSS executive order","Donald C. Stone","Office of the Historian, U.S. Department of State","1945-09-20","FRUS 1945–1950, Emergence of the Intelligence Establishment, doc. 16; postscript and note 2",A),
            ("ream-jr","https://www.latimes.com/archives/la-xpm-1994-01-15-mn-11983-story.html","Louis M. Ream Jr.; Former Arco Executive Founded Winery",None,"Los Angeles Times","1994-01-15","Namesake comparison only; later career not attributed to the indexed deputy",C),
            ("hoover","https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=24","OSS board proceedings and personnel interviews, OSS AAI","Office of Strategic Services","Hoover Institution Library & Archives","1944-05","M. Preston Goodfellow papers, HIA-GOODFELLOW-4-A-9-9-9; interview CIII, printed pp. 24–25; physical images 24–25",A),
        ]
    else:
        specs=[
            ("timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,"COI begins July 1941; OSS begins June 1942",A),
            ("hood39","https://api.mdsoar.org/server/api/core/bitstreams/55d9d1f9-0d8a-4172-94cb-03ec07200b6a/content#page=17","The Touchstone (1939)","Hood College","Hood College Archives via MD-SOAR","1939","Handle 11603/32056; physical image 17, Faculty section",B),
            ("hood42","https://api.mdsoar.org/server/api/core/bitstreams/2b1f8102-e573-4068-8c92-de1051f8d139/content#page=20","The Touchstone (1942)","Hood College","Hood College Archives via MD-SOAR","1942","Handle 11603/32059; physical image 20, faculty listing",B),
            ("machlup","https://oac.cdlib.org/findaid/ark:/13030/tf000000hs","Register of the Fritz Machlup Papers","Hoover Institution Library & Archives","Online Archive of California",None,"Box 45, folder 14, Hood College (Olive I. Reddick, Henry I. Stahr), 1941–1944; correspondence locator",B),
            ("brown","https://archives.upenn.edu/wp-content/uploads/2017/02/upt50b879.pdf#page=15","Guide, W. Norman Brown Papers",None,"University of Pennsylvania Archives",None,"UPT 50 B879; image 15, correspondence with Dr. Olive Reddick, 1940–1969",B),
            ("margot","https://www.legacy.com/us/obituaries/kansascity/name/margot-reck-obituary?id=4262627","Margot Ford Reck obituary",None,"Kansas City Star via Legacy.com","2004-01-18","Opening biographical paragraphs: Smith College, design degree and OSS cartography",C),
            ("wasp","https://twu.edu/library/womans-collection/collections/women-airforce-service-pilots-official-archive/research/training-classes/alphabetical-class-list/alphabetical-class-listing-d-h/","WASP alphabetical class listing D–H",None,"Texas Woman's University Libraries",None,"Maiden-name roster check; does not resolve the obituary dates or establish nonservice",B),
            ("willis","https://www.psywarrior.com/FrederickJohnsonOSS.html","OSS Counterfeit Products – Washington DC","Herbert A. Friedman","Psywarrior",None,"Biographical text on Willis C. Reddick, reported Army-to-OSS transfer; not a transfer order","D_correlative_or_secondary"),
        ]
    docs.extend(source(p+k,*args) for k,*args in specs)
    return docs


def correct_earlier(db,b):
    for filename,person_key,oid,fields,note,claim,refs in (
        ("evidence-page385-rea-reck-review_batch-791_2026-10-14.json","constantino-reboa-italian-merchant-marine-b791",
         "16f765aa-5e83-59d3-8d9d-4bcac9afc8d7",dict(employer_name_status="unnamed",
            date_precision="Civilian merchant service before recruitment and August 1943 induction; specific dates unknown"),MAR_TIME,
         "Constantino Reboa's documented civilian occupation was radio officer in the Italian Merchant Marine. The interview does not identify a shipowner or company.",
         (385,"hoover","army","code-171")),
        ("evidence-page386-reck-reed-review_batch-792_2026-10-14.json","olive-reddick-hood-college-b792",
         "8b9de407-36a0-525a-b09a-e8ced7774788",dict(employer_name_status="named",relationship_type="employment",
            occupation="economist and professor",role_title="Professor of Economics and Sociology",
            date_precision="Documented in the 1939 and 1942 faculty listings; exact dates unknown",
            claim_confidence="high",publication_status="published"),HOOD_TIME,
         "Hood College lists Olive I. Reddick as Professor of Economics and Sociology in its 1939 and 1942 yearbooks.",
         (386,"hood39","hood42","machlup","brown")),
    ):
        old=json.loads((ROOT/"research"/filename).read_text(encoding="utf-8"))
        a=next(a for a in old["affiliations"] if a["key"]==person_key)
        b["organizations"].append(existing_org(db,a["organization_key"],oid))
        b["affiliations"].append(dict(a,research_notes=note,**fields))
        c=next(c for c in old["claims"] if c.get("affiliation_key")==person_key)
        page,*keys=refs
        match=MAR if page==385 else HOO
        prefix=P+str(page)+"-"
        b["claims"].append(dict(c,claim_text=claim,evidence_excerpt=None,evidence_paraphrase=claim,identity_match_assessment=match,
             temporal_assessment=note,match_notes=note,claim_confidence="high",publication_status="published",
             sources=[dict(source_key=prefix+k,**({"support_type":"context_only"} if k in ("army","code-171","machlup","brown") else {}))
                      for k in keys]))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    verify_inputs(db,archive)
    bundle={k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    for page in (385,386):
        prefix=P+str(page)+"-"
        orgs=[existing_org(db,prefix+"army",ARMY_ID)]
        if page==386:
            for key,oid in (
                ("smith","8c458c45-c94a-5e4a-b1a9-693a91d9cb0c"),
                ("owu","82ec98d3-36a7-50f7-901d-733e140223e3"),
                ("columbia","87e3d52a-9ace-512a-9677-e966b7fbd5e5"),
                ("radcliffe","8b718239-988a-55f0-a231-decd01eb0642"),
            ):
                orgs.append(existing_org(db,prefix+key,oid))
        cases={k%100:(name,BOX,OLD_STATUS.get(k,ARCHIVE),OLD_N.get(k,3),identity,status,None,note,"Box 635: "+follow,refs,roles(k))
               for k,(name,_,identity,status,refs,note,follow) in CASES.items() if k//100==page}
        part=assemble(db,started,completed,documents(prefix,page),orgs,cases,prefix=prefix,reviewer=REVIEWER,page=page)
        for a in part["research_attempts"]:
            k=100*page+int(a["key"].rsplit("-",1)[1])
            name,_,_,_,refs,note,_=CASES[k]
            detail="; ".join(refs) if refs else "printed index and prior candidate assessment"
            a.update(query_text=f'Box 635 documentary review: "{name}"; {detail}',query_variant_type="box635_documentary_review",
                     rejection_reasons=note,candidate_sources_rejected=int(k in (REAM,38544)))
        for u in part["person_updates"]:
            u["archival_review_priority"],u["manual_review_required"]=db.execute(
                "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        for k in bundle:
            bundle[k].extend(part[k])
    correct_earlier(db,bundle)
    for doc in bundle["sources"]:
        doc["access_date"]=DATE
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,**bundle)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
