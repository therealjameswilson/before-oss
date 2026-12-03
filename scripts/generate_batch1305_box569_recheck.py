"""Replay the Box 569 documentary and protected-field recheck."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, PRINTED_BASIS,
    _eligible_rows, _verified_scan, historical_entry_date,
)
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, HQ, IDENTITY, OLD, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE = "2026-12-03"
OUT = ROOT / f"research/evidence-box569-recheck_batch-1305_{DATE}.json"
BOX, LOCATION = 569, "230/86/37/07"
PAGES = (347, 348)
CONFLICT = "conflicting_sources"
OFFIN, THOMAS, MILDRED, EZRA, OGLEVEE = 34745, 34806, 34813, 34814, 34815
WAAC_ID = "13cb93ac-0a5a-5267-8bc3-4a0c36294476"
CCNY_ID = "712fb18c-4920-5bec-ba7f-c4736c829bb7"
CCNY = "https://cohenlibrary.ccny.cuny.edu/circumspice/cs55-1.html"
IOWAN = "https://dailyiowan.lib.uiowa.edu/DI/1939/di1939-11-07.pdf#page=6"
OHIO = "https://trustees.osu.edu/sites/default/files/documents/2018/11/archived_minutes_1943-1946.pdf#page=143"
MSU = "https://onthebanks.msu.edu/recordFiles/162-565-449/S201_1950.pdf#page=10"

# Printed name and grade; expected prior status and attempt counter; resulting
# identity and disposition; observed boundary, distinct follow-up, citations.
CASES = {
    34736: ("Francis Oechsner",None,OLD,2,"unresolved",ARCHIVE,
        "The Army band has no literal match. The official Army history names Fred Oechsner in OSS, not Francis; no alias or direct file bridge links them.",
        "Verify signed name and accession. Do not attach Frederick Cable Oechsner’s United Press career to Francis.",("army-history",)),
    34737: ("Cecil f Oelker","2nd Lt",IDENTITY,5,"unresolved",IDENTITY,
        "The index middle character is lowercase f. No padded match; the Army literal record has a different initial. Urbana's clipping index lists a Cecil E. Oelker and does not identify this lieutenant.",
        "Compare the signed middle name, branch and appointment with the separately indexed military clipping and HQ card finding aid.",("clippings",)),
    34738: ("Herbert W Oelschlaeger","Pfc",OLD,2,"unresolved",ARCHIVE,
        "No exact protected or literal Army match. A 1956 Charlotte directory lists a matching name at Ralston Purina, but is postwar and independently unlinked to the OSS file.",
        "Confirm signed identity and check dated directories from before wartime service.",("charlotte",)),
    34740: ("Frederick C Oesh","Caf-15",OLD,2,"unresolved",ARCHIVE,
        "Print reads Oesh, not Oesch or Oechsner. Variant searches do not bridge this CAF-15 filing to Frederick Cable Oechsner or identify prior work.",
        "Resolve signed surname, grade and appointment from Box 569 before using a candidate biography.",("army-history",)),
    34741: ("Jack Oestreich","Cpl",OLD,2,"unresolved",ARCHIVE,
        "The exact field and literal band yield no hit. The 1943 Texan Pvt. Fritz W. E. Oestreich is not shown to be the indexed Jack or a Jack/John variant.",
        "Check the signed full name, entry and preceding military or civilian affiliation.",("llano",)),
    34742: ("Edward W Oexner","M/Sgt",ARCHIVE,2,"probable",ARCHIVE,
        "Exact name, wartime Army and master sergeant align with the cemetery transcription, but the eligible protected field gives no hit and no preceding job or unit is dated.",
        "Confirm the probable cemetery identity and obtain the pre-OSS assignment from signed service papers.",("oexner-cemetery",)),
    34743: ("John L Ofax","T-4",CONFLICT,2,"conflicting",CONFLICT,
        "The protected Army match has a substantively different surname, OFAK; the index prints Ofax. Do not use the Army date or occupation on this profile while the discrepancy is open.",
        "Compare signed forms and assignment dates before accepting either surname as a variant.",("tech",)),
    34744: ("Evelyn K Offers",None,OLD,2,"unresolved",ARCHIVE,
        "No literal Army entry; exact and variant-name searches do not independently link this ungraded filing to a wartime job.",
        "Retrieve the signed full name, appointment and employment history.",()),
    OFFIN: ("Charles Z Offin",None,"occupation_only_found",2,"probable",IDENTITY,
        "The City College estate notice gives the exact uncommon name and separate teaching, criticism and publishing roles. The Iowan independently identifies the same initialized byline in the Brooklyn Eagle. Neither identifies the Box 569 filing independently of name.",
        "Compare signed contact or institutional history and date the first OSS appointment; do not rank the magazine as immediate.",("college","iowan","offin-archive")),
    34746: ("Wilma B Offut",None,OLD,2,"unresolved",ARCHIVE,
        "The print has one final t. Checked Offut/Offutt variants and the literal Army band did not establish a matching assignment or employer.",
        "Verify signed spelling and full initial and obtain the civilian appointment and earlier work.",()),
    34801: ("Julian A Oflaherty","Caf-4",OLD,2,"unresolved",ARCHIVE,
        "Apostrophe variants return modern and substantially earlier namesakes, not an independent WWII identifier or civilian job.",
        "Establish the full name and earlier employer from the original CAF appointment.",()),
    34802: ("Douglas N Ogan","Caf-12",OLD,2,"ambiguous",IDENTITY,
        "A March 1948 Contracts Division memo addresses Douglas Ogan without N. It is a government-office lead, not a pre-OSS record or independent confirmation of the middle initial.",
        "Compare signed pre-1945 appointment and prior agency with the postwar procurement lead without projecting it backward.",("ogan-memo",)),
    34803: ("Dorothy T Ogata",None,ARCHIVE,2,"probable",ARCHIVE,
        "Hayashi names Dorothy Ogata as a colleague but attributes the Office of War Information transfer only to the Iwamatsu couple. A 1944 same-name press notice supplies no independent T or OSS linkage.",
        "Find the signed first appointment and predecessor office. Do not transfer the coworkers’ employment to Ogata.",("hayashi","pacific-citizen")),
    34804: ("Edward Ogden","Sgt",CONFLICT,2,"conflicting",CONFLICT,
        "The protected field points to OGDEE EDWARD, not Ogden. The Texas Aggie independently prints Ogdee for an Army serviceman. Neither resolves whether the signed Box 569 surname differs from the printed index.",
        "Review the original signed documents before merging Ogdee or assigning his reserve or college history.",("tech","texas-aggie")),
    34805: ("Marcus R Ogden","Lt",OLD,2,"unresolved",IDENTITY,
        "The six-digit officer field is outside the numeric Army comparison. The aviation roster lead is Marcus L., a sergeant rather than the indexed lieutenant; no direct bridge.",
        "Verify the full middle name, branch, commission and preceding posting in the original file.",("bomb-group",)),
    THOMAS: ("Thomas A Ogden","T-3",OLD,2,"high_confidence",TEMPORAL,
        "Exact name and nonshared field support the June 24, 1943 Army entry. Its civilian category is general office clerks. Neither first OSS assignment nor the office name was found.",
        "Obtain dated OSS orders, Army posting and the office employer underlying the recorded category.",("tech","code-171")),
    34807: ("William L Ogden","PD",OLD,2,"ambiguous",IDENTITY,
        "Retain PD without expansion. Two Army names align on L and dozens differ; the postwar patent contains other initials and no OSS bridge.",
        "Find the signed full name, meaning of PD and appointment chronology.",()),
    34808: ("Robert E Ogg","Sgt",OLD,2,"unresolved",ARCHIVE,
        "No exact protected match and no E in the literal Army band; the reviewed namesakes do not establish a unit or employer.",
        "Verify the signed reference and initial in Box 569 before selecting a service record.",()),
    34809: ("Martha C Ogilvie","P-1",OLD,2,"unresolved",ARCHIVE,
        "No name-compatible Army entry or identifiable civilian employer from Ogilvie/Ogilvy searches; P-1 does not identify a job.",
        "Use the signed civilian application to establish name and earlier work.",()),
    34810: ("Carla Ogle","Caf-5",OLD,2,"unresolved",ARCHIVE,
        "No name-compatible Army entry and no WWII institutional or press result supplying a reliable bridge for this CAF-5 filing.",
        "Request signed name, duties and previous civilian work.",()),
    34811: ("Lairo M Ogle","Lt",OLD,2,"unresolved",IDENTITY,
        "The original image confirms Lairo, not Lario. No padded match and no literal Army band match; exact and variant searches did not independently date the commission or identify a unit.",
        "Inspect the signed name and officer identifier and obtain commission and transfer orders.",()),
    MILDRED: ("Mildred E Ogle",None,OLD,2,"confirmed",TEMPORAL,
        "The as-printed A-prefixed, nonshared field and exact name match a March 5, 1943 AUX/8W Army card. It establishes Women’s Army Auxiliary Corps entry and a civilian category, not a named lab or date of transfer.",
        "Find dated WAAC enrollment and OSS appointment or reassignment documents and the laboratory workplace if recorded.",("tech","code-171","waac-history")),
    EZRA: ("Ezra G Ogletree","Sgt",OLD,2,"high_confidence",TEMPORAL,
        "The exact protected field and name match the September 30, 1942 Enlisted Reserve Corps card. The 1950 Michigan State College program is postwar; it does not turn the 1942 civilian electrical-manufacturing category into a claim of employment as an engineer.",
        "Find the activation and first OSS posting; confirm the pre-service firm and occupation from signed papers.",("tech","code-174","msu")),
    OGLEVEE: ("John F Oglevee","P-2",TEMPORAL,2,"probable",TEMPORAL,
        "Ohio State recorded John Finley Oglevee in the December 1943 M.A. list and a paid Reader in History appointment effective January 1944. Bowling Green later corroborates the Ohio State educational history, not the OSS start date.",
        "Find signed timing and identity evidence before calling the January 1944 Reader post pre-OSS or immediate.",("osu","bgsu")),
}

# Offsets and exact/padded conditions validated against the pinned 9.2m-card
# corpus without serials, ordinals or raw records in the bundle.
MATCHES = {
    34743: ("name_conflict","211141","773","enlistment"),
    34804: ("name_conflict","050642","003","enlisted_reserve_corps"),
    THOMAS: ("name_agrees","240643","105","enlistment"),
    EZRA: ("name_agrees","300942","699","enlisted_reserve_corps"),
}
PADDED = {34737,34811}
EXACT = set(MATCHES) | {34738,34741,34742,34808}
BANDS = {34737:(0,0,1),34804:(10,0,0),THOMAS:(1,0,20),34807:(2,0,47),34808:(0,0,7),
         MILDRED:(1,0,0),EZRA:(1,0,0)}
DOCS = (
    ("army-history","https://history.army.mil/portals/143/Images/Publications/catalog/7-1.pdf#page=112",
     "The Supreme Command",None,"U.S. Army Center of Military History",None,
     "PDF image 112 and cited April 1944 material name Fred Oechsner (OSS), not Francis",A),
    ("clippings","https://collections.heritagecenter.us/images/upload/MilCatMilitaryServiceClippings.pdf#page=42",
     "Military Service Clippings index",None,"Champaign County Historical Society",None,
     "PDF image 42; Oelker, Cecil E.; possible namesake only",B),
    ("charlotte","https://ldsgenealogy.com/NC/books/Hills-Charlotte-Mecklenburg-County-NC-City-Directory-1956-part-183.htm",
     "Hill's Charlotte City Directory","Hill Directory Company","LDSGenealogy directory transcription","1956",
     "Part 183; matching name, postwar lead only; no residence retained",C),
    ("llano","https://texashistory.unt.edu/ark:/67531/metapth816018/m1/1/",
     "The Llano News, Fighting Men",None,"University of North Texas, Portal to Texas History","1943-01-21",
     "Image 1; Fritz W. E. Oestreich, not a proven Jack variant",C),
    ("oexner-cemetery","https://www.interment.net/data/us/ny/suffolk/national/records-od-ok.htm",
     "Long Island National Cemetery, surnames Od–Ok",None,"Interment.net (VA records transcription)",None,
     "Edward W. Oexner, matching rank and WWII, no earlier assignment",C),
    ("college",CCNY,"Charles Z. Offin estate notice",None,"City College Library, CircumSpice","Winter 1998",
     "No. 55; dated School of Education teaching and names the Brooklyn Eagle and Pictures on Exhibit",B),
    ("iowan",IOWAN,"The Daily Iowan, November 7, 1939",None,"University of Iowa Libraries","1939-11-07",
     "PDF image 6; quotes a February 1936 Brooklyn Eagle review under Charles Z. Offin's byline",C),
    ("offin-archive","https://archives.brooklynmuseum.org/repositories/2/archival_objects/2095",
     "Offin, C.Z., 1937–1938",None,"Brooklyn Museum Archives","1937–1938",
     "Finding aid entry; Offin, Charles Z.; correspondence not inspected",B),
    ("ogan-memo","https://documents3.theblackvault.com/documents/jfkfiles/NARA-Oct2017/104-10291-10006.pdf#page=118",
     "Contractual Documents memorandum","Chief, Contracts Division","National Archives release facsimile (The Black Vault)","1948-03-11",
     "Record 104-10291-10006, image 118; addressee Douglas Ogan; postwar lead only",A),
    ("hayashi","https://www.konan-u.ac.jp/souken/wp-content/uploads/2015/02/c862d92851678fdb21da1dbafe00cdc9.pdf#page=56",
     "Asian American Mata Hari","Brian Masaru Hayashi","Konan University repository",None,
     "Printed p. 57; distinguishes Ogata from the Iwamatsus' transfer",C),
    ("pacific-citizen","https://downloads.densho.org/ddr-pc-16/ddr-pc-16-27-mezzanine-cccccc1d6f.pdf#page=7",
     "Pacific Citizen, July 1, 1944",None,"Densho Digital Repository","1944-07-01",
     "Image 7, same-name notice; no matching middle initial or job",C),
    ("texas-aggie","https://newspaper.library.tamu.edu/lccn/sn84009780/1944-11-15/ed-1/seq-3/",
     "The Texas Aggie, November 15, 1944",None,"Texas A&M Newspaper Collection","1944-11-15",
     "Image 3, Ed Ogdee in the service column; not linkage to the Ogden filing",C),
    ("bomb-group","https://www.301bg.com/Ogden_Marcus_O2543_301BG.cfm",
     "Marcus Ogden, 301st Bomb Group, 353rd Squadron",None,"301st Bomb Group online roster",None,
     "Discovery only; Marcus L. Ogden, sergeant; roster preview used only to exclude the mismatching name and rank",
     "E_discovery_only"),
    ("waac-history","https://history.army.mil/portals/143/Images/Publications/catalog/70-57.pdf#page=96",
     "Biennial Reports of the Chief of Staff of the United States Army","George C. Marshall","U.S. Army Center of Military History",None,
     "Image 96; auxiliary designation, not individual orders",A),
    ("msu",MSU,"Michigan State College 1950 Commencement",None,"Michigan State University Archives","1950",
     "Image 10; Ezra Glenn Ogletree, electrical engineering, a postwar date",B),
    ("osu",OHIO,"Ohio State University Board of Trustees record of proceedings, 1943–1946","Board of Trustees","Ohio State University","1943–1946",
     "Printed pp. 108 and 140; M.A. list and appointment as Reader effective January 1, 1944",B),
    ("bgsu","https://www.bgsu.edu/content/dam/BGSU/musical-arts/documents/cma-history/catalogs/4-kennedy-years/1965-1966-catalog.pdf#page=9",
     "Bowling Green State University 1965–1966 Catalog",None,"Bowling Green State University","1965–1966",
     "Faculty directory; Ohio State degrees, no OSS date",B),
)


def validate_baseline(db, archive):
    selected = {r["source_page"] * 100 + r["source_row_number"]
                for r in audit_dispositions(db,limit=500,single_attempt=True)["people"] if r["box_number"] == BOX}
    if selected != {k for k,v in CASES.items() if v[2] == OLD}:
        raise ValueError("Recheck single-log selection.")
    rows = list(db.execute("""SELECT source_page*100+source_row_number, last_name, first_name,
        middle_name_or_initial, rank_raw, archive_location FROM source_records WHERE box_number=?""",(BOX,)))
    scoped = [r for r in rows if r[0] in CASES]
    if {r[0] for r in rows} != set(CASES) | {34739,34812} or len(rows) != 26:
        raise ValueError("Recheck Box 569 membership.")
    if any((r[4],r[5]) != (CASES[r[0]][1],LOCATION) for r in scoped):
        raise ValueError("Recheck printed rank and location.")
    found = {r["page"]*100+r["row"]:r for r in compare(db,archive,*PAGES,True,True)["rows"]
             if r["page"]*100+r["row"] in CASES}
    if set(found) != EXACT | PADDED:
        raise ValueError("Recheck protected field eligibility.")
    for k,r in found.items():
        basis = "seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit"
        records = [(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],
                    m["private_card_context"]["layout"]) for m in r["matches"]]
        if r["shared_identifier"] or r["comparison_basis"] != basis or records != ([MATCHES[k]] if k in MATCHES else []):
            raise ValueError(f"Recheck protected match for {k}.")
    factory = db.row_factory
    try:
        db.row_factory = sqlite3.Row
        waac,_ = _eligible_rows(db,source_page=348,row_start=13,row_end=13,include_waac_prefix=True)
    finally:
        db.row_factory = factory
    selected_waac = [r for group in waac.values() for r in group]
    if len(selected_waac) != 1 or selected_waac[0].shared_identifier or selected_waac[0].comparison_basis != PRINTED_BASIS:
        raise ValueError("Recheck as-printed auxiliary field.")
    hits,*_ = _verified_scan(archive,waac,ARMY_BULK_SHA256)
    if [(h.army_name,h.alignment,h.entry_date_code,h.occupation_code,h.card_layout) for h in hits] != [
        ("OGLE MILDRED E","name_agrees","050343","050","enlistment"),
    ]:
        raise ValueError("Recheck auxiliary card.")
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as stream:
        bands,n,digest = count_candidate_prefixes([r[:4] for r in scoped],stream)
    if (n,digest) != (ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or set(bands) != CASES.keys():
        raise ValueError("Recheck literal name scan.")
    for k,v in bands.items():
        if (v["middle_agrees"]+v["middle_not_required"],v["middle_absent"],v["middle_differs"]) != BANDS.get(k,(0,0,0)):
            raise ValueError(f"Recheck literal name band for {k}.")


def findings(k):
    if k == OFFIN:
        return [
            result("ccny","School of Education at the City College","Instructor in art","employment","medium",B,
                   "Years as reported by the college","documented_prewar",
                   "The City College library reports that Charles Z. Offin taught art in its School of Education from 1933 to 1936.",
                   "Dated employment, but the person in the college biography is only a probable match to the ungraded OSS filing.",
                   ("college",),("offin-archive",),start="1933",end="1936",location=("New York","New York","United States"),field="named"),
            result("eagle","Brooklyn Eagle","Art critic","employment","medium",B,
                   "February 1936 byline; the beginning and end of employment are unknown","documented_prewar",
                   "City College identifies Offin as a Brooklyn Eagle art critic. A 1939 Daily Iowan item attributes a February 1936 Brooklyn Eagle review to him.",
                   "A dated credit confirms the work, not a direct transfer, final employer or a second identifier for the OSS filing.",
                   ("college","iowan"),("offin-archive",),location=("Brooklyn","New York","United States"),field="named"),
        ]
    if k not in {THOMAS,MILDRED,EZRA}:
        return []
    org,org_text,role,rel,date,code,img,category = {
        THOMAS:("army-org","U.S. Army","Army entry (unit not established)","military_assignment",
                historical_entry_date(MATCHES[THOMAS][1]),"105",171,"General office clerks"),
        MILDRED:("waac","Women's Army Auxiliary Corps","Auxiliary entry","government_assignment",
                 historical_entry_date("050343"),"050",171,"Laboratory technicians and assistants"),
        EZRA:("army-org","Enlisted Reserve Corps","Reserve entry (activation not established)","military_assignment",
              historical_entry_date(MATCHES[EZRA][1]),"699",174,"Electrical machinery and accessories manufacturing, not elsewhere classified"),
    }[k]
    return [
        result(org,org_text,role,rel,"medium",A,f"Entry recorded {date}","temporal_relation_uncertain",
               f"The matched card records entry in the {org_text} on {date}.",
               "The entry does not date the first OSS assignment or prove a direct transfer. No employer is imputed.",
               ("army",),("tech","waac-history") if k==MILDRED else ("tech",),start=date),
        result(None,None,category+" (Army civilian category)","unknown","medium",A,
               f"Category recorded on entry, {date}; civilian work dates unknown","temporal_relation_uncertain",
               f"The matched card records civilian category {code}: {category.lower()}.",
               "The code is a broad civilian category, not a named workplace, precise job title, credential, or proved last civilian employer.",
               ("army",f"code-{img}"),("tech",)),
    ]


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion is earlier than start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate_baseline(db,archive)
    idx,army,tech,codes = official()
    merged = dict(bundle_version="b1305-box569-v1",reviewer="Before OSS: Box 569 documentary review",
                  sources=[],organizations=[],affiliations=[],claims=[],person_updates=[],research_attempts=[])
    for page in PAGES:
        p = f"b1305-p{page}-"
        local = {k:v for k,v in CASES.items() if k//100 == page}
        refs = {x for v in local.values() for x in v[-1]}
        docs = [
            dict(index_doc(idx,p,page,min(local)%100,BOX),locator=f"Printed p. {page}, selected Box {BOX} rows, {LOCATION}"),
            dict(army,key=p+"army",locator="Pinned Army extract; literal band, exact, padded or auxiliary checks as eligible"),
            source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services","National Archives",None,
                   "Box 100 locator only; no individual jacket reviewed",A),
        ]
        if "tech" in refs:
            docs.append(dict(tech,key=p+"tech",locator="Army technical documentation; regular, auxiliary and reserve entry fields"))
        for image in (171,174):
            if f"code-{image}" in refs:
                docs.append(dict(codes,key=p+f"code-{image}",stable_url=codes["stable_url"]+f"#page={image}",
                                 locator=f"PDF image {image}; visually confirmed exact code row"))
        docs.extend(source(p+k,url,title,creator,repo,date,loc,quality) for k,url,title,creator,repo,date,loc,quality in DOCS if k in refs)
        if page==347:
            orgs = [existing_org(db,p+"ccny",CCNY_ID),
                    dict(key=p+"eagle",canonical_name="Brooklyn Daily Eagle",historical_name="Brooklyn Eagle",
                         aliases=["Brooklyn Eagle"],organization_type="newspaper",sector="journalism_and_media",
                         city="Brooklyn",state_or_region="New York",country="United States",
                         normalization_notes="The historical newspaper and its shortened title; not a modern successor.")]
        else:
            orgs = [existing_org(db,p+"army-org",ARMY_ID),existing_org(db,p+"waac",WAAC_ID)]
        variants = {OFFIN:["Charles Z. Offin","Charles Offin"],EZRA:["Ezra G. Ogletree Jr.","Ezra Glenn Ogletree"]}
        cases = {k%100:(v[0],BOX,v[2],v[3],v[4],v[5],variants.get(k),v[6],f"Box {BOX}: {v[7]}",
                         ("army","hq",*v[-1]),findings(k)) for k,v in local.items()}
        part = assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer=merged["reviewer"])
        for doc in part["sources"]:
            doc["access_date"] = DATE
        for record in part["research_attempts"]:
            k = page*100+int(record["key"].rsplit("-",1)[-1])
            v = local[k]
            counts = BANDS.get(k,(0,0,0))
            record.update(query_text=f"{v[0]}: Box 569 index and pinned Army name/eligible field comparison; exact or variant name, OSS and pre-OSS dates; targeted earlier-work and archival leads.",
                          query_variant_type="box569_documentary_recheck",
                          rejection_reasons=v[6],
                          research_notes=f"Literal Army name band: {counts[0]} compatible or initial not required, {counts[1]} missing initial, {counts[2]} differing initial. Records, not people. No individual OSS jacket opened.")
        for update in part["person_updates"]:
            prior, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(update["person_id"],)).fetchone()
            update["archival_review_priority"] = prior if prior in {"critical","high"} else "high"
        for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
            merged[k].extend(part[k])
    return merged


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
