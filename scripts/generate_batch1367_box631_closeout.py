"""Box 631: verify a securities career and separate look-alike service histories."""
from __future__ import annotations

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import re
import sqlite3
import subprocess

from oss_research.evidence import EvidenceBundle
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, IDENTITY, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, PAGE, BOX, LOC = "2026-12-05", 383, 631, "230/86/39/02"
P = "b1367-box631-"
OUT = ROOT / f"research/evidence-box631-closeout_batch-1367_{DATE}.json"
OLD = ROOT / "research/evidence-page383-rago-ramirez-review_batch-786_2026-10-13.json"
REVIEWER = "Before OSS: Box 631 documentary review"
JOSEPH, MILTON, RAINEY, RAIVIO, JOE, MICHAEL, RALPH, RAMBIN = 4,5,9,12,13,14,18,22
H,U,CONF = "high_confidence","unresolved","confirmed"
VERIFIED = "verified_employer_found"
EARLY,OPEN = "documented_prewar","temporal_relation_uncertain"
FSJ = "https://afsa.org/sites/default/files/fsj-1944-12-december_0.pdf#page=42"
MERGER = "https://fraser.stlouisfed.org/files/docs/publications/monthlybanknews/monthlybanknews_19350415.pdf#page=2"
CHRONICLE = "https://fraser.stlouisfed.org/files/docs/publications/cfc/cfc_19571107.pdf#page=5"
ROLL85 = "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/directors-microfilm-roll-list.pdf#page=122"
COMMEND = "https://documents2.theblackvault.com/documents-5/OSS/Hayden_Sterling_Hamilton_John_Capt.pdf#page=62"
JOE_OBIT = "https://www.colonialchapel.com/obituaries/joe-rajacic"
BABAC = "https://www.mod.gov.rs/eng/11747/ministar-vulin-na-promociji-knjige-srbi-americki-ratni-heroji-11747"
RAIC_MATCH = ("The uncommon exact name appears in the OSS director's correspondence index and in a contemporary "
              "Foreign Service military-service roster as Navy. The 1935 company notice names the same person at "
              "Harris, Upham & Co.; the independent 1957 trade profile links both the firm and 1941 Navy entry.")
JOE_MATCH = ("The original 25 April 1945 Allied commendation agrees on the indexed name and complete protected field "
             "and identifies Joe Rajacic as U.S. Navy personnel. His obituary independently confirms both Navy and OSS "
             "service. His chronology is not Michael Rajacich's.")

CASES = {
    2: ("Maurice T Ragsdale","P-5",H,TEMPORAL,("army-data","code-170"),
        "Exact name and private field agree with the July 1942 Army intake and its authors, editors and reporters category. The code does not identify a publication or a specific role.",
        "Seek a signed wartime transfer and dated press or publishing work record."),
    3: ("Charles E Rahn","M/Sgt",H,TEMPORAL,("army-data","code-171"),
        "Exact private field and name match July 1942 Army entry. The general industry-clerk classification does not establish a workplace or named employer.",
        "Find the original employment statement, first military unit and OSS appointment."),
    JOSEPH: ("Joseph L Raichle","Lt. Cmdr",H,VERIFIED,("roll-85","foreign-service","merger","chronicle","timeline"),
        RAIC_MATCH+" The nearby Milton Raichle filing and the earlier Joe L. naval name are not used for this biography.",
        "Inspect OSS roll 85, A-8, files 234–246, and the Navy duty orders. Establish precise transfer chronology and whether there was a separate intervening assignment."),
    MILTON: ("Milton E Raichle","Cpl",H,TEMPORAL,("army-data","code-172"),
        "Exact private field and name match February 1943 Army entry. The Army describes nonconsumer sales, not an employer or an association with Joseph L. Raichle.",
        "Find the actual sales organization and early wartime orders from this separate person's jacket."),
    6: ("Renato Raimondi","",U,ARCHIVE,(),
        "The clipped Polish Ar note is as printed. Same-name and translated searches do not establish which Allied organization, if any, the note denotes or identify his earlier career.",
        "Inspect the complete original note and signed appointment before choosing a Polish, Italian or other Allied record."),
    7: ("Alice L Raine","",U,ARCHIVE,(),
        "A Minneapolis census namesake is a location lead, not a bridge to this unranked filer. No candidate employer or household inference is accepted.",
        "Get a full signed identity, appointment date and locality, then check relevant dated census or directory records."),
    8: ("Richard F Rainer","Maj",U,ARCHIVE,(),
        "The Also Ann note is incomplete and preserved literally. Same-name military results do not confirm the as-filed officer and do not establish an alias or employer.",
        "Find the full cross-reference, commission and first OSS posting."),
    RAINEY: ("Archie B Rainey","Sgt",H,TEMPORAL,("army-data","code-170"),
        "The exact Army record gives July 1942 Enlisted Reserve Corps intake and an actors-and-actresses code. It does not identify a production, employer or activation date.",
        "Seek the acting employer or company, actual active-duty orders and the first OSS appointment."),
    10: ("John Raiss","Lt. Col",U,ARCHIVE,(),
        "The exact or variant name leads do not establish an earlier occupation, branch or officer appointment for this filing.",
        "Find the full name and original rank chronology, then compare distinct identifiers against namesakes."),
    11: ("James B Raiter","Pvt",U,ARCHIVE,("army-data",),
        "The bounded exact-field Army search returned no match. Same-surname leads do not supply a second corroborating identifier.",
        "Check the original protected field, military branch and dated hiring record."),
    RAIVIO: ("Matti Raivio","T/5",H,TEMPORAL,("army-data","code-174","fis"),
        "The exact Army match gives May 1943 intake and a broad driver category. No independent bridge ties this record to the Finnish skiing namesake.",
        "Find the employing carrier or business, first unit and dated OSS order."),
    JOE: ("Joe Rajacic","",CONF,ARCHIVE,("joe-commendation","joe-obit","army-data"),
        JOE_MATCH+" The Army padded-field no-hit is not disconfirming evidence for the positively matched naval filing.",
        "Find the earlier Navy muster, enlistment and OSS orders; do not assume the April 1945 date was when he entered Navy or OSS."),
    MICHAEL: ("Michael Rajacich","1st Lt",H,ARCHIVE,("michael-nara","michael-dvids","babac"),
        "An official NARA record and the Department of Defense account identify Michael Rajacich in wartime or postwar service. His Army and OSS association is distinct from Joe's Navy identity. A cited biographical page in Babac is a follow-up, not verified evidence of pre-OSS schooling, mining or government work.",
        "Inspect Dušan Babac, Serbs, American War Heroes (2017), p. 282; compare any pre-service details with original school, employer or military records."),
    15: ("Robert Rajacich","Cpl",U,ARCHIVE,(),
        "The printed given name and grade differ from the locally adjacent Rajacich and Rajacic filings. Shared surname alone does not establish a personal or work connection.",
        "Find the individual signed identity and earlier work papers, without inheriting dates or assignments from nearby profiles."),
    16: ("Hardy L Raley","Sgt",U,ARCHIVE,("army-data",),
        "The exact-field Army comparison returned no match. Cemetery and common name leads do not link to the filed sergeant.",
        "Verify branch and original identifier from signed service papers before deciding among name leads."),
    17: ("Mary S Raley","CAF-4",U,ARCHIVE,(),
        "Neither the grade nor the accessible civilian namesakes identify a dated earlier employer.",
        "Find the signed appointment and application with prior employer and locality."),
    RALPH: ("Vincent P Ralph","",U,IDENTITY,("army-data",),
        "The optional padded field yields a substantive Army name disagreement. This is not evidence against the printed identity or an established earlier role. The French note is left literal.",
        "Seek the original French-language identity and full reference; do not assume foreign nationality from the note."),
    19: ("William F. W. Ram","Pfc",U,ARCHIVE,(),
        "The initials, punctuation and clipped Also Par are as printed. The note does not identify an alias, relative or employer.",
        "Locate the complete cross-reference, signed name and wartime work record."),
    20: ("Waitman M Ramage","Pfc",U,ARCHIVE,("army-data",),
        "The exact-field comparison did not match an Army card. Similar given names and family-history records do not establish identity or earlier occupation.",
        "Confirm the first assignment and actual civilian workplace in the personnel file."),
    21: ("Ralph L Ramberg","1st Lt",U,ARCHIVE,("army-data",),
        "The Army padded lead returned no record. Wartime officers with a similar surname or different initials are not substituted.",
        "Find the officer appointment, branch and date before comparing duty or employment."),
    RAMBIN: ("Floyd B Rambin","",H,TEMPORAL,("army-data","code-172","timeline"),
        "The exact Army record gives January 1942 entry, earlier than the formal OSS but after COI formation, and a general-farm-hand classification without a named employer.",
        "Find initial military unit, a named farm if any, and the first assignment to COI or OSS."),
    23: ("Emile D Ramel","CAF-9",U,ARCHIVE,(),
        "Accessible French and English near-names did not establish wartime identity or an earlier employer. The grade is not an occupation.",
        "Find the original full name, locality and signed employer details, with alternative spellings used only as query leads."),
    24: ("Angelo Ramirez","Cpl",U,ARCHIVE,("army-data",),
        "The exact protected-field Army comparison returned no match. The common surname and corporal grade do not distinguish similarly named candidates.",
        "Inspect signed identity and first unit, then corroborate any pre-service role with dated sources."),
}
NOTES={6:"Polish Ar",8:"Also Ann",18:"French",19:"Also Par"}
ENTRY,RESERVE="enlistment","enlisted_reserve_corps"
M,X="name_agrees","name_conflict"
MATCH={
    2:(M,"170742","006",ENTRY),3:(M,"070742","118",ENTRY),5:(M,"230243","185",ENTRY),
    9:(M,"250742","002",RESERVE),12:(M,"100543","736",ENTRY),18:(X,"200639","040",ENTRY),
    22:(M,"090142","316",ENTRY),
}
ARMY={
    2:("1942-07-17","Authors, editors, and reporters",170),3:("1942-07-07","General industry clerks",171),
    5:("1943-02-23","Salespersons and sales agents, except to consumers",172),
    9:("1942-07-25","Actors and actresses",170),12:("1943-05-10","Chauffeurs and drivers, including bus, taxi, truck and tractor",174),
    22:("1942-01-09","Farm hands, general farms",172),
}
PADDING={13,14,18,21}
NO_HITS={11,13,14,16,20,21,24}


def verify_inputs(db,archive,commendation):
    actual=db.execute("""SELECT source_page,source_row_number,display_name,COALESCE(rank_raw,''),COALESCE(notes_raw,'')
                         FROM source_records WHERE box_number=? AND archive_location=? ORDER BY 1,2""",(BOX,LOC)).fetchall()
    if actual!=[(PAGE,r,v[0],v[1],NOTES.get(r,"")) for r,v in CASES.items()]:
        raise ValueError("Recheck Box 631 printed bounds, row values and notes.")
    candidates={v["row"]:v for v in compare(db,archive,PAGE,PAGE,True,True)["rows"] if v["row"] in CASES}
    if set(candidates)!=set(MATCH)|NO_HITS:
        raise ValueError("Recheck which Box 631 rows are comparable with the Army file.")
    for r,v in candidates.items():
        matches=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],
                  m["private_card_context"]["layout"]) for m in v["matches"]]
        basis="seven_digit_zero_padded_lead" if r in PADDING else "exact_eight_digit"
        if (v["comparison_basis"],v["shared_identifier"],matches)!=(basis,False,[MATCH[r]] if r in MATCH else []):
            raise ValueError(f"Recheck the Army textual evidence at p. 383 row {r}.")
    # The original scan has no text layer. Read only its separately rendered page 62.
    body=subprocess.check_output(["tesseract",str(commendation),"stdout","--psm","6"],text=True,stderr=subprocess.DEVNULL)
    line=next((s for s in body.splitlines() if re.search(r"Joe\s+Rajacic",s,re.I)),None)
    field,=db.execute("SELECT serial_number_normalized FROM source_records WHERE source_page=? AND source_row_number=?",(PAGE,JOE)).fetchone()
    digits=lambda text:re.sub(r"[^0-9]","",text)
    if not line or not re.search(r"US\s*N",line,re.I) or not digits(field or "") or digits(field or "") not in digits(line):
        raise ValueError("Recheck the full protected match privately on the original commendation image.")


def roles(r):
    if r==JOSEPH:
        return [
            result("harris","Harris, Upham & Co.","Denver office joint manager","employment","high",C,
              "Company merger effective 8 April 1935; departure reported in 1941","strongly_date_bounded",
              "The 1935 company notice names Joseph L. Raichle as joint manager of the merged firm's Denver office; the later industry profile places him at Harris-Upham until Navy entry in 1941.",
              "The joint management title is established at the time of the announcement, not necessarily throughout his tenure. This is his last documented civilian employer before the reported 1941 Navy entry.",
              ("merger","chronicle"),("roll-85","foreign-service"),start="1935-04",end="1941",last=True,field="named",
              location=("Denver","Colorado","United States")),
            result("boettcher","Boettcher-Newton & Company","Investment business; partner from 1929","employment","high",C,
              "Year precision; partnership reported 1929–1935",EARLY,
              "The trade biography reports that Raichle joined Boettcher-Newton in 1928 and was a partner from 1929 to 1935.",
              "The company merger notice confirms the contemporaneous firm and successor context. This partnership was with Boettcher-Newton, not Harris-Upham.",
              ("chronicle",),("merger",),start="1928",end="1935",field="named"),
            result("otis","Otis & Company","Early investment work","employment","medium",C,
              "Start year reported in 1926; title and exact departure unknown",EARLY,
              "The 1957 trade biography records that Raichle began his investment career at Otis & Company in 1926.",
              "The account does not state a job title. No earlier company role is inferred from the 1935 notice.",
              ("chronicle",),start="1926",field="named"),
            result("navy","Navy","U.S. Navy service","military_assignment","high",C,
              "Navy entry reported in 1941; independently listed as Navy on 7 November 1944",EARLY,
              "The career profile dates Raichle's Navy entry to 1941, and the 1944 Foreign Service roster independently identifies Joseph L. Raichle as serving in the Navy.",
              "This Navy service predates establishment of OSS. The OSS correspondence locator does not establish his joining date, a direct transfer or an intervening assignment.",
              ("chronicle","foreign-service"),("roll-85","timeline"),start="1941"),
        ]
    if r not in ARMY:
        return []
    day,label,image=ARMY[r]
    reserve=r==RAINEY
    org="Enlisted Reserve Corps" if reserve else "U.S. Army"
    strength="high" if r==RAMBIN else "medium"
    basis=EARLY if r==RAMBIN else OPEN
    context=("timeline",) if r==RAMBIN else ()
    return [
        result("reserve" if reserve else "army",org,"Army reserve entry (activation unknown)" if reserve else "Army enlistment (unit unknown)",
               "military_assignment",strength,A,"Exact enlistment or reserve date recorded on Army card",basis,
               f"The exact Army record gives {org} entry on {day}.",
               ("The date predates formal OSS creation but not COI. No COI affiliation, first OSS order or direct transfer follows from the card."
                if r==RAMBIN else "The record does not establish a direct transfer, first OSS date, or (for reserve entry) a separate activation."),
               ("army-data","tech"),context,start=day),
        result(None,None,label+" (Army civilian category)","unknown","medium",A,
               "Civilian category at Army intake; other dates unknown",basis,
               f"The matched Army card records civilian category {MATCH[r][2]}: {label}.",
               "The code does not identify a named employer, a precise job or dates of earlier employment.",
               ("army-data",f"code-{image}")),
    ]


def documents(prior):
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,P,PAGE,2,BOX),locator="Printed p. 383, rows 2–24; Box 631, location 230/86/39/02"),
        dict(army,key=P+"army-data",locator="Box 631 protected-field comparisons; exact fields withheld"),
        dict(tech,key=P+"tech",locator="Physical images 44–46, Army enlistment and reserve layouts"),
    ]
    for image in (170,171,172,174):
        docs.append(dict(codes,key=P+f"code-{image}",stable_url=codes["stable_url"]+f"#page={image}",locator=f"Physical codebook image {image}"))
    mapping={"nara-rajacich-b786":"michael-nara","dvids-rajacich-b786":"michael-dvids"}
    docs.extend(dict(d,key=P+mapping[d["key"]]) for d in prior["sources"] if d["key"] in mapping)
    specs=[
        ("joe-commendation",COMMEND,"Commendation, Headquarters Mediterranean Allied Air Forces",
         "John K. Cannon","U.S. Army; OSS personnel file facsimile (The Black Vault mirror)","1945-04-25",
             "PDF image 62 in the Sterling Hayden personnel file, Joe Rajacic, RM 3/c, U.S. Navy; protected field withheld",A),
        ("joe-obit",JOE_OBIT,"Joe Rajacic obituary",None,"Colonial Chapel Funeral Home","2007-08-09",
         "Biographical paragraph names both Navy and OSS service but gives no earlier dates or employer",C),
        ("merger",MERGER,"Harris, Upham & Co. and Boettcher, Newton & Co.: merger notice",
         "Harris, Upham & Co.; Boettcher, Newton & Co.","Monthly Bank News (FRASER, Federal Reserve Bank of St. Louis)","1935-04-15",
         "PDF image 2; Denver office joint managers and 8 April 1935 effective merger date",C),
        ("chronicle",CHRONICLE,"Five Partners for Boettcher & Co.",None,
         "Commercial and Financial Chronicle (FRASER, Federal Reserve Bank of St. Louis)","1957-11-07",
         "PDF image 5, Joseph L. Raichle's former firms and 1941 Navy entry",C),
        ("foreign-service",FSJ,"Foreign Service Officers and Employees Known to Be in the Military Service",None,
         "American Foreign Service Journal","1944-12",
         "Printed p. 684, PDF image 42, Joseph L. Raichle, Navy; list dated 7 November 1944",C),
        ("roll-85",ROLL85,"OSS Director's Office microfilm roll list",None,"National Archives",None,
         "PDF image 122, Roll 85 A-8, correspondence files 234–246, Joseph L. Raichle",A),
        ("timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
         "July 1941 COI and June 1942 OSS",A),
        ("babac",BABAC,"Promotion of Serbs, American War Heroes by Dušan Babac",
         None,"Ministry of Defence of the Republic of Serbia","2017",
         "Publication announcement; cited p. 282 not inspected, publication lead only",A),
        ("fis","https://www.fis-ski.com/DB/general/athlete-biography.html?competitorid=49714&sectorcode=CC",
         "Matti Raivio: athlete biography",None,"International Ski and Snowboard Federation",None,"Namesake lead; no wartime linkage",B),
    ]
    docs.extend(source(P+k,*args) for k,*args in specs)
    return docs


def build(db,archive,commendation,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes review.")
    db.execute("PRAGMA temp_store=MEMORY")
    verify_inputs(db,archive,commendation)
    prior=json.loads(OLD.read_text(encoding="utf-8"))
    orgs=[existing_org(db,P+"army",ARMY_ID),
          existing_org(db,P+"reserve","22e40bd6-d828-55e5-a17b-ea489758709a"),
          existing_org(db,P+"navy","3960fa8e-a551-56cf-8305-b2b9e4961b9d"),
          existing_org(db,P+"harris","acb55fc7-8a85-5013-9789-51b184112a6a"),
          dict(key=P+"boettcher",canonical_name="Boettcher, Newton & Co.",historical_name="Boettcher, Newton & Co.",
               aliases=["Boettcher-Newton & Company"],organization_type="securities and investment firm",sector="finance_and_banking",
               country="United States",normalization_notes="1935 notice distinguishes the predecessor partnership, the merged Harris-Upham business and the Boettcher & Co. business it corresponded with."),
          dict(key=P+"otis",canonical_name="Otis & Company",historical_name="Otis & Company",
               organization_type="investment firm",sector="finance_and_banking",country="United States",
               normalization_notes="Period business as described in Raichle's trade biography; not a similarly named manufacturing company.")]
    attempts={24:5}
    cases={r:(name,BOX,ARCHIVE,attempts.get(r,3),id_status,status,None,note,"Box 631: "+follow,refs,roles(r))
           for r,(name,_,id_status,status,refs,note,follow) in CASES.items()}
    b=assemble(db,started,completed,documents(prior),orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    for doc in b["sources"]:
        doc["access_date"]=DATE
    b["bundle_version"]=P+"v1"
    for a in b["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        name,_,_,_,refs,note,_=CASES[r]
        detail="; ".join(refs) if refs else "index, exact and variant names, military and dated civilian leads"
        a.update(query_text=f'Box 631 documentary review: "{name}"; {detail}',
                 query_variant_type="box631_documentary_review",research_notes=note,rejection_reasons=note,
                 candidate_sources_rejected=int(r in {6,7,8,10,11,12,15,16,18,19,20,21,23,24}))
        if r in {JOSEPH,JOE}:
            jo=r==JOE
            refs=("index","joe-commendation","joe-obit") if jo else ("index","roll-85","foreign-service","merger","chronicle")
            b["claims"].append(dict(key=P+("joe-identity" if jo else "raichle-identity"),person_id=a["person_id"],claim_type="identity",
                claim_text=("A 1945 military commendation confirms the indexed Joe Rajacic as U.S. Navy personnel in OSS service."
                            if jo else "The OSS correspondence index, wartime Navy roster and trade publications support the match to Joseph L. Raichle."),
                evidence_paraphrase=note,identity_match_assessment=note,match_notes=note,
                temporal_assessment=("The commendation shows the affiliation during OSS service, not the first Navy or OSS appointment."
                                     if jo else "The trade sources date earlier finance work and Navy entry without establishing the OSS transition."),
                source_quality=A,claim_confidence="confirmed" if jo else "high",publication_status="published",
                sources=[dict(source_key=P+s) for s in refs]))
    for u in b["person_updates"]:
        u["archival_review_priority"],u["manual_review_required"]=db.execute(
            "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",
            (u["person_id"],)).fetchone()
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--commendation-page",type=Path,required=True,help="Private raster of public Hayden file, image 62")
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.commendation_page,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
