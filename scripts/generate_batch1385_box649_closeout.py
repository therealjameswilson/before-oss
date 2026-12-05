"""Box 649: credit documented research work and retain unlinked employment leads."""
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

DATE, BOX, PAGE = "2026-12-05",649,394
P = "b1385-box649-"
OUT = ROOT / f"research/evidence-box649-closeout_batch-1385_{DATE}.json"
REVIEWER = "Before OSS: Box 649 documentary review"
H,U,PROBABLE,CONFIRMED = "high_confidence","unresolved","probable","confirmed"
IDENTITY,OCC = "needs_identity_review","occupation_only_found"
EARLY,OPEN = "documented_prewar","temporal_relation_uncertain"
CHESTER,EDGAR,EDYTHE,GLAUCIA = 13,21,39,45
NOTES = {11:"Record",17:"Record",21:"Record",25:"French",27:"French",34:"French"}
OLD = {12:TEMPORAL,33:TEMPORAL}
SHORT = {17,24,35}
NO_HIT = {32,34}|SHORT
ARMY = {
    10:("130443","111","Railroad clerks, not elsewhere classified",171),
    15:("271142","068","Semiprofessional occupations, not elsewhere classified",171),
    23:("220643","599","Foremen, not elsewhere classified",175),
    25:("211142","685","Welders and flame cutters",174),
    42:("040143","232","Barbers, beauticians and manicurists",172),
}
LATE = {12:("071245","345"),33:("170646","137")}
GLAUCIA_ID = ("Myrdal's first-person preface uses the distinctive exact name Glaucia B. Roberts for an assistant "
              "during the study’s 1939–40 research phase. The chronology fits the civilian filing, but no personnel "
              "jacket or second biographical marker directly links this assistant to the indexed person. Keep the match probable.")

ROWS = {
    10:("James R Roach","Cpl",CONFIRMED,TEMPORAL,(),
        "The exact Army card dates April 1943 intake and lists a railroad-clerks category, without naming a railroad, station or prior unit.",
        "Find a dated railroad personnel register or signed work statement and initial OSS orders."),
    11:("William E Roach","",U,ARCHIVE,(),
        "The civilian work history cannot be assigned from the unranked Record filing and common name.",
        "Find the complete Record item and a second identifier independent of the name."),
    12:("James Roaden","Pfc",CONFIRMED,TEMPORAL,(),
        "The exact-field December 1945 Army observation is after OSS dissolution. It corroborates identity, not pre-OSS service or civilian work.",
        "Find earlier wartime service or an original appointment in the indexed jacket."),
    13:("Chester F Robards","1st Lt",U,IDENTITY,("robards-directory","robards-naca"),
        "The 1940 Lexington directory names a candidate student at the University of Kentucky. A later NACA report names a matching author but does not link the engineering career to this wartime index filing.",
        "Obtain full commission and protected-file linkage before transferring the student career or postwar job."),
    14:("Janice Robarge","Caf-3",U,ARCHIVE,("robarges-register",),
        "The later register has a compatible spelling without an independent OSS appointment or work history. Proximity to another Robarge record is not identity proof.",
        "Find signed full name, pre-OSS employment and an independently dated locality."),
    15:("Woodrow W Robarge","T/Sgt",CONFIRMED,TEMPORAL,("robarges-register",),
        "The exact Army card and a later veterans register agree on name and cohort. The November 1942 card's broad semiprofessional category names no workplace. The difference between intake and index grades is not a documented promotion.",
        "Verify earliest unit, dates of changes in rank and a named civilian employer."),
    16:("Cornelia T Robb","Caf-3",U,ARCHIVE,(),
        "No independently anchored employment record matches the name and civilian grade.",
        "Find signed appointment, workplace and an independent locality or complete name."),
    17:("George W Robb","2nd Lt",U,ARCHIVE,(),
        "The seven-digit comparison-only check was negative. Records about other officers named George W. Robb cannot date this filing's career.",
        "Inspect the Record item and original identifier before linking a commission or prior unit."),
    18:("Roberta H Robb","Caf-4",U,ARCHIVE,(),
        "The later social-register lead does not specify employment or establish wartime identity.",
        "Match a signed civilian appointment and earlier dated employment record."),
    19:("Billy A Robbins","",U,ARCHIVE,(),
        "The patent-attorney lead is postwar and is not independently linked to the indexed person.",
        "Find full signed name, prewartime locality and a dated institutional connection."),
    20:("Clyde C Robbins Jr.","",U,ARCHIVE,(),
        "The literal suffix is retained. No employer or agency is established by adjacent wartime records sharing the surname.",
        "Check full name, signed work statement and a second identifier."),
    21:("Edgar S Robbins","CPC-3","ambiguous",IDENTITY,("rhodes-directory","rhodes-listing"),
        "The directory documents a candidate corporate role but does not identify the Box 649 civilian or give an OSS bridge. The printed grade is CPC-3, not CAF-3; neither that grade nor the directory's product listing establishes an employer for this filing.",
        "Read the Record item and use the Galax and Washington, N.C., anchors to find a signed business-to-OSS chronology."),
    22:("Gene A Robbins","",U,ARCHIVE,(),
        "The common name has no dated employer bridge. No occupational inference is made from nearby Robbins entries.",
        "Verify signed full name, locality and first wartime association."),
    23:("Hilton W Robbins","T-4",CONFIRMED,TEMPORAL,(),
        "The exact Army card dates June 1943 intake and gives a foremen category; no industry or employer is given.",
        "Find the named employer and dated first wartime posting."),
    24:("Warren D Robbins","2nd Lt",U,ARCHIVE,(),
        "The shortened-field Army comparison was negative. The diplomat who died before OSS is not an independently matched wartime second lieutenant.",
        "Locate commissioning orders and a signed chronology for the indexed person."),
    25:("Felix W Robbio","T-5",CONFIRMED,TEMPORAL,(),
        "The exact Army card dates November 1942 intake and a welders and flame cutters category. It does not explain the French note or name a shipyard or other employer.",
        "Find signed work and service history and read the full French notation."),
    26:("Cletis L Roberson","",U,ARCHIVE,("roberson-ceramics",),
        "A 1948 trade roster gives the rare exact name but does not document the wartime identity or an earlier affiliation.",
        "Find signed wartime identity and a contemporary pre-OSS employment or training record."),
    27:("James B Roberson","",U,ARCHIVE,(),
        "The French index note is not a proved nationality, military branch, or posting, and exact-name candidates remain unlinked.",
        "Read original appointment and meaning of the note; find an independent corroborating identifier."),
    28:("Fabiola M Robert","Caf-4",U,ARCHIVE,(),
        "Comparable names in family or marriage indexes do not establish the indexed civilian appointment or an earlier employer.",
        "Verify the full name, jurisdiction and dated employment using independent records."),
    29:("H B Robert","Caf-5",U,ARCHIVE,(),
        "The similar next-box H. B. Roberts filing shares initials and grade, but neither has a listed protected field. The different surnames and boxes are preserved; there is no basis to merge.",
        "Compare Box 649 and Box 650 original jackets and signed names for possible duplication."),
    30:("Henry F Robert","Lt",U,ARCHIVE,(),
        "The unexpanded Lieutenant rank and name do not identify an earlier posting or service branch.",
        "Find the original commission and a second corroborating identifier."),
    31:("Jacques Robert","",U,ARCHIVE,("robert-liberation",),
        "French institutional records identify Jacques Robert-Rewez, but this common-name and unranked filing does not provide his alias, a grade or an independent bridge.",
        "Compare the signed personnel jacket with the earlier French archival file before using the candidate chronology."),
    32:("Authur P Roberta","Sgt",U,ARCHIVE,(),
        "The image confirms the literal Authur spelling. The exact Army comparison was negative; Arthur variants are search leads only.",
        "Verify signed full name, protected field and earlier assignment."),
    33:("Joseph M Roberto","Caf-5",H,TEMPORAL,(),
        "An exact-field Army card dates June 1946, after OSS dissolution. That observation cannot supply an earlier civilian role or Army assignment.",
        "Check the civilian appointment and any earlier wartime duty in the original personnel file."),
    34:("Arthur M Roberts","Cpl",U,ARCHIVE,(),
        "The exact Army check returned no card. Neither the French note nor the corporal grade identifies a previous institution.",
        "Verify original protected field, meaning of the note and dated earlier work."),
    35:("Carl E Roberts","Capt",U,ARCHIVE,(),
        "The shortened-field Army comparison was negative. Same-name corporate and military leads have no reliable bridge to this captain.",
        "Check the original field and signed commission; use a second identifier to find prior work."),
    36:("Charles W Roberts","Lt",U,ARCHIVE,(),
        "Several namesakes share the common surname and officer context. No earlier unit or employer can safely be attributed.",
        "Obtain original orders and identify the officer with another independent marker."),
    37:("Dennis J Roberts","Lt",U,ARCHIVE,(),
        "The indexed rank does not distinguish the same-name civilian, military or public-office candidates.",
        "Verify branch and commission independently before assigning an earlier role."),
    38:("Donald H Roberts","Sgt",U,ARCHIVE,(),
        "Same-name military records do not prove an identifier match or earlier employer for this filing.",
        "Retrieve original earlier orders or work statement and a second identifier."),
    39:("Edythe Roberts","Caf-4",U,IDENTITY,("edythe-payroll",),
        "A federal payroll names a compatible candidate with an additional middle initial. The indexed name and grade do not identify her as that employee.",
        "Look for the complete middle name and agency-to-OSS appointment before assigning the payroll job."),
    40:("Eleanor C Roberts","Caf-5",U,ARCHIVE,(),
        "The common name and civilian grade cannot secure a pre-OSS appointment or job.",
        "Verify original locality and signed employment chronology."),
    41:("Eloise Roberts","Caf-3",U,ARCHIVE,(),
        "No documentary bridge connects the civilian filing to an independently dated employer.",
        "Find signed full name, previous work and another identity anchor."),
    42:("Eston J Roberts","Pfc",CONFIRMED,TEMPORAL,(),
        "Exact identifier and name establish January 1943 intake and the combined barbers, beauticians and manicurists category. The code does not choose a single trade or name a shop.",
        "Identify a dated establishment or professional listing and first military assignment."),
    43:("Forrest C Roberts","Caf-1",U,ARCHIVE,(),
        "The civilian grade and a same-name search do not substantiate pre-OSS affiliation.",
        "Find signed appointment and dated previous work, with an independent corroborating locality."),
    44:("George Roberts","1st Lt",U,ARCHIVE,(),
        "A common name and first-lieutenant rank do not distinguish this filing from other officers.",
        "Match original protected identifier with signed appointment and dated assignment."),
    45:("Glaucia B Roberts","Caf-3",PROBABLE,OCC,("myrdal-preface","myrdal-archives"),
        GLAUCIA_ID,"Check Carnegie-Myrdal personnel or correspondence records for the particular role, payer and dates; verify the Box 649 appointment."),
}
PRIVATE = {CHESTER,EDGAR,EDYTHE}


def verify(db,file):
    actual=db.execute("""SELECT source_row_number,display_name,coalesce(rank_raw,''),
       coalesce(notes_raw,''),archive_location FROM source_records WHERE box_number=? AND source_page=? ORDER BY 1""",
                      (BOX,PAGE)).fetchall()
    assert actual==[(r,*entry[:2],NOTES.get(r,""),"230/86/39/04") for r,entry in ROWS.items()]
    assert db.execute("""SELECT count(*),count(distinct person_id) FROM source_records
                         JOIN person_source_links USING(source_record_id) WHERE box_number=?""",(BOX,)).fetchone()==(36,36)
    boundary=db.execute("""SELECT s.source_row_number,s.box_number,s.display_name,l.person_id
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        WHERE source_page=? AND source_row_number IN (29,46) ORDER BY 1""",(PAGE,)).fetchall()
    assert [r[:3] for r in boundary]==[(29,649,"H B Robert"),(46,650,"H B Roberts")]
    assert len({r[3] for r in boundary})==2
    cards={c["row"]:c for c in compare(db,file,PAGE,PAGE,True,True)["rows"] if c["row"] in ROWS}
    expected=dict(LATE)
    expected.update({r:v[:2] for r,v in ARMY.items()})
    assert set(cards)==set(expected)|NO_HIT
    for r,c in cards.items():
        hits=[(x["name_alignment"],x["army_entry_date_code"],x["civilian_occupation_code"],x["private_card_context"]["layout"])
              for x in c["matches"]]
        assert (c["comparison_basis"],c["shared_identifier"],hits)==(
            "seven_digit_zero_padded_lead" if r in SHORT else "exact_eight_digit",
            False,[("name_agrees",*expected[r],"enlistment")] if r in expected else []),r


def roles(r):
    if r==GLAUCIA:
        return [result("study","Carnegie-Myrdal study","Research study assistant (probable identity)",
                       "professional_affiliation","medium",C,
                       "Named among assistants during the 1939–40 research stage; individual work dates not stated",EARLY,
                       "Myrdal’s first-edition preface names Glaucia B. Roberts among assistants to staff and outside collaborators.",
                       "The book does not name her specific supervisor, salary or formal employer. Carnegie sponsored the work, but that does not establish that it employed her.",
                       ("myrdal-preface",),("myrdal-archives",))]
    if r==EDGAR:
        return [result("rhodes","E P Rhodes Inc","Vice president (candidate identity)",
                       "employment","medium",C,"Listed in the 1937 directory; no appointment term established",EARLY,
                       "Baldwin’s company and name entries list Edgar S. Robbins as vice president of E. P. Rhodes Inc.",
                       "The company distributed Gulf Oil products; Gulf Oil is not the employer named. The Box 649 identity bridge is not established.",
                       ("rhodes-directory","rhodes-listing"),field="named",
                       location=("Washington","North Carolina","United States"))]
    if r==EDYTHE:
        return [result("ogr","Office of Government Reports","Informational representative (candidate identity)",
                       "employment","medium",A,"Federal civilian payroll observation as of 31 December 1940",EARLY,
                       "The published federal payroll lists Edythe C. Roberts as an informational representative in Nebraska.",
                       "The record does not tie the employee with middle initial C to the later OSS filing. Do not publish the assignment for that filing.",
                       ("edythe-payroll",),location=(None,"Nebraska","United States"),field="named")]
    if r==CHESTER:
        return [result("kentucky","University of Kentucky","University student (candidate identity)","student","medium",C,
                       "Designated a student in the 1940 Lexington directory; academic term not known",EARLY,
                       "The directory identifies Chester F. Robards as a University of Kentucky student.",
                       "The exact name and later technical authorship do not supply an OSS link, degree, or documented paid university position.",
                       ("robards-directory",),("robards-naca",),location=("Lexington","Kentucky","United States"))]
    if r not in ARMY:
        return []
    raw,code,label,img=ARMY[r]
    date=historical_entry_date(raw)
    return [
        result("army","U.S. Army","Army intake (unit unknown)","military_assignment","medium",A,
               "Recorded Army date",OPEN,f"The exact protected-field, same-name Army entry dates intake to {date}.",
               "The card does not establish an earlier unit or the date of first OSS duty.",
               ("army","tech"),start=date),
        result(None,None,label+" (Army civilian category)","unknown","medium",A,
               "Coded category recorded on Army intake",OPEN,f"The Army card records civilian category {code}: {label}.",
               "The category describes a group of occupations, not a named employer, particular appointment or precise role.",
               ("army",f"code{img}")),
    ]


def documents():
    idx,army,tech,codebook=official()
    base=[dict(index_doc(idx,P,PAGE,10,BOX),locator="Printed p. 394, rows 10–45; Box 649; protected fields withheld"),
          dict(army,key=P+"army",locator="Box 649 comparison and wartime or postwar intake; protected fields withheld"),
          dict(tech,key=P+"tech",locator="Physical images 44–46; Army intake and civilian-category field layout")]
    for img in sorted({v[3] for v in ARMY.values()}):
        base.append(dict(codebook,key=P+f"code{img}",stable_url=codebook["stable_url"]+f"#page={img}",
                         locator=f"Physical image {img}; historical civilian categories"))
    directory=("https://upload.wikimedia.org/wikipedia/commons/8/8f/"
               "Baldwin%27s_Washington%2C_North_Carolina_City_Directory_%281937%29_-_DPLA_-_607bcb0f78b336335492d59f43a8480c.pdf")
    specs=(
        ("robards-directory","https://cdm17538.contentdm.oclc.org/digital/api/collection/p17538coll13/id/864/download#page=1",
         "Lexington City Directory, 1940",None,"Lexington Public Library digital collection",
         "1940","Printed p. 271; CONTENTdm child 864, parent 1133; exact-name student listing",C),
        ("robards-naca","https://ntrs.nasa.gov/api/citations/19930082589/downloads/19930082589.pdf#page=1",
         "Physical Properties at Elevated Temperature of Seven Hot-Pressed Ceramics","James J. Gangler, Chester F. Robards and James E. McNutt",
         "National Advisory Committee for Aeronautics; NASA Technical Reports Server","1949-07",
         "Cover; named coauthor, postwar only",A),
        ("robarges-register","https://www.interment.net/united-states/virginia/arlington-county/arlington-national-cemetery/transcription/821.php?page=1041&sort=za",
         "Arlington National Cemetery burial register: transcription",None,"Interment.net / Office of Army Cemeteries data",
         None,"Page 1041, Woodrow age and name context; Janice entry not a wartime employer bridge",C),
        ("rhodes-directory",directory+"#page=158","Baldwin’s Washington, North Carolina, City Directory (1937)","Baldwin Directory Company",
         "Digital Public Library of America facsimile / Wikimedia Commons","1937",
         "Physical image 158; company officer entry and Gulf Oil products distributorship",C),
        ("rhodes-listing",directory+"#page=159","Baldwin’s Washington, North Carolina, City Directory (1937)","Baldwin Directory Company",
         "Digital Public Library of America facsimile / Wikimedia Commons","1937",
         "Physical image 159; alphabetic Edgar S. Robbins entry and Galax locality; same edition as the company entry",C),
        ("roberson-ceramics","https://cdn.toxicdocs.org/mq/mq2zoMbrwewNnyZaaV3rDxjrg/mq2zoMbrwewNnyZaaV3rDxjrg.pdf#page=36",
         "American Ceramic Society Bulletin: Membership Roster 1948",None,"American Ceramic Society; Toxic Docs facsimile","1948",
         "Physical image 36, exact-name professional directory; postwar context only",C),
        ("robert-liberation","https://www.ordredelaliberation.fr/fr/compagnons/jacques-robert","Jacques Robert",None,
         "L’Ordre de la Libération et son Musée",None,"Biographical note, named aliases and French career; no direct connection to the indexed row",A),
        ("edythe-payroll","https://www.govinfo.gov/content/pkg/GPO-CRECB-1941-pt4/pdf/GPO-CRECB-1941-pt4-13-1.pdf#page=15",
         "Congressional Record: Office of Government Reports payroll","United States Senate",
         "U.S. Government Publishing Office","1941-05-20",
         "Printed p. 4249, Nebraska continuation of payroll as of 31 December 1940; Edythe C. Roberts",A),
        ("myrdal-preface","https://runeberg.org/adilemma/0013.html","An American Dilemma: Author’s Preface","Gunnar Myrdal",
         "Harper & Brothers; Project Runeberg facsimile","1944",
         "First edition, printed p. xi; lists Glaucia B. Roberts among assistants",C),
        ("myrdal-archives","https://archives.nypl.org/scm/20555","Carnegie-Myrdal Study of the Negro in America research memoranda collection",
         None,"Schomburg Center for Research in Black Culture, New York Public Library",None,
         "Historical and scope notes for project sponsorship and files; no individual personnel or payroll record inspected",B),
    )
    return base+[source(P+k,*fields) for k,*fields in specs]


def organizations(db):
    return [
        existing_org(db,P+"army",ARMY_ID),
        existing_org(db,P+"kentucky","a37eb02e-3814-5d7a-be8f-0667f2ce311d"),
        existing_org(db,P+"ogr","8bc0568f-6970-5aa4-ab72-990c41e08c66"),
        dict(key=P+"study",canonical_name="Carnegie-Myrdal Study of the Negro in America",
             historical_name="Study of the Negro in America",organization_type="sponsored research project",
             sector="academia_and_research",country="United States",
             normalization_notes="Research project and sponsor are distinct. Sponsorship does not establish a staff member’s payer."),
        dict(key=P+"rhodes",canonical_name="E. P. Rhodes Inc.",historical_name="E P Rhodes Inc",
             organization_type="petroleum products distributor",sector="business_and_industry",
             city="Washington",state_or_region="North Carolina",country="United States",
             normalization_notes="Independent distributor named by the directory; do not substitute Gulf Oil Corporation as candidate employer."),
    ]


def build(db,file,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes start.")
    verify(db,file)
    cases={}
    for r,(name,_,identity,status,refs,notes,action) in ROWS.items():
        checked=(*refs,"army") if r in ARMY or r in LATE or r in NO_HIT else refs
        prior=4 if r==24 else (3 if r<24 else 2)
        cases[r]=(name,BOX,OLD.get(r,ARCHIVE),prior,identity,status,None,notes,"Box 649: "+action,checked,roles(r))
    bundle=assemble(db,started,completed,documents(),organizations(db),cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    withheld={P+f"{r}-1" for r in PRIVATE}
    for a in bundle["affiliations"]:
        if a["key"] in withheld:
            a["publication_status"]="needs_review"
    for c in bundle["claims"]:
        if c["affiliation_key"] in withheld:
            c["publication_status"]="needs_review"
    for a in bundle["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        name,_,_,_,_,notes,_=ROWS[r]
        consulted=cases[r][8]
        a.update(query_text=f'Box 649 documentary review: "{name}"; '+("; ".join(consulted) if consulted else
                 "printed index and prior candidate assessment"),query_variant_type="box649_documentary_review",
                 rejection_reasons=notes,candidate_sources_rejected=int(r in {12,CHESTER,14,18,19,EDGAR,24,26,28,29,31,33,EDYTHE}))
    for u in bundle["person_updates"]:
        u["archival_review_priority"],u["manual_review_required"]=db.execute(
           "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
    for d in bundle["sources"]:
        d["access_date"]=DATE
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
