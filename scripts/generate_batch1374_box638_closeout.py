"""Review Box 638: preserve the staff roll, disputed fields and dated pathways."""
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

P, DATE, BOX, LOC = "b1374-box638-", "2026-12-05", 638, "230/86/39/03"
OUT = ROOT / f"research/evidence-box638-closeout_batch-1374_{DATE}.json"
RDIR = ROOT / "research"
FELIX_OLD = RDIR / "evidence-page387-regan-reid-review_batch-794_2026-10-14.json"
REIFMAN_OLD = RDIR / "evidence-page387-reid-reinert-review_batch-795_2026-10-14.json"
ARTHUR_OLD = RDIR / "evidence-radio-and-cryptology-pathways_batch-034_2026-07-29.json"
REVIEWER = "Before OSS: Box 638 documentary review"
H, U, CF = "high_confidence", "unresolved", "conflicting"
EMP, CONFLICT = "verified_employer_found", "conflicting_sources"
EARLY, OPEN = "documented_prewar", "temporal_relation_uncertain"
FELIX, REIFKIND, REIFMAN, ARTHUR = 38719, 38733, 38734, 38801
FELIX_MATCH = "The indexed Reichman is retained; the scholarly and institutional sources use Felix Reichmann and document the librarian's named wartime OSS assignment and earlier bookselling career."
FELIX_TIME = "Edelman dates partnership to 1926; the Austrian provenance lexicon, citing the Vienna commercial register, dates admission as a partner to 1927. The dates are not silently reconciled. Both document the earlier involvement and loss of control in 1938."
REIFKIND_MATCH = "The unusual exact name appears in both wartime Library of Congress reports and in the Army record, which agrees on the nonshared protected field and independently dates military intake."
REIFKIND_TIME = "The 1944 report expressly lists staff who left the Library to enter U.S. armed service. The Army match dates April 1943 intake, but the Library appointment and separation dates, specific job title and OSS appointment date are not stated."
REIFMAN_MATCH = "The official 1948 Senate chronology names the economist and his successive price-administration, Army and OSS roles. The Foreign Service Journal independently identifies the same name, Michigan education and wartime OSS work."
OPA_TIME = "The 1948 résumé calls the whole June 1941–October 1942 job Office of Price Administration. The National Archives dates that formal title to 28 August 1941, after the Office of Price Administration and Civilian Supply. The earlier appointment papers have not been located; the source wording and reported span are retained, not treated as two documented appointments."
ARTHUR_MATCH = "The exact-name Army match and indexed technical grade align with the National Park Service interview-based history and the CIA biography's expanded name Arthur Frederick Reinhardt, Air Corps training and subsequent OSS recruitment."
ARTHUR_TIME = "Army intake is recorded in November 1943. The National Park Service identifies Scott Field as his communications school and describes subsequent OSS recruitment. Neither source fixes the school reporting date."

CASES = {
    38716:("Edward T Reichelt","Sgt",U,ARCHIVE,("army",),
           "No exact-field Army hit; the rank and name alone do not identify previous work.",
           "Read the original service field, branch and previous-employment section."),
    38717:("Jack Reichenstein","Pfc",CF,CONFLICT,("army",),
           "The exact-field Army candidate has a substantively different name; neither its dates nor its work code is assigned to this person.",
           "Compare the original jacket, protected field and branch before accepting any Army candidate."),
    38718:("William L Reichle","T-5",H,TEMPORAL,("army","code-172","timeline"),
           "Exact Army intake in May 1942 predates formal OSS, not COI. The card identifies a general farm-hand category, not a farm or the significance of the French c note.",
           "Find the named farm, first unit, and complete annotation or citation in the original file."),
    FELIX:("Felix Reichman","Caf-11",H,EMP,("edelman","provenance","vienna"),
           FELIX_MATCH+" The dates of his early partnership remain discrepant.",
           "Verify the 1926–1927 partnership against the commercial register and date his exact Army-to-OSS transfer and Philadelphia library separation."),
    38720:("Edward M Reichmuth","Pvt",U,ARCHIVE,("army",),
           "No exact-field Army match and no independently matched employer among similar spellings.",
           "Check the original field, career statement and initial military appointment."),
    38721:("Phoebe L Reichner","Caf-4",U,ARCHIVE,(),
           "The civilian grade does not establish an occupation or a bridge to similarly named biographies.",
           "Verify the full signed name, appointment and earliest local employment."),
    38722:("Andrew G Reid Jr.","T-3",CF,CONFLICT,("army",),
           "The exact-field Army record is under a substantively different name; the Record note does not explain the difference.",
           "Compare original identifiers and full name with suffix before using either identity or any occupational result."),
    38723:("Gordon S Reid","",U,ARCHIVE,(),
           "An unranked common-name result does not independently establish this person's prewar job or service.",
           "Find two identifiers in the original personnel record and check contemporary civilian sources."),
    38724:("Lesta L Reid","Caf-4",U,ARCHIVE,(),
           "The printed spelling and civilian grade are not evidence of an employer.",
           "Check signed prior work and any source-documented alternate surname."),
    38725:("Lucille M Reid","Caf-7",U,ARCHIVE,(),
           "Charged is retained exactly as printed. An unclipped record is needed to interpret it; it is not treated as a job, accusation or biographical fact.",
           "Locate the referenced personnel paperwork and signed civilian appointment."),
    38726:("Marne F Reid","Pfc",H,TEMPORAL,("army","code-174","timeline"),
           "Exact December 1941 Army intake predates formal OSS but not COI. The structural and ornamental metalwork category does not identify a firm or earlier job title.",
           "Find the named fabricator and original Army and OSS reporting orders."),
    38727:("Peter C Reid","1st Lt.",U,ARCHIVE,("army",),
           "The optional padded comparison has no Army hit; officer namesakes are not interchangeable.",
           "Check the original commission, military branch and signed prior work."),
    38728:("Roberta J Reid","Caf-2",U,ARCHIVE,(),
           "The civilian grade does not establish a named office or locally corroborated employer.",
           "Locate the original appointment and an independent prior work statement."),
    38729:("William S Reid","Lt Col",U,ARCHIVE,(),
           "A common name and lieutenant-colonel grade alone are insufficient to resolve a named prior employer or military candidate.",
           "Check the signed commission and another identifier before accepting prior work."),
    38730:("James A Reidler Jr.","T-4",U,ARCHIVE,("army",),
           "The exact-field Army comparison found no card for this filing. The suffix is retained without adopting similar-name careers.",
           "Check the protected field, branch and original work declaration."),
    38731:("Joseph P Reidy","",U,ARCHIVE,(),
           "An unranked common-name filing has no independently corroborated employer, branch or civilian appointment.",
           "Find full signed identity and contemporary local corroboration."),
    38732:("Michael J Reidy","Caf-5",U,ARCHIVE,(),
           "The grade and middle initial do not independently identify one candidate or a named preceding agency.",
           "Retrieve the original appointment and exact earlier office."),
    REIFKIND:("Bertram Reifkind","S/Sgt",H,EMP,("loc44","loc45","army","code-171"),
             REIFKIND_MATCH+" The earlier staff roll documents departure from the Library into military service.",
             "Use the Library staff file to date the appointment, title and separation; seek the original Army-to-OSS orders."),
    REIFMAN:("Alfred Reifman","Capt",H,EMP,("senate","afsa","opa-history"),
             REIFMAN_MATCH+" The OPA dates use the Senate résumé's retrospective naming.",
             "Find Michigan commencement records and the June 1941 appointment papers to verify the original agency name and hiring date."),
    38735:("John Reifsnider","Caf-12",U,ARCHIVE,(),
           "The civilian grade does not establish a former employer; similar names are not joined.",
           "Find the signed prior employment and dated civilian appointment."),
    38736:("Anita R Reilly","",U,ARCHIVE,(),
           "The unranked, common-name record has no authenticated link to prospective employers.",
           "Obtain another identifier and the original appointment before assigning prior work."),
    38737:("Gordon E Reilly","T-5",H,TEMPORAL,("army","code-171"),
           "An exact April 1943 Army match gives a purchasing-agents and buyers category, not a company or first OSS date.",
           "Find the named company and recorded first Army posting or transfer."),
    38738:("John J Reilly","Pvt",U,ARCHIVE,("army","timeline"),
           "The seven-digit padded name lead carries an October 25, 1945 Army date, after OSS dissolution. It is not published as an earlier role. The also pos note is unexpanded.",
           "Verify the complete note and original wartime service records rather than backdating the later Army candidate."),
    38739:("Judith C Reilly","Caf-4",U,ARCHIVE,(),
           "Neither the civilian grade nor the clipped British A note corroborates nationality, British Army service or employment.",
           "Read the full annotation and original appointment before assigning an earlier agency."),
    38740:("Richard W Reilly","T-5",H,TEMPORAL,("army","code-304"),
           "The nonshared protected field and given and family names agree; the Army card omits the indexed middle initial. Its January 1944 intake and student category remain qualified and identify no school.",
           "Find the signed education record and middle name; document military and OSS dates separately."),
    38741:("Richard K Reilly","Pvt",CF,CONFLICT,("army",),
           "The exact-field Army candidate carries a substantively different name; Richard W. Reilly's adjacent filing is not combined with this one.",
           "Check the original protected field and signed identity rather than borrowing either other candidate's employment."),
    38742:("George Reim","Cpl",H,TEMPORAL,("army","code-170","timeline"),
           "The exact February 1942 Army card predates formal OSS but not COI. Its actors category does not establish a production company, stage name or particular engagement.",
           "Seek a named production, theatre employer and original first orders."),
    38743:("Charles F Reimer","S/Sgt",H,TEMPORAL,("army","code-175"),
           "The exact February 1943 Army record gives a surveying field-crew category. It does not establish a company or professional surveyor qualification.",
           "Find a named surveying employer and the initial Army and OSS assignments."),
    38744:("Clarence Reimer","CM 1/C",U,ARCHIVE,("army",),
           "The padded-field Army candidate has a different name. Neither its chronology nor its code is attributed, and the indexed rating is not expanded.",
           "Verify the service branch, rating and original earlier employment in the signed jacket."),
    38745:("William W Rein","Sgt",U,ARCHIVE,(),
           "No independent identifier connects an earlier civilian career to this sergeant.",
           "Check the full name and original appointment rather than transferring a similar biography."),
    38746:("Albert C Reinert","Capt",U,ARCHIVE,(),
           "The Record notation does not identify an earlier workplace or match an officer independently.",
           "Obtain the referenced papers, commission and named prior employment."),
    ARTHUR:("Arthur F Reinhardt","T-5",H,"completed",("army","cia","nps","code-304"),
            ARTHUR_MATCH+" The CIA biography also distinguishes documented work on a neighboring dairy farm from the family-farm upbringing.",
            "Seek a named dairy farm or school in signed earlier documents if available; keep the established Air Corps-to-OSS pathway separate."),
}
NOTES={38718:"French c",38719:"French c",38722:"Record",38725:"Charged",38733:"certificat",
       38738:"also pos",38739:"British A",38746:"Record",ARTHUR:"extract fr"}
OLD={38717:CONFLICT,38722:CONFLICT,38741:CONFLICT,FELIX:EMP,REIFMAN:EMP,ARTHUR:"completed"}
OLD_N={38718:19,38746:5,ARTHUR:6}
ARMY={
    38718:("1942-05-12","316","Farm hands, general farms",172),
    38726:("1941-12-19","484","Structural- and ornamental-metal workers",174),
    REIFKIND:("1943-04-28","137","Stenographers and typists",171),
    38737:("1943-04-08","091","Purchasing agents and buyers, not elsewhere classified",171),
    38740:("1944-01-18","992","Students",304),
    38742:("1942-02-07","002","Actors and actresses",170),
    38743:("1943-02-10","787","Chainmen, rodmen, and axmen, surveying",175),
    ARTHUR:("1943-11-17","992","Students",304),
}
PADS={38727,38738,38744}
NO_HITS={38716,38720,38727,38730}
NONEXACT={
    38717:("name_conflict","130542","999","enlistment"),
    38722:("name_conflict","280541","444","enlistment"),
    38738:("name_agrees","251045","164","enlistment"),
    38741:("name_conflict","280744","992","enlistment"),
    38744:("name_conflict","060440","000","enlistment"),
}


def verify_inputs(db,archive):
    rows=db.execute("""SELECT source_page*100+source_row_number,display_name,COALESCE(rank_raw,''),
                       COALESCE(notes_raw,''),archive_location FROM source_records WHERE box_number=? ORDER BY 1""",(BOX,)).fetchall()
    if rows != [(k,v[0],v[1],NOTES.get(k,""),LOC) for k,v in CASES.items()]:
        raise ValueError("Recheck the printed Box 638 rows.")
    matches={100*m["page"]+m["row"]:m for m in compare(db,archive,387,388,True,True)["rows"]
             if 100*m["page"]+m["row"] in CASES}
    expected={k:("surname_given_only" if k==38740 else "name_agrees",
                 datetime.fromisoformat(day).strftime("%d%m%y"),code,"enlistment")
              for k,(day,code,_,_) in ARMY.items()}|NONEXACT
    if set(matches)!=set(expected)|NO_HITS:
        raise ValueError("Recheck which Box 638 fields can be compared.")
    for k,m in matches.items():
        actual=[(r["name_alignment"],r["army_entry_date_code"],r["civilian_occupation_code"],r["private_card_context"]["layout"])
                for r in m["matches"]]
        kind="seven_digit_zero_padded_lead" if k in PADS else "exact_eight_digit"
        if (m["comparison_basis"],m["shared_identifier"],actual)!=(kind,False,[expected[k]] if k in expected else []):
            raise ValueError(f"Recheck Army comparison at {k//100}/{k%100}.")


def roles(k):
    if k==FELIX:
        return [
            result("vienna","University of Vienna","Doctoral student in art history","student","high",B,
                   "Documented university study in 1919–1923 and doctorate in 1923",EARLY,
                   "The University of Vienna biography records earlier art-history studies and a 1923 doctorate.",
                   "This is education, not university employment.",("vienna","edelman"),start="1919",end="1923",
                   location=("Vienna",None,"Austria")),
            result("chicago","University of Chicago","Graduate student in library science","student","high",B,
                   "Studied over three summers; master's degree in 1942",EARLY,
                   "The university biography and Edelman's chronology record Reichmann's library-science studies in Chicago and his 1942 degree.",
                   "University study is distinct from the concurrent Landis Valley position; Chicago is not an employer.",
                   ("edelman","vienna"),end="1942",location=("Chicago","Illinois","United States")),
            result("olschki","Leo Olschki & Co.","Bookselling internship or training affiliation","professional_affiliation","medium",C,
                   "After his studies, before the Vienna partnership",EARLY,
                   "Edelman describes earlier bookselling internships and identifies an association with Leo Olschki & Co. in Florence.",
                   "The source does not establish pay, title, contract or exact dates.",("edelman",),
                   location=("Florence",None,"Italy")),
        ]
    if k==REIFMAN:
        return [result("michigan","University of Michigan","Undergraduate and master's student","student","high",B,
                       "Degrees reported before wartime service; exact graduation years unknown",EARLY,
                       "The Foreign Service Journal names the University of Michigan for Reifman's undergraduate and master's degrees. The Senate chronology independently records the degrees.",
                       "Neither source puts him on the university payroll or dates both graduations. This is earlier education, not employment.",
                       ("afsa","senate"),location=("Ann Arbor","Michigan","United States"))]
    if k==ARTHUR:
        return [
            result(None,None,"Dairy-farm worker","employment","high",A,
                   "Reported during his school years, before 1943 Army entry",EARLY,
                   "The CIA biography reports that Reinhardt worked on a neighboring dairy farm while completing school.",
                   "The neighboring farm is distinct from his family's farm. No proprietor, exact term, wage or uniquely last civilian employer is identified.",
                   ("cia",),("nps","army"),field="unnamed"),
            result(None,None,"High-school student","student","high",A,
                   "Graduated in 1943 before joining the Air Corps",EARLY,
                   "The CIA and National Park Service both date Reinhardt's high-school graduation to 1943, before Army service.",
                   "The school is not named and this status is not an employer.",("cia","nps"),("army","code-304"),end="1943"),
        ]
    if k not in ARMY:
        return []
    day,code,label,image=ARMY[k]
    early=k in (38718,38726,38742)
    same_name="The exact-name Army match" if k!=38740 else "The protected-field match with agreeing given and family names"
    ret=[
        result("army","U.S. Army","Army intake (unit unknown)","military_assignment","high" if early else "medium",A,
               "Exact recorded date",EARLY if early else OPEN,f"{same_name} records Army intake on {day}.",
               "The date precedes formal OSS, not COI; it does not establish a first unit or direct transfer." if early else
               "This is an Army intake date, not a dated OSS transfer. The Army card lacks the indexed middle initial." if k==38740 else
               "The Army card does not give the first OSS date or establish a direct transfer.",
               ("army","tech"),("timeline",) if early else (),start=day),
        result(None,None,label+" (Army civilian category)","student" if code=="992" else "unknown","medium",A,
               "Category at Army intake; civilian dates unknown",EARLY if early else OPEN,
               f"The Army card records civilian category {code}: {label}.",
               "This category does not name an employer, school, worksite, job dates or specific duties.",
               ("army",f"code-{image}")),
    ]
    if k==REIFKIND:
        ret.insert(0,result("loc","Library of Congress","Staff member, Division of Books for the Adult Blind",
            "employment","high",A,"Named as leaving the Library for U.S. military service by the end of fiscal 1944","explicit_immediate",
            "The Library of Congress names Bertram Reifkind in its Division of Books for the Adult Blind among employees who left to enter U.S. armed service.",
            REIFKIND_TIME,("loc44","loc45"),("army",),last=True,field="named"))
    return ret


def documents(p,page):
    idx,army,tech,codes=official()
    first,last=(16,46) if page==387 else (1,1)
    docs=[dict(index_doc(idx,p,page,first,BOX),locator=f"Printed p. {page}, rows {first}–{last}; Box 638; protected fields withheld"),
          dict(army,key=p+"army",locator=f"Printed p. {page}; Box 638 reviewed protected-field comparisons"),
          dict(tech,key=p+"tech",locator="Physical images 44–46; standard enlistment fields and occupation layout")]
    for image in sorted({v[3] for k,v in ARMY.items() if k//100==page}):
        docs.append(dict(codes,key=p+f"code-{image}",stable_url=codes["stable_url"]+f"#page={image}",locator=f"Physical Army civilian-codebook image {image}"))
    if page==387:
        specs=[
            ("timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,"July 1941 COI; June 1942 OSS; October 1945 dissolution",A),
            ("edelman","https://geschichtegesichtet.univie.ac.at/data/Edelman.pdf","Felix Reichmann (1899–1987): Scholar, bookseller and librarian in Europe and the United States",
             "Hendrik Edelman","University of Vienna",None,"Physical images 1–2; Vienna partnership account, Florence association, Chicago degree, and U.S. wartime sequence",C),
            ("provenance","https://www.lexikon-provenienzforschung.org/reichmann-alois-buch-und-antiquariatshandlung",
             "Reichmann, Alois, Buch- und Antiquariatshandlung",None,"Lexikon Provenienzforschung, Austria",None,
             "Company chronology and commercial-register reference WStLA, MA 8, A13, 75a; 1927 admission to the partnership",B),
            ("vienna","https://geschichtegesichtet.univie.ac.at/f_reichmann.html","Felix Reichmann",None,"University of Vienna",None,
             "Study and doctoral chronology; Chicago library science and subsequent Philadelphia employment",B),
            ("loc44","https://tile.loc.gov/storage-services/service/gdc/scd0002/0014/00142142041/00142142041.pdf#page=147",
             "Annual Report of the Librarian of Congress for the Fiscal Year Ended June 30, 1944",
             "Library of Congress","U.S. Government Printing Office","1945",
             "Appendix III, printed pp. 142 and 146 (physical images 143 and 147); staff leaving to enter armed service, Reifkind's division on p. 146",A),
            ("loc45","https://tile.loc.gov/storage-services/service/gdc/scd0002/0000/00000738657/0000738657.pdf#page=206",
             "Annual Report of the Librarian of Congress, 1945","Library of Congress","U.S. Government Printing Office","1946",
             "Appendix XIV, printed p. 206; Reifkind and his Library division, wartime staff roll",A),
            ("senate","https://www.govinfo.gov/content/pkg/GPO-CRECB-1948-pt2/pdf/GPO-CRECB-1948-pt2-16.pdf#page=67",
             "Congressional Record, Senate: economic cooperation staff biographies","United States Senate","Government Publishing Office","1948",
             "Physical image 67, printed p. 2674, right column; Reifman degrees and employment chronology",A),
            ("afsa","https://afsa.org/sites/default/files/fsj-2015-01-02-january-february.pdf#page=82",
             "Alfred Reifman obituary",None,"The Foreign Service Journal","2015-01",
             "Physical image 82, In Memory; Michigan undergraduate and master's degrees, wartime context",B),
            ("opa-history","https://www.archives.gov/research/guide-fed-records/groups/188.html",
             "Records of the Office of Price Administration","National Archives","National Archives",None,
             "RG 188.1, administrative history: predecessor office and EO 8875 of 28 August 1941; context only",A),
        ]
    else:
        specs=[
            ("cia","https://www.cia.gov/stories/story/spy-sites-footprints-in-the-forest/",
             "Spy Sites: Footprints in the Forest","Central Intelligence Agency","Central Intelligence Agency",None,
             "For the Love of a Park: The Legacy of Art Reinhardt; neighboring dairy farm, school and Army chronology",A),
            ("nps","https://www.nps.gov/articles/instructing-for-dangerous-missions.htm",
             "Instructing for Dangerous Missions","John Whiteclay Chambers II","National Park Service",None,
             "Recruiting Radio Operators for the OSS, Reinhardt biographical paragraph and note 174; Scott Field and recruitment chronology",A),
        ]
    docs.extend(source(p+k,*args) for k,*args in specs)
    return docs


def correct_earlier(db,b):
    specs=[
        (FELIX_OLD,387,"reichmann-bookstore-b794","1ead791a-5421-5237-af80-355b947dc3a8",
         dict(start_date=None,date_precision="Sources date partnership to 1926 or 1927; lost control in 1938"),
         FELIX_TIME,"Felix Reichmann was a partner in the Vienna family bookselling and antiquarian firm. Sources disagree on the partnership start year.",
         FELIX_MATCH,("edelman","provenance"),()),
        (REIFMAN_OLD,387,"reifman-opa-b795","a37403a5-5878-511c-9413-dd7054848aa0",
         dict(date_precision="June 1941–October 1942, as reported in the retrospective Senate chronology"),
         OPA_TIME,"The Senate résumé lists Alfred Reifman as an economist in price administration from June 1941 to October 1942, before Army service.",
         REIFMAN_MATCH,("senate",),("opa-history",)),
        (ARTHUR_OLD,388,"arthur-reinhardt-army-air-corps","27378252-f855-504f-b916-d3fb6fb40fd0",
         dict(date_precision="Army intake recorded November 1943; Scott Field communications course before 1944 OSS recruitment"),
         ARTHUR_TIME,"The Army Air Corps communications school at Scott Field was Reinhardt's documented assignment before OSS recruited him.",
         ARTHUR_MATCH,("nps","cia"),("army",)),
    ]
    for path,page,key,oid,fields,note,text,identity,support,context in specs:
        old=json.loads(path.read_text(encoding="utf-8"))
        a=next(a for a in old["affiliations"] if a["key"]==key)
        b["organizations"].append(existing_org(db,a["organization_key"],oid))
        b["affiliations"].append(dict(a,research_notes=note,**fields))
        c=next(c for c in old["claims"] if c.get("affiliation_key")==key)
        prefix=P+str(page)+"-"
        b["claims"].append(dict(c,claim_text=text,evidence_excerpt=None,evidence_paraphrase=text,
            identity_match_assessment=identity,temporal_assessment=note,match_notes=note,
            sources=[dict(source_key=prefix+k) for k in support]+
                    [dict(source_key=prefix+k,support_type="context_only") for k in context]))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    verify_inputs(db,archive)
    b={k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    for page in (387,388):
        prefix=P+str(page)+"-"
        orgs=[existing_org(db,prefix+"army",ARMY_ID)]
        if page==387:
            for key,oid in (("loc","11a2ad2b-e917-5a2a-abe3-9c391b43a51a"),
                            ("michigan","4ee8a858-3cd1-5a2d-94a7-0d3c7a3fdb3a"),
                            ("chicago","f2c878b0-ee44-573d-ab30-7e4282bc85e5")):
                orgs.append(existing_org(db,prefix+key,oid))
            orgs.extend([
                dict(key=prefix+"vienna",canonical_name="University of Vienna",historical_name="Universität Wien",
                     organization_type="university",sector="academia_and_research",city="Vienna",country="Austria"),
                dict(key=prefix+"olschki",canonical_name="Leo Olschki & Co. (Florence)",historical_name="Leo Olschki & Co.",
                     organization_type="publisher and bookseller",sector="journalism_and_media",city="Florence",country="Italy",
                     normalization_notes="Retains the firm name as used in Edelman's account. The training affiliation is not a documented job contract."),
            ])
        cases={k%100:(name,BOX,OLD.get(k,ARCHIVE),OLD_N.get(k,3),identity,status,None,note,
                      "Box 638: "+follow,refs,roles(k))
               for k,(name,_,identity,status,refs,note,follow) in CASES.items() if k//100==page}
        part=assemble(db,started,completed,documents(prefix,page),orgs,cases,prefix=prefix,reviewer=REVIEWER,page=page)
        for a in part["research_attempts"]:
            k=100*page+int(a["key"].rsplit("-",1)[1])
            name,_,_,_,refs,note,_=CASES[k]
            detail="; ".join(refs) if refs else "printed index and prior candidate assessment"
            a.update(query_text=f'Box 638 documentary review: "{name}"; {detail}',query_variant_type="box638_documentary_review",
                     rejection_reasons=note,candidate_sources_rejected=int(k in NONEXACT))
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
