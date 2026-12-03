"""Replay the Box 570 recheck from the Batch 1305 database and pinned Army extract."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, historical_entry_date,
)
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, HQ, IDENTITY, OLD, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE = "2026-12-03"
OUT = ROOT / f"research/evidence-box570-recheck_batch-1306_{DATE}.json"
PAGE, BOX, P, LOCATION = 348, 570, "b1306-p348-", "230/86/37/07"
WARREN, LOUIS, PATRICK, EDWARD, JAMES, OLE, OISHI, TITO = 18,19,20,21,22,29,30,36
CCC = "https://www.archives.gov/research/guide-fed-records/groups/035.html"
OBIT = "https://www.dignitymemorial.com/obituaries/hayward-wi/warren-ogren-4928791"
GAZETTE = "https://www.thegazette.co.uk/London/issue/37909/supplement/1313/data.pdf"
TULARE = "https://downloads.densho.org/ddr-densho-197/ddr-densho-197-31-mezzanine-7f4094b9c2.pdf#page=16"
RIVERS = "https://www.the442.org/images/RG389b1740f1_1a.pdf#page=22"
MIS = "https://www.javadc.org/MISLS%20Registry%2002-02-03.pdf#page=112"
PACIFIC = "https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.020_%2313_Mar_31_1945.pdf#page=2"

# Indexed name, printed rank, prior disposition/counter, revised identity and
# research disposition, documentary assessment, next step, supporting context.
CASES = {
    16:("Phyllis Ogrean",None,OLD,2,"unresolved",ARCHIVE,
        "A San Francisco directory lead is postwar and has no independent OSS link. The literal Army name band has no match.",
        "Verify the signed middle name and first civilian appointment; then check contemporaneous directories.",("ogrean-directory",)),
    17:("Shirley D Ogren","Caf-5",OLD,2,"unresolved",ARCHIVE,
        "The Canby memorial roster has Shirley H., not D. Neither the Army name band nor the reviewed variants connect the CAF-5 filing to earlier work.",
        "Compare actual middle name and earlier jobs on the signed application.",("canby",)),
    WARREN:("Warren A Ogren","T-5",OLD,2,"high_confidence","documented_prewar_employer_found",
        "The exact protected field and name match an Army reserve entry in 1942. The obituary for Warren Alfred Ogren agrees on the 1923 birth year and 1942 Army entry, explicitly reports OSS service, and places Civilian Conservation Corps work before joining the Army.",
        "Check the nonmedical CCC enrollee record for camp and dates, then the activation and first OSS orders for unit and transfer date.",("obit","ccc","ccc-enrollee","tech")),
    LOUIS:("Louis Oguss",None,OLD,2,"high_confidence","conflicting_sources",
        "Two Army cards repeat the exact nonshared reference and name but disagree on entry date, birth-year field and civilian category. The 1944 Smithsonian union correspondence listing is not a payroll or appointment record and does not resolve the conflict.",
        "Compare both Army images, the signed Box 570 jacket and the union correspondence before assigning either entry, occupation or employer.",("tech","gellert")),
    PATRICK:("Patrick Ohanlon","Lt Col",ARCHIVE,2,"high_confidence",TEMPORAL,
        "The Gazette names Patrick Hudson O’Hanlon as temporary lieutenant-colonel in the Intelligence Corps. Its postwar award notice does not date his appointment or OSS liaison. The 1957 Foreign Office notice is not pre-OSS.",
        "Request dated British commission, Intelligence Corps postings and OSS liaison papers; do not project the Foreign Office title backward.",("gazette","gazette-later")),
    EDWARD:("Edward C Ohara","Pfc",ARCHIVE,5,"high_confidence",TEMPORAL,
        "The exact nonshared Army entry on November 14, 1942 matches Edward C. O’Hara. No verified expansion of occupation code 993 or link to a preceding unit and dated OSS assignment was found.",
        "Check signed service papers and first OSS assignment; leave the civilian code uninterpreted.",("tech",)),
    JAMES:("James F Ohara","Cpl",OLD,2,"high_confidence",TEMPORAL,
        "The exact protected field distinguishes this reserve card from 13 other F-compatible Army records. Code 106 is a broad financial-institution clerical category, not a named bank or firm.",
        "Use signed reserve activation/transfer orders and a civilian application to date the predecessor and learn the employer name.",("tech","code-171")),
    23:("James W Ohara","Capt",OLD,2,"unresolved",IDENTITY,
        "The padded officer field gives no Army hit. Seven W-compatible cards in the literal band and unrelated captain and later service leads do not identify this filing.",
        "Confirm full middle name, branch, commission and earlier assignment using the signed file.",()),
    24:("John H Ohara",None,OLD,2,"ambiguous",IDENTITY,
        "Five H-compatible and six initial-absent Army cards remain unbridged. Variant spellings and exact searches did not establish an earlier job or posting.",
        "Obtain signed name, agency and chronology before assigning a common-name candidate.",()),
    25:("Pauline C Ohara","P-1",OLD,2,"unresolved",ARCHIVE,
        "The P-1 grade and checked O’Hara/O'Hara variants do not identify a previous agency or earlier occupation.",
        "Inspect the signed civilian application, duties and prior work.",()),
    26:("Kurt Ohlson","Pvt",OLD,2,"unresolved",ARCHIVE,
        "No eligible protected Army hit or literal name record. The Swedish contemporary/recollection name leads do not provide an American military or OSS bridge.",
        "Compare signed Kurt/Curt spelling and branch before using a same-name job.",()),
    27:("Francis Ohshita",None,OLD,2,"unresolved",ARCHIVE,
        "The index spelling is Ohshita. Oshita/Ohshita searches found other named service and camp records without an exact wartime bridge; a similar surname supplies no identity.",
        "Compare signed forenames, surname spelling, and prior work without assigning an Oshita namesake.",()),
    OLE:("Ole P Oines","T-4",OLD,2,"high_confidence",TEMPORAL,
        "The exact protected field and name agree with a July 9, 1942 Army reserve record. The civilian code is automobile manufacturing. Same-name alumni and local records do not identify the workplace or first OSS date.",
        "Find signed activation, first duty and prior employer; do not name a firm from the industry code.",("tech","code-174")),
    OISHI:("Junichiro Oishi",None,OLD,2,"probable",IDENTITY,
        "The rare printed name matches the 1942 Tulare recreation staff list and aligns with Junichiro Alfred Oishi in a 1943 Army screening list at Rivers. The latter records acceptability, not an enlistment; neither supplies an independent link to Box 570.",
        "Verify the added forename, obtain the first OSS appointment, and determine whether the Tulare role was paid, volunteer or another arrangement.",("tulare","rivers")),
    32:("Tor Ojesdal",None,OLD,2,"unresolved",ARCHIVE,
        "A 1965 World Bank file names Tor Ojesdal in United Nations correspondence. Neither that item nor the spelling-variant searches independently identify the wartime filing or establish a pre-OSS press role.",
        "Match the signed filing before looking for dated Norwegian or Allied employment.",("world-bank",)),
    34:("Fred K Okamoto",None,OLD,2,"ambiguous",IDENTITY,
        "A 1943 newsletter names Fred Okamoto as an executive aide in the relocation project's Employment Division but does not independently link him to the printed K or the short ASN note.",
        "Resolve the signed full name and ASN notation; do not treat the WRA namesake's work as this person's job without a bridge.",("wra-newsletter",)),
    35:("Mary N Okamoto",None,OLD,2,"unresolved",ARCHIVE,
        "The short ASN note is not an eligible service field. Wartime records under other initials or with no initial do not identify this filing as a worker, detainee or military member.",
        "Find the signed name, role and meaning of the note; compare earlier work only after the identity is resolved.",()),
    TITO:("Tito U Okamoto","Pvt",OLD,2,"high_confidence",TEMPORAL,
        "An exact Army match records April 9, 1941, before COI and OSS. The matching rare name and WWII rank appear in the contemporary press. A language-school registry lists Uyeoka Tito Okamoto in the December 1942 Savage class but does not date the OSS accession.",
        "Obtain dated soldier's assignments and first OSS orders to distinguish the Army entry, later training, unit service and prior named employer.",("tech","code-171","timeline","mis","pacific")),
    37:("Yone Okamura",None,OLD,2,"unresolved",ARCHIVE,
        "Repository place and name searches do not corroborate a signed Box 570 identity. Other persons named Okamura or Yone are not evidence of an occupation.",
        "Check signed forename and accession before matching a Japanese-American archival candidate.",()),
    38:("George J Okeefe","CPC",OLD,2,"ambiguous",IDENTITY,
        "Keep CPC unexpanded. Three J-compatible Army cards and several mismatches do not link the grade to a branch or earlier job.",
        "Verify CPC's meaning and full name in the personnel paperwork; then disambiguate by assignment.",()),
    39:("John H Okeefe","Lt",OLD,2,"ambiguous",IDENTITY,
        "No padded Army match, five H-compatible literal records, and no signed wartime link among O'Keefe variants. A rank alone does not identify a branch or duty.",
        "Obtain the signed branch, lieutenant's orders and preceding assignment.",()),
    40:("Daniel G Okeeffe","Capt",IDENTITY,5,"unresolved",IDENTITY,
        "The index has two f's and a final e. No padded match; an exact-name Army candidate has no corroborating reference. The HQ catalog lead is a finding aid, not the officer's actual card.",
        "Compare signed surname, commission and transfer before publishing any earlier unit.",()),
    41:("John P Okeeffee","Caf-14",OLD,2,"unresolved",ARCHIVE,
        "The original spelling has two final e's. O'Keeffe/O'Keefe searches do not identify the CAF-14 filing's earlier agency or profession.",
        "Obtain the civilian application and confirm original spelling, grade and predecessor.",()),
}

BANDS = {18:(1,0,0),19:(2,0,0),20:(2,0,0),21:(3,1,26),22:(14,3,65),23:(7,3,72),24:(5,6,135),
         29:(1,0,0),36:(1,0,0),38:(3,0,5),39:(5,4,99),40:(1,0,3)}
MATCHES = {
    18:[("041142","993","enlisted_reserve_corps")],
    19:[("041040","175","enlistment"),("231042","718","enlistment")],
    21:[("141142","993","enlistment")],
    22:[("231142","106","enlisted_reserve_corps")],
    29:[("090742","902","enlisted_reserve_corps")],
    36:[("090441","056","enlistment")],
}
EXACT = set(MATCHES) | {26}
PADDED = {23,39,40}
SOURCES = (
    ("obit",OBIT,"Warren Alfred Ogren obituary",None,"Dignity Memorial","2011",
     "Biography; school and university attendance, CCC work before Army in 1942, joined OSS while in the Army",C),
    ("ccc",CCC,"Records of the Civilian Conservation Corps, Record Group 35",None,"National Archives",None,
     "Functions and administrative history of the civilian work program",A),
    ("ccc-enrollee","https://www.archives.gov/st-louis/archival-programs/civilian-personnel-archival/ccc-finding-aid",
     "Civilian Conservation Corps (CCC), Enrollee Records",None,"National Archives",None,
     "Finding aid for possible nonmedical enrollee papers; not an individual review",A),
    ("gazette",GAZETTE,"Supplement to The London Gazette, issue 37909",None,"The London Gazette","1947-03-20",
     "Page 1313, Medal of Freedom with Bronze Palm, temporary lieutenant-colonel, Intelligence Corps",A),
    ("gazette-later","https://www.thegazette.co.uk/London/issue/41089/supplement/3378/data.pdf",
     "Supplement to The London Gazette, 1957 Birthday Honours",None,"The London Gazette","1957",
     "Foreign Office post reported for full name; postwar evidence only",A),
    ("gellert","https://sirismm.si.edu/EADpdfs/AAA.gellhugo.pdf#page=12","Hugo Gellert papers: Series 2, Correspondence",
     None,"Smithsonian Archives of American Art",None,"Series 2, 1944 National Maritime Union correspondence lists Oguss; letters not inspected",B),
    ("ogrean-directory","https://library.sfgenealogy.org/directory/san-francisco-county-directory/1969/1969_2165.pdf",
     "Polk's San Francisco directory, 1969",None,"SFgenealogy directory library","1969","Name lead only; postwar",C),
    ("canby","https://www.canbyoregon.gov/sites/default/files/fileattachments/cemetery/page/4871/cemweb-august2025.pdf#page=107",
     "Canby cemetery index",None,"City of Canby","2025","PDF image 107, Shirley H. Ogren; different initial",A),
    ("tulare",TULARE,"Tulare News, final issue","Tulare Assembly Center","Densho Digital Repository","1942-08-19",
     "Object ddr-densho-197-31, image 16; Recreation Department, Boys Playground leaders",C),
    ("rivers",RIVERS,"Men at Rivers, Arizona acceptable for military service","U.S. Army","National Archives facsimile (The 442nd)",
     "1943-04-12","Record Group 389, box 1740, folder 1, image 22; Junichiro Alfred Oishi under acceptable",A),
    ("world-bank","https://thedocs.worldbank.org/en/doc/301811635851705561-0560011965/original/WorldBankGroupArchivesFolder30422353.pdf#page=101",
     "Public Relations — United Nations Department of Public Information",None,"World Bank Group Archives","1965",
     "Image 101, exact-name correspondence context, postwar",A),
    ("wra-newsletter","https://digicoll.lib.berkeley.edu/record/173652/files/cubanc_35_1_00259682ta.pdf#page=11",
     "Colorado River War Relocation Project Employment Division newsletter","War Relocation Authority","The Bancroft Library, UC Berkeley",
     "1943-08-14","Image 11, Fred Okamoto without K; candidate only",A),
    ("mis",MIS,"Military Intelligence Service Language School Registry, 1941–1946",
     None,"Japanese American Veterans Association",None,"Images 1 and 112; class-code legend and Uyeoka Tito Okamoto, December 1942 Savage class",B),
    ("pacific",PACIFIC,"Pacific Citizen, March 31, 1945",None,"Pacific Citizen","1945-03-31",
     "Page 2; Pfc. Tito U. Okamoto; contemporaneous name and service evidence, no OSS accession",C),
)


def validate_baseline(db, archive):
    q=audit_dispositions(db,limit=500,single_attempt=True)["people"]
    if {r["source_row_number"] for r in q if r["box_number"]==BOX} != {r for r,v in CASES.items() if v[2]==OLD}:
        raise ValueError("Recheck the original Box 570 one-log cohort.")
    rows=list(db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,rank_raw,
           archive_location,notes_raw FROM source_records WHERE source_page=? AND box_number=?""",(PAGE,BOX)))
    if {r[0] for r in rows}!=set(range(16,42)) or len(rows)!=26:
        raise ValueError("Recheck full Box 570 membership.")
    selected=[r for r in rows if r[0] in CASES]
    for r,_,_,_,rank,loc,notes in selected:
        if (rank,loc)!=(CASES[r][1],LOCATION) or bool(notes)!=(r in {34,35}):
            raise ValueError(f"Recheck printed fields for row {r}.")
        if notes and not (notes.startswith("ASN ") and len(notes)==7 and notes[-3:].isdigit()):
            raise ValueError(f"Recheck short note for row {r}.")
    found={r["row"]:r for r in compare(db,archive,PAGE,PAGE,True,True)["rows"] if r["row"] in CASES}
    if set(found)!=EXACT | PADDED:
        raise ValueError("Recheck eligible protected fields.")
    for r,v in found.items():
        basis="seven_digit_zero_padded_lead" if r in PADDED else "exact_eight_digit"
        records=sorted((m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"]) for m in v["matches"])
        if v["shared_identifier"] or v["comparison_basis"]!=basis or any(m["name_alignment"]!="name_agrees" for m in v["matches"]) or records!=MATCHES.get(r,[]):
            raise ValueError(f"Recheck protected matches at row {r}.")
    conflict=found[LOUIS]["matches"]
    if len({m["private_card_context"]["birth_year_code"] for m in conflict})!=2:
        raise ValueError("Recheck conflicting Army birth-year fields.")
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as f:
        bands,n,digest=count_candidate_prefixes([r[:4] for r in selected],f)
    if (n,digest)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or bands.keys()!=CASES.keys():
        raise ValueError("Recheck complete literal name pass.")
    for r,v in bands.items():
        if (v["middle_agrees"]+v["middle_not_required"],v["middle_absent"],v["middle_differs"])!=BANDS.get(r,(0,0,0)):
            raise ValueError(f"Recheck literal name counts at row {r}.")


def findings(row):
    if row==WARREN:
        return [
            result("ccc-org","Civilian Conservation Corps","Civilian Conservation Corps work (camp unknown)","employment","high",C,
                   "Before joining the U.S. Army in 1942, exact dates unknown","documented_prewar",
                   "Warren Alfred Ogren's obituary documents work in the Civilian Conservation Corps before he entered the Army in 1942.",
                   "A named civilian work program before Army service, not necessarily his final civilian role. No camp, precise work dates, duties or civil-service appointment are established.",
                   ("obit",),("army","ccc"),field="named"),
            result("army-org","U.S. Army","Army service before joining OSS (unit unknown)","military_assignment","high",C,
                   "Army reserve entry dated November 4, 1942; activation and transfer dates unknown","explicit_immediate",
                   "His obituary says he joined OSS while in the Army. A matching Army record documents reserve entry in 1942.",
                   "Army affiliation at OSS accession is explicitly reported; reserve date is not an active-duty date or the transfer date, and the specific preceding unit is not named.",
                   ("obit","army"),("tech",),immediate=True),
            result("wisconsin","University of Wisconsin","Student (campus and dates unverified)","student","medium",C,
                   "Two years reported; dates not stated","temporal_relation_uncertain",
                   "The obituary says Ogren attended the University of Wisconsin for two years.",
                   "No enrollment dates, campus, degree, or contemporaneous work for the university are established.",
                   ("obit",)),
        ]
    if row==PATRICK:
        return [result("brit-intel","Intelligence Corps","Temporary lieutenant-colonel","military_assignment","medium",A,
                       "Corps and rank reported in March 1947 award notice; wartime posting dates unknown","temporal_relation_uncertain",
                       "The 1947 Gazette names Patrick Hudson O’Hanlon as a temporary lieutenant-colonel of the Intelligence Corps in its U.S. award list.",
                       "This records the branch and rank but not when he entered it, a civilian employer, or whether the corps immediately preceded an OSS assignment.",
                       ("gazette",),("index",))]
    if row==OISHI:
        return [result("tulare-rec","Recreation Department","Boys’ playground recreation leader (capacity unverified)","unknown","medium",C,
                       "Named in August 1942 publication; duration unknown","temporal_relation_uncertain",
                       "The Tulare News lists Junichiro Oishi among the boys’ playground recreation leaders in August 1942.",
                       "Confinement at Tulare is not employment. The staff listing does not establish wages, volunteer status, date of accession, or chronological relationship to the OSS filing.",
                       ("tulare",),("rivers",),location=("Tulare","California","United States"))]
    if row not in {EDWARD,JAMES,OLE,TITO}:
        return []
    day,code,layout=MATCHES[row][0]
    day=historical_entry_date(day)
    before=row==TITO
    reserve=layout=="enlisted_reserve_corps"
    org="Enlisted Reserve Corps" if reserve else "U.S. Army"
    basis="documented_prewar" if before else "temporal_relation_uncertain"
    roles=[result("army-org",org,"Reserve entry; activation unverified" if reserve else "Army entry; unit unknown","military_assignment",
                  "high" if before else "medium",A,f"Entry recorded {day}",basis,
                  f"A matching Army record shows {org} entry on {day}.",
                  "The entry does not date the first OSS assignment or establish the immediate preceding unit.",
                  ("army",),("tech","timeline","pacific") if before else ("tech",),start=day)]
    if row!=EDWARD:
        label,im={JAMES:("Financial-institution clerks, not elsewhere classified",171),
                  OLE:("Occupations in automobile manufacturing",174),TITO:("Photographers",171)}[row]
        roles.append(result(None,None,label+" (Army civilian category)","unknown","medium",A,
                            f"Category recorded on {day}; work dates unknown",basis,
                            f"The matched Army card identifies civilian category {code}, {label.lower()}.",
                            "The code does not name a workplace, define precise duties, or establish a final civilian employer.",
                            ("army",f"code-{im}"),("tech",)))
    if row==TITO:
        roles.append(result("mis-org","Military Intelligence Service Language School","Listed in December 1942 Camp Savage class","military_assignment","medium",B,
                            "Class month per roster code; completion and OSS dates unknown","temporal_relation_uncertain",
                            "The language-school registry lists Uyeoka Tito Okamoto in the December 1942 Savage class.",
                            "The roster's name form and wartime press attribution align with the matched card. Listing is not proof of graduation, a job for the school or the immediately prior OSS posting.",
                            ("mis",),("army","pacific"),start="1942-12"))
    return roles


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate_baseline(db,archive)
    idx,army,tech,codes=official()
    docs=[dict(index_doc(idx,P,PAGE,16,BOX),locator=f"Printed p. {PAGE}, Box {BOX}, rows 16–41, {LOCATION}"),
          dict(army,key=P+"army",locator="Pinned extract; literal name band, exact and padded comparisons, and retained conflicting card fields"),
          dict(tech,key=P+"tech",locator="Codebook documentation; enlistment and reserve card fields"),
          source(P+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services","National Archives",None,
                 "Collection locator only; no individual jacket consulted",A),
          source(P+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
                 "COI and OSS creation dates",A)]
    docs.extend(dict(codes,key=P+f"code-{i}",stable_url=codes["stable_url"]+f"#page={i}",locator=f"Image {i}; visually checked civilian categories") for i in (171,174))
    docs.extend(source(P+k,url,title,creator,repo,date,loc,quality) for k,url,title,creator,repo,date,loc,quality in SOURCES)
    orgs=[existing_org(db,P+k,oid) for k,oid in (
        ("army-org",ARMY_ID),("ccc-org","1ff0bd9b-094a-5700-abfc-ee495e8a8fd2"),
        ("wisconsin","887835f0-4cc0-571a-80db-c01301e96130"),
        ("brit-intel","470644fd-e3dc-5a3c-b930-314c43f92b42"),
        ("mis-org","505260bf-425e-56b6-add8-af85df816a81"))]
    orgs.append(dict(key=P+"tulare-rec",canonical_name="Tulare Assembly Center Recreation Department",
                     historical_name="Recreation Department",organization_type="recreation program at wartime incarceration site",
                     sector="federal_government",city="Tulare",state_or_region="California",country="United States",
                     normalization_notes="The program named in the Tulare News. This is an organizational role, not an inference of employment from incarceration."))
    variants={WARREN:["Warren A. Ogren","Warren Alfred Ogren"],PATRICK:["Patrick Hudson O’Hanlon","Patrick Hudson Ohanlon"],
              OISHI:["Junichiro Oishi"],TITO:["Tito U. Okamoto","Uyeoka Tito Okamoto"]}
    cases={r:(v[0],BOX,v[2],v[3],v[4],v[5],variants.get(r),v[6],f"Box {BOX}: {v[7]}",
              ("army","hq",*v[-1]),findings(r)) for r,v in CASES.items()}
    out=assemble(db,started,completed,docs,orgs,cases,page=PAGE,prefix=P,reviewer="Before OSS: Box 570 documentary review")
    out["bundle_version"]="b1306-box570-v1"
    for d in out["sources"]:
        d["access_date"]=DATE
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        good,missing,wrong=BANDS.get(r,(0,0,0))
        a.update(query_text=f"{CASES[r][0]}: original index, printed name variants, OSS and earlier work, eligible Army comparison and documentary leads.",
                 query_variant_type="box570_documentary_recheck",rejection_reasons=CASES[r][6],
                 research_notes=f"Literal Army name band: {good} compatible or initial not required, {missing} missing initial, {wrong} differing initial. Records, not people.")
        if r==LOUIS:
            a["sources_reviewed"]+=1
            out["claims"].append(dict(key=P+"oguss-card-conflict",person_id=a["person_id"],claim_type="other_pre_oss_affiliation",
                claim_text="Conflicting Army entry records: October 4, 1940 and October 23, 1942.",
                evidence_paraphrase="The same protected reference and name appear on two cards with incompatible entry dates, civilian occupation codes and birth-year fields.",
                identity_match_assessment=CASES[r][6],temporal_assessment="Neither card can yet anchor the pre-OSS sequence or a named civilian employer.",
                source_quality=A,claim_confidence="conflicting",publication_status="conflicting",
                match_notes="Both cards retained; the 1944 correspondence is not confirmation of a union job.",
                sources=[dict(source_key=P+"army"),dict(source_key=P+"tech",support_type="context_only")]))
    for u in out["person_updates"]:
        prior,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"]=prior if prior in {"high","critical"} else "high"
    return out


if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--database",type=Path,required=True)
    a.add_argument("--army-zip",type=Path,required=True)
    a.add_argument("--started",required=True)
    a.add_argument("--completed",required=True)
    args=a.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
