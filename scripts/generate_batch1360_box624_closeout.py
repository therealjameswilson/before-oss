"""Box 624: add civilian-to-Army pathways and resolve only the matched Puleo filing."""
from __future__ import annotations

import argparse
from contextlib import closing
from datetime import datetime
from hashlib import sha256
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
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, IDENTITY, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX, LOC = "2026-12-05", 624, "230/86/39/01"
PREFIX = "b1360-box624-"
OUT = ROOT / f"research/evidence-box624-closeout_batch-1360_{DATE}.json"
REVIEWER = "Before OSS: Box 624 documentary review"
UDOM_OLD = ROOT / "research/evidence-page379-psinas-puleo-review_batch-779_2026-10-13.json"
PULEO_OLD = ROOT / "research/evidence-page380-puleo-purdy-review_batch-780_2026-10-13.json"
HOOVER = "https://web.archive.org/web/20211218150104id_/https://digitalcollections.hoover.org/internal/media/dispatcher/331531/full"
HOOVER_SHA256 = "7e45c3c8c5cc5d03d7835d3cd88282865bfa2f407c2bedb5280e190490f9ef9c"
U,H,AM,X,P,CONF = "unresolved","high_confidence","ambiguous","conflicting","probable","confirmed"
EARLY,UNCERTAIN = "documented_prewar","temporal_relation_uncertain"
EMP,OCC,CON = "documented_prewar_employer_found","occupation_only_found","conflicting_sources"
SPERO,PSOINOS,PUCCINI,GEORGE,PETER,UDOM,MICHAEL,PEP1,PEP2 = 37922,37925,37929,37939,37940,37943,37946,38001,38002
NOTES = {GEORGE:"Ind. Arm",MICHAEL:"French"}
ARMY = {
    SPERO:("171242","1942-12-17","525","Carpenters",174),
    37923:("141142","1942-11-14","073","Wholesale managers",171),
    37924:("020142","1942-01-02","794","Machinists’ apprentices",175),
    37926:("240243","1943-02-24","240","Recreation and amusement attendants, not elsewhere classified",172),
    PUCCINI:("250243","1943-02-25","022","Lawyers and judges",171),
    37930:("120543","1943-05-12","903","Unskilled occupations in aircraft building, not elsewhere classified",174),
    37932:("171141","1941-11-17","736","Semiskilled chauffeurs and bus, taxi, truck and tractor drivers",174),
    37936:("260543","1943-05-26","878","Unskilled machine-shop and related occupations, not elsewhere classified",174),
    37937:("160443","1943-04-16","480","Tinsmiths, coppersmiths and sheet-metal workers",174),
    37942:("031141","1941-11-03","862","Unskilled manufacture of leather products other than boots and shoes",173),
    37945:("050243","1943-02-05","783","Semiskilled mechanics and repairers, not elsewhere classified",175),
    MICHAEL:("140641","1941-06-14","232","Barbers, beauticians and manicurists",172),
}
EARLY_ENTRIES = {37924,37932,37942,MICHAEL}
NO_HIT = {PSOINOS,37928,37941,PEP1,PEP2}
SHORT = {PSOINOS,37941,PEP2}
DISAGREEMENTS = {GEORGE:("name_conflict","020343","999"),PETER:("middle_disagreement","100842","022")}
STATUSES = dict.fromkeys(ARMY,TEMPORAL) | {PUCCINI:EMP,GEORGE:CON,PETER:IDENTITY,UDOM:OCC,PEP1:EMP,PEP2:IDENTITY}
IDENTITIES = dict.fromkeys((*ARMY,PSOINOS,UDOM),H) | {GEORGE:X,PETER:AM,37944:P,PEP1:CONF,PEP2:AM}
CONTEXT = {
    SPERO:("nps-greek",),PSOINOS:("army-data","nps-greek","nps-china"),37928:("army-data",),
    PUCCINI:("nevada-1944","nevada-1946"),GEORGE:("army-data",),PETER:("army-data",),37941:("army-data",),
    UDOM:("nd","umn"),37944:("fr-inventory",),
    PEP1:("army-data","bari","obit"),PEP2:("army-data","bari","obit"),
}

CASES = {
    SPERO:("Spero Psarakis","1942 Army carpenter 122nd Infantry OSS",
        "The exact Army card records December 1942 entry and the carpenters category. The National Park Service identifies this corporal in the Greek-American OSS effort, but its account of recruiting from the 122nd Battalion is not an individual transfer order.",
        "Find the prior workshop or contractor and the original unit and transfer dates."),
    37923:("Charles D Psilopoulos","1942 Army wholesale manager earlier firm",
        "The exact Army card gives a November 1942 entry and wholesale managers as the civilian category. It does not name an employer.",
        "Find the full signed work history and the first OSS assignment."),
    37924:("Alvin G Psinas","1942 Army machinist apprentice Peoria occupation",
        "January 1942 Army entry predates OSS. The apprenticeship category gives no firm, apprenticeship sponsor or duties beyond its broad group.",
        "Find an earlier apprentice roll and dated OSS assignment."),
    PSOINOS:("George N Psoinos","OSS Greek-American radio operator 1944 1945 before appointment",
        "The National Park Service records radio work with OSS in Greece in 1944 and China in 1945. This does not identify earlier radio education or an employer; the shortened Army field comparison did not produce a hit.",
        "Read the first appointment and prior employment history. Keep documented OSS radio service distinct from his pre-OSS career."),
    37926:("Alexander Psomas","Army 1943 recreation attendant OSS Greek",
        "The exact Army card gives February 1943 entry and a recreation and amusement category; there is no named employer or specific pre-OSS unit.",
        "Seek the civilian workplace and transfer records."),
    37927:("Charles K Ptacek","World War II civil service workplace 1940",
        "The unnumbered filing supplies no corroborated bridge to an earlier employer or dated wartime appointment.",
        "Use full signed name, locality and chronology to distinguish the similarly named candidates."),
    37928:("Leo F Ptacek","corporal wartime Army prewar work",
        "The Army comparison gave no hit. Bare same-surname and rank occurrences do not identify the earlier career.",
        "Review the original assignment and signed employment papers; do not connect this filing to the nearby Ptacek."),
    PUCCINI:("Alexander L Puccinelli","Elko County Nevada district attorney Army induction 1943",
        "The February 1943 matched Army card gives a legal occupation category. Nevada Attorney General opinion 150 independently quotes Puccinelli's letter identifying his office and Army induction. It treats the March 1943 county action as filling a compulsory vacancy during his leave, not a voluntary resignation.",
        "Locate the first OSS order and exact period of his county term; keep military leave distinct from the later return to office."),
    37930:("Edward W Pucel","Army 1943 aircraft building prior employer",
        "The exact May 1943 Army card records a broad aircraft-building category, not a factory, job title, or employment contract.",
        "Look for the signed work history and original dated OSS order."),
    37931:("Margaret R Puchner","P-1 wartime civilian employment 1940",
        "No inspected exact-name or civilian-grade lead independently ties this filing to a dated employer or appointment.",
        "Read the signed full name and appointment; keep the grade as printed."),
    37932:("Tode Puchovich","Army 1941 civilian driving occupation",
        "The matched November 1941 Army card gives a broad driving category. No carrier, vehicle type, or particular prior employer is named.",
        "Verify pre-Army employment and first OSS orders independently."),
    37933:("Frankie B Puckett","wartime Army T/5 civilian work 1940",
        "Common-name and name-variant results do not establish an identifiable earlier career for this filing.",
        "Find the original signed identity, posting and work history before importing a namesake."),
    37934:("Anna P Puett","CAF-2 civilian wartime household directory",
        "The printed grade does not identify the prior workplace and no corroborated dated biography was located.",
        "Check the signed middle name, earlier work statement, and effective appointment."),
    37935:("Gerald F Puetz","wartime Puetz 1940 college occupation employer",
        "Available lead records lacked an independent OSS connection or a signed name match that supports a prior employer attribution.",
        "Find the original signed name and first wartime posting."),
    37936:("Arthur Pugh","May 1943 Army machine shop occupation",
        "The exact Army card records May 1943 entry and a machine-shop group but no plant or precise duties.",
        "Find the pre-Army employer and dated transfer from the original paperwork."),
    37937:("Leon L Pugh","April 1943 Army sheet metal civilian occupation",
        "The exact Army record gives a multi-trade sheet-metal group rather than a specific earlier job title or firm.",
        "Establish the workshop and first OSS date with the signed papers."),
    37938:("Robert E Pugh","CAF-3 Washington wartime civilian occupation",
        "Common-name civilian leads do not corroborate a signed identity, appointment, or earlier employer.",
        "Find exact dates and place from the original indexed jacket."),
    GEORGE:("George J Pugliese","corporal Ind. Arm notation wartime occupation",
        "The Army card returned under the protected field disagrees materially on name. The clipped Ind. Arm notation does not independently identify a branch or nationality. No occupation or date from the conflicting card is attributed.",
        "Compare the original field and signed name; verify the meaning of the clipped note before expanding it."),
    PETER:("Peter N Pugliese","Pugliese middle initial wartime legal occupation",
        "The Army card returned under the protected field differs on middle initial. That may represent a recording error or a different person. The legal category and date are not adopted without an independent bridge.",
        "Compare the signed original and the candidate card; do not borrow the neighboring captain's grade."),
    37941:("Peter F Pugliese","captain wartime Army occupation",
        "The shortened Army comparison did not yield a lead. Adjacent surname and given-name similarity is not evidence of identity.",
        "Check signed commission and prior employment records, independently of Peter N. Pugliese."),
    37942:("Vincent Puglisi","November 1941 Army leather goods occupation",
        "The exact November 1941 Army card gives a broad leather-products category. It does not identify a firm or work dates.",
        "Find the named employer, workplace and first OSS transfer."),
    UDOM:("Udom Puhpadhana","George Puhpadhana Miami University October 1942 Free Thai",
        "The October 1942 profile gives a dated student observation and earlier places of study without institution names. It does not say he finished Miami that year or that he personally worked his way through college.",
        "Find Miami enrollment and departure records and the first dated Free Thai/OSS appointment."),
    37944:("Jacques Pujol","French resistance Second World War employment",
        "French resistance and military inventory leads lack a verified personal bridge to this unnumbered filing. A probable identity is not enough to publish an earlier workplace.",
        "Compare full signed identity, date and theater with the individual French archival dossier."),
    37945:("Chester J Pulaski","February 1943 Army mechanics employment",
        "The exact February 1943 record records a broad mechanics and repair category; no employer or specific trade is proved.",
        "Seek the original pre-Army employment statement and transfer dates."),
    MICHAEL:("Michael C Puleo","June 1941 Army barbers French note",
        "The exact June 1941 Army card places a broad personal-grooming category before OSS. The French note does not establish nationality or employer, and surname alone does not connect the Peppino rows.",
        "Read the original dated Army transfer papers and the personal employment statement."),
    PEP1:("Peppino Puleo","Bari board May 1944 Detroit police Army induction 1942",
        "The May 1944 OSS board report matches the first filing's name and protected field exactly. It names Detroit patrol work before 3 December 1942 Army induction, a direct transfer on reporting to the induction center, and reporting to OSS on 25 January 1943. It also documents one year of teachers' college attendance.",
        "Compare original commissioning orders with the second filing. Do not treat the later police tenure in the obituary as his only Detroit police employment."),
    PEP2:("Peppino Puleo","Peppino Puleo officer appointment duplicate filing",
        "The 1944 board report matches only the first filing's protected field. A possible field commission is not proof that this separate officer-field row belongs to the same person. Earlier work and education remain unassigned here.",
        "Find a commission or cross-reference that links both protected identifiers. Do not duplicate the first profile's claims."),
}


def check_puleo(db,pdf):
    if sha256(pdf.read_bytes()).hexdigest()!=HOOVER_SHA256:
        raise ValueError("The reviewed Hoover scan hash did not match.")
    raw=subprocess.run(["pdftotext","-f","2","-l","2","-layout",str(pdf),"-"],
                       check=True,capture_output=True,text=True).stdout
    readings=re.findall(r"(?i)\bpeppino\s+puleo,\s*([0-9][0-9 .-]{5,11}[0-9])",raw)
    if len(readings)!=1:
        raise ValueError("Review the protected reading in the archival scan.")
    field=re.sub(r"\D","",readings[0])
    agree=[r for r,v in db.execute("""SELECT source_row_number,serial_number_normalized
            FROM source_records WHERE source_page=380 AND box_number=624 ORDER BY source_row_number""")
           if v==field]
    if agree!=[1]:
        raise ValueError("The archived source no longer maps uniquely to the first filing.")


def check_scope(db,archive,pdf):
    doc=db.execute("""SELECT source_page*100+source_row_number,display_name,archive_location,notes_raw
                      FROM source_records WHERE box_number=? ORDER BY 1""",(BOX,)).fetchall()
    if doc!=[(r,x[0],LOC,NOTES.get(r)) for r,x in CASES.items()] or len(doc)!=27:
        raise ValueError("Box 624 scope or notes changed.")
    check_puleo(db,pdf)
    hits={m["page"]*100+m["row"]:m for m in compare(db,archive,379,380,True,True)["rows"]
          if m["page"]*100+m["row"] in CASES}
    if set(hits)!=set(ARMY)|NO_HIT|set(DISAGREEMENTS):
        raise ValueError("Review the scope of the protected Army comparison.")
    for r,m in hits.items():
        basis="seven_digit_zero_padded_lead" if r in SHORT else "exact_eight_digit"
        if (m["comparison_basis"],m["shared_identifier"])!=(basis,False):
            raise ValueError(f"Review comparison basis at {r}.")
        if any(v["private_card_context"]["layout"]!="enlistment" for v in m["matches"]):
            raise ValueError(f"Review card layout at {r}.")
        actual=[(v["name_alignment"],v["army_entry_date_code"],v["civilian_occupation_code"]) for v in m["matches"]]
        expected=[("name_agrees",ARMY[r][0],ARMY[r][2])] if r in ARMY else [DISAGREEMENTS[r]] if r in DISAGREEMENTS else []
        if actual!=expected:
            raise ValueError(f"Review comparison at {r}.")
    pair=db.execute("""SELECT count(DISTINCT l.person_id),count(DISTINCT s.serial_number_normalized)
                       FROM source_records s JOIN person_source_links l USING(source_record_id)
                       WHERE s.source_page=380 AND s.box_number=624""").fetchone()
    if pair!=(2,2):
        raise ValueError("Recheck the independently printed Puleo filings.")


def roles(r):
    out=[]
    if r in ARMY:
        _,day,code,label,img=ARMY[r]
        early=r in EARLY_ENTRIES
        basis=EARLY if early else UNCERTAIN
        context=("nevada-1944",) if r==PUCCINI else ("nps-greek",) if r==SPERO else ()
        out.extend([
            result("army","U.S. Army","U.S. Army enlistment","military_assignment","high" if early else "medium",A,
                "Day recorded on Army card",basis,f"The matched Army enlistment record is dated {day}.",
                "No individual first OSS order or intervening posting is established.",("army-data","tech"),context,start=day),
            result(None,None,label+" (Army civilian category)","unknown","medium",A,
                "Recorded at Army intake; dates of civilian work unknown",basis,
                f"The matched Army card records civilian occupation category {code}: {label}.",
                "The category itself does not establish an employer or individual position.",("army-data",f"code-{img}"),("tech",)),
        ])
    if r==PUCCINI:
        out.append(result("elko","District Attorney of the County of Elko","Elected district attorney","government_assignment","high",A,
            "Held office before February 1943 induction; March 5 county action on the vacancy, not an exact employment end date",EARLY,
            "The Nevada Attorney General quotes Puccinelli's letter identifying his Elko County district attorney office and the Army induction that compelled him to leave.",
            "The opinion treats the appointment to fill his place as temporary during military leave. No first OSS date or direct transfer from the county is established.",
            ("nevada-1944",),("army-data","nevada-1946"),last=True,location=("Elko","Nevada","United States")))
    if r==PEP1:
        out.extend([
            result("army","United States Army","Army inductee, then assigned to OSS","military_assignment",CONF,A,
                "Inducted 3 December 1942; reported to OSS 25 January 1943", "explicit_immediate",
                "The OSS board report states that Puleo was inducted into the Army in December and transferred directly to OSS after reporting to the induction center.",
                "The endpoint records the OSS report date, not his discharge from Army service.",
                ("bari",),start="1942-12-03",end="1943-01-25",immediate=True,location=(None,None,"United States")),
            result("detroit","police force in the city of Detroit","Patrolman","employment",CONF,A,
                "Before Army induction on 3 December 1942; actual hiring and departure dates unknown",EARLY,
                "Puleo's wartime OSS interview identifies him as a Detroit police patrolman before his Army induction.",
                "This is the last documented civilian employer before military service. His later return to Detroit policing is distinct.",
                ("bari",),("obit",),field="named",last=True,location=("Detroit","Michigan","United States")),
            result("indiana","Indiana State Teachers’ College","College student","student","high",A,
                "One year reported in the wartime interview; enrollment and completion dates unstated",EARLY,
                "The board report records one year of study at Indiana State Teachers’ College in Indiana, Pennsylvania.",
                "His obituary corroborates attendance in Indiana, Pennsylvania using a later institutional name. No degree, employer or academic year is established.",
                ("bari",),("obit",),location=("Indiana","Pennsylvania","United States")),
            result("rossiter","Rossiter High School","High-school student","student","medium",C,
                "Graduation reported before the college years; exact year unstated",EARLY,
                "His obituary records graduation from Rossiter High School before attending the college in Indiana, Pennsylvania.",
                "The school is earlier education, not employment.",
                ("obit",),("bari",),location=("Rossiter","Pennsylvania","United States")),
        ])
    return out


def documents(db,page,udom,puleo):
    idx,army,tech,codes=official()
    p=f"{PREFIX}{page}-"
    docs=[
        dict(index_doc(idx,p,page,22 if page==379 else 1,BOX),
             locator="Printed p. 379, rows 22–46" if page==379 else "Printed p. 380, rows 1–2; protected fields withheld"),
        dict(army,key=p+"army-data",locator=f"Protected-field comparison for Box 624, printed page {page}"),
    ]
    orgs=[existing_org(db,p+"army",ARMY_ID)]
    def doc(key,url,title,author,repo,date,locator,quality):
        docs.append(source(p+key,url,title,author,repo,date,locator,quality))
    if page==379:
        docs.append(dict(tech,key=p+"tech",locator="Physical images 44–46, Army entry and civilian occupation fields"))
        docs.extend(dict(codes,key=p+f"code-{i}",stable_url=codes["stable_url"]+f"#page={i}",
                         locator=f"Physical codebook image {i}") for i in sorted({v[4] for v in ARMY.values()}))
        doc("nps-greek","https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm",
            "OSS in Action: The Mediterranean and European Theaters","John Whiteclay Chambers II","National Park Service",
            None,"Greek-American groups, named Psarakis; Greek theatre account also names Psoinos",B)
        doc("nps-china","https://www.nps.gov/articles/oss-in-action-the-pacific-and-the-far-east.htm",
            "OSS in Action: The Pacific and the Far East","John Whiteclay Chambers II","National Park Service",
            None,"Peking mission, George N. Psoinos and the earlier Greek service",B)
        doc("nevada-1944","https://epubs.nsla.nv.gov/statepubs/epubs/364899-1944.pdf#page=69",
            "Opinion 150: District Attorneys—Vacancy in Office by Reason of Military Service","Alan Bible; W. T. Mathews",
            "Nevada Attorney General; Nevada State Library, Archives and Public Records","1944-07-06",
            "PDF images 69–71; quotes Puccinelli’s letter, discusses March 1943 county action and military leave",A)
        doc("nevada-1946","https://epubs.nsla.nv.gov/statepubs/epubs/364899-1946.pdf#page=60",
            "Official Opinions of the Attorney General, 1946","Nevada Attorney General",
            "Nevada State Library, Archives and Public Records","1946",
            "May 23 opinion to Alexander L. Puccinelli, District Attorney of Elko County; identity context, not pre-OSS timing",A)
        doc("fr-inventory","https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2019-10/SHDGR_INV_28P4_DOSSIERS_DES_AGENTS_DES_RESEAUX_0.pdf",
            "Dossiers des agents des réseaux des Forces françaises combattantes",None,"Service historique de la Défense",
            None,"French index discovery only; no accepted Jacques Pujol identification",A)
        keys={"notre-dame-puhpadhana-b779":"nd","minnesota-puhpadhana-b779":"umn"}
        docs.extend(dict(s,key=p+keys[s["key"]]) for s in udom["sources"] if s["key"] in keys)
        orgs.append(dict(key=p+"elko",canonical_name="Elko County District Attorney’s Office",
                         historical_name="District Attorney of the County of Elko",organization_type="county office",
                         sector="state_or_local_government",city="Elko",state_or_region="Nevada",country="United States"))
    else:
        doc("bari",HOOVER+"#page=2","Bari board interviews, 22 May 1944","Office of Strategic Services board recorder",
            "Hoover Institution Library & Archives, digitized Goodfellow files","1944-05-22",
            "PDF image 1 (date) and image 2 (Peppino Puleo’s interview); exact protected-field comparison performed privately",A)
        docs[-1]["archival_identifier"]="HIA-GOODFELLOW-4-A-9-4-4, 22 May 1944, pp. 1–2"
        docs.append(dict(next(s for s in puleo["sources"] if s["key"]=="grosse-pointe-puleo-b780"),key=p+"obit"))
        orgs.extend([
            dict(key=p+"detroit",canonical_name="Detroit Police Department",historical_name="Police Department, City of Detroit",
                 organization_type="municipal police department",sector="state_or_local_government",
                 city="Detroit",state_or_region="Michigan",country="United States"),
            dict(key=p+"indiana",canonical_name="Indiana State Teachers’ College (Pennsylvania)",
                 historical_name="Indiana State Teachers’ College",organization_type="teachers’ college",
                 sector="academia_and_research",city="Indiana",state_or_region="Pennsylvania",country="United States",
                 normalization_notes="Use the wartime name in the 1944 report rather than a later university name."),
            dict(key=p+"rossiter",canonical_name="Rossiter High School",historical_name="Rossiter High School",
                 organization_type="high school",sector="academia_and_research",
                 city="Rossiter",state_or_region="Pennsylvania",country="United States"),
        ])
    return docs,orgs


def revisions(out,udom,puleo):
    a=next(a for a in udom["affiliations"] if a["key"]=="udom-puhpadhana-miami-b779")
    c=next(c for c in udom["claims"] if c.get("affiliation_key")==a["key"])
    out["organizations"].extend(x for x in udom["organizations"] if x["key"]==a["organization_key"])
    used={s["source_key"] for s in c["sources"]}
    out["sources"].extend(dict(s,access_date=DATE) for s in udom["sources"] if s["key"] in used)
    limitation="Documented as a Miami University student in October 1942; no end date or graduation is stated."
    out["affiliations"].append(dict(a,end_date=None,date_precision=limitation,
        research_notes="The contemporary profile records enrollment at the time of publication, not his departure. The earlier schools are not named."))
    out["claims"].append(dict(c,temporal_assessment=limitation,
        sources=[*c["sources"],dict(source_key=PREFIX+"379-nd",support_type="context_only")]))
    old=[c for c in puleo["claims"] if c["key"] in ("identity-peppino-puleo-row1-b780","identity-peppino-puleo-row2-b780")]
    used={s["source_key"] for x in old for s in x["sources"]}
    out["sources"].extend(dict(s,access_date=DATE) for s in puleo["sources"] if s["key"] in used)
    for c in old:
        exact="-row1-" in c["key"]
        note=CASES[PEP1 if exact else PEP2][2]
        out["claims"].append(dict(c,
            claim_text="The OSS Bari board report confirms indexed Peppino Puleo in the first Box 624 filing." if exact else
                       "The second Peppino Puleo filing remains a possible match; the wartime report identifies the first filing only.",
            evidence_paraphrase=note,identity_match_assessment=note,match_notes=note,
            temporal_assessment="Army induction and the OSS report date are documented independently of any later commission.",
            source_quality=A,claim_confidence=CONF if exact else "medium",
            publication_status="published" if exact else "publish_qualified",
            sources=[*c["sources"],dict(source_key=PREFIX+"380-bari",support_type="supports" if exact else "context_only")]))
    for r in (GEORGE,PETER):
        a=next(a for a in out["research_attempts"] if a["key"]==PREFIX+f"379-attempt-{r%100}")
        note=CASES[r][2]
        out["claims"].append(dict(key=PREFIX+f"379-identity-disagreement-{r%100}",person_id=a["person_id"],claim_type="identity",
            claim_text="The Army records comparison does not establish an identity match for this Pugliese filing.",
            evidence_paraphrase=note,identity_match_assessment=note,match_notes=note,
            temporal_assessment="No dates or prior occupation can be transferred from the candidate card.",
            source_quality=A,claim_confidence="conflicting",publication_status="conflicting",
            sources=[dict(source_key=PREFIX+"379-index"),dict(source_key=PREFIX+"379-army-data")]))


def build(db,archive,pdf,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes research.")
    db.execute("PRAGMA temp_store=MEMORY")
    check_scope(db,archive,pdf)
    udom=json.loads(UDOM_OLD.read_text(encoding="utf-8"))
    puleo=json.loads(PULEO_OLD.read_text(encoding="utf-8"))
    out={k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    for page in (379,380):
        p=f"{PREFIX}{page}-"
        docs,orgs=documents(db,page,udom,puleo)
        counts={37923:4,37924:3,37926:3,PUCCINI:5}
        rows={r%100:(name,BOX,OCC if r==UDOM else ARCHIVE,counts.get(r,2),IDENTITIES.get(r,U),
                     STATUSES.get(r,ARCHIVE),None,note,f"Box 624: {follow}",CONTEXT.get(r,()),roles(r))
              for r,(name,_,note,follow) in CASES.items() if r//100==page}
        b=assemble(db,started,completed,docs,orgs,rows,prefix=p,reviewer=REVIEWER,page=page)
        for d in b["sources"]:
            d["access_date"]=DATE
        for a in b["research_attempts"]:
            r=page*100+int(a["key"].rsplit("-",1)[-1])
            name,query,note,_=CASES[r]
            a.update(query_text=f'Research focus: "{name}"; OSS, {query}',
                     query_variant_type="box624_documentary_review",research_notes=note,rejection_reasons=note)
        for u in b["person_updates"]:
            u["archival_review_priority"],u["manual_review_required"]=db.execute(
                "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",
                (u["person_id"],)).fetchone()
        for k in out:
            out[k].extend(b[k])
    revisions(out,udom,puleo)
    return dict(bundle_version=PREFIX+"v1",reviewer=REVIEWER,**out)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--puleo-report",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.puleo_report,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
