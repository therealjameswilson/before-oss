"""Recheck all 37 Box 606 filings without reassignment of duplicate source rows."""
from __future__ import annotations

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

DATE, BOX, LOC = "2026-12-05", 606, "230/86/38/05"
OUT = ROOT / f"research/evidence-box606-closeout_batch-1342_{DATE}.json"
ID, DONE, OCC_ONLY, CONFLICT = "needs_identity_review", "completed", "occupation_only_found", "conflicting_sources"
U, AM, PR, H, CF = "unresolved", "ambiguous", "probable", "high_confidence", "conflicting"
M, X, E, R = "name_agrees", "name_conflict", "enlistment", "enlisted_reserve_corps"
ED1, ED2, JOHN, PILLOIS, PINKNEY, PIOTROWSKI, PIPP = 36941, 36942, 36943, 36945, 37006, 37014, 37019
AWARDS = "https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf"
YICK = "https://archives.gcah.org/bitstreams/facc5ef3-57fc-4053-825e-a8f618e5eed3/download"
HITS = {
    36936: (M,"1943-07-07",E), 36938: (M,"1944-07-11",E), 36944: (X,None,E),
    37001: (M,"1943-07-15",E), 37005: (M,"1943-10-07",E), 37010: (M,"1945-02-09",E),
    37011: (M,"1943-03-13",E), 37013: (M,"1942-04-20",E), 37015: (X,None,E),
    37016: (M,"1942-09-16",R), 37018: (M,"1943-03-09",E), PIPP: (X,None,E), 37020: None,
    37022: (M,"1943-05-13",E), 37024: (M,"1944-01-03",E), 37025: (M,"1943-03-29",E),
    37026: (M,"1943-04-16",E),
}
OCC = {
    36936: ("726","Cement and concrete finishers",174),
    36938: ("992","Students",304),
    37001: ("627","Fabrication of textile products, not elsewhere classified",173),
    37010: ("056","Photographers",171),
    37011: ("736","Chauffeurs and bus, taxi, truck or tractor drivers",174),
    37013: ("685","Welders and flame cutters",174),
    37016: ("306","General farmers",172),
    37018: ("475","Machinists",173),
    37022: ("724","Brick and stone masons, and tile setters",174),
    37024: ("992","Students",304),
    37025: ("684","Structural- and ornamental-metal workers",174),
    37026: ("485","Welders and flame cutters",174),
}

# The first web probe for each printed row, plus the decisive follow-ups.
# Log searchable names and terms, never protected service references.
PROBES = {
    36936: '"Antonio Pilichi" OSS wartime civilian',
    36937: '"Harlan Pilkington" OSS 1940 wartime job',
    36938: '"Michael A Pilla" WWII OSS occupation',
    36939: '"John Andrew Pillepich" OSS military Norwich 1942',
    36940: '"Robert Pillet" OSS SOE 1943 France Algérie',
    ED1: '"Edward F. Pilley" "Joe E. Ward" Texas OSS army 1942 engineer',
    ED2: '"Pilley" "Joe E. Ward" 1941 1942 Lamb County Edward engineer employment',
    JOHN: '"John A. Pilley" China "Office of Strategic Services" or "OSS" Methodist',
    36944: '"Alphonse A. Pilliccieri" OSS before military employer',
    PILLOIS: '"Paul Pillois" OSS 1944 résistance France',
    36946: '"Mary E Pillsbury" OSS WWII 1944 employment',
    37001: '"Albert V Pilone" WWII prewar job',
    37002: '"Irwin N. Pincus" board economic warfare 1941 occupation',
    37003: '"Alwyn C. Pinder" OSS 1943 company',
    37004: '"Frederick D. Pingree" WWII OSS 1940',
    37005: '"Frank B. Pinkerton" OSS WWII prewar',
    PINKNEY: '"David H. Pinkney" historian OSS 1941 1942 taught before',
    37007: '"Dora B. Pinkney" 1940 1942 wartime employment',
    37008: '"Mildred I Pinkney" OSS or 1940',
    37009: '"Roberta H Pinkney" OSS 1943 office',
    37010: '"John S. Pinover" WWII 1939 1940 job',
    37011: '"Ernest M. Pinson" WWII Army 1940 occupation',
    37012: '"George T. Pinson" WWII OSS company',
    37013: '"John Pintar" OSS military civilian WWII job',
    PIOTROWSKI: 'site:archives.gov "Sgt Wladyslaw Piotrowski" "Pol Army"',
    37015: '"Gere K. Piper" OR "Gero K. Piper" WWII',
    37016: '"Herbert S. Piper" WWII OSS 1940 employer',
    37017: '"Donald R Pipin" WWII OSS',
    37018: '"Eleftherios Pipinias" prewar occupation 1942 OSS',
    PIPP: '"Paul P Hipp" OSS 1942 prewar',
    37020: '"Donald H. Pippens" OSS WWII',
    37021: '"Juliette E. Pippens" OSS 1940',
    37022: '"Luigi Pirastru" OSS 1944 military civilian',
    37023: '"John J. Pirch" OSS WWII 1942',
    37024: '"Elmer F. Pire" OSS WWII employer',
    37025: '"Gus W. Pirpitsakis" OSS civilian employer',
    37026: '"John T Pirpos" WWII Greek OSS civilian',
}
FOLLOW_UP_PROBES = {
    JOHN: '"John A Pilley" intelligence missionary China 1944 1943 army',
    PILLOIS: 'site:archives.gov "Paul Pillois" "Fr gendarme"',
    ED1: '"Edward F. Pilley" "Office of Strategic Services" OR "OSS" "Pilley"',
    PINKNEY: '"David Pinkney" OSS historian Harvard 1941 Princeton appointment',
}

# Each verdict and follow-up is attached to its particular printed row,
# not to all records with the same surname or normalized name.
CASES = {
    36936: ("Antonio Pilichi","Cpl",ARCHIVE,1,H,TEMPORAL,
        "The exact Army card gives a July 1943 date and concrete finishing group. A much later La Spezia namesake is not connected to this U.S. enlistment.",
        "Find the specific construction firm and first posting.",()),
    36937: ("Harlan Pilkington",None,ARCHIVE,1,U,ARCHIVE,
        "A burial transcription names a WWII-era Harlan M. Pilkington, but the middle initial is absent in the OSS index and the source does not connect him to the OSS filing.",
        "Find original personnel and civilian chronology before adopting the burial candidate.",()),
    36938: ("Michael A Pilla",None,ARCHIVE,1,H,TEMPORAL,
        "The matched Army card records July 1944 entry and a student code. An exact-name Navy listing is not shown to be this Army entrant.",
        "Find his school and individual transfer; do not attribute Navy service on name alone.",()),
    36939: ("John A Pillepich",None,DONE,1,H,DONE,
        "Contemporary Norwich records name John Andrew Pillepich as a student and Guidon editor. Later university records of graduate study are postwar; the earlier Norwich claim is retained.",
        "Find the original Army or civilian appointment and earlier paid work if documented.",("norwich",)),
    36940: ("Robert Pillet",None,ARCHIVE,1,PR,ID,
        "A French military archive inventory indexes a resistance-related individual file with the exact name. It does not describe his wartime employer or explicitly link the OSS filing.",
        "Compare the archival file at GR 28 P 4 396 / 137 with the OSS jacket.",("pillet-shd",)),
    ED1: ("Edward F Pilley",None,OCC_ONLY,1,PR,OCC_ONLY,
        "The 1941 newspaper describes the exact-name resident engineer working for consulting engineer Joe E. Ward. Neither newspaper distinguishes the two identical OSS filings, nor establishes that this is the OSS person. No new named work is attached.",
        "Compare both jackets with the Texas Tech reference file, the engineer's contract or payroll, and wartime employment records.",("pilley-1941","pilley-1942","pilley-ttu")),
    ED2: ("Edward F Pilley",None,OCC_ONLY,1,PR,OCC_ONLY,
        "The second printed filing remains separate. The Ward newspaper lead identifies a Texas engineer but cannot select this filing over the other one. No work claim is copied or attributed on that basis.",
        "Review both archival jackets before adopting the newspaper identity or merging the rows.",("pilley-1941","pilley-1942","pilley-ttu")),
    JOHN: ("John A Pilley",None,ID,1,H,DONE,
        "Yick names John Allen Pilley, dates the Methodist teaching placements, and traces the same person into wartime OSS service. The Methodist archival guide independently identifies his earlier Board of Missions correspondence. This resolves the more specific missionary candidate, not the similar Pillepich or Edward Pilley entries.",
        "Find the original transfer and effective dates. Do not infer payroll or a particular employing entity from a sponsored posting.",("pilley-yick-182","pilley-yick-183","pilley-mission-files")),
    36944: ("Alphonse A Pilliccieri","S/Sgt",ARCHIVE,1,PR,ID,
        "The Army surname and reference agree but the given name on that record consists of initials. A similar burial name alone does not resolve his personal file or employer. Also 381 remains the literal cross-reference.",
        "Check the Box 381 cross-reference and obtain the original military card or appointment.",()),
    PILLOIS: ("Paul Pillois",None,ARCHIVE,1,H,TEMPORAL,
        "The OSS board minutes name Paul Pillois in the French resistance context and identify him as a gendarme. These are wartime affiliations, not proof of an employing station or his effective recruitment date.",
        "Seek a French service jacket and dated transfer evidence; keep the gendarmerie posting sequence open.",("pillois-awards","pillois-resistance")),
    36946: ("Mary E Pillsbury",None,ID,1,AM,ID,
        "Several same-name civilian or married-name candidates remain uncorroborated. A postwar obituary index cannot identify the OSS filing or a previous workplace.",
        "Find the original appointment and signed fuller identity.",()),
    37001: ("Albert V Pilone","Pfc",ARCHIVE,3,H,TEMPORAL,
        "The exact Army card dates July 1943 entry and a textile fabrication group. The obituary independently corroborates WWII Army service, not the date or name of the earlier civilian employer.",
        "Find the textile employer and compare the England and OSS assignments.",("pilone-obit",)),
    37002: ("Irwin N Pincus",None,DONE,1,H,DONE,
        "Walt Rostow's Enemy Objectives Unit table identifies Irwin N. Pincus and the Board of Economic Warfare. The existing precursor agency affiliation is retained; no earlier civilian firm is identified.",
        "Find the Board appointment, prior civilian work, and individual OSS transfer date.",("pincus-rostow",)),
    37003: ("Alwyn C Pinder",None,ARCHIVE,1,U,ARCHIVE,
        "No independent match of the distinct name and initial ties the indexed person to a firm, military branch, or dated civilian post.",
        "Request the original filing for a fuller name, nationality if documented, and earlier work.",()),
    37004: ("Frederick D Pingree",None,ID,1,AM,ID,
        "Same-surname and military variants include a different generation without a link to this exact initial and ungraded OSS record.",
        "Find signed identity and appointment chronology.",()),
    37005: ("Frank B Pinkerton",None,ARCHIVE,1,H,TEMPORAL,
        "The exact Army card includes a junior suffix and dates October 1943 enlistment. Civilian code 993 does not establish a recognized occupation here.",
        "Find the workplace and wartime posting in original personnel papers.",()),
    PINKNEY: ("David Pinkney",None,ID,1,PR,ID,
        "The AHA obituary and the institutional biography describe David H. Pinkney's graduate training and wartime OSS service. The unnumbered index omits the middle initial, so the candidate is qualified rather than definitively linked.",
        "Compare the original OSS appointment and exact Navy chronology; do not project postwar university jobs backward.",("pinkney-aha","pinkney-sfhs")),
    37007: ("Dora B Pinkney",None,ARCHIVE,1,U,ARCHIVE,
        "Exact-name and institutional candidates do not establish the indexed initial, a wartime identity, or an earlier employer. The other Pinkney listings are not corroboration.",
        "Find the signed civilian appointment and earlier employer.",()),
    37008: ("Mildred I Pinkney",None,ARCHIVE,1,U,ARCHIVE,
        "Directory and variant search results do not independently tie this name and middle initial to wartime OSS work.",
        "Identify the original office and dated prior position.",()),
    37009: ("Roberta H Pinkney",None,ARCHIVE,1,U,ARCHIVE,
        "No contemporary directory or institutional record independently connects the exact initial to the OSS filing.",
        "Locate the signed original appointment and prior civilian post.",()),
    37010: ("John S Pinover","Pvt",ARCHIVE,1,H,TEMPORAL,
        "The exact Army card records February 1945 entry and the photographer category. Later names and family references cannot name the earlier photographic employer.",
        "Find a professional directory, payroll or dated wartime transfer.",()),
    37011: ("Ernest M Pinson","Cpl",ARCHIVE,1,H,TEMPORAL,
        "The exact card dates March 1943 entry and a driver category. A same-name directory entry does not establish the employing company or corroborate the OSS chronology.",
        "Identify the driving employer and first military unit.",()),
    37012: ("George T Pinson",None,ID,1,AM,ID,
        "Same-initial names include a later inventor, but the later patent does not tie him to the OSS filing or prove a prewar employer.",
        "Check signed appointment papers and wartime records.",()),
    37013: ("John Pintar","T/5",ARCHIVE,1,H,TEMPORAL,
        "The exact Army card dates April 1942 entry and a welding and flame-cutting group. The writer John I. Pintar is not independently tied to this filing.",
        "Find the named shop and unit; match a memoir only with a separate identifier.",()),
    PIOTROWSKI: ("Wladyslaw Piotrowski","Sgt",ARCHIVE,1,H,TEMPORAL,
        "The OSS board names the exact sergeant in the Polish Army. It distinguishes him from officers and other Polish namesakes but does not establish his earliest posting or individual transfer date.",
        "Find the Polish service jacket and dated original assignment orders.",("piotrowski-awards",)),
    37015: ("Gero K Piper",None,ID,1,PR,ID,
        "The index says Gero and the Army card says Gere; the shared-looking name and matching private field were not enough to adjudicate the given-name difference. No occupation or date is attributed from that card.",
        "Find a signed form or original military card image before resolving the spelling.",()),
    37016: ("Herbert S Piper",None,ARCHIVE,1,H,TEMPORAL,
        "The exact Army form gives September 1942 reserve entry and a general farming category. It does not establish a farm, tenancy, ownership, activation, or first unit.",
        "Find the farm or employer and active-duty orders.",()),
    37017: ("Donald R Pipin","Sgt",ARCHIVE,1,U,ARCHIVE,
        "The exact Pipin index spelling and the Pippin/Pippen search variants do not corroborate an early assignment or employer for this particular sergeant.",
        "Locate the signed name and service file before adopting a variant.",()),
    37018: ("Eleftherios Pipinias","Pfc",TEMPORAL,1,H,TEMPORAL,
        "The matched card dates Army entry and encodes machinists. The Denver roster and contemporary OSS source support distinct wartime affiliations but do not establish the exact first transfer or earlier workplace.",
        "Retain the existing Company C claim and trace dated transfer and named shop records.",("pipinias-roster","pipinias-oss")),
    PIPP: ("Paul P Pipp",None,CONFLICT,1,CF,CONFLICT,
        "The Army card uses Hipp and the same private field is printed under the separately indexed Hipp and Pipp profiles. Neither a new occupation nor a merger is authorized.",
        "Compare both original jackets with the Army field and signed names.",("hipp-other",)),
    37020: ("Donald H Pippens","T/5",ARCHIVE,3,U,ARCHIVE,
        "The exact-field comparison is empty; the printed technician grade and Pippens variants do not identify a dated earlier role.",
        "Find the signed original service and civilian work records.",()),
    37021: ("Juliette E Pippens",None,ARCHIVE,1,U,ARCHIVE,
        "No external identity or employing-office source connects the exact given name and initial to the ungraded filing. The adjacent Pippens is not evidence of a family relationship.",
        "Find the original civilian appointment and prior employer.",()),
    37022: ("Luigi Pirastru","Pvt",ARCHIVE,1,H,TEMPORAL,
        "The exact Army card records May 1943 entry and a masonry and tile-setting category. An Italian intellectual with the same name is not linked to this American Army record.",
        "Find the individual construction firm or contracting history and first posting.",()),
    37023: ("John J Pirch",None,ARCHIVE,1,U,ARCHIVE,
        "Earlier service and later engineering namesakes remain unlinked to the exact unnumbered OSS filing.",
        "Check original appointment, middle name and previous employment.",()),
    37024: ("Elmer F Pire",None,ARCHIVE,1,H,TEMPORAL,
        "The exact Army card records January 1944 entry and the student code. It does not name a school, employer, or earlier military unit.",
        "Find educational and early assignment records.",()),
    37025: ("Gus W Pirpitsakis",None,ARCHIVE,1,H,TEMPORAL,
        "The exact Army card dates March 1943 entry and structural or ornamental metal work. The unfamiliar grade code is not expanded to a rank.",
        "Find the named metal shop and original assignment orders.",()),
    37026: ("John T Pirpos",None,ARCHIVE,1,H,TEMPORAL,
        "The exact Army card records April 1943 entry and welding or flame cutting. An independent Greek Operations roster names him during OSS service, not his former employer or first attachment date.",
        "Find the named firm and original service-to-OSS transfer.",("pirpos-oss",)),
}


def validate(db, archive):
    rows = {100*page+r:(grade,note,loc) for page,r,grade,note,loc in db.execute(
        "SELECT source_page,source_row_number,rank_raw,notes_raw,archive_location FROM source_records WHERE box_number=?",(BOX,))}
    if rows!={r:(d[1],"Also 381" if r==36944 else None,LOC) for r,d in CASES.items()}:
        raise ValueError("Recheck Box 606 boundaries, grades, and cross-reference.")
    checks={100*v["page"]+v["row"]:v for v in compare(db,archive,369,370,True,True)["rows"]
            if 100*v["page"]+v["row"] in CASES}
    if checks.keys()!=HITS.keys():
        raise ValueError("Recheck the Box 606 Army comparison scope.")
    for r,v in checks.items():
        matches=v["matches"]
        verdicts=[(m["name_alignment"],historical_entry_date(m["army_entry_date_code"]) if m["name_alignment"]==M else None,
                   m["private_card_context"]["layout"]) for m in matches]
        expected=[HITS[r]] if HITS[r] else []
        if verdicts!=expected or v["shared_identifier"]!=(r==PIPP) or v["comparison_basis"]!="exact_eight_digit":
            raise ValueError(f"Recheck the Army comparison at {r}.")
        if r in OCC and matches[0]["civilian_occupation_code"]!=OCC[r][0]:
            raise ValueError(f"Recheck the documented civilian category at {r}.")
    links=list(db.execute("""SELECT s.source_page*100+s.source_row_number,l.person_id
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        WHERE s.source_page*100+s.source_row_number IN (20912,36941,36942,37019)"""))
    if len(links)!=4 or len({p for _,p in links})!=4:
        raise ValueError("Recheck separate Pilley filings and the Hipp/Pipp conflict.")


def roles(r):
    if r==JOHN:
        return [
            result("mount","Mt. Herman School, Darjeeling","Methodist-sponsored school assignment",
                   "professional_affiliation","high",C,"Board assignment in August 1944; OSS volunteer service reported from September",
                   "strongly_date_bounded",
                   "Yick places Pilley at the Board of Missions' school assignment in Darjeeling before he volunteered for wartime OSS service the following month.",
                   "Named as the latest documented affiliation. The evidence does not say whether the school directly employed him or when the assignment ended.",
                   ("pilley-yick-183",),("pilley-mission-files",),start="1944-08",immediate=True,location=("Darjeeling",None,"British India")),
            result("college","Anglo-Chinese College at Yangkow","Teacher on a Methodist mission assignment",
                   "professional_affiliation","high",C,"Returned to the college in late 1941 and left Fukien in 1944",
                   "documented_prewar",
                   "The study places Pilley among the teachers at the Anglo-Chinese College's wartime relocation at Yangkow before his move to India.",
                   "The Methodist Board sponsored the teaching; the source does not identify a separate employment contract with the college.",
                   ("pilley-yick-183",),("pilley-yick-182","pilley-mission-files"),start="1941",end="1944",location=("Yangkow","Fukien","China")),
            result("mission","Methodist Board of Missions","Mission-sponsored educator",
                   "professional_affiliation","high",B,"Accepted for teaching by 1940; a further posting documented in August 1944",
                   "documented_prewar",
                   "Yick describes the Methodist Board of Missions accepting Pilley for teaching. The church archive indexes his 1940–41 missionary files.",
                   "The record establishes the sponsoring body, not who issued a salary or employment contract.",
                   ("pilley-yick-182","pilley-mission-files"),("pilley-yick-183",),start="1940"),
        ]
    if r==PILLOIS:
        return [
            result(None,None,"Participant in the French Resistance","professional_affiliation","high",A,
                   "Active before documented collaboration with the American mission; exact dates not recorded","documented_prewar",
                   "The OSS board minutes list Pillois among people already involved in the French Resistance before assisting American missions.",
                   "The minutes do not identify a specific resistance organization, salaried job or effective date for an OSS assignment.",
                   ("pillois-resistance",),("pillois-awards",),location=(None,None,"France")),
            result("gendarmerie","French gendarmerie","Gendarme","military_assignment","medium",A,
                   "Status recorded in OSS award material; station and appointment dates unknown","temporal_relation_uncertain",
                   "An OSS award record identifies Paul Pillois as a French gendarme and references his recruitment in France.",
                   "The wartime identification does not establish when his gendarmerie posting began, which post he held, or his immediate transfer.",
                   ("pillois-awards",),("pillois-resistance",),location=(None,None,"France")),
        ]
    if r==PINKNEY:
        return [result("oberlin","Oberlin College","Student (reported)","student","medium",B,
                       "Oberlin studies before the Harvard doctorate in 1941","documented_prewar",
                       "The American Historical Association obituary describes Oberlin study before Pinkney's graduate work at Harvard and wartime OSS service.",
                       "The index omits the middle initial. This is a qualified candidate education entry, not an employer or dated transfer.",
                       ("pinkney-aha",),("pinkney-sfhs",),location=("Oberlin","Ohio","United States"))]
    if r==PIOTROWSKI:
        return [result("polish-army","Polish Army","Sergeant","military_assignment","medium",A,
                       "Status in wartime OSS awards minutes; entry and posting dates unknown","temporal_relation_uncertain",
                       "The OSS board's list describes Sergeant Wladyslaw Piotrowski as Polish Army personnel.",
                       "The wartime branch is documented, but the record does not establish the individual unit or whether it immediately preceded OSS work.",
                       ("piotrowski-awards",))]
    if r not in HITS or not HITS[r] or HITS[r][0]!=M:
        return []
    _,day,layout=HITS[r]
    title="Enlisted Reserve Corps entry" if layout==R else "U.S. Army enlistment"
    basics=[result("army","U.S. Army",title,"military_assignment","medium",A,
                   f"Recorded {day}; first posting and individual OSS date unknown","temporal_relation_uncertain",
                   f"The matched Army card dates {title} to {day}.",
                   "Reserve entry does not establish activation." if layout==R else
                   "The Army date does not establish an earliest unit or its place in the personal OSS chronology.",
                   ("army-data","tech"),("timeline",),start=day)]
    if r in OCC:
        code,label,image=OCC[r]
        basics.append(result(None,None,label+" (Army civilian category)","student" if code=="992" else "unknown",
                             "medium",A,f"Recorded {day}; underlying civilian dates unknown","temporal_relation_uncertain",
                             f"The Army card uses the civilian category {code}: {label.lower()}.",
                             "The historical code does not give the institution or an employer.",
                             ("army-data",f"code-{image}"),("tech",)))
    return basics


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion must follow the start of the review.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate(db,archive)
    idx,army,tech,codes=official()
    previous={s["key"]:s for batch in ("758","759","760") for path in (ROOT/"research").glob(f"*batch-{batch}_2026-10-12.json")
              for s in json.loads(path.read_text(encoding="utf-8"))["sources"]}
    out={k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    reviewer="Before OSS: Box 606 documentary review"
    for page,first,last in ((369,36,46),(370,1,26)):
        p=f"b1342-p{page}-"
        docs=[
            dict(index_doc(idx,p,page,first,BOX),locator=f"Printed p. {page}, rows {first}–{last}; protected fields withheld"),
            dict(army,key=p+"army-data",locator="Independent private field comparison; protected fields not transcribed"),
            dict(tech,key=p+"tech",locator="Wartime Army entry and reserve record layouts"),
            source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
                   "Establishment and dissolution of OSS",A),
            *[dict(codes,key=p+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
                   locator=f"Army civilian occupational classification, PDF image {im}")
              for im in sorted({v[2] for k,v in OCC.items() if k//100==page})],
        ]
        orgs=[existing_org(db,p+"army",ARMY_ID)]
        def doc(k,url,title,author,publisher,date,loc,quality):
            docs.append(source(p+k,url,title,author,publisher,date,loc,quality))
        def old(k,ref):
            docs.append(dict(previous[ref],key=p+k))
        def org(k,name,kind,sector,country,note):
            orgs.append(dict(key=p+k,canonical_name=name,historical_name=name,organization_type=kind,
                             sector=sector,country=country,normalization_notes=note))
        if page==369:
            old("norwich","norwich-guidon-b758")
            old("pilley-1942","lamb-county-leader-b758")
            doc("pilley-1941","https://newspapers.swco.ttu.edu/server/api/core/bitstreams/783b0f64-6169-43dd-9825-1dfb3a7d58a2/content#page=20",
                "Lamb County Leader: county road construction",None,"Texas Tech Southwest Collection","1941",
                "PDF image 20; names Pilley and consulting engineer Ward; unlinked candidate",C)
            doc("pilley-ttu","https://www.depts.ttu.edu/swco/reference/reference-list/ref-p.php",
                "Southwest Collection reference file list: P",None,"Texas Tech University",None,
                "Edward F. Pilley reference-file entry; contents not inspected",B)
            doc("pillet-shd","https://museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/196.pdf#page=356",
                "Dossiers des réseaux et des agents des services spéciaux de la Seconde Guerre mondiale",None,
                "Service historique de la Défense / Musée de la Résistance en ligne",None,
                "PDF image 356; GR 28 P 4 396 / 137, Robert Pillet; candidate file, no contents reviewed",A)
            for printed,img in ((182,2),(183,3)):
                doc(f"pilley-yick-{printed}",YICK+f"#page={img}",
                    "Methodist Missionary Contributions to Sino-American Friendship: The Caldwells and the Pilleys in Pre-1949 China",
                    "Joseph K. S. Yick","Methodist History","2007-04",
                    f"Printed p. {printed}, PDF image {img}; Methodist appointments and their relationship to OSS",C)
            doc("pilley-mission-files","https://assets.cengage.com/gale/psm/9500057C.pdf#page=22",
                "Missionary Files: Methodist Church",None,"General Commission on Archives and History / Gale",None,
                "Reel 41, frame 0636, Rev. John A. Pilley, 1940–1941; directory description only",B)
            doc("pillois-awards",AWARDS+"#page=127","Office of Strategic Services awards material",
                "OSS Awards and Decorations Board","National Archives","1945",
                "PDF image 127, SO Branch continuation; gendarme and recruitment identification",A)
            doc("pillois-resistance",AWARDS+"#page=167","Office of Strategic Services awards minutes",
                "OSS Awards and Decorations Board","National Archives","1945",
                "PDF image 167, item 6; named French participants already active with the Resistance",A)
            orgs.append(existing_org(db,p+"mission","382bdd89-d4a7-5d52-b31c-6d817a6c4287"))
            org("mount","Mt. Herman School, Darjeeling","mission school","academia_and_research","British India",
                "Historical spelling from Yick; the Board's placement is not a verified employment contract.")
            org("college","Anglo-Chinese College at Yangkow","college","academia_and_research","China",
                "Wartime relocation of the Anglo-Chinese College; distinguish this period from later campuses and institutions.")
            org("gendarmerie","French gendarmerie","military police institution","military","France",
                "National service as characterized by the OSS record; no individual station is inferred.")
        else:
            old("pilone-obit","pilone-obituary-b759")
            old("pincus-rostow","nara-secrets-war-b759")
            old("pinkney-sfhs","sfhs-pinkney-b759")
            old("pipinias-roster","denver-10th-roster-b759")
            old("pipinias-oss","pipinias-oss-missions-b759")
            old("pirpos-oss","pirpos-oss-missions-b760")
            docs.append(dict(index_doc(idx,p,209,12,336),key=p+"hipp-other"))
            doc("pinkney-aha","https://www.historians.org/perspectives-article/david-h-pinkney-1914-93/",
                "David H. Pinkney (1914–93)",None,"American Historical Association","1993",
                "Career chronology: Oberlin, Harvard, OSS and Navy, followed by university teaching",B)
            doc("piotrowski-awards",AWARDS+"#page=6","Office of Strategic Services awards minutes",
                "OSS Awards and Decorations Board","National Archives","1945",
                "Official online PDF image 6, Bronze Star list; exact name, sergeant and Polish Army",A)
            orgs.append(existing_org(db,p+"oberlin","16dafe5b-0c9d-540b-bc4c-51008fc287fa"))
            org("polish-army","Polish Army","military branch","military","Poland",
                "The OSS record identifies the broad branch; no command or force affiliation is inferred.")
        cases={}
        for r,(name,_,prior,n,identity,status,match,next_action,context) in CASES.items():
            if r//100==page:
                variants=["John Allen Pilley"] if r==JOHN else None
                cases[r%100]=(name,BOX,prior,n,identity,status,variants,match,f"Box {BOX}, {LOC}: {next_action}",
                               context+(("army-data",) if r in HITS else ()),roles(r))
        part=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer=reviewer)
        for d in part["sources"]:
            d["access_date"]=DATE
        for attempt in part["research_attempts"]:
            r=100*page+int(attempt["key"].rsplit("-",1)[-1])
            _,_,_,_,_,_,match,_,_=CASES[r]
            queries=[PROBES[r],*([FOLLOW_UP_PROBES[r]] if r in FOLLOW_UP_PROBES else [])]
            attempt.update(query_variant_type="box606_documentary_review",research_notes=match,rejection_reasons=match,
                           query_text="; ".join(queries))
        for update in part["person_updates"]:
            update["archival_review_priority"]=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",
                                                        (update["person_id"],)).fetchone()[0]
        for key in out:
            out[key].extend(part[key])
    return dict(bundle_version="b1342-box606-closeout-v1",reviewer=reviewer,**out)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        payload=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(payload)
    OUT.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
