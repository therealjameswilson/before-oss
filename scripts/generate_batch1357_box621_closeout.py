"""Box 621: document earlier banking, college, and Army pathways without merging filings."""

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
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, IDENTITY, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, PAGE, BOX, LOC = "2026-12-05", 378, 621, "230/86/38/07"
PREFIX = "b1357-box621-"
OUT = ROOT / f"research/evidence-box621-closeout_batch-1357_{DATE}.json"
REVIEWER = "Before OSS: Box 621 documentary review"
U, H, X, AMB = "unresolved", "high_confidence", "conflicting", "ambiguous"
CON, EMP = "conflicting_sources", "documented_prewar_employer_found"
EARLY, UNCERTAIN = "documented_prewar", "temporal_relation_uncertain"
EDGAR, NANCY, KATE, HERBERT = 18, 20, 12, 24
BANK_ID = "750cf4fc-218d-5fce-a23e-e088921ee102"
BANK_KEY = "herbert-prochnow-first-national-bank-b777"
BANK_BUNDLE = ROOT / "research/evidence-page378-prochnow-prosnak-review_batch-777_2026-10-13.json"
NOTES = {11: "Netherla", KATE: "Also in B", 22: "see fold"}

# Expected comparison, date code, normalized date, category, and physical codebook image.
# 999 is retained only in the guard; there is no published occupation claim for it.
ARMY = {
    3: ("surname_given_only", "231240", "1940-12-23", "003", "Architects", 170),
    8: ("name_agrees", "200143", "1943-01-20", "149", "Clerks and kindred occupations, not elsewhere classified", 171),
    9: ("surname_given_only", "180543", "1943-05-18", "083", "Officials of lodges, societies, unions, etc.", 171),
    11: ("name_agrees", "110643", "1943-06-11", "999", None, None),
    14: ("name_agrees", "020742", "1942-07-02", "684", "Semiskilled structural and ornamental-metal workers", 174),
    16: ("name_agrees", "210344", "1944-03-21", "638", "Semiskilled cooperage occupations, not elsewhere classified", 173),
    22: ("name_agrees", "010143", "1943-01-01", "659", "Semiskilled occupations in manufacture of leather", 173),
    23: ("surname_given_only", "050343", "1943-03-05", "513", "Skilled occupations in manufacture of miscellaneous products", 174),
}
STATUS = {r: TEMPORAL for r in ARMY}
STATUS.update({6: IDENTITY, 10: IDENTITY, 19: IDENTITY, EDGAR: CON, KATE: EMP, HERBERT: EMP})
IDENTITIES = dict.fromkeys((*ARMY, KATE, HERBERT), H) | {EDGAR: X, NANCY: AMB}
CONTEXT = {
    6: ("primmer", "primmer-1935"),
    10: ("prindle",),
    KATE: ("swg", "adst", "loc-pringle"),
    14: ("prioletti-nasa",),
    EDGAR: ("box620", "ed-cia"),
    19: ("oath",),
    NANCY: ("box620", "nancy-sao"),
    21: ("army-data",),
    HERBERT: ("union25", "union30", "bank42"),
}

# One explicit finding and unresolved question per printed row. The names in
# these search strings are public; never persist the protected-field search.
CASES = {
    2: ("Agnes M Prime", "civilian Washington 1940", "Exact-name and civilian search results did not provide a supported earlier role.",
        "Identify the signed full name, civilian appointment and prior employment from the original jacket."),
    3: ("Russell G Primeaux", "architect Army 1940 1941",
        "The unique exact Army field and surname/given-name agreement support the prior identity match; the Army card does not corroborate G. Entry predates COI. The architects category does not name a firm or establish licensure.",
        "Find a contemporary licensing or employer record and the first dated OSS posting."),
    4: ("Kenneth L Primm", "civil service CAF-3 wartime",
        "The CAF-3 grade does not identify a prior employer. No checked exact-name lead connects a prewar occupation to this filing.",
        "Read the dated appointment and signed name. Do not assume a household connection with Ruth Primm."),
    5: ("Ruth N Primm", "civil service CAF-2 wartime",
        "The CAF-2 grade and adjacent Primm filing do not identify earlier employment or a family relationship.",
        "Establish the full name and civilian personnel chronology independently of Kenneth Primm."),
    6: ("George H Primmer", "Duluth State Teachers College geography federal wartime",
        "Clark University's newsletter names George H. Primmer as the geography chair at State Teachers College, Duluth. The Minnesota Historical Society confirms the candidate's 1935 geographic publication. Neither links the educator to the OSS filing; the P-3 grade is not a second identifier.",
        "Compare the official jacket and original employment statement with the Duluth educator's professional record. Do not publish the college as this profile's employer."),
    7: ("Elizabeth A Prince", "CAF-4 Washington civilian 1940",
        "Name and grade alone did not distinguish this filing from other Elizabeth Prince records.",
        "Identify the signed middle name, location and wartime appointment before accepting a directory match."),
    8: ("Roland Prince", "1943 Army clerical occupation",
        "The matched January 1943 Army card reports a broad clerical category, not a named workplace. The card gives no dated transfer into OSS.",
        "Inspect the first orders and prior-employment statement for an employer."),
    9: ("Salvatore T Principato", "Army 1943 lodge union occupation",
        "The unique exact Army field agrees on surname and given name but does not corroborate the index initial T. The category covers several types of organizations and is not evidence of a named union or of paid union work.",
        "Find the complete signed name, named organization and dated OSS assignment."),
    10: ("James P Prindle", "Alcoa 1940 1944 film wartime",
         "A 1944 trade journal carries James Prindle's first-person account of wartime film production. It does not give the indexed middle initial or independently establish a connection to OSS or an earlier employer.",
         "Compare the jacket's signed work history and first wartime appointment with the film candidate."),
    11: ("Glen E Pringle", "Army 1943 Netherla OSS Netherlands",
         "The matched June 1943 Army record supports an entry date. No usable occupation is established from the coded field. The truncated Netherla note does not prove a deployment, nationality, or prior employer.",
         "Read the full note and original personnel history for its meaning and first assignment."),
    KATE: ("Katharine Pringle", "Katharine Douglas Massel Berkeley 1931 Time Life Fortune OWI",
           "The Society of Woman Geographers' interview description dates the Berkeley political-science degree to 1931. Robert Pringle separately recalls attendance and Time work before OWI. The Library of Congress supplies the 1944 married-name bridge, not an OWI-to-OSS transfer order.",
           "Read the original orders and Time, Life and Fortune staff chronology before assigning a last civilian employer or an exact transfer."),
    13: ("Ralph P Pringle", "wartime 1940 occupation",
         "No checked source provides the corroborating adult identity or earlier employment for this unnumbered filing.",
         "Use the original signed name and appointment to disambiguate regional directory leads."),
    14: ("Nick Prioletti", "1940 occupation Army NACA Cleveland",
         "The matched July 1942 Army card records structural and ornamental metal work. NASA identifies the unusual name as a WWII Army veteran and places its security work after Army discharge in 1944, not before Army entry. No evidence fixes that job relative to his first OSS assignment.",
         "Find the first OSS orders and the pre-Army employer; do not substitute the later aviation work."),
    15: ("Roger A Prior", "Captain 1944 1945 military occupation",
         "No inspected captain or same-surname result supplies a corroborated service and employer link. His printed officer field is not an eight-digit Army enlistment match.",
         "Check officer orders and signed pre-service chronology rather than padding or borrowing another name's record."),
    16: ("Raymond W Priore", "1944 Army cooperage wartime",
         "The matched March 1944 card records a broad cooperage category. The row does not give a rank; Army entry is independent evidence, not a basis for supplying a printed rank.",
         "Identify the manufacturer or workshop and the first agency assignment from original documents."),
    17: ("Dolores M Pristow", "Pristow 1940 wartime civil service",
         "No checked spelling lead connected the printed name to a corroborated prior employment or appointment.",
         "Verify spelling against a signature and extract civilian service dates from the jacket."),
    EDGAR: ("Edgar A Pritchard", "Edgar Allen Prichard Box 620 Box 621 COI",
            "Box 621 prints Pritchard and First Lieutenant. Box 620 prints Prichard. The two rows share a protected officer field, but Chambers cites the Box 620 filing and not both jackets. The short-field Army comparison is shared and supplies no additional match.",
            "Pull both jackets and compare signed spellings, effective rank and orders. Do not duplicate the Box 620 career on this unresolved Box 621 filing."),
    19: ("George K Pritchard", "Minnesota land clerk 1938 civil service CAF-7",
         "A Minnesota archival oath index card names a George K. Pritchard as land clerk in 1938. There is no second identifier connecting that state record to the CAF-7 filing.",
         "Check the signed OSS application for Minnesota service and request the full oath if the identifying details agree."),
    NANCY: ("Nancy M Pritchard", "Nancy Montague McCandlish Prichard Smithsonian Box 620 Box 621",
            "The neighboring Nancy filings differ by one letter and sit beside the two Edgar spellings, but lack a shared protected field. Smithsonian evidence supports the McCandlish/Prichard career, not an independent link to this Box 621 filing.",
            "Compare both original Nancy jackets, including maiden name and effective appointments; keep the Smithsonian claim on the independently supported profile only."),
    21: ("Wayne A Pritchard", "Private Army World War II OSS",
         "The exact protected Army comparison produced no hit; exact-name postwar results do not identify the wartime filer.",
         "Seek the signed service record and original occupational history, without treating a negative bulk hit as absence of service."),
    22: ("James J Prizio", "1943 Army leather manufacturing",
         "The matched January 1943 Army card gives a broad leather-manufacturing category, not a specific tannery or trade. The printed see fold is not an appointment or affiliation.",
         "Inspect the referenced folder, the prior employer and the transfer chronology."),
    23: ("Mario J Procaccini", "1943 Army wartime manufacturing",
         "The unique exact Army field agrees on surname and given name, not independently on J. The March 1943 card supplies a broad manufacturing category and names no firm.",
         "Find dated orders and the earlier civilian employment; do not assign a later rank from a bare namesake match."),
    HERBERT: ("Herbert V Prochnow", "Chicago Union Trust Company First National Bank 1925 1930 1942 war service",
              "Two contemporary trade issues trace the distinctive exact name from Chicago's Union Trust Company to First National Bank of Chicago. July 1942 confirms his title at the latter bank, but the record does not date his OSS entry.",
              "Find official appointment and any bank leave records before calling First National the immediate or last civilian predecessor."),
}


def check_scope(db, archive):
    rows = db.execute("""SELECT source_page,source_row_number,display_name,archive_location,notes_raw
                         FROM source_records WHERE box_number=? ORDER BY source_page,source_row_number""", (BOX,)).fetchall()
    if rows != [(PAGE,r,CASES[r][0],LOC,NOTES.get(r)) for r in range(2,25)]:
        raise ValueError("Box 621 filing span, names or printed notes changed.")
    matches = {m["row"]: m for m in compare(db,archive,PAGE,PAGE,True,True)["rows"] if m["row"] in CASES}
    if set(matches) != set(ARMY) | {EDGAR,21}:
        raise ValueError("Box 621 Army comparison coverage changed.")
    for r,m in matches.items():
        shared = r == EDGAR
        if (m["comparison_basis"],m["shared_identifier"]) != (
            "seven_digit_zero_padded_lead" if shared else "exact_eight_digit",shared
        ):
            raise ValueError(f"Recheck protected comparison for row {r}.")
        found = [(v["name_alignment"],v["army_entry_date_code"],v["civilian_occupation_code"],
                  v["private_card_context"]["layout"]) for v in m["matches"]]
        expected = [(ARMY[r][0],ARMY[r][1],ARMY[r][3],"enlistment")] if r in ARMY else []
        if found != expected:
            raise ValueError(f"Recheck Army card for row {r}.")
    for other,local in ((37735,EDGAR),(37736,NANCY)):
        links = db.execute("""SELECT p.person_id,p.possible_duplicate_group FROM source_records s
            JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
            WHERE s.source_page*100+s.source_row_number IN (?,?) ORDER BY s.source_page""",
            (other,PAGE*100+local)).fetchall()
        if len(links) != 2 or links[0][0] == links[1][0] or not links[0][1] or links[0][1] != links[1][1]:
            raise ValueError(f"Recheck spelling cluster for row {local}.")


def roles(r):
    if r in ARMY:
        _,_,day,code,label,image = ARMY[r]
        early = r == 3
        basis = EARLY if early else UNCERTAIN
        out = [result("army","U.S. Army","U.S. Army enlistment","military_assignment","high" if early else "medium",A,
                      "Day of recorded Army entry",basis,f"The matched Army record dates the Army entry to {day}.",
                      "No individual first OSS order or intervening unit has been established.",("army-data","tech"),start=day)]
        if label:
            out.append(result(None,None,label+" (Army civilian category)","unknown","medium",A,
                              "Recorded at Army entry; civilian work dates unknown",basis,
                              f"The matched Army card records civilian occupation category {code}: {label}.",
                              "The code identifies a category, not a workplace, employment contract or exact duties.",
                              ("army-data",f"code-{image}"),("tech",)))
        return out
    if r == KATE:
        return [result("berkeley","University of California, Berkeley","Political science student","student","medium",B,
                       "B.A. in 1931, as reported by the oral history catalogue; start unstated",EARLY,
                       "The Society of Woman Geographers records her 1931 Berkeley B.A. in political science.",
                       "Robert Pringle corroborates attendance. This is education, not work for the university.",("swg",),("adst","loc-pringle"),
                       end="1931",location=("Berkeley","California","United States"))]
    if r == HERBERT:
        return [result("union-chicago","Union Trust Company","Advertising manager","employment","high",C,
                       "Bank affiliation attested in September 1925; reported as former advertising manager by March 1930",EARLY,
                       "Commercial West places Herbert V. Prochnow at Union Trust Company in 1925 and reports his earlier title of advertising manager in 1930.",
                       "The 1925 notice does not date the start of the job or attest that title at that exact date. The 1930 article separates the two banks and does not establish the first OSS date.",
                       ("union25","union30"),("bank42",),field="named",location=("Chicago","Illinois","United States"))]
    return []


def documents(db, old_bank):
    idx,army,tech,codes = official()
    docs = [
        dict(index_doc(idx,PREFIX,PAGE,2,BOX),locator="Printed p. 378, rows 2–24; protected fields withheld"),
        dict(index_doc(idx,PREFIX,PAGE-1,35,620),key=PREFIX+"box620",locator="Printed p. 377, rows 35–36; distinct variant filings"),
        dict(army,key=PREFIX+"army-data",locator="Box 621 protected-field comparison; identifiers withheld"),
        dict(tech,key=PREFIX+"tech",locator="Army-entry date and civilian-occupation field descriptions"),
    ]
    for image in sorted({v[5] for v in ARMY.values() if v[5]}):
        docs.append(dict(codes,key=PREFIX+f"code-{image}",stable_url=codes["stable_url"]+f"#page={image}",
                         locator=f"Physical codebook image {image}"))
    def doc(key,url,title,author,repo,date,locator,quality):
        docs.append(source(PREFIX+key,url,title,author,repo,date,locator,quality))
    doc("primmer","https://www.clarku.edu/departments/geography/www-content/blogs.dir/5/files/sites/44/2018/10/Monadnock.1936.Vol10.No2_.May_.pdf#page=3",
        "The Monadnock, vol. 10, no. 2",None,"Clark University, Graduate School of Geography","1936-05",
        "Image 3, alumni news: George H. Primmer, head of Geography at State Teachers College, Duluth; candidate only",B)
    doc("primmer-1935","https://mnhs.gitlab.io/archive/minnesotahistory/articles/v16i03.html",
        "Minnesota History, vol. 16, no. 3",None,"Minnesota Historical Society","1935-09",
        "Contents, George H. Primmer, Pioneer Roads Centering at Duluth; candidate only",B)
    doc("prindle","https://upload.wikimedia.org/wikipedia/commons/0/0d/American_cinematographer._%28Vol._25%2C_1944%29_%28IA_americancinemato25unse%29.pdf#page=96",
        "Let’s Be Efficient","James Prindle","American Cinematographer; Internet Archive scan","1944-03",
        "Vol. 25, printed p. 88, image 96; first-person account of wartime film work; candidate only",C)
    doc("swg","https://iswg.org/about/oral-histories/","Oral Histories: Katharine Douglas Massel","Flora Elizabeth Reynolds (interviewer)",
        "Society of Woman Geographers","1994","Catalogue entry describing interview; B.A. and journalism/OSS chronology",B)
    doc("adst","https://adst.org/OH%20TOCs/Pringle.Robert.pdf#page=5","Interview with Robert Pringle","Kenneth L. Brown (interviewer)",
        "Association for Diplomatic Studies and Training","2015-03-10","Printed pp. 4–5; mother’s Berkeley attendance and Time/OWI chronology",C)
    doc("loc-pringle","https://findingaids.loc.gov/repositories/19/resources/5017","Henry F. Pringle Papers",None,
        "Library of Congress, Manuscript Division",None,"Biographical and acquisition notes; 1944 marriage and married name",B)
    doc("prioletti-nasa","https://www.nasa.gov/wp-content/uploads/2015/02/afjan2017r1.pdf#page=7","Aerospace Frontiers",None,
        "NASA Glenn Research Center","2017-01","Printed p. 7, Nick Prioletti retrospective; post-discharge aviation employment only",B)
    doc("ed-cia","https://www.cia.gov/resources/csi/static/9fcce008aa5f6c6617523f9516c378e0/Studies54No2-Extracts.pdf#page=50",
        "Studies in Intelligence, vol. 54, no. 2","John Whiteclay Chambers II","CIA Center for the Study of Intelligence","2010-06",
        "Image 50, footnote identifies the Box 620 filing, not the Box 621 variant",B)
    doc("oath","https://www.lrl.mn.gov/archive/sos/cards/pdf/oaths_of_office_0001646406.pdf","Oaths of Office index card: George K. Pritchard",
        "Minnesota Secretary of State","Minnesota Legislative Reference Library","1938-09-03",
        "One-page index card, Land Clerk, file 3084; candidate only",A)
    doc("nancy-sao","https://siarchives.si.edu/collections/siris_sic_8308","SAO Staff, 1941","Earl S. Johnston","Smithsonian Institution Archives",
        "1941","Record Unit 7005, Box 186, Folder 4, image 94-4430; evidence for McCandlish/Prichard, not a Box 621 link",A)
    doc("union25","https://fraser.stlouisfed.org/files/docs/publications/nfr/commercialwest/commercialwest_19250912.pdf#page=14",
        "Chicago Bankers to Teach Rudiments of Finance",None,"Commercial West; FRASER","1925-09-12",
        "Printed p. 14, identifies Prochnow with Union Trust Company",C)
    doc("union30","https://fraser.stlouisfed.org/files/docs/publications/nfr/commercialwest/commercialwest_19300322.pdf#page=29",
        "Prochnow Addresses Credit Men",None,"Commercial West; FRASER","1930-03-22",
        "Printed p. 29, First National Bank of Chicago and earlier Union Trust Company advertising management",C)
    bank42 = next(s for s in old_bank["sources"] if s["key"] == "fraser-prochnow-b777")
    docs.append(dict(bank42,key=PREFIX+"bank42"))
    orgs = [existing_org(db,PREFIX+"army",ARMY_ID),
            existing_org(db,PREFIX+"berkeley","dd5d0a44-0368-5e91-a5d3-074de36840ed"),
            dict(key=PREFIX+"union-chicago",canonical_name="Union Trust Company (Chicago)",historical_name="Union Trust Company",
                 organization_type="bank and trust company",sector="finance_and_banking",
                 city="Chicago",state_or_region="Illinois",country="United States",successor_organization_id=BANK_ID,
                 normalization_notes="The March 1930 trade report identifies its merger with First National Bank of Chicago. Kept separate from similarly named banks, including the Washington, D.C., Union Trust Company.")]
    return docs,orgs


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes research.")
    db.execute("PRAGMA temp_store=MEMORY")
    check_scope(db,archive)
    old_bank = json.loads(BANK_BUNDLE.read_text(encoding="utf-8"))
    docs,orgs = documents(db,old_bank)
    cases = {r:(name,BOX,STATUS[r] if r in {EDGAR,KATE,HERBERT} else ARCHIVE,5 if r==EDGAR else 3,
                IDENTITIES.get(r,U),STATUS.get(r,ARCHIVE),None,note,f"Box 621: {follow}",CONTEXT.get(r,()),roles(r))
             for r,(name,_,note,follow) in CASES.items()}
    out = assemble(db,started,completed,docs,orgs,cases,prefix=PREFIX,reviewer=REVIEWER,page=PAGE)
    for d in out["sources"]:
        d["access_date"] = DATE
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        name,query,note,_=CASES[r]
        a.update(query_text=f'"{name}" OSS WWII; "{name}" {query}',
                 query_variant_type="box621_documentary_review",research_notes=note,rejection_reasons=note)
    for u in out["person_updates"]:
        u["archival_review_priority"],u["manual_review_required"]=db.execute(
            "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",
            (u["person_id"],)).fetchone()
    old_role=next(x for x in old_bank["affiliations"] if x["key"]==BANK_KEY)
    old_claim=next(x for x in old_bank["claims"] if x.get("affiliation_key")==BANK_KEY)
    out["organizations"].extend(o for o in old_bank["organizations"] if o["key"]==old_role["organization_key"])
    used = {s["source_key"] for s in old_claim["sources"]}
    out["sources"].extend(dict(s,access_date=DATE) for s in old_bank["sources"] if s["key"] in used)
    timing = ("First National affiliation documented in March 1930; assistant vice president attested in July 1942. "
              "The sources neither date promotion or departure nor establish a direct transition into OSS.")
    out["affiliations"].append(dict(old_role,date_precision=timing,research_notes=timing))
    out["claims"].append(dict(old_claim,temporal_assessment=timing,
        sources=[*old_claim["sources"],dict(source_key=PREFIX+"union30",support_type="context_only")]))
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
