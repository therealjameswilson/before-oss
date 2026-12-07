"""Review Box 774's documented postings, scoped namesakes, and date disagreements."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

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
from scripts.inspect_army_name_card_context import (
    ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, inspect_context,
)
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOCATION, DATE, P = 774, "230/86/42/01", "2026-12-07", "b1510-box774-"
OUT = ROOT / f"research/evidence-box774-closeout_batch-1510_{DATE}.json"
OLD = (
    "evidence-page465-lewis-v-thomas-to-allen-j-thompson-review_batch-950_2026-10-28.json",
    "evidence-page466-austin-h-thompson-to-james-l-thompson-review_batch-951_2026-10-28.json",
)
CONF, PROB, AMB, CON, CF, TEMP = (
    "confirmed", "probable", "ambiguous", "conflicting", "conflicting_sources", "needs_temporal_review",
)
PIN = {
    (465,42):("name_agrees","1942-10-26","157",ENTRY),
    (466,1):("name_agrees","1942-09-01","698",ENTRY),
    (466,5):("name_agrees","1938-10-07","530",ENTRY),
    (466,11):("name_agrees","1943-01-05","963",ENTRY),
    (466,15):("name_conflict","1943-02-16","788",ENTRY),
    (466,18):("name_agrees","1942-10-03","001",RES),
    (466,19):("name_agrees","1943-05-12","105",ENTRY),
    (466,21):("name_agrees","1942-07-20","721",ENTRY),
    (466,23):("name_agrees","1944-10-20","992",ENTRY),
}
HITS = {(465,41):1,(465,42):1,(465,45):2,(466,1):1,(466,2):2,(466,3):29,(466,4):16,
        (466,10):20,(466,11):4,(466,14):1,(466,18):1,(466,19):2,(466,26):35}
SATURATED = {(466,r) for r in (5,6,20,21,22,23,27)}
PRIOR_ATTEMPTS = {(466,24):6,(466,25):5,(466,26):5,(466,27):5}
OCCS = {
    (465,42):("harvey-w-thomasson",950,"Insurance salesmen"),
    (466,1):("austin-h-thompson",951,"Occupations in manufacture of radios and phonographs"),
    (466,11):("edwin-e-thompson",951,"Nonprocess occupations in manufacturing, not elsewhere classified"),
    (466,18):("granville-k-thompson",951,"Accountants and auditors"),
    (466,19):("harry-n-thompson",951,"General office clerks"),
    (466,21):("james-c-thompson",951,"Miners and mining-machine operators"),
    (466,23):("james-l-thompson",951,"Student"),
}
PAUL = ("The official Wisconsin roll and index establish Paul P Thomle's identity. Bolland names him as a private "
        "in the selected OSS roster in an account of recruiting among the Army's 99th Infantry Battalion. "
        "The battalion association's OSS memorial roll also names him, but does not "
        "specify his pre-transfer posting. Army service is the probable predecessor; a specific battalion and date "
        "remain qualified. The records identify no civilian employer.")
BEN = ("The two interviews describe a Yale-trained naval officer and OSS employee. Katz identifies the architect "
       "with the OSS Presentation Branch at the spring 1945 San Francisco conference. Both literal enlisted Army "
       "candidates disagree with the architect's documented birth year. The OSS index lacks a rank or identifier, "
       "so the architect remains the probable candidate, not a confirmed identity.")
BEN_TIME = ("The 1963 profile calls his OSS work postwar; Katz places the named architect at the San Francisco "
            "conference during spring 1945, before the end of the war. The 1992 interview connects his OSS "
            "assignment with Navy service and describes State Department work afterward. The accounts do not date "
            "the initial OSS assignment, determine his last Navy posting, or rule out a separate later assignment.")
FRANCES = ("The index prints Frances K Thompson; its protected field selects a card for Frank K Thompson. "
           "No signed record supports a first-name correction, identity merge or transfer of occupation. "
           "Frances M Thompson is a separate filing.")


def army_note(pos):
    _,date,_,layout = PIN[pos]
    entry="reserve accession (not activation)" if layout==RES else "Army accession"
    return (f"The concordant Army card dates {entry} to {date} and lists the civilian category {OCCS[pos][2]}. "
            "It does not date civilian work, identify a specific employer or establish the OSS transfer.")


ROWS = {
    (465,41):("William J Thomason",U,ARCHIVE,U,ID,"The padded comparison missed. A literal lead alone does not connect this filing to an earlier workplace.","Find two additional identifiers; do not substitute Thomasson."),
    (465,42):("Harvey W Thomasson",H,OCC,H,OCC,None,"Identify the insurer or agency and the actual role."),
    (465,43):("Stefan A Thomasson",U,ARCHIVE,U,ID,"The exact protected-field comparison did not find a card; no independently verified earlier role.","Inspect the signature, field type and pre-OSS employment or service."),
    (465,44):("Paul P Thomle",CONF,ARCHIVE,CONF,TEMP,PAUL,"Locate Army orders giving the specific pre-OSS unit, recruitment date and any earlier civilian work."),
    (465,45):("Allen R Thompson",U,ARCHIVE,U,ID,"Two literal leads lack the independent identifiers needed to distinguish this filing.","Find complete name and signed dates; keep Allen J Thompson separate."),
    (465,46):("Allen J Thompson",U,ARCHIVE,U,ID,"The padded comparison missed; similarly named records do not establish this filing.","Check the original protected field and the signed first appointment."),
    (466,1):("Austin H Thompson",H,OCC,H,OCC,None,"Find the manufacturer and nature of the work."),
    (466,2):("Benjamin C Thompson",AMB,ID,PROB,CF,BEN,"Compare Yale biography and dated Navy and OSS personnel orders; resolve the conflict in the first appointment date."),
    (466,3):("Charles D Thompson",U,ARCHIVE,U,ID,"Twenty-nine literal leads do not determine the indexed person or prior work.","Require complete name and two corroborating details."),
    (466,4):("Charles F Thompson",U,ARCHIVE,U,ID,"Sixteen literal leads and a short protected field do not select this filing.","Verify service type, signature and two identifiers without moving facts from other Charles Thompsons."),
    (466,5):("Charles L Thompson",U,ARCHIVE,U,ID,"One padded candidate agrees in spelling; the bounded literal probe saturated. The same name and a padded-field lead are insufficient.","Verify the full field and signed entry history before accepting the 1938 card or its occupation."),
    (466,6):("Charles W Thompson",U,ARCHIVE,U,ID,"The literal probe saturated. No earlier role can be attached to the common name alone.","Check complete name and two corroborating identifiers."),
    (466,7):("Cynthia N Thompson",U,ARCHIVE,U,ARCHIVE,"No corroborated earlier role or matching known name variant.","Seek signed name, first appointment and work history."),
    (466,8):("Cyril S Thompson",U,ARCHIVE,U,ID,"The padded comparison missed; records of other Cyril Thompsons do not identify this filing.","Verify complete middle name, protected field and dates of earlier work."),
    (466,9):("Delwyn D Thompson",U,ARCHIVE,U,ARCHIVE,"No independently linked prior employer or usable wartime candidate.","Find original full name and prior occupation or appointment."),
    (466,10):("Edward A Thompson",U,ARCHIVE,U,ID,"Twenty literal leads do not identify the initialized filing.","Identify branch, signed name and dates."),
    (466,11):("Edwin E Thompson",H,OCC,H,OCC,None,"Locate the manufacturer; the broad nonprocess category is not a named job or firm."),
    (466,12):("Elise E Thompson",U,ARCHIVE,U,ARCHIVE,"No corroborated pre-OSS employer for this exact initialized filing.","Find a dated first appointment and signed work history."),
    (466,13):("Esther V Thompson",U,ARCHIVE,U,ARCHIVE,"No earlier role confirmed by sources tied to the filing.","Find signed full name and earlier employment or assignment."),
    (466,14):("Eugene K Thompson",U,ARCHIVE,U,ID,"One literal Army lead alone does not resolve the common name.","Require two independent identifiers and signed earlier work."),
    (466,15):("Frances K Thompson",CON,CF,CON,CF,FRANCES,"Compare signed given name and protected field in the original personnel file before assigning military or civilian details."),
    (466,16):("Frances M Thompson",U,ARCHIVE,U,ARCHIVE,"No prior work linked; the adjacent Frances K filing does not identify this person.","Check original middle name and signed work history."),
    (466,17):("Genevieve Thompson",U,ARCHIVE,U,ARCHIVE,"No independent wartime identity or earlier role verified for this uninitialized name.","Obtain full signature and first assignment."),
    (466,18):("Granville K Thompson",H,OCC,H,OCC,None,"Find the accounting employer and verify the later activation date if available."),
    (466,19):("Harry N Thompson",H,OCC,H,OCC,None,"Identify the employer and work actually performed."),
    (466,20):("James W Thompson",U,ARCHIVE,U,ID,"The exact comparison missed and the literal probe saturated.","Verify original identifier and keep James W, James C, James H and James L distinct."),
    (466,21):("James C Thompson",H,OCC,H,OCC,None,"Find the mine, employing concern or operator and verify first posting."),
    (466,22):("James H Thompson",U,ARCHIVE,U,ID,"Literal probes saturated; a common name and short field do not establish an Army or earlier employment link.","Check full middle name, field type and dates."),
    (466,23):("James L Thompson",H,OCC,H,OCC,None,"Locate the school and relation of 1944 Army accession to OSS; do not infer employment from study."),
    (466,24):("Janet F Thompson",U,ARCHIVE,U,ARCHIVE,"Prior source-specific searches did not corroborate this filing or an employer.","Seek signed full name and funded appointment history."),
    (466,25):("Jewell B Thompson",U,ARCHIVE,U,ARCHIVE,"Prior searches do not establish an earlier occupation or namesake bridge.","Find signed full name and prior work records."),
    (466,26):("John T Thompson",U,ARCHIVE,U,ID,"Thirty-five literal leads do not identify this filing or an earlier employer.","Establish two independent identifiers before assigning work from any candidate."),
    (466,27):("John W Thompson",U,ARCHIVE,U,ID,"The literal probe saturated. Separate John T and John W and do not infer identity or employer from the common name.","Find signed full name, branch, and independent dates."),
}


def verify_rejected_benjamin_cards(archive):
    """Recheck the number-free context used to reject the two literal Army leads."""
    with ZipFile(archive) as z, z.open(ARMY_BULK_MEMBER) as binary:
        found=inspect_context(binary,"THOMPSON","BENJAMIN C",5)
    if (found["payload_sha256"],found["army_records_audited"]) != (ARMY_BULK_SHA256,ARMY_BULK_RECORDS):
        raise ValueError("Literal comparison was not read from the pinned official Army archive.")
    if sorted((m["name"],m["entry_date_code"],m["birth"]) for m in found["matches"]) != [
        ("THOMPSON BENJAMIN C","240941","16"),("THOMPSON BENJAMIN C","260942","16"),
    ]:
        raise ValueError("Box 774 literal namesake checks changed.")


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old=[load_old(f) for f in OLD]
    idx,army,tech,codes=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=465",archival_identifier="RG 226, Entry A1-224, Box 774",
             locator="Printed p. 465 rows 41–46 and p. 466 rows 1–27; visually checked."),
        dict(idx,key=P+"index466",stable_url=idx["stable_url"]+"#page=466",archival_identifier="RG 226, Entry A1-224, Box 774",
             locator="Printed p. 466 rows 1–27; visually checked."),
        dict(army,key=P+"army",locator="Box 774 exact, padded and bounded literal comparisons; protected identifiers withheld."),
        dict(tech,key=P+"tech",locator="PDF images 44–46; Army accession, birth-year and civilian category fields."),
        dict(codes,key=P+"codes",locator="Historical occupational groups, not named employers or dates of work."),
        dict(prior_item(old,"sources","nara-wisconsin-casualty-b950"),key=P+"wisconsin",
             locator="Wisconsin p. 22, Milwaukee County, Paul P Thomle; matched protected field withheld."),
        dict(prior_item(old,"sources","new-yorker-benjamin-thompson-b951"),key=P+"new-yorker",
             locator="First-person education, construction, Corps and Navy chronology; profile's postwar characterization."),
        source(P+"bolland","https://www.casematepublishers.com/9781636241210/among-the-firsts-lieutenant-colonel-gerhard-l-bollands-unconventional-war/",
               "Among the Firsts: Lieutenant Colonel Gerhard L. Bolland’s Unconventional War","Matthew T. Bolland",
               "Casemate","2022-05-12","Printed pp. 105–107, 99th Infantry recruiting account and OSS roster entry for Paul P Thomle.",C),
        source(P+"unit-roll","https://www.99battalion.org/roll-of-honor","Roll of Honor",None,
               "99th Infantry Battalion (Separate) history project",None,
               "OSS Norwegian Group subsection, names the private; individual pre-transfer posting not given.",C),
        source(P+"post","https://www.washingtonpost.com/archive/lifestyle/1992/01/25/a-sense-of-places/d75c95bb-3f47-48ee-9084-986ba145d824/",
               "A Sense of Places","Benjamin Forgey","The Washington Post","1992-01-25",
               "Interview on AIA honor, Yale graduation and recollections of Navy, OSS and State Department.",C),
        source(P+"architecture","https://architectureboston.wordpress.com/2011/02/03/a-life-in-architecture/",
               "A Life in Architecture","Mildred F. Schmertz","ArchitectureBoston / Boston Society of Architects","2011-02-03",
               "Education and Navy service; reports the architect's 1918 birth year.",B),
        source(P+"katz","https://arccadigest.org/arts-war-visual-presentation-national-intelligence/",
               "The Arts of War: Visual Presentation and National Intelligence","Barry Katz","arcCA / AIA California","2005",
               "Conference section; identifies the architect's role in the OSS Presentation Branch at the 1945 San Francisco conference.",C),
        source(P+"un","https://research.un.org/en/docs/uncharter/intro",
               "Charter of the United Nations (1945) Research Guide","Dag Hammarskjöld Library","United Nations",None,
               "San Francisco conference section; April 25 to June 26, 1945, not the date he joined OSS.",A),
    ]
    orgs=[prior_item(old,"organizations","us-army-existing-b950")]
    for k,name in (("army-org","United States Army"),("navy","United States Navy"),
                   ("yale","Yale University"),("virginia","University of Virginia"),
                   ("engineers","United States Army Corps of Engineers")):
        oid, = db.execute("SELECT organization_id FROM organizations WHERE canonical_name=? ORDER BY organization_id LIMIT 1",(name,)).fetchone()
        orgs.append(existing_org(db,P+k,oid))
    refs={(465,44):("wisconsin","unit-roll","bolland"),
          (466,2):("new-yorker","post","architecture","katz","un","tech")}
    b=None
    for page in (465,466):
        cases={}
        for pos,(name,_,before,identity,status,note,follow) in ROWS.items():
            pg,row=pos
            if pg!=page:
                continue
            roles=[]
            if pos in OCCS:
                date,layout=PIN[pos][1],PIN[pos][3]
                role="Army reserve accession; activation unknown" if layout==RES else "Army accession; first posting unknown"
                roles.append(result("army-org","U.S. Army",role,"military_assignment","medium",A,
                    "Military accession only, not civilian tenure or entry into OSS",OPEN,
                    f"The concordant Army card records accession on {date}.",army_note(pos),("army","tech"),start=date))
            if pos==(465,44):
                roles.append(result("army-org","U.S. Army; 99th Infantry Battalion recruiting cohort",
                    "Army private; probable predecessor, exact posting unverified","military_assignment","medium",C,
                    "Named on OSS selection roster; individual Army posting and exact transfer date unconfirmed","probable_immediate",
                    "The published OSS roster and recruiting account support prior Army service for Paul P Thomle.",
                    PAUL,("bolland","unit-roll"),("wisconsin",),immediate=True))
            if pos==(466,2):
                roles.extend([
                    result("yale","Yale School of Art and Architecture","Architecture student; graduate in 1941","student","medium",C,
                        "1941 graduation consistently reported; no date of hire or evidence of employment",EARLY,
                        "The architect reports graduating from Yale in 1941, corroborated by the later profile.",BEN,
                        ("new-yorker","post"),("architecture",),end="1941",location=("New Haven","Connecticut","United States")),
                    result("virginia","University of Virginia","Student","student","medium",C,
                        "Several years of earlier study recalled; enrollment and graduation dates not given",EARLY,
                        "In the 1963 interview he describes University of Virginia study before Yale.",BEN,
                        ("new-yorker",),("architecture",),location=("Charlottesville","Virginia","United States")),
                    result(None,None,"Construction work near Minneapolis","unknown","medium",C,
                        "Reported after Yale and before Corps work; no firm, exact dates, or title",EARLY,
                        "The architect recalls construction work near Minneapolis before working with the Corps.",
                        "The project and location are not an employer.",("new-yorker",),
                        location=(None,"Minnesota","United States")),
                    result("engineers","Corps of Engineers","Project work; appointment type not documented",
                        "professional_affiliation","medium",C,
                        "Reported after construction work and before Navy service; dates and employment terms not established",EARLY,
                        "The architect recalls earlier work for the Corps of Engineers before entering the Navy.",
                        "No federal hiring record or civilian contractor is identified.",("new-yorker",),
                        ("architecture","katz"),location=(None,"New York","United States")),
                    result("navy","U.S. Navy","Naval officer; probable predecessor to OSS assignment","military_assignment","medium",C,
                        "Wartime Navy service precedes or overlaps OSS work; transfer day and last Navy posting unknown","probable_immediate",
                        "The interviews and an architecture history document Navy service; the 1992 interview describes assignment to OSS as a naval officer.",
                        BEN_TIME,("post","architecture"),("new-yorker","katz","un"),immediate=True),
                ])
            cases[row]=(name,BOX,before,PRIOR_ATTEMPTS.get(pos,1),identity,status,None,note or army_note(pos),
                f"Box 774: {follow}",
                ("army",)+refs.get(pos,())+(("tech","codes") if pos in PIN else ()),roles)
        part=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=page,
            reviewer="Before OSS: Box 774 official Army context, dated OSS work and biographies")
        if b is None:
            b=part
        else:
            for table in ("affiliations","claims","person_updates","research_attempts"):
                b[table].extend(part[table])

    def amend(table,key,**values):
        b[table].append(dict(prior_item(old,table,key),**values))

    def recite(key,note,timing,*support,context=(),**values):
        amend("claims",key,evidence_excerpt=None,evidence_paraphrase=note,match_notes=note,
              identity_match_assessment=note,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+[
                  dict(source_key=P+k,support_type="context_only") for k in context],**values)

    for pos,(slug,batch,label) in OCCS.items():
        note=army_note(pos)
        index="index" if pos[0]==465 else "index466"
        amend("affiliations",f"{slug}-occupation-b{batch}",role_title=label,
              relationship_type="student" if label=="Student" else "unknown",
              start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,
              date_precision="Category at Army accession; actual work or school attendance dates unknown.",research_notes=note)
        recite(f"identity-{slug}-b{batch}",note,"The accession date does not establish the first OSS assignment.",
               index,"army",context=("tech",))
        recite(f"occupation-{slug}-b{batch}",note,"No work, enrollment or transfer dates are supplied.",
               "army","codes",context=("tech",),claim_text=note)
    recite("identity-paul-thomle-b950",PAUL,"The linked roll confirms identity and rank; the recruitment account lacks individual orders.",
           "index","wisconsin",context=("bolland","unit-roll","army"))
    recite("conflict-frances-k-thompson-army-b951",FRANCES,"A protected-field collision does not date a civilian job or any posting.",
           "index466","army",context=("tech",),claim_text=FRANCES)
    recite("candidate-benjamin-c-thompson-architect-b951",BEN,BEN_TIME,
           "index466","post","new-yorker","katz",context=("architecture","un","army","tech"),
           claim_text="The Yale-trained architect Benjamin C Thompson is a probable candidate for this OSS index filing.",
           claim_confidence="medium",publication_status="publish_qualified")
    b["claims"].append(dict(
        key=P+"benjamin-oss-chronology-conflict",
        person_id=prior_item(old,"claims","candidate-benjamin-c-thompson-architect-b951")["person_id"],
        claim_type="other_pre_oss_affiliation",claim_text="Published accounts disagree on the architect's OSS chronology.",
        evidence_paraphrase=BEN_TIME,identity_match_assessment=BEN,temporal_assessment=BEN_TIME,
        match_notes="The earlier dated conference evidence does not establish the date of first assignment or any separate later stint.",
        source_quality=C,claim_confidence="conflicting",publication_status="conflicting",
        sources=[dict(source_key=P+k) for k in ("new-yorker","katz","post","un")]))
    for pos,u,a in zip(ROWS,b["person_updates"],b["research_attempts"],strict=True):
        pg,row=pos
        name,_,_,_,status,note,_=ROWS[pos]
        priority, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"]="high" if pos in {(465,44),(466,2),(466,5),(466,15),(466,20),(466,26),(466,27)} else priority
        a.update(query_text=f'"{name}": Box 774 p. {pg}/{row}; original index, bounded Army comparison and cited sources.',
                 query_variant_type="box774_documentary_review",rejection_reasons=note or army_note(pos),
                 candidate_sources_rejected=2 if pos==(466,2) else int(pos==(466,15)))
    verify_cohort(db,archive,box=BOX,location=LOCATION,
        printed={pos:PrintedRow(row[0],row[1]) for pos,row in ROWS.items()},pinned=PIN,literal=HITS,
        padded_misses=frozenset({(465,41),(465,46),(466,8)}),padded_matches=frozenset({(466,5)}),
        exact_misses=frozenset({(465,43),(465,44),(466,20)}),saturated=frozenset(SATURATED),
        spelling_checks={(466,15):("THOMPSON","FRANK","K")})
    verify_rejected_benjamin_cards(archive)
    EvidenceBundle.model_validate(b)
    return b


if __name__=="__main__":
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
