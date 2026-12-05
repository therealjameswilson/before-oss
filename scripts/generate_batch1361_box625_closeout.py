"""Build the human-reviewed Box 625 evidence bundle from the Box 624 checkpoint."""
from __future__ import annotations

import argparse
from contextlib import closing
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_MEMBER, ARMY_BULK_SHA256, _card_context, _field, _tokens,
)
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, IDENTITY, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX, LOCATION = "2026-12-05", 625, "230/86/39/01"
PREFIX = "b1361-box625-"
OUT = ROOT / f"research/evidence-box625-closeout_batch-1361_{DATE}.json"
REVIEWER = "Before OSS: Box 625 documentary review"
OLD = ROOT / "research/evidence-page380-puleo-purdy-review_batch-780_2026-10-13.json"
NA = "https://www.nationaalarchief.nl/onderzoeken/archief/"
PURNER_ROSTER = "https://artilleryocshistory.org/uploads/1/4/5/9/145902858/ocs_class_rosters_1940s__updated_8-6-2025_a.pdf#page=29"
PURNER_DRAFT = "https://goodtimesweb.org/covert-operations/2015/cia-nazi-collaboration.pdf#page=88"
PATENT = "https://patentimages.storage.googleapis.com/54/be/69/688d30d78de5ca/US2305467.pdf#page=4"
GDN = "https://sites.google.com/view/titmouse-3witches-josvanhaeren/originele-tekst-van-opa-jos/de-heer-fisher---gdn"
PULPAN = "https://texashistory.unt.edu/ark:/67531/metapth632310/m1/9/"
H, U, P, AM, X = "high_confidence", "unresolved", "probable", "ambiguous", "conflicting"
EARLY, UNCERTAIN = "documented_prewar", "temporal_relation_uncertain"
STD, ERC = "enlistment", "enlisted_reserve_corps"
PLUNKETT, PULOS, PULPAN_ROW, PUNTMAN, LOUIS, PURNER = 37136, 38004, 38005, 38010, 38012, 38028
ARMY = {
    PLUNKETT: ("190643", "1943-06-19", "949", "Transportation occupations, not elsewhere classified", 174, STD),
    38003: ("060443", "1943-04-06", "971", "Oilers of machinery", 175, STD),
    PULOS: ("071242", "1942-12-07", "118", "General industry clerks", 171, STD),
    38007: ("151242", "1942-12-15", "992", "Students", 304, ERC),
    38011: ("200243", "1943-02-20", "718", "Semiskilled dyers", 174, STD),
    38018: ("100842", "1942-08-10", "105", "General office clerks", 171, STD),
    38022: ("280742", "1942-07-28", "137", "Stenographers and typists", 171, STD),
    38024: ("080343", "1943-03-08", "992", "Students", 304, STD),
}
NO_HIT = {38008, 38009, 38016, PURNER}
SHORT = {PULPAN_ROW, 38008, 38016, PURNER}
NOTES = {38006: "Also Gre", 38011: "Extract fr", 38014: "One fold", 38021: "Also in B", 38025: "Also in B"}

# Each item names the actual recheck and the next unresolved historical question.
CASES = {
    PLUNKETT: ("Richard F Plunkett", "Box 609 cross-reference and Army card",
        "The two separately printed Plunkett filings share the name and protected field with the exact Army record. Both printed grades and boxes remain intact. The June 1943 Army record and broad transportation category are already cited to this person.",
        "Find his specific transportation employer, dated Army postings and earliest OSS assignment."),
    38003: ("Harley N Pulling", "April 1943 Army entry; machinery lubrication",
        "The exact direct Army comparison dates intake to April 1943 and records machinery lubrication as an occupation group. It does not imply oil-industry employment.",
        "Locate the actual machinery workplace and first OSS assignment."),
    PULOS: ("Harry J Pulos", "December 1942 Army entry; Greek roster and AHEPA profile",
        "The exact Army card records December 1942 entry and a general industry clerks category. The AHEPA profile independently describes his WWII OSS service; the company and association offices it describes later are not assigned to the pre-OSS period.",
        "Find his dated transfer from the Army and a named clerical employer."),
    PULPAN_ROW: ("Jerry Pulpan", "short Army field; wartime newspaper and 1996 society notice",
        "A zero-padded comparison gives an agreeing Army name, but the birth-year punch is not compatible with a conventional date for this intake and does not corroborate the print notice. The wartime press mentions a same-name soldier without linking the protected field or OSS. The printing-office job in that article applies to a different person.",
        "Compare the original card and OSS identity documents before attributing any date or trade."),
    38006: ("Grace W Pulver", "CAF-4 and clipped Also Gre note",
        "Neither the grade nor the clipped cross-reference supplies a full alias or an employer. Same-name results are not linked to the file.",
        "Read the full cross-reference and signed application in the personnel file."),
    38007: ("Alan E Pumphrey", "December 1942 Enlisted Reserve Corps record",
        "The exact Army card has the Enlisted Reserve Corps layout and records a student category. It does not identify a school, active-duty transfer or employment.",
        "Seek the reserve activation papers, the actual institution and the first OSS order."),
    38008: ("Edmund J Pung", "short-field Army comparison; official namesake",
        "The bounded comparison returned no hit. The postwar St. Louis context does not establish that the same-named official is this OSS major or provide a pre-OSS workplace.",
        "Seek the original commissioning papers and signed prior employment history."),
    38009: ("Chalong Pungtragul", "Army field and University of Wisconsin alumni bulletin",
        "The exact Army field returned no card in the pinned file. The alumni bulletin supports identification but its 1946 class designation and later club office do not date enrollment before OSS or establish an employer.",
        "Locate wartime enrollment and the first dated Free Thai or OSS appointment."),
    PUNTMAN: ("Antoon N. A. Puntman", "Dutch archive, alternate name and Nijmegen resistance chronology",
        "The uncommon complete name and initials agree across the OSS index, the Dutch archival finding aid and the OSS mission roster. A Dutch account reports that he co-led the Nijmegen district of Geheime Dienst Nederland in 1944. The first OSS appointment and the interval between those roles are not established.",
        "Request Dutch Nationaal Archief 2.13.71 inv. 2805, Waalbrug agenda item 342 and the signed OSS appointment. Do not adopt a reported Bureau Inlichtingen appointment without checking its initials."),
    38011: ("John M Punzirudu", "exact Army card; dyers; clipped Extract fr note",
        "The exact Army card dates entry to February 1943 and records a semiskilled dyeing category. The index note is clipped and cannot be expanded into an assignment or a workplace.",
        "Read the original extract and find the dye works and transfer documents."),
    LOUIS: ("Louis A Punzirudu", "overlength printed field; repeated-digit comparison only",
        "The printed Army field is overlength. One repeated-digit hypothesis gives the uncommon complete name on an Army card; another yields a different name. The earlier divisional roster lead does not link the printed field to the agreeing card. No date or occupation was assigned.",
        "Compare the original OSS and Army images and preserve the printed field even if independently corroborated."),
    38013: ("Udom Pupadhana", "reevaluate Puhpadhana near-match",
        "Adjacent boxes, rank and similar spellings are not sufficient for merger. This unnumbered row does not inherit the Miami University finding attached to Udom Puhpadhana.",
        "Compare a signed name, appointment date and Thai or OSS cross-reference."),
    38014: ("Donald H Purcell", "officer grade and One fold clipped note",
        "The clipped note adds no employer, branch or locality. The short officer field is outside the checked enlisted layouts, and namesakes lack an independently matched identifier.",
        "Check original appointment orders and the indexed folder."),
    38015: ("Doris Purcell", "civilian grade and prior namesake rejection",
        "The CAF-3 grade is not a hiring date or an employer. The prior obituary namesake is not a documented link to the person in this file.",
        "Locate a signed personnel application and a dated civilian work history."),
    38016: ("Francis R Purcell", "captain and short Army-field check",
        "The bounded short-field comparison returned no hit; this does not exclude officer service. Name and rank alone cannot distinguish the accessible candidates.",
        "Check the officer register and original signed transfer papers."),
    38017: ("Robert Purcell", "unnumbered captain filing and same-name separation",
        "No corroborated earlier assignment is supplied by this short name and rank. A different Purcell filing does not establish an identity match.",
        "Find a middle name, service branch and dated first assignment in the file."),
    38018: ("William L Purcell", "August 1942 Army entry; clerks",
        "The exact Army entry and general office clerk category do not identify a civilian office or establish transfer directly into OSS.",
        "Find the named office, earlier duties and dated transfer."),
    38019: ("Maude E Purdue", "civilian grade and dated identity review",
        "The index records a P-2 grade. No reviewed contemporaneous workplace is independently bridged to this person; a genealogy entry is not employer evidence.",
        "Seek the signed personnel application and prewar employer section."),
    38020: ("James S Purdum", "Congressional Record and Perdum identity conflict",
        "The later nomination corroborates the Purdum spelling only. Its chronology does not establish pre-OSS employment or resolve the protected reference shared by the other printed spelling.",
        "Compare both signed files and their original appointment dates."),
    38021: ("Elizabeth J Purdy", "clipped Also in B note and separate Purdy filings",
        "The literal clipped cross-reference does not identify the second location, an alternate name or a prior employer.",
        "Read the complete cross-reference and original application."),
    38022: ("John M Purdy", "July 1942 Army entry; stenographers and typists",
        "The exact Army comparison records July 1942 intake and a combined stenographer and typist category. It does not select one job title or identify the employer.",
        "Find the civilian office and dated Army-to-OSS sequence."),
    38023: ("Mary C Purdy", "unnumbered filing and same-surname comparisons",
        "The prior common-name candidates do not identify this distinct filing. Neither the neighboring Purdy records nor the box establish a connection.",
        "Seek signed middle name, locality and dated prior work."),
    38024: ("Raymond J Purdy", "March 1943 Army intake; student category",
        "The exact Army comparison records March 1943 entry and student status. It does not identify a school or prove the first OSS assignment.",
        "Locate a dated school or registration source and transfer papers."),
    38025: ("Irma J Purifoy", "CAF-4 and clipped Also in B note",
        "The grade and clipped note do not bridge a candidate to the person or establish earlier employment. No modern same-name record is used.",
        "Read the complete cross-reference and hiring application."),
    38026: ("Betty A Purnell", "CAF-6 and protected field review",
        "The grade does not establish an occupation or employer. The older candidate sources did not link a unique namesake to the protected field and date.",
        "Seek original application, full given names and work history."),
    38027: ("Jane Purnell", "CAF-5 incomplete-name review",
        "The civilian grade and two-part name alone do not support a merge with Betty Purnell or any prior employer claim.",
        "Find a middle name and date-attested civilian history in the indexed file."),
    PURNER: ("Thomas F Purner", "January 1942 enlisted card, Fort Sill roster and later OSS document reference",
        "A distinctive full name and the same Jr. suffix connect the January 1942 enlisted card to the named OSS/X-2 officer cited in the CIA history draft. The Fort Sill roster is consistent with the subsequent commission. The shortened officer field gives no hit in the enlisted search; it is not the card's matching field. A patent in the unsuffixed name neither links its inventor to the officer nor establishes employment.",
        "Find the combined enlisted and officer papers and the first OSS order; verify the civilian employer on the original application."),
    38029: ("Minnie K Purvey", "unnumbered filing and name variant review",
        "The three printed name elements have not been corroborated by a dated OSS or employer item. Similar spellings are not interchangeable.",
        "Find the signed application, locality and institution in the paper file."),
    38030: ("Harry A Puryear", "unnumbered filing and middle-initial review",
        "Available namesake matches do not corroborate both this name and OSS context; no military branch or occupation is assigned.",
        "Seek the full signed name, employer statement and first dated appointment."),
}


def checked_short_leads(db, path):
    """Compare narrowly scoped leads without returning or storing protected fields."""
    printed = db.execute("SELECT serial_number_normalized FROM source_records WHERE source_page=380 AND source_row_number=12").fetchone()[0]
    if len(printed) != 9 or not printed.isdigit():
        raise ValueError("Recheck the overlength printed Punzirudu field.")
    alternatives = {
        (printed[:i] + printed[i+1:]).encode()
        for i in range(len(printed)-1) if printed[i] == printed[i+1]
    }
    louis, thomas, digest = [], [], sha256()
    with ZipFile(path) as archive, archive.open(ARMY_BULK_MEMBER) as records:
        for raw in records:
            digest.update(raw)
            test_louis = raw[:8] in alternatives
            if not test_louis and raw[8:14] != b"PURNER":
                continue
            name = _tokens(_field(raw, 8, 32))
            layout, _, _, code = _card_context(raw)
            if test_louis:
                louis.append(name == ["PUNZIRUDU", "LOUIS", "A"])
            if name[:3] == ["PURNER", "THOMAS", "F"]:
                thomas.append((name[3:], _field(raw, 41, 47), layout, code))
    if digest.hexdigest() != ARMY_BULK_SHA256 or sorted(louis) != [False, True]:
        raise ValueError("Recheck the pinned Army file and the two distinct Punzirudu leads.")
    if thomas != [(["JR"], "200142", STD, "133")]:
        raise ValueError("Recheck the singleton name-and-suffix Army lead.")


def verify_inputs(db, archive):
    cohort = db.execute(
        """SELECT source_page, source_row_number, display_name, COALESCE(notes_raw,'')
           FROM source_records WHERE box_number=? AND archive_location=?
           ORDER BY source_page, source_row_number""", (BOX, LOCATION)
    ).fetchall()
    expected = [(r//100, r%100, CASES[r][0], NOTES.get(r,"")) for r in CASES]
    if cohort != expected:
        raise ValueError("Recheck the printed Box 625 scope and clipped notes.")
    matched = {
        a["page"]*100+a["row"]: a for a in compare(db,archive,371,380,True,True)["rows"]
        if a["page"]*100+a["row"] in CASES
    }
    if set(matched) != set(ARMY) | NO_HIT | {PULPAN_ROW}:
        raise ValueError("Recheck the set eligible for Army comparisons.")
    for row, value in matched.items():
        basis = "seven_digit_zero_padded_lead" if row in SHORT else "exact_eight_digit"
        actual = [(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],
                   m["private_card_context"]["layout"]) for m in value["matches"]]
        expected = [("name_agrees",ARMY[row][0],ARMY[row][2],ARMY[row][5])] if row in ARMY else []
        if row == PULPAN_ROW:
            expected = [("name_agrees","200540","325",STD)]
            if len(value["matches"]) != 1 or value["matches"][0]["private_card_context"]["birth_year_code"] != "59":
                raise ValueError("Recheck the incompatible Pulpan card punch.")
        if value["shared_identifier"] or value["comparison_basis"] != basis or actual != expected:
            raise ValueError(f"Recheck reviewed comparison at {row}.")
    checked_short_leads(db,archive)


def roles(row):
    if row == PLUNKETT:  # Already recorded from the other filing.
        return []
    if row in ARMY or row == PURNER:
        _, day, code, label, image, layout = (
            ARMY[row] if row in ARMY else ("200142","1942-01-20","133","Secretaries",171,STD)
        )
        reserve = layout == ERC
        status = "Enlisted Reserve Corps record" if reserve else "U.S. Army enlistment"
        context = ("purner-oss","purner-ocs") if row == PURNER else ("pulos-ahepa",) if row == PULOS else ()
        basis = EARLY if row == PURNER else UNCERTAIN
        records = [
            result("army","U.S. Army",status,"military_assignment","high" if row == PURNER else "medium",A,
                "Date recorded on the Army card",basis,f"The reviewed Army record is dated {day}.",
                "No first OSS order or complete sequence of intervening Army postings is established.",
                ("army-data","tech"),context,start=day),
            result(None,None,label+" (Army civilian category)","student" if code=="992" else "unknown","medium",A,
                "Category reported on the Army record, not separately dated",basis,
                f"The Army record reports {label.lower()} as civilian category {code}.",
                "This category does not name an employer or institution.",("army-data",f"code-{image}"),context),
        ]
        if row == PURNER:
            records.append(result("ocs","Field Artillery Officer Candidate School","Officer candidate (reported class roster)",
                "military_assignment","medium",C,"Class 27-42; June through August 1942 are cohort dates",UNCERTAIN,
                "A compiled Fort Sill roster lists Thomas F Purner under Class 27-42.",
                "The roster omits the suffix and protected field. It corroborates the military pathway but does not independently establish an exact personal commissioning date or OSS transfer.",
                ("purner-ocs",),("army-data","purner-oss"),location=("Fort Sill","Oklahoma","United States")))
        return records
    if row == PUNTMAN:
        return [result("gdn","Geheime Dienst Nederland","Reported Nijmegen district co-leader",
            "professional_affiliation","medium","D_correlative_or_secondary","Reported in the 1944 Nijmegen chronology",UNCERTAIN,
            "A retrospective account based on Dutch records names A. N. A. Puntman as a co-leader of the Geheime Dienst Nederland district in Nijmegen.",
            "This is a qualified resistance affiliation, not paid employment. It predates his documented 1945 OSS mission but the first OSS appointment is not established.",
            ("puntman-gdn",),("puntman-london","puntman-waal","puntman-roster"),location=("Nijmegen",None,"Netherlands"))]
    return []


CONTEXT = {
    PLUNKETT: ("army-data","tech"), PULPAN_ROW: ("army-data","pulpan-notice","pulpan-press"),
    38008: ("army-data",), 38009: ("army-data","pungtragul-alumni"), LOUIS: ("army-data",),
    38016: ("army-data",), 38020: ("purdum-nomination",), PURNER: ("purner-patent",),
}


def documents(db,page):
    index,army,tech,codes = official()
    p = f"{PREFIX}{page}-"
    docs = [
        dict(index_doc(index,p,page,36 if page==371 else 3,BOX),
            locator="Printed p. 371, row 36" if page==371 else "Printed p. 380, rows 3–30"),
        dict(army,key=p+"army-data",locator=f"Box 625 comparison at printed p. {page}; protected fields omitted"),
        dict(tech,key=p+"tech",locator="Physical images 44–46: Army entry, enlisted reserve layout and civilian category"),
    ]
    orgs = [existing_org(db,p+"army",ARMY_ID)]
    if page == 371:
        return docs,orgs
    docs.extend(dict(codes,key=p+f"code-{i}",stable_url=codes["stable_url"]+f"#page={i}",
                     locator=f"Physical codebook image {i}") for i in (171,174,175,304))
    keys={"ahepa-pulos-b780":"pulos-ahepa","wisconsin-pungtragul-b780":"pungtragul-alumni","congress-purdum-b780":"purdum-nomination"}
    docs.extend(dict(s,key=p+keys[s["key"]]) for s in json.loads(OLD.read_text(encoding="utf-8"))["sources"] if s["key"] in keys)
    def add(key,url,title,author,repository,date,locator,quality,identifier=None):
        d=source(p+key,url,title,author,repository,date,locator,quality)
        if identifier:
            d["archival_identifier"]=identifier
        docs.append(d)
    add("pulpan-notice",PULPAN,"Věstník, death claims, vol. 84 no. 27",None,"SPJST; University of North Texas",
        "1996-07-10","Printed p. 9, Jerry Pulpan; retrospective identity lead only",C)
    add("pulpan-press","https://collections2.swco.ttu.edu/bitstream/handle/20.500.12255/391998/Ochiltree_County_Herald_1942_09_24.pdf?isAllowed=y&sequence=1#page=20",
        "Ochiltree County Herald, military news supplement",None,"Southwest Collection, Texas Tech University",
        None,"PDF image 20, military-news items; Jerry mentioned in another soldier's entry",C)
    add("puntman-london",NA+"2.13.71/invnr/2.18.2.4?page=53","Inventaris van het Ministerie van Oorlog te Londen",
        "Nationaal Archief","Nationaal Archief (Netherlands)",None,
        "2.18.2.4, item 2805, name and alternate name; finding aid only",A,"2.13.71, inventory no. 2805")
    add("puntman-waal",NA+"2.13.128/beschrijving/appendices","Inventaris van de Commissie Onderzoek Waalbrug, Bijlagen",
        "Nationaal Archief","Nationaal Archief (Netherlands)",None,
        "Named-person index points to agenda item 342; original not reviewed",A,"2.13.128, agenda item 342")
    add("puntman-roster","https://www.englandspiel.eu/verslagen/KluitersDAGversie2.pdf#page=35",
        "Dutch Agents 1940–1945","Frans A. C. Kluiters","Englandspiel archival research site",None,
        "Printed p. 35, Puntman entry; identity and OSS mission context, not an appointment date",C)
    add("puntman-gdn",GDN,"Geheime Dienst Nederland (GDN)",None,"Onderzoek van Haeren",None,
        "Rayon Nijmegen van de GDN; retrospective account cites Dutch archival records","D_correlative_or_secondary")
    add("purner-ocs",PURNER_ROSTER,"Field Artillery Officer Candidate School, 1940s rosters",
        None,"Artillery OCS History",None,"Class 27-42, Thomas F Purner listing; roster, not personnel file",C)
    add("purner-oss",PURNER_DRAFT,"Eagle and Swastika: CIA and Nazi War Criminals and Collaborators (declassified working draft)",
        "Kevin Conley Ruffner","CIA History Staff (declassified scan, mirrored)","2003-04",
        "PDF image 88, printed p. 14, note 30; cites Thomas F. Purner Jr., OSS/X-2 Germany, 10 September 1945",
        B,"Cited original: LWX-003-910, 10 September 1945")
    add("purner-patent",PATENT,"U.S. Patent 2,305,467: Machine for Making Peanut Butter","U.S. Patent Office",
        "U.S. Patent Office; Google Patents mirror","1942-12-15",
        "Last image; assignee is not proof of employment and the inventor is not linked to the indexed officer",A,"US 2305467")
    orgs += [
        dict(key=p+"gdn",canonical_name="Geheime Dienst Nederland",organization_type="Dutch resistance network",
             country="Netherlands",sector="unknown"),
        dict(key=p+"ocs",canonical_name="Field Artillery Officer Candidate School",organization_type="Army training school",
             sector="military",parent_organization_id=ARMY_ID,city="Fort Sill",state_or_region="Oklahoma",country="United States"),
    ]
    return docs,orgs


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completed before it began.")
    db.execute("PRAGMA temp_store=MEMORY")
    verify_inputs(db,archive)
    bundle={k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    statuses=dict.fromkeys(ARMY,TEMPORAL) | {
        38007:TEMPORAL, PUNTMAN:TEMPORAL, LOUIS:IDENTITY, PURNER:TEMPORAL,
        38013:IDENTITY, 38020:"conflicting_sources",
    }
    identities=dict.fromkeys(ARMY,H) | {38009:H,PUNTMAN:H,PURNER:H,LOUIS:P,38013:AM,38020:X}
    variants={PUNTMAN:["Anton Nicolaas Albert Puntman","Antoon Nicolaas Albert Puntman","Jack Pompe"],
              PURNER:["Thomas F. Purner Jr."]}
    for page in (371,380):
        prefix=f"{PREFIX}{page}-"
        docs,orgs=documents(db,page)
        rows={}
        for r,(name,_,note,follow) in CASES.items():
            if r//100 != page:
                continue
            before = TEMPORAL if r==PLUNKETT else ARCHIVE
            attempts = 5 if r==38007 else 2
            rows[r%100]=(name,BOX,before,attempts,identities.get(r,U),statuses.get(r,ARCHIVE),
                        variants.get(r),note,f"Box 625: {follow}",CONTEXT.get(r,()),roles(r))
        block=assemble(db,started,completed,docs,orgs,rows,prefix=prefix,reviewer=REVIEWER,page=page)
        for doc in block["sources"]:
            doc["access_date"]=DATE
        for attempt in block["research_attempts"]:
            r=page*100+int(attempt["key"].rsplit("-",1)[1])
            name,query,note,_=CASES[r]
            attempt.update(query_text=f'Box 625 documentary recheck: "{name}"; {query}',
                           query_variant_type="box625_documentary_review",research_notes=note,rejection_reasons=note,
                           candidate_sources_rejected=1 if r in {PULPAN_ROW,38008,38013,38020,PURNER} else 0)
            if r in {PUNTMAN,PURNER,LOUIS}:
                citations,statement,confidence,visibility,quality = {
                    PUNTMAN:(("index","puntman-london","puntman-roster"),"The Dutch finding aid and OSS roster align with the uncommon indexed name and initials.", "high","published",A),
                    PURNER:(("index","purner-oss","army-data"),"The wartime OSS officer is identified as Thomas F. Purner Jr. in the CIA history's archival citation; the Army enlisted record gives the same distinctive name and suffix.", "high","published",B),
                    LOUIS:(("index","army-data"),"An overlength printed field has a plausible Army comparison, but no Army date or category is attributed.", "low","withheld_low_confidence",A),
                }[r]
                block["claims"].append(dict(
                    key=prefix+f"identity-{r%100}",person_id=attempt["person_id"],claim_type="identity",
                    claim_text=statement,evidence_paraphrase=note,identity_match_assessment=note,match_notes=note,
                    temporal_assessment="Identity documentation does not establish the first OSS assignment date.",
                    source_quality=quality,claim_confidence=confidence,publication_status=visibility,
                    sources=[dict(source_key=prefix+k) for k in citations],
                ))
        for update in block["person_updates"]:
            update["archival_review_priority"],update["manual_review_required"]=db.execute(
                "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",
                (update["person_id"],)).fetchone()
        for key in bundle:
            bundle[key].extend(block[key])
    return dict(bundle_version=PREFIX+"v1",reviewer=REVIEWER,**bundle)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as conn:
        bundle=build(conn,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
