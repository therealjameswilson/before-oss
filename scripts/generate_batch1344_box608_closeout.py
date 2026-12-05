"""Audited Box 608 recheck: earlier work, Navy transfer, and civilian Army codes."""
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
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX, LOC = "2026-12-05", 608, "230/86/38/05"
P = "b1344-box608-"
OUT = ROOT / f"research/evidence-box608-closeout_batch-1344_{DATE}.json"
U, PR, H, F, X = "unresolved", "probable", "high_confidence", "confirmed", "conflicting"
ID, EMP, CON = "needs_identity_review", "verified_employer_found", "conflicting_sources"
PAST, UNDATED = "documented_prewar", "temporal_relation_uncertain"
ENLIST, RESERVE = "enlistment", "enlisted_reserve_corps"
PLAUT, PLEASANTS, PLATNER, PLANTE = 37121, 37124, 37114, 37112
ARMY = {
    37102: ("040742","1942-07-04","592","Manufacturing foremen",175,ENLIST),
    37103: ("291042","1942-10-29","784","Tool sharpeners and dressers",175,ENLIST),
    37104: ("120842","1942-08-12","138","Stock clerks",171,ENLIST),
    37109: ("111142","1942-11-11","992","Students",304,RESERVE),
    PLANTE: ("040342","1942-03-04","104","General clerks",171,ENLIST),
    37115: ("050543","1943-05-05","581","Motor-vehicle mechanics and repair workers",175,ENLIST),
}
NO_HIT = {37046,37105,PLATNER,37126}
CONFLICT = {37108,37119}

# Every tuple is a frozen index row, its pre-review state, the review's
# conclusion, the actual primary probe, and its separate follow-up.
CASES = {
    37045: ("Donald W Pixley",3,ARCHIVE,U,ARCHIVE,'"Donald W Pixley" "Office of Strategic Services" 1942 occupation',
            "Exact and variant names in OCS and regional newspaper discovery did not produce a document matching the six-character officer reference.",
            "Find the original officer or appointment record before attaching a military branch or employer.",()),
    37046: ("James P Pizor",1,ARCHIVE,PR,ID,'"James P Pizor" WWII Grove City employment',
            "Grove City College names a James Pizor of the class of 1940 alongside other Pizors. The roster does not provide the middle initial or a service-reference bridge.",
            "Retain the separately qualified college candidate and compare the original appointment with the individual school record.",("pizor-grove",)),
    37101: ("Vincent Pizutto",1,ARCHIVE,U,ARCHIVE,'"Vincent Pizutto" OSS OR Army WWII 1944',
            "Pizutto and Pizzuto variants produced unrelated military leads without the exact indexed name and service context. Preserve the original spelling.",
            "Verify the spelling and unit in the personnel jacket before attaching any Pizzuto candidate.",()),
    37102: ("Alexander J Pizzi",3,ARCHIVE,H,TEMPORAL,'"Alexander J Pizzi" OSS wartime 1940 occupation',
            "The protected field and indexed name agree with the Army card. Its broad manufacturing-foreman group does not identify a plant or establish chronology to OSS.",
            "Check the original One fold filing, the first military unit, and a documentary civilian workplace.",()),
    37103: ("John Pizzoferrato",1,ARCHIVE,H,TEMPORAL,'"John Pizzoferrato" "OSS" WWII occupation',
            "Exact name and protected field agree with the U.S. Army card. Contemporary searches also find other given names and do not name this man's shop.",
            "Find an individual employment record for the coded tool work and his first Army posting.",()),
    37104: ("Frank R Pizzuto",1,ARCHIVE,PR,ID,'"Frank R Pizzuto" WWII "OSS" 1941',
            "A zero-padded seven-character index reference produces a name-consistent Army card, but padding is interpretive, not an exact printed field, and nearby names are not bridges.",
            "Check the full identifier on the personnel file before promoting the stock-clerk or Army candidate.",()),
    37105: ("Samuel J Pizzuto",1,ARCHIVE,U,ARCHIVE,'"Samuel J Pizzuto" WWII "OSS" 1940',
            "The exact eight-character field has no Army merged-file match. Namesake searches do not establish a branch or employer.",
            "Read the original identifier and appointment. A bulk-file miss is not evidence of no military service.",()),
    37106: ("Russell P Place",1,ARCHIVE,U,ARCHIVE,'"Russell P Place" OSS federal prewar occupation CAF-13',
            "Searches by exact name and printed CAF-13 did not identify the person in a corresponding federal personnel record.",
            "Find the signed civilian appointment or earlier agency before interpreting the grade as a specific job.",()),
    37107: ("Lyle G Pladna",1,ARCHIVE,U,ARCHIVE,'"Lyle G Pladna" WWII "Office of Strategic Services"',
            "An Iowa vital-record index supplies a same-name lead but no period work or service link. The newspaper discovery result does not establish an earlier role.",
            "Check a commission, original jacket, or complete signed civilian record before linking the candidate.",()),
    37108: ("William G Plaetti",1,CON,X,CON,'"William G Plaetti" OSS WWII 1940',
            "The protected field is shared with William G. Paletti in Box 581. It returns a materially different name from the Army file; a transposition in the indexed surnames does not resolve the identity.",
            "Compare both originals before applying a spelling variant, merging the records, or using the Army card.",("paletti","army-data")),
    37109: ("Alfred D Plamondon",1,ARCHIVE,H,TEMPORAL,'"Alfred D Plamondon" OSS WWII Canadian Army work',
            "The matched reserve card codes student. A North Carolina historic-preservation file describes an Indiana industrialist with a similar full name and suffix, but does not match the protected field or give an OSS link.",
            "Find the school and reserve activation if documented. Do not attribute the industrialist's career or infer active service from reserve entry.",("plamondon-nr",)),
    37110: ("Rade Plan",1,ARCHIVE,PR,ID,'"Rade Plan" "Robert Perry" OSS wartime before Yugoslav Battalion',
            "Retained the qualified Yugoslav Battalion lead and reported alias, based on a historian's personnel-file account. No inspected primary file proves capacity, entry date or earlier employment.",
            "Request the original Box 608 jacket and the referenced correspondence; leave the battalion sequence qualified.",("plan-gerbner",)),
    37111: ("Henry B Plant",1,ARCHIVE,U,ARCHIVE,'"Henry B Plant" "Office of Strategic Services" WWII captain',
            "Searches return the nineteenth-century railroad executive and other Henry Plants, not a wartime identity with the printed officer reference.",
            "Check the full name and officer record. Do not attach the railroad executive, his companies, or naval namesakes.",()),
    PLANTE: ("Gerard A Plante",1,ARCHIVE,H,TEMPORAL,'"Gerard A Plante" OSS WWII occupation',
            "Name and protected field agree with the March 1942 Army card. Entry predates OSS establishment. The general-clerk code does not identify a firm or an intervening military posting.",
            "Find an employer and the individual assignment into OSS.",()),
    37113: ("Norman W Plantin",1,ARCHIVE,U,ARCHIVE,'"Norman W Plantin" OSS WWII engineer employer',
            "Exact and variant-name searches did not establish a wartime organization or earlier employer for the ungraded, unnumbered filing.",
            "Read the original appointment and fuller name before attributing directory or publication namesakes.",()),
    PLATNER: ("James J Platner",1,ARCHIVE,PR,ID,'"James J Platner" Army OSS World War II occupation',
            "The field artillery OCS compilation contains an exact middle initial and officer-training context consistent with the indexed rank. No matching protected field or dated OSS bridge was found.",
            "Compare the original commission or officer candidate file to the OSS jacket before adopting the class, date, or branch as fact.",("platner-ocs",)),
    37115: ("Frank P Platnick",1,ARCHIVE,H,TEMPORAL,'"Frank P Platnick" OSS wartime occupation',
            "The Army card's exact protected field, name and initial support a motor-vehicle mechanic category. OSS awards corroborate the wartime identity; neither source names a civilian employer.",
            "Find a garage, transport employer, or civil service posting and the dated Army-to-OSS transfer.",("platnick-award",)),
    37116: ("Gardiner S Platt",1,ARCHIVE,H,ARCHIVE,'"Gardiner S Platt" OSS 1940 employer biography',
            "A 1944 OSS memorandum and the 1946 federal finding aid corroborate the distinctive wartime identity. They do not name an earlier employer or show his recruitment date.",
            "Request the original appointment and search pre-1944 federal or institutional directories; exclude the successor agency as pre-OSS evidence.",("platt-elia","platt-microfilm")),
    37117: ("Helen I Platt",1,ARCHIVE,U,ARCHIVE,'"Helen I Platt" "Office of Strategic Services" 1940',
            "Name and directory results lack a second corroborating identifier and do not connect the unnumbered filing to a prewar institution.",
            "Recover the full name, any earlier name and a documented appointment from the original jacket.",()),
    37118: ("Robert S Platt",1,ARCHIVE,PR,ID,'"Robert S Platt" geographer "Office of Strategic Services" 1942 WWII Chicago',
            "The Library of Congress annual report names University of Chicago geographer Robert Swanton Platt as its maps appointee. Its named OSS service refers to Colonel Martin, not Platt. The academic history is not attributed to the OSS filing.",
            "Check the original appointment for a full name and bridge before applying either the university or Library of Congress candidacy.",("platt-loc","platt-aag")),
    37119: ("Karl J Platz",1,CON,X,CON,'"Karl J Platz" OSS WWII Army before service',
            "The Army comparison has a name conflict. Neither the printed grade nor namesakes in civil records justify attributing that card's Army entry or earlier work.",
            "Check the protected identifier on the physical jacket and compare original Army records; leave the conflict visible.",("army-data",)),
    37120: ("Maja H Platzer",1,ARCHIVE,U,ARCHIVE,'"Maja H Platzer" OSS WWII before employer',
            "Maja and Maya variants yielded no independently corroborated wartime identity or earlier workplace.",
            "Inspect the original file for country, fuller name, and dated civilian affiliation without presuming nationality.",()),
    PLAUT: ("James S Plaut",1,EMP,F,EMP,'"James S Plaut" OSS "Office of Naval Intelligence" museum 1942 museum earlier employment',
            "Plaut's 1941 letterhead as Boston institute director complements the institutional timeline and NARA's ONI-to-OSS sequence. The 1944 directive is a unit authorization, not a Navy separation date.",
            "Keep the earlier civilian directorship separate from the immediate naval assignment; inspect original orders for date and rank progression.",("phillips-plaut","ica-plaut-b763","nara-plaut-b763")),
    37122: ("Margaret F Player",1,ARCHIVE,U,ARCHIVE,'"Margaret F Player" OSS 1940 employment',
            "The wartime city-directory discovery does not supply a connection to the full indexed name or CAF-6 appointment.",
            "Confirm the individual and signed appointment before adopting a local directory entry.",()),
    37123: ("Delia T Pleasants",1,ARCHIVE,H,ARCHIVE,'"Delia T Pleasants" OSS history job before 1942',
            "OSS History Project credits corroborate the indexed name and Washington association. They do not establish earlier federal service or identify a civilian employer.",
            "Seek the original employment forms or wartime appointment; do not infer earlier work from later project credits.",("cia-delia",)),
    PLEASANTS: ("Frederick R Pleasants",1,EMP,H,EMP,'"Frederick R Pleasants" OSS Peabody early employment Army 1942',
            "Harvard's Peabody Museum identifies Frederick Rhodes Pleasants, an earlier graduate student and museum professional, and dates his Buffalo Museum of Science work to 1938. The later Peabody and OSS chronology remains separately documented.",
            "Request the 1946 federal employment application and original OSS appointment for exact role dates and the Buffalo position title.",("peabody-object","monuments-pleasants-b763")),
    37125: ("Helen L Pleasants",1,ARCHIVE,U,ARCHIVE,'"Helen L Pleasants" OSS 1940 personnel occupation',
            "Civil-directory and genealogy candidates do not link this exact name to an OSS role. Adjacent family names are not evidence of identity or employment.",
            "Recover the appointment and earlier activity from the unnumbered original jacket.",()),
    37126: ("Pierre Plechot",1,ARCHIVE,U,ARCHIVE,'"Pierre Plechot" OSS Résistance 1944 military OR Pierre Pléchot',
            "The literal Also 055 annotation remains a pull lead. The exact Army-field comparison returns no card, and French prisoner-list discovery does not identify this filing.",
            "Request Box 608 and verify the meaning of 055 before treating any paper in another box as this person's.",()),
}

FOLLOW = {
    37045:'"Donald W. Pixley" "artillery" WWII 1942 before service college occupation',
    37107:'"Lyle Pladna" University of Iowa wartime military ROTC graduate "Pladna"',
    37110:'"Rade Plan" "Robert Perry" "Haifa" records before OSS industry trade',
    37116:'"Gardiner Platt" "OSS" Greece before recruitment career',
    37118:'"Robert Swanton Platt" OSS OR government service "geography" wartime biography',
    PLEASANTS:'"Frederick Pleasants" "Buffalo Museum of Science" 1938 museum director employee',
    PLAUT:'"James S. Plaut" "Institute of Modern Art" 1939 1940 museum director contemporary museum archive',
}


def checked_army(db,archive):
    indexes = db.execute("SELECT source_page*100+source_row_number FROM source_records WHERE box_number=? ORDER BY 1",
                         (BOX,)).fetchall()
    if [r for r, in indexes] != list(CASES):
        raise ValueError("Box 608 printed rows changed.")
    hits = {r["page"]*100+r["row"]:r for r in compare(db,archive,370,371,True,True)["rows"]
            if r["page"]*100+r["row"] in CASES}
    if set(hits)!=set(ARMY)|NO_HIT|CONFLICT:
        raise ValueError("Army comparison set changed.")
    for r,item in hits.items():
        expected_basis = "seven_digit_zero_padded_lead" if r in (37046,37104,PLATNER) else "exact_eight_digit"
        if (item["comparison_basis"],item["shared_identifier"]) != (expected_basis,r==37108):
            raise ValueError(f"Unexpected Army match basis at row {r}.")
        actual=[(x["name_alignment"],x["army_entry_date_code"],x["civilian_occupation_code"],x["private_card_context"]["layout"])
                for x in item["matches"]]
        if r in ARMY:
            code,_,occ,_,_,layout=ARMY[r]
            if actual!=[("name_agrees",code,occ,layout)]:
                raise ValueError(f"Army record changed at row {r}.")
        elif r in CONFLICT:
            if [x[0] for x in actual]!=["name_conflict"]:
                raise ValueError(f"Recheck conflicting card at row {r}.")
        elif actual:
            raise ValueError(f"Recheck no-hit case at row {r}.")


def roles(r):
    if r in ARMY:
        _,day,occ,label,img,layout=ARMY[r]
        reserve=layout==RESERVE
        title="Enlisted Reserve Corps entry" if reserve else "U.S. Army enlistment"
        temporal=PAST if r==PLANTE else UNDATED
        caveat="Reserve entry does not establish activation." if reserve else "No first Army unit or individual OSS transfer date is recorded."
        if r==37104:
            caveat += " The seven-character index field required zero-padding; this is a candidate, not a confirmed match."
        return [
            result("army","U.S. Army",title,"military_assignment","high" if r==PLANTE else "medium",A,
                   "day",temporal,f"The compared Army card records {title} on {day}.",caveat,("army-data","tech"),
                   start=day),
            result(None,None,label+" (Army civilian category)","student" if occ=="992" else "unknown","medium",A,
                   "unknown",temporal,f"The same Army card records civilian category {occ}: {label}.",
                   "The historical classification does not name an employer or school, nor dates for the activity.",("army-data",f"code-{img}"),("tech",)),
        ]
    if r==PLATNER:
        return [result("army","Field Artillery Officer Candidate School","Candidate on Field Artillery class roster","military_assignment","medium",B,
                       "Class 108-44; individual commission date not verified",UNDATED,
                       "The Field Artillery OCS alumni compilation lists James J. Platner in Class 108-44.",
                       "Exact name and officer-training context are suggestive only. The date bounds for the class do not prove an individual commission or a sequence into OSS.",("platner-ocs",))]
    if r==PLEASANTS:
        return [
            result("buffalo","Buffalo Museum of Science","Museum employee (job title not established)","employment","high",B,
                   "Documented in 1938; full interval unknown",PAST,
                   "Peabody Museum provenance research documents Pleasants working at the Buffalo Museum of Science in 1938.",
                   "The documented work precedes the Peabody assistantship and OSS. The 1938 year is an attestation, not a verified start or end.",
                   ("peabody-object",),location=("Buffalo","New York","United States"),field="named"),
            result("harvard","Harvard University","Graduate student; class of 1938","student","high",B,
                   "Class year, not exact attendance dates",PAST,
                   "The Peabody Museum identifies Pleasants as a Harvard graduate student in the class of 1938.",
                   "The class reference is educational history, not evidence of a particular degree, employer or term of study.",
                   ("peabody-object",),location=("Cambridge","Massachusetts","United States")),
        ]
    return []


def prior(batch):
    path,= (ROOT/"research").glob(f"*batch-{batch}_2026-10-1?.json")
    return json.loads(path.read_text(encoding="utf-8"))


def revise_existing(b,old):
    """Update prior stable claim keys so primary corroboration does not create duplicate roles."""
    by_key={a["key"]:a for a in old["affiliations"]}
    for key in ("james-plaut-oni-b763","james-plaut-bima-b763","frederick-pleasants-peabody-b763"):
        affiliation=dict(by_key[key])
        claim=dict(next(c for c in old["claims"] if c.get("affiliation_key")==key))
        claim["sources"]=[dict(s) for s in claim["sources"]]
        if key=="james-plaut-oni-b763":
            note=("NARA dates Plaut's Office of Naval Intelligence service from 1942 and names it before his selection for OSS. "
                  "November 21, 1944 is the unit authorization, not Plaut's personal transfer or separation date.")
            affiliation.update(role_title="Naval Intelligence officer",end_date=None,date_precision="Starting year only; personal transfer date unverified",research_notes=note)
            claim["temporal_assessment"]=note
        elif key=="james-plaut-bima-b763":
            affiliation.update(organization_name_as_found="The Institute of Modern Art, Boston",employer_name_status="named",
                               research_notes="Plaut's February 1941 letter names him as director. Institutional history establishes the 1939–42 period and subsequent naval service.")
            claim["sources"].append(dict(source_key=P+"371-phillips-plaut"))
        else:
            affiliation["employer_name_status"]="named"
            claim["sources"].append(dict(source_key=P+"371-peabody-object",support_type="context_only"))
        b["affiliations"].append(affiliation)
        b["claims"].append(claim)


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes work.")
    db.execute("PRAGMA temp_store=MEMORY")
    checked_army(db,archive)
    idx,army,tech,codes=official()
    old = [prior(i) for i in (761,762,763)]
    src = {d["key"]:d for v in old for d in v["sources"]}
    b={k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    reviewer="Before OSS: Box 608 documentary review"
    for page,first,last in ((370,45,46),(371,1,26)):
        p=f"{P}{page}-"
        docs=[dict(index_doc(idx,p,page,first,BOX),locator=f"Printed p. {page}, rows {first}–{last}; protected fields withheld"),
              dict(army,key=p+"army-data",locator="Box 608 row-specific private comparison; no protected field transcribed")]
        orgs=[]
        def doc(key,url,title,creator,repository,date,locator,quality,ident=None):
            docs.append(dict(source(p+key,url,title,creator,repository,date,locator,quality),archival_identifier=ident))
        def cached(key,ref):
            docs.append(dict(src[ref],key=p+key))
        if page==370:
            cached("pizor-grove","grove-city-heroes-b761")
        else:
            docs.extend([dict(tech,key=p+"tech",locator="Army entry dates, reserve layout, and civilian occupation fields"),
                         *[dict(codes,key=p+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                                locator=f"Historical civilian occupation groups, PDF image {img}") for img in (171,175,304)]])
            for key,ref in (("plan-gerbner","rade-plan-gerbner-b762"),("platt-elia","gardiner-platt-oss-memo-b762"),
                            ("cia-delia","cia-delia-pleasants-b763")):
                cached(key,ref)
            docs.extend(dict(src[key]) for key in ("nara-plaut-b763","ica-plaut-b763","monuments-pleasants-b763","nara-index-b763"))
            docs.append(dict(index_doc(idx,p,355,20,581),key=p+"paletti"))
            doc("plamondon-nr","https://files.nc.gov/ncdcr/historic-preservation-office/NRAC-Agenda/PL1_Cotton-Patch-NRN-for-NRAC.pdf#page=25",
                "The Cotton Patch: National Register nomination draft",None,"North Carolina State Historic Preservation Office",None,
                "Section 8 pp. 25–26; Indiana industrialist lead is not a matched filer",B)
            doc("platner-ocs","https://artilleryocshistory.org/uploads/1/4/5/9/145902858/ocs_class_rosters_1940s__updated_8-6-2025_a.pdf#page=144",
                "Field Artillery Officer Candidate School Class Rosters, 1940s",None,"Field Artillery OCS Alumni Chapter","2025-08-06",
                "PDF image 144; class 108-44, exact name only",B)
            doc("platnick-award","https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=152",
                "Office of Strategic Services awards material","OSS Awards and Decorations Board","National Archives","1945",
                "PDF image 152, name and grade; no civilian employer",A,"104-10165-10120")
            doc("platt-microfilm","https://www.archives.gov/files/research/holocaust/microfilm-publications/m1934-subject-list.pdf#page=155",
                "Subject Listing of OSS Washington Secret Intelligence/Special Funds Records, 1942–46",None,"National Archives",None,
                "PDF image 155; 1946 SSU staff context, not pre-OSS chronology",A,"M1934")
            doc("platt-loc","https://tile.loc.gov/storage-services/service/gdc/scd0002/0014/00142142041/00142142041.pdf#page=37",
                "Annual Report of the Librarian of Congress, fiscal year ended June 30, 1944","Library of Congress","U.S. Government Printing Office",
                "1945","Printed p. 37; contemporary appointment and Colonel Martin's distinct OSS assignment",A)
            doc("platt-aag","https://www.aag.org/presidents-of-the-aag/","Presidents of the AAG: Robert S. Platt",None,
                "American Association of Geographers",None,"Robert S. Platt entry, academic chronology only; name candidate",B)
            doc("phillips-plaut","https://s3.amazonaws.com/archives.phillipscollection.org/pdf/IRD_1640_a.pdf#page=6",
                "James S. Plaut to Duncan Phillips","James S. Plaut","The Phillips Collection Archives","1941-02-04",
                "Institute of Modern Art, Boston correspondence; letterhead and signature, PDF image 6",A,"IRD_1640_a")
            doc("peabody-object","https://peabody.harvard.edu/reconstructing-objects-story","(re)Constructing an Object’s Story",
                "Peabody Museum of Archaeology & Ethnology","Harvard University",None,
                "Frederick Pleasants: Donor and Monuments Man; archival work and federal application cited below",B)
            orgs.extend([existing_org(db,p+"army",ARMY_ID),
                         existing_org(db,p+"harvard","45ddf347-21c6-59f5-a8ae-517418adf941"),
                         dict(key=p+"buffalo",canonical_name="Buffalo Museum of Science",historical_name="Buffalo Museum of Science",
                              organization_type="science museum",sector="academia_and_research",city="Buffalo",state_or_region="New York",country="United States"),
                         *old[-1]["organizations"]])
        cases={}
        for r,(name,n,before,identity,status,_,match,next_action,context) in CASES.items():
            if r//100!=page:
                continue
            # Existing source keys needed for amendments are registered below
            # without adding alternate source IDs for the same claim.
            context=tuple(k for k in context if k not in src)
            cases[r%100]=(name,BOX,before,n,identity,status,None,match,f"Box {BOX}, {LOC}: {next_action}",
                          context+(("army-data",) if r in ARMY or r in NO_HIT else ()),roles(r))
        part=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer=reviewer)
        for d in part["sources"]:
            d["access_date"]=DATE
        for at in part["research_attempts"]:
            r=page*100+int(at["key"].rsplit("-",1)[-1])
            at.update(query_variant_type="box608_documentary_review",
                      query_text="; ".join([CASES[r][5],*([FOLLOW[r]] if r in FOLLOW else [])]),rejection_reasons=CASES[r][6])
            at["sources_reviewed"]+=sum(k in src for k in CASES[r][-1])
        for u in part["person_updates"]:
            u["archival_review_priority"],u["manual_review_required"]=db.execute(
                "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        for key in b:
            b[key].extend(part[key])
    revise_existing(b,old[-1])
    return dict(bundle_version=P+"v1",reviewer=reviewer,**b)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        data=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(data)
    OUT.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
