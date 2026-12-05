"""Box 652: verify prior broadcast, Army and educational affiliations."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _verified_scan, historical_entry_date
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX, PAGE, P = "2026-12-05",652,396,"b1388-box652-"
OUT = ROOT / f"research/evidence-box652-closeout_batch-1388_{DATE}.json"
REVIEWER = "Before OSS: Box 652 documentary review"
U,H,CONFIRMED = "unresolved","high_confidence","confirmed"
IDENTITY,OCC = "needs_identity_review","occupation_only_found"
EARLY,OPEN = "documented_prewar","temporal_relation_uncertain"
ENTRY,RES = "enlistment","enlisted_reserve_corps"
HENSON,RAYMOND,VINCENT,ANTHONY,ALFRED,ROBERT = 3,24,25,26,27,28
SHORT = {21,30,31,32}
NO_HIT = {4,*SHORT}
BEFORE_OSS = {5,6,10}
ARMY = {
    5: ("name_agrees","151040","999",ENTRY,None,None),
    6: ("name_agrees","160442","263",RES,172,"Firemen, fire department"),
    10:("name_agrees","070342","783",ENTRY,177,"Mechanics and repairmen, not elsewhere classified"),
    13:("surname_given_only","140742","106",ENTRY,171,"Financial institution clerks, not elsewhere classified"),
    14:("name_conflict","290343","992",ENTRY,304,"Student"),
    15:("name_agrees","170345","922",ENTRY,174,"Occupations in extraction of minerals, not elsewhere classified"),
    18:("name_agrees","220942","814",RES,173,"Occupations in manufacture of knit goods"),
    19:("name_agrees","201143","685",ENTRY,174,"Welders and flame cutters"),
    25:("name_agrees","270742","175",RES,171,"Salespersons"),
    26:("name_conflict","081242","125",RES,171,"Office machine operators"),
}
FROZEN_VARIANTS = {
    13:("OREN ROBINSON","Oren Robinson"),
    14:("PHILIP L ROBINSON","Philip L Robinson"),
    26:("ANTHONY A ROCCA","Anthony A Rocca"),
}
RAYMOND_ID = ("The distinctive initialized name, 1975 interview, agency biography, earlier broadcast role and documented "
              "Rome OSS service support the same person. The two accounts agree on agency sequence but differ in intake "
              "and OSS dates. No Box 652 appointment or first duty orders have been examined.")
RAYMOND_DATES = ("The interview summary places broadcast intake in April 1942 and OSS entry around September 1943. "
                 "The agency biography dates them to 3 May 1942 and April 1944. Both put broadcast analysis first; "
                 "neither provides its end date or conclusively excludes an intervening appointment.")
HENSON_ID = ("The National Park Service's archival study identifies Colonel Henson L. Robinson as a career Army field "
             "artillery officer and later OSS official, with a cited wartime order using the initials. A contemporary "
             "Field Artillery Journal listing independently aligns on full indexed name and rank. No personal transfer order was examined.")

ROWS = {
    3: ("Henson L Robinson","Col",H,TEMPORAL,("henson-nps","henson-order","artillery-journal"),HENSON_ID,
        "Find his last field artillery posting and first OSS orders; do not use an internal OSS assignment as his predecessor."),
    4: ("Hubert E Robinson","T-4",U,ARCHIVE,(),
        "The exact protected field did not produce an Army intake record. A common name and enlisted grade do not secure a previous assignment.",
        "Verify the original protected field, branch and earliest duty orders."),
    5: ("James C Robinson","Pfc",CONFIRMED,TEMPORAL,(),
        "The exact Army record dates October 1940 intake before OSS was created. Its nonspecific occupation field does not supply a civilian job.",
        "Find an earlier work statement and the dated unit history before OSS."),
    6: ("James R Robinson","S/Sgt",CONFIRMED,OCC,(),
        "The exact April 1942 Enlisted Reserve Corps card contains the fire department firemen category, not a department name or active-duty reporting date.",
        "Identify a civil or municipal fire department in a dated roster and locate active-duty orders."),
    7: ("Jay T Robinson","SP-8",U,ARCHIVE,(),
        "The literal SP-8 grade and an initialized name do not establish an employing agency or a specialty.",
        "Read the signed appointment and an independent locality or professional credential."),
    8: ("John G Robinson","",U,ARCHIVE,(),
        "No corroborated match for a common unranked name. A same-name directory cannot establish this filing's employer.",
        "Obtain signed full name, jurisdiction, and dated work before appointment."),
    9: ("John L Robinson","Capt",U,ARCHIVE,(),
        "Different same-name service histories lack an independent link to the indexed captain.",
        "Check signed commission, branch and a second person-level identifier."),
    10:("John W Robinson Jr.","S/Sgt",CONFIRMED,OCC,(),
        "Exact name, suffix and protected field support March 1942 Army entry and a mechanics/repairmen category with no trade specialty or firm given.",
        "Identify an earlier employer and first dated posting without filling the gap from a same-name filing."),
    11:("Joseph A Robinson","",U,ARCHIVE,(),
        "The unranked common name does not distinguish prewar candidates.",
        "Find signed full name, a locality, and employment or appointment dates."),
    12:("Kenneth L Robinson","Capt",U,ARCHIVE,(),
        "Same-name wartime officers do not corroborate the protected field and Box 652 appointment.",
        "Identify the branch, commission and first duty from signed records."),
    13:("Oren H Robinson","T-5",CONFIRMED,TEMPORAL,(),
        "The exact nonshared field matches the distinctive Oren Robinson Army name without H. July 1942 intake records a financial-institution clerks category, not a bank or an exact role.",
        "Confirm the middle name and find a dated financial workplace and first duty assignment."),
    14:("Phillip L Robinson","S/Sgt",CONFIRMED,TEMPORAL,(),
        "The nonshared exact field agrees on surname and L.; the Army entry spells the given name Philip. It gives a March 1943 student category, not a school or an employer.",
        "Verify both spellings on signed records and identify the institution only if documented."),
    15:("Roy M Robinson","Pvt",CONFIRMED,TEMPORAL,(),
        "The exact March 1945 card records a residual mineral extraction category, not a named mine, oil firm or workplace. The postwar Union Oil namesake remains unlinked.",
        "Locate the pre-service work statement and first OSS orders; do not infer an industry subdivision from the code."),
    16:("Virginia C Robinson","Caf-4",U,ARCHIVE,(),
        "No dated employer or signed appointment ties this C. filing to a namesake; Virginia M. is separate.",
        "Find full middle name and a contemporaneous federal or civilian work record."),
    17:("Virginia M Robinson","P-3",U,ARCHIVE,(),
        "The P-3 grade and M. do not establish an employer, and do not identify the adjacent C. filing.",
        "Find signed appointment and an independently dated earlier job."),
    18:("Wilfred L Robinson","Pvt",CONFIRMED,TEMPORAL,(),
        "Exact September 1942 Enlisted Reserve Corps entry records knit-goods manufacturing without a named mill or start of active duty.",
        "Find the manufacturer in a dated employment source and recover the active-duty report date."),
    19:("William H Robinson","Pvt",CONFIRMED,TEMPORAL,(),
        "The exact November 1943 Army record supplies the combined welders and flame-cutters category, not an employer or particular trade assignment.",
        "Find a signed earlier workplace and date of first OSS duty."),
    20:("Charles B Robison","Maj",U,ARCHIVE,(),
        "A different surname Robinson is not a correction of the printed Robison. No exact commission and independent chronology match.",
        "Obtain the original protected field, signed commission and a corroborating dated assignment."),
    21:("Paul E Robison","2nd Lt",U,ARCHIVE,(),
        "A leading-zero comparison of the short field was negative and does not identify an officer or rule out earlier service.",
        "Compare a commissioned roster against the original signed E. and date of first duty."),
    22:("Martha J Robyn","Caf-5",U,ARCHIVE,(),
        "The literal Robyn spelling and CAF grade remain intact. Variant-name leads did not document an attributable earlier job.",
        "Verify the signed surname and both the appointment and earlier employer."),
    23:("Maria T Rocca","",U,ARCHIVE,(),
        "No independent identity or employment record supports this unranked filing; adjacent Rocca entries supply neither kinship nor occupation.",
        "Check signed name, nationality if documented and dated prior institution."),
    RAYMOND:("Raymond G Rocca","",H,TEMPORAL,("rocca-bio","rocca-interview","broadcast-history"),
        RAYMOND_ID,"Read the original personnel actions to resolve start/exit dates at the broadcast service and exact OSS entry."),
    VINCENT:("Vincent M Rocca","1st Sgt",CONFIRMED,TEMPORAL,("vincent-nps",),
        "The exact July 1942 Reserve Corps card records a salespersons category; the NPS history corroborates his later OSS communications work. The Army entry does not name a store or prove civilian radio employment.",
        "Find a dated commercial employer and official active-duty/OSS orders; do not borrow Raymond's broadcast affiliation."),
    ANTHONY:("Anthony A Rocco","T-5",CONFIRMED,TEMPORAL,(),
        "Exact nonshared protected field and both given-name elements link the December 1942 Reserve Corps card carrying Rocca, not printed Rocco. Office machine operators is a civilian category without a named employer.",
        "Compare the signed surname, actual active-duty date and a named office if documented."),
    ALFRED:("Alfred Roch","",U,IDENTITY,("roch-catalog",),
        "Capt is literally in the middle-initial column, with the rank cell blank; the existing corrected normalized rank preserves that layout. Confracourt's Alfred Roch dossier is a plausible French captain lead, but the index has no independent identifying bridge.",
        "Compare original Box 652 signed name and the French dossier; do not assign nationality, branch, or prior work from the displaced grade."),
    ROBERT:("Robert Rochard","",U,IDENTITY,("rochard-shd","rochard-aviation"),
        "The French defense register establishes a dossier for Robert Lionel Rochard, and an aviation history reports earlier assignments for a compatible name. The rankless American filing supplies no identifier or alias to link the French career.",
        "Compare the Box 652 jacket with GR 16 P 515806 and signed French or Allied orders before importing a unit."),
    29:("Gerald E Roche","",U,ARCHIVE,(),
        "The unranked and initialized name does not distinguish same-name military and civilian careers.",
        "Find signed full name, date and original institution."),
    30:("Thomas J Roche","SK 2/c",U,ARCHIVE,(),
        "The naval storekeeper rating is preserved. A leading-zero Army comparison is not proof about Navy service or a civilian store job.",
        "Locate the naval muster and original orders using the protected field."),
    31:("William H Roche Jr.","2nd Lt",U,ARCHIVE,(),
        "No short-field comparison hit or signed commission securely links other William H. Roche Jr. careers.",
        "Check signed commission, suffix and branch before naming a prior assignment."),
    32:("John H Rochelle","2nd Lt",U,ARCHIVE,(),
        "The padded comparison did not match. The surname and rank alone do not establish a first unit or work history.",
        "Verify signed name and the original officer field, then establish a dated assignment."),
}


def verify(db,archive):
    printed=db.execute("""
        SELECT s.source_row_number,s.display_name,coalesce(s.rank_raw,''),coalesce(s.notes_raw,''),
               s.archive_location,l.person_id,e.research_status,e.research_attempt_number
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities e USING(person_id) WHERE s.source_page=? AND s.box_number=? ORDER BY 1
    """,(PAGE,BOX)).fetchall()
    assert len(printed)==len({x[5] for x in printed})==30
    assert {x[0] for x in printed}==set(ROWS)==set(range(3,33))
    for r,name,rank,notes,loc,_,status,attempt in printed:
        assert (name,rank,notes,loc,status,attempt)==(
            *ROWS[r][:2],"","230/86/39/05",ARCHIVE,4 if r==20 else 2),r
    assert db.execute("""
       SELECT middle_initial_raw,rank_raw,rank_normalized,visual_review_status
       FROM source_records WHERE source_page=396 AND source_row_number=27
    """).fetchone()==("Capt",None,"CAPT","reviewed_corrected")
    indexed,records=plan(db,PAGE,PAGE,True)
    cards,_,_,_=_verified_scan(archive,indexed,ARMY_BULK_SHA256)
    known={x["row"]:x for x in records.values() if x["row"] in ROWS}
    assert set(known)==set(ARMY)|NO_HIT
    actual={}
    for card in cards:
        row=records[card.source_record_id,card.person_id]["row"]
        if row in ROWS:
            assert row not in actual,row
            actual[row]=(card.alignment,card.entry_date_code,card.occupation_code,card.card_layout)
            if row in FROZEN_VARIANTS:
                assert set(card.army_name.split())==set(FROZEN_VARIANTS[row][0].split()),row
    assert actual=={r:d[:4] for r,d in ARMY.items()}
    for r,d in known.items():
        assert not d["shared_identifier"] and d["comparison_basis"]==(
            "seven_digit_zero_padded_lead" if r in SHORT else "exact_eight_digit"),r


def roles(r):
    if r==HENSON:
        return [result("field-artillery","U.S. Army Field Artillery","Career field artillery officer",
                       "military_assignment","high",B,"Earlier service; no start or end date established",EARLY,
                       "The archival study identifies Henson L. Robinson as a career Army officer from field artillery before describing his OSS assignments.",
                       "The study does not identify his last pre-OSS unit, the date he joined OSS or an earlier civilian employer.",
                       ("henson-nps",),("henson-order","artillery-journal"))]
    if r==RAYMOND:
        return [
            result("broadcast","Foreign Broadcast Intelligence Service","Italian broadcast analyst",
                   "government_assignment","high",A,"1942 entry; April and 3 May reported separately","probable_immediate",
                   "An agency biography and interview summary document Raymond George Rocca's Italian broadcast analysis for the federal broadcast service before he joined OSS.",
                   RAYMOND_DATES+" The FCC service was named Foreign Broadcast Monitoring Service until 28 July 1942.",
                   ("rocca-bio","rocca-interview"),("broadcast-history",),start="1942",
                   location=("Washington","District of Columbia","United States")),
            result("berkeley","University of California, Berkeley","Political science and international relations student",
                   "student","high",A,"AB in 1938, MA in 1939, and doctoral work documented through April 1942",EARLY,
                   "Rocca's biography records Berkeley degrees in 1938 and 1939 and doctoral study and oral examinations through April 1942.",
                   "The biography states that he passed oral examinations, not that a doctorate was awarded or that Berkeley employed him.",
                   ("rocca-bio","rocca-interview"),end="1942",location=("Berkeley","California","United States")),
        ]
    if r not in ARMY:
        return []
    alignment,raw,code,layout,img,label=ARMY[r]
    date=historical_entry_date(raw)
    title="Army Enlisted Reserve Corps entry" if layout==RES else "Army enlistment (unit unknown)"
    grade,basis=("high",EARLY) if r in BEFORE_OSS else ("medium",OPEN)
    precision=("Reserve entry without an active-duty date" if layout==RES else "Date on Army entry card")
    note=("Reserve entry does not establish active-duty reporting, a named unit, or the date of first OSS service."
          if layout==RES else "The Army entry does not establish the first unit or the date of first OSS duty.")
    observations=[result("army","U.S. Army",title,"military_assignment",grade,A,precision,basis,
                         f"The matched Army card dates {title.lower()} to {date}.",note,("army","tech"),start=date)]
    if not label:
        return observations
    kind="student" if code=="992" else "unknown"
    detail=("The generic category does not identify a school, completed degree or employer." if kind=="student" else
            "The category does not identify a specific role or employer.")
    if r==15:
        detail+=" It does not identify the extractive industry, and the unlinked later Union Oil result is not evidence of oil-company employment."
    observations.append(result(None,None,label+" (Army civilian category)",kind,grade,A,
                               "Civilian category recorded at Army entry",basis,
                               f"The matched Army card records civilian category {code}: {label}.",detail,("army",f"code{img}")))
    return observations


def documents():
    idx,army,tech,code=official()
    docs=[
        dict(index_doc(idx,P,PAGE,3,BOX),locator="Printed p. 396, rows 3–32; Box 652; protected fields withheld"),
        dict(army,key=P+"army",locator="Box 652 exact and comparison-only checks; protected identifiers withheld"),
        dict(tech,key=P+"tech",locator="Physical images 45–46; Army and Enlisted Reserve Corps entry fields"),
    ]
    docs += [dict(code,key=P+f"code{i}",stable_url=code["stable_url"]+f"#page={i}",
                  locator=f"Physical image {i}; civilian occupation code tables")
             for i in sorted({v[4] for v in ARMY.values() if v[4]})]
    nps="https://irma.nps.gov/DataStore/FileSource/Get/2205578?filename=Chambers_2008_OSSTrainingintheNationalParksandServiceAbroadinWWII.pdf"
    rocca="https://www.archives.gov/files/research/jfk/releases/2018/104-10150-10011.pdf"
    specs=(
        ("henson-nps",nps+"#page=74","OSS Training in the National Parks and Service Abroad in World War II",
         "John Whiteclay Chambers II","National Park Service","2008","Printed p. 69, earlier field artillery career and later OSS assignments",B),
        ("henson-order",nps+"#page=82","OSS Training in the National Parks and Service Abroad in World War II",
         "John Whiteclay Chambers II","National Park Service","2008","Printed p. 77, note 172; cites signed H. L. Robinson order, RG 226 E133 Box 163 Folder 1401",B),
        ("artillery-journal","https://tradocfcoeccafcoepfwprod.blob.core.usgovcloudapi.net/fires-bulletin-archive/1946/SEP_1946/SEP_1946_FULL_EDITION.pdf#page=46",
         "The Field Artillery Journal: awards list",None,"The United States Field Artillery Association; U.S. Army Fires archive",
         "1946-09","Printed p. 540; Colonel Henson L. Robinson, corroborates name and rank, not entry chronology",C),
        ("rocca-bio",rocca+"#page=50","Biography: Raymond George Rocca","Central Intelligence Agency",
         "National Archives, JFK Assassination Records Collection",None,
         "Record 104-10150-10011, physical image 50; Berkeley studies, broadcast work in May 1942, and OSS entry in April 1944",A),
        ("rocca-interview",rocca+"#page=2","Interview with Raymond G. Rocca: memorandum to file","James B. Weidner",
         "Commission on CIA Activities Within the United States; National Archives","1975-02-14",
         "Section A, physical image 2 of 104-10150-10011; April 1942 broadcast appointment and 1943 OSS chronology",A),
        ("broadcast-history","https://www.govinfo.gov/content/pkg/GOVPUB-S-PURL-LPS659/pdf/GOVPUB-S-PURL-LPS659.pdf#page=253",
         "Foreign Broadcast Intelligence Service records: historical agency description","National Archives",
         "U.S. Government Publishing Office",None,
         "Printed p. 241; identifies the February 1941 commissioning in the FCC and July 28, 1942 name change",A),
        ("vincent-nps","https://www.nps.gov/articles/oss-in-action-the-pacific-and-the-far-east.htm",
         "OSS in Action: The Pacific and the Far East","John Whiteclay Chambers II","National Park Service",None,
         "Names Sergeant Vincent M. Rocca; wartime identity corroboration only",B),
        ("roch-catalog","https://mairie-confracourt.fr/histoire/","Histoire: Dossier du capitaine Alfred Roch",
         "Commune de Confracourt","Commune de Confracourt",None,
         "Dossier listing; original underlying dossier download timed out; no OSS personnel link witnessed",B),
        ("rochard-shd","https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_R.pdf#page=398",
         "Dossiers individuels de résistants, GR 16 P, R","Service historique de la Défense",
         "Service historique de la Défense; Musée de la Résistance en ligne",None,
         "Image 398, GR 16 P 515806, Robert Lionel Rochard; inventory evidence only",A),
        ("rochard-aviation","https://enpa-capmatifou.com/Enpa3/Aero/EVENEMENTS/66_seconde_guerre_13.pdf#page=16",
         "French wartime aviation history: Groupe de transport II/15",None,"Amicale ENPA Cap Matifou",None,
         "Physical image 16; candidate military chronology, not an OSS identification",C),
    )
    docs += [source(P+k,*fields) for k,*fields in specs]
    for key in ("rocca-bio","rocca-interview"):
        next(d for d in docs if d["key"]==P+key)["archival_identifier"]="NARA JFK record 104-10150-10011"
    for doc in docs:
        doc["access_date"]=DATE
    return docs


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes start.")
    verify(db,archive)
    cases={}
    for r,(name,_,identity,status,refs,notes,follow) in ROWS.items():
        checked=(*refs,"army") if r in set(ARMY)|NO_HIT else refs
        variants=None
        if r in FROZEN_VARIANTS:
            (old,)=db.execute("""
                SELECT p.name_variants_json FROM person_entities p JOIN person_source_links USING(person_id)
                JOIN source_records s USING(source_record_id) WHERE s.source_page=? AND s.source_row_number=?
            """,(PAGE,r)).fetchone()
            variants=sorted({*json.loads(old),FROZEN_VARIANTS[r][1]})
        cases[r]=(name,BOX,ARCHIVE,4 if r==20 else 2,identity,status,variants,notes,
                  "Box 652: "+follow,checked,roles(r))
    orgs=[
        existing_org(db,P+"army",ARMY_ID),
        existing_org(db,P+"field-artillery","04d90237-ae57-55c9-91fc-00744f8d6170"),
        existing_org(db,P+"broadcast","82743d08-1a05-5ef9-ab62-6fa33b67c90c"),
        existing_org(db,P+"berkeley","dd5d0a44-0368-5e91-a5d3-074de36840ed"),
    ]
    docs=documents()
    bundle=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    for d in bundle["sources"]:
        d["access_date"]=DATE
    for a in bundle["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        a.update(query_text=f'Box 652 documentary review: "{ROWS[r][0]}"; '+("; ".join(cases[r][8]) or "printed index and prior candidate assessment"),
                 query_variant_type="box652_documentary_review",rejection_reasons=ROWS[r][5],
                 candidate_sources_rejected=int(r in {4,9,12,15,20,21,ALFRED,ROBERT,30,31,32}))
    for u in bundle["person_updates"]:
        u["archival_review_priority"],u["manual_review_required"]=db.execute(
            "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
    # Document Henson's identity as a distinct, sourced claim, not an OSS predecessor.
    pid=next(a["person_id"] for a in bundle["research_attempts"] if a["key"]==P+f"attempt-{HENSON}")
    bundle["claims"].append(dict(key=P+"henson-identity",person_id=pid,claim_type="identity",
        claim_text="The indexed Colonel Henson L. Robinson is a high-confidence match to the Army officer later identified in the OSS Schools and Training Branch.",
        evidence_paraphrase=HENSON_ID,identity_match_assessment=HENSON_ID,
        temporal_assessment="The Wartime OSS appointment and later awards listing corroborate identity; neither dates his original transfer.",
        match_notes="The exact distinctive name, rank and official wartime branch context align. The original jacket remains unexamined.",
        claim_confidence="high",publication_status="published",source_quality=B,
        sources=[dict(source_key=P+k) for k in ("index","henson-nps","henson-order","artillery-journal")]))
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
