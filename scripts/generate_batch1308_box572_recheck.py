"""Replay the Box 572 documentary review on the Batch 1307 checkpoint."""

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
OUT = ROOT / f"research/evidence-box572-recheck_batch-1308_{DATE}.json"
BOX, LOC, PAGES = 572, "230/86/37/07", (349,350)
CONFLICT = "conflicting_sources"
VICTOR, RICHARD, ERLING, IVER, JOHN, RODNEY, CURTIS = 34926,34928,34936,34939,34940,34945,35001
BOLLAND = "https://www.casematepublishers.com/9781636241227/among-the-firsts-lieutenant-colonel-gerhard-l-bollands-unconventional-war/"
IVER_SNL = "https://snl.no/Iver_Olsen"
IVER_GPO = "https://www.govinfo.gov/content/pkg/GOVPUB-GP3-db3579669f4f12bd82f095c7e81bb602/pdf/GOVPUB-GP3-db3579669f4f12bd82f095c7e81bb602.pdf#page=23"
IVER_DIARY = "https://fraser.stlouisfed.org/archival-collection/diaries-henry-morgenthau-jr-6880/volume-716-635300/content/fulltext/morgenthau-diaries-1003"
IVER_ACT = "https://www.govinfo.gov/content/pkg/PLAW-112publ148/pdf/PLAW-112publ148.pdf#page=2"

# Used with review evidence below; no protected numbers are emitted here.
# Indexed name/rank, previous queue state, revised identity/queue state, basis,
# precise archival next action, and evidence context keys.
CASES = {
    34924:("Maida O Oliver","Caf-4",OLD,"unresolved",ARCHIVE,
           "A 1950 Maida Oliver discovery lead lacks the indexed O, is postwar, and does not identify the wartime CAF-4 filing or an employer.",
           "Verify signed full name, duty, and prior employment.",()),
    34925:("Richard H Oliver","Lt Col",ARCHIVE,"ambiguous",IDENTITY,
           "Seven H-compatible Army records and three missing-initial records are not an independent match to the short officer reference. Exact and branch variants did not resolve the individual.",
           "Retrieve the signed commission, full middle name and dated prior assignment.",()),
    VICTOR:("Victor M Oliveria","T/Sgt",OLD,"high_confidence",ARCHIVE,
           "The exact match supports the printed Oliveria identity, but the located Army entry is November 16, 1945, after OSS closed. It cannot be used to date any job or earlier Army posting.",
           "Use the original wartime jacket and earlier orders; keep Oliveria unless signed evidence supports a variant.",("tech","timeline")),
    34927:("Jean M Olivier",None,OLD,"unresolved",ARCHIVE,
           "No literal Army hit. Olivier and Oliver variants do not link the wartime file to a particular Jean or to a named affiliation.",
           "Check signed forenames, spelling, nationality if documented, and earlier work.",()),
    RICHARD:("Richard P Ollenburg","T-3",OLD,"high_confidence",TEMPORAL,
           "The exact matching card records January 24, 1942 Army entry, before OSS. Its civilian code means accountants and auditors. A 1970s Nebraska teaching directory cannot be projected back to 1942.",
           "Obtain the last dated Army posting and the organization behind the civilian category.",("tech","code-170","timeline","ollenburg")),
    34929:("Bernadine V Ollinger",None,OLD,"unresolved",ARCHIVE,
           "The Iowa birth index has a Bernadine Berna Ollinger, which does not establish V or a wartime appointment. The literal Army band is empty.",
           "Use the signed wartime papers to test the name and earlier job; do not take a near-name vital record as employment evidence.",("ollinger",)),
    34930:("Clarence W Olmstead","P-5",OLD,"unresolved",ARCHIVE,
           "The indexed Olmstead spelling and P-5 are retained. Army records with missing or different initials do not establish the civilian affiliation or its chronology.",
           "Confirm W, the grade context and prior agency or employer.",()),
    34931:("John M Olmstead","Maj",ARCHIVE,"unresolved",ARCHIVE,
           "The short officer field is outside the eligible enlisted comparison. No literal Army row reports M; period Olmstead and Olmsted results do not link a named earlier duty.",
           "Check commission, branch and signed chronology before assigning another officer's career.",()),
    34932:("Martha K Olmstead","Caf-2",OLD,"unresolved",ARCHIVE,
           "There is no literal Army bridge. Earlier Martha Olmstead records without K and later matching name leads supply no corroborated wartime employment.",
           "Obtain signed name, opening appointment and previous work.",()),
    34934:("Benjamin C Olsen","Caf-9",OLD,"unresolved",ARCHIVE,
           "No C-compatible card in the literal Army band; variants and namesakes do not identify this CAF-9 filing or a preceding agency.",
           "Check full signed name, grade and named prior employer.",()),
    34935:("Erik J Olsen",None,OLD,"unresolved",ARCHIVE,
           "Erik/Erick and Olsen/Olson searches do not support a unique earlier affiliation. There is no literal Army candidate.",
           "Verify signed spelling, role, nationality if documented, and accession.",()),
    ERLING:("Erling M Olsen","S/Sgt",OLD,"confirmed",TEMPORAL,
           "The December 4, 1942 Army entry and Bolland's selected Norwegian group roster agree on the nonshared protected reference and name. The roster lists Erling Olsen as a corporal at selection; the index's staff-sergeant grade is not backdated.",
           "Confirm dated orders from the 99th Infantry Battalion and first OSS assignment, and verify the actual workplace behind the civilian code.",("bolland","tech","code-174")),
    34937:("Franklin H Olsen",None,OLD,"unresolved",ARCHIVE,
           "No eligible military reference or literal Army entry. Contemporary and name-variant searches do not establish a unique wartime job.",
           "Obtain the full signed identity, opening OSS assignment and civilian job history.",()),
    34938:("Harvey W Olsen","Sgt",ARCHIVE,"unresolved",ARCHIVE,
           "No match after testing the short value as a padded lead. The literal Army records differ in initial. Neither technique establishes the branch, possible missing digit or prior unit.",
           "Compare signed Army or branch record, not an expanded service number guessed from the printed field.",()),
    IVER:("Iver C Olsen",None,OLD,"high_confidence","documented_prewar_employer_found",
         "The exact initialized name, the Norwegian reference biography and Treasury records, and the independently documented OSS role in Sweden distinguish Iver C. Olsen from the Navy namesake. Evidence documents Commerce bureau work in 1929 and Treasury Foreign Funds Control before OSS; the Stockholm and refugee-board roles do not supply an earlier predecessor.",
         "Locate the U.S. civil-service and OSS appointment papers, confirm early Commerce tenure, and establish the exact relation of Treasury duty to the October 1943 accession reported in scholarship.",("iver-snl","iver-catalog","iver-diary","iver-law","iver-study","navy-namesake")),
    JOHN:("John E Olsen","Pvt",CONFLICT,"ambiguous",CONFLICT,
         "The protected reference is shared with John E Olson (Box 573, printed p. 350 row 9). The matched Army card has the Olsen spelling, but the shared field and a common name do not prove duplicate identity or authorize moving its civilian category.",
         "Compare both signed jackets, current Box 572 and Box 573; use neither spelling or role as an automatic correction.",("tech","olson-index")),
    34941:("Lynn T Olsen","Caf-7",OLD,"unresolved",ARCHIVE,
           "The one literal Army record differs in initial. Earlier employer and wartime searches do not establish the CAF-7 filing's identity.",
           "Verify full signed name and original civilian appointment.",()),
    34942:("Matthias C Olsen","Lt",ARCHIVE,"unresolved",ARCHIVE,
           "A literal C-compatible enlisted name cannot identify the short officer reference. Matthias/Mathias and Olsen/Olson variants do not confirm the branch or an earlier posting.",
           "Match signed officer papers and first dated OSS posting.",()),
    34943:("Olaf Olsen",None,ARCHIVE,"ambiguous",IDENTITY,
           "Seventeen literal Army cards match the two uninitialized names. Name or Norwegian origin alone cannot identify the period, role or employer of this individual.",
           "Obtain signed middle name or protected reference and earliest duty before using earlier work records.",()),
    34944:("Oliver A Olsen",None,OLD,"ambiguous",IDENTITY,
           "An A-compatible Army card and a differing-initial record remain unbridged to this ungraded filing. The Olson spelling is a search variant, not a correction.",
           "Obtain full signed name, date and earlier appointment.",()),
    RODNEY:("Rodney E Olsen","S/Sgt",OLD,"high_confidence",TEMPORAL,
           "The exact nonshared card records Army reserve entry on October 21, 1942. Its code means radio and phonograph manufacturing, a broad category, not a maker or workshop. Later veteran namesakes do not date this accession.",
           "Find activation and transfer dates and the employer behind the manufacturing category.",("tech","code-174")),
    CURTIS:("Curtis Olson","T-4",OLD,"confirmed",TEMPORAL,
            "An exact protected match distinguishes the October 5, 1940 Army card from seven other literal Curtis Olson cards. The same nonshared reference and name appear on Bolland's OSS selection roster. The 1940 card records the broad general-farm-hands category.",
            "Obtain the individual 99th Infantry Battalion and OSS orders, then identify the farm and earlier work dates without assuming farm ownership.",("bolland","tech","code-172","timeline")),
    35002:("Donald E Olson",None,ARCHIVE,"ambiguous",IDENTITY,
           "Nine E-compatible Army records and four missing-initial cases do not identify the printed Olson filing. Donald Olmstead and later servicemen are not a basis for merger.",
           "Check signed middle name and prior agency or wartime assignment.",()),
    35003:("Ernest Olson","Pvt",OLD,"ambiguous",IDENTITY,
           "The exact printed field returns no Army hit. The 37 literal cards lack an independently corroborated OSS bridge for this private.",
           "Check the service reference and exact signed name against dated unit papers.",()),
    35004:("Evald B Olson","Lt",ARCHIVE,"unresolved",ARCHIVE,
           "No B-compatible literal Army card. The short officer field is outside the enlisted comparison; Ewald spelling references do not date a commission or earlier service.",
           "Verify Evald and the printed rank from the signed file and identify the branch before searching a unit roster.",()),
    35005:("Greta G Olson","Caf-5",ARCHIVE,"unresolved",ARCHIVE,
           "The original gives Greta G and CAF-5. No literal Army entry or independently linked wartime civilian job emerged from Greta, Gretta or Olsen searches.",
           "Check full signed name, grade and first posting and previous employer.",()),
    35006:("Harlan R Olson","Capt",ARCHIVE,"unresolved",ARCHIVE,
           "The short officer reference is outside the enlisted comparison. Five literal Army names differ in initial, including no R-compatible card; no candidate supplies the needed commission or date.",
           "Request signed commission, branch and preceding assignment, and retain Olson and R.",()),
}

MATCHES={
    VICTOR:("name_agrees","161145","124","enlistment"),
    RICHARD:("name_agrees","240142","001","enlistment"),
    ERLING:("name_agrees","041242","733","enlistment"),
    JOHN:("name_agrees","030543","789","enlisted_reserve_corps"),
    RODNEY:("name_agrees","211042","698","enlisted_reserve_corps"),
    CURTIS:("name_agrees","051040","316","enlistment"),
}
PADDED={34938}
EXACT=set(MATCHES)|{35003}
BANDS={34925:(7,3,45),VICTOR:(1,0,0),RICHARD:(1,0,0),34930:(0,1,1),34931:(0,1,8),34934:(0,1,3),
       ERLING:(1,1,4),34938:(0,0,5),IVER:(0,0,3),JOHN:(6,7,73),34941:(0,0,1),34942:(1,0,0),
       34943:(17,0,0),34944:(1,0,1),RODNEY:(1,0,2),CURTIS:(8,0,0),35002:(9,4,104),35003:(37,0,0),
       35004:(0,0,3),35006:(0,0,5)}

SOURCES = (
    ("bolland",BOLLAND,"Among the Firsts: Lieutenant Colonel Gerhard L. Bolland's Unconventional War","Matthew T. Bolland",
     "Casemate Publishers","2022","ISBN 9781636241227, printed pp. 104–107; Camp Hale recruitment narrative and roster; privately checked matching fields",C),
    ("ollenburg","https://govdocs.nebraska.gov/epubs/E2200/D001-197273.pdf#page=63","75th Nebraska Educational Directory",
     "Nebraska Department of Education","Nebraska Library Commission","1972–1973","Catalogued faculty name; postwar only",A),
    ("ollinger","https://history.iowa.gov/sites/default/files/vital-records/history-research-collections-vitalrecords-birthcertificateindex-johnsoncounty.pdf#page=132",
     "Johnson County birth certificate index, 1909–June 1921",None,"State Historical Society of Iowa",None,
     "Image 132, alternate middle-name candidate only; neither appointment nor employment",A),
    ("iver-snl",IVER_SNL,"Iver Olsen","Tore Pryser","Store norske leksikon",None,
     "Personal and wartime chronology: civil service from 1929, Treasury Foreign Funds Control from 1940, later Stockholm posting and OSS role",B),
    ("iver-catalog",IVER_GPO,"Monthly Catalogue, United States Public Documents, October 1929",
     "U.S. Government Printing Office","GovInfo","1929-10","Image 23, Finance and Investment Division, Trade Information Bulletin 659, exact credited compiler",A),
    ("iver-diary",IVER_DIARY,"Diaries of Henry Morgenthau, Jr., Volume 716, Part 2",None,
     "Franklin D. Roosevelt Presidential Library (FRASER)","1944","War Refugee Board staffing memorandum, Sweden subsection; Treasury representative named before proposed board designation",A),
    ("iver-law",IVER_ACT,"Public Law 112-148: Raoul Wallenberg Centennial Celebration Act","United States Congress",
     "GovInfo","2012-07-26","Section 2, congressional finding 9; identifies Iver Olsen's OSS service, not its start date",A),
    ("iver-study","https://www.raoul-wallenberg.eu/wp-content/uploads/2010/02/2001Sw_russ_asp.pdf#page=37",
     "Swedish Aspects of the Raoul Wallenberg Case (abridged report)","Susanne Berger","Raoul Wallenberg research archive","2001",
     "Image 37; reports October 1943 OSS accession and January 1944 memorandum; the original appointment was not inspected",C),
    ("navy-namesake","https://archive.dartmouthalumnimagazine.com/article/1943/10/1/1940","Class of 1940 notes, October 1943",None,
     "Dartmouth Alumni Magazine","1943-10","Same-name Navy member in the Pacific; not used for the Treasury career",C),
    ("olson-index","https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=350",
     "OSS Personnel Files from Excel",None,"National Archives and Records Administration","2010-12-23",
     "Printed p. 350, row 9, Box 573; John E Olson; protected reference matches another spelling",A),
)


def validate_baseline(db,archive):
    q=audit_dispositions(db,limit=500,single_attempt=True)["people"]
    if {r["source_page"]*100+r["source_row_number"] for r in q if r["box_number"]==BOX}!={k for k,v in CASES.items() if v[2]==OLD}:
        raise ValueError("Recheck the Box 572 single-log cohort.")
    rows=list(db.execute("""SELECT source_page*100+source_row_number,last_name,first_name,middle_name_or_initial,
           rank_raw,archive_location,notes_raw FROM source_records WHERE box_number=?""",(BOX,)))
    if {r[0] for r in rows}!=set(CASES)|{34946} or len(rows)!=28:
        raise ValueError("Recheck Box 572 membership.")
    selected=[r for r in rows if r[0] in CASES]
    if any((r[4],r[5],r[6] or "")!=(CASES[r[0]][1],LOC,"") for r in selected):
        raise ValueError("Recheck printed rank, archival notes and location.")
    report=compare(db,archive,*PAGES,True,True)["rows"]
    found={r["page"]*100+r["row"]:r for r in report if r["page"]*100+r["row"] in CASES}
    if set(found)!=EXACT|PADDED:
        raise ValueError("Recheck exact and padded cohort.")
    for k,r in found.items():
        basis="seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit"
        matches=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],
                  m["private_card_context"]["layout"]) for m in r["matches"]]
        if r["shared_identifier"]!=(k==JOHN) or r["comparison_basis"]!=basis or matches!=([MATCHES[k]] if k in MATCHES else []):
            raise ValueError(f"Recheck protected match at {k}.")
    crosswalk=db.execute("""SELECT count(DISTINCT serial_number_normalized),count(*) FROM source_records
      WHERE (source_page=349 AND source_row_number=40 AND box_number=572) OR
            (source_page=350 AND source_row_number=9 AND box_number=573)""").fetchone()
    if crosswalk!=(1,2):
        raise ValueError("Recheck the two John E records across boxes.")
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as stream:
        bands,n,digest=count_candidate_prefixes([r[:4] for r in selected],stream)
    if (n,digest)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or bands.keys()!=CASES.keys():
        raise ValueError("Recheck Army literal-name survey.")
    for k,v in bands.items():
        if (v["middle_agrees"]+v["middle_not_required"],v["middle_absent"],v["middle_differs"])!=BANDS.get(k,(0,0,0)):
            raise ValueError(f"Recheck Army name counts at {k}.")


def findings(k):
    if k==IVER:
        return [
            result("commerce","Finance and Investment Division, Bureau of Foreign and Domestic Commerce","Trade bulletin compiler",
                   "government_assignment","high",A,"Publication dated October 1929; appointment dates unknown","documented_prewar",
                   "The federal publications catalogue credits Iver C. Olsen with compiling Trade Information Bulletin 659 for the Finance and Investment Division in 1929.",
                   "The work for the bureau is documented, but the publication credit alone does not establish the terms, length or exact title of a paid appointment.",
                   ("iver-catalog",),("iver-snl","iver-law"),start="1929"),
            result("treasury","Foreign Funds Control, U.S. Treasury Department","Foreign Funds Control work","employment","high",B,
                   "From 1940 per biographical source; end and individual posting dates unverified","documented_prewar",
                   "Tore Pryser identifies Olsen's Treasury Foreign Funds Control employment from 1940, before the separately documented OSS service.",
                   "The 1944 diary separately identifies Olsen as Treasury's representative. It is not used to assign the exact end of his earlier duty, an immediate transfer, or an earlier War Refugee Board posting.",
                   ("iver-snl",),("iver-diary","iver-law","iver-study"),start="1940",field="named"),
        ]
    if k not in {RICHARD,ERLING,RODNEY,CURTIS}:
        return []
    _,d,code,layout=MATCHES[k]
    day=historical_entry_date(d)
    before=k in {RICHARD,CURTIS}
    basis="documented_prewar" if before else "temporal_relation_uncertain"
    reserve=layout=="enlisted_reserve_corps"
    branch="Enlisted Reserve Corps" if reserve else "U.S. Army"
    label,im={RICHARD:("Accountants and auditors",170),ERLING:("Asbestos and insulation workers",174),
              RODNEY:("Occupations in manufacture of radios and phonographs",174),CURTIS:("Farm hands, general farms",172)}[k]
    roles=[
        result("army-org",branch,"Reserve entry, activation unverified" if reserve else "Army entry, unit not established",
               "military_assignment","high" if before else "medium",A,f"Dated entry, {day}",basis,
               f"The exact matching card records {branch} entry on {day}.",
               "This date is not a unit assignment or the date of the first OSS appointment.",
               ("army",),("tech","timeline") if before else ("tech",),start=day),
        result(None,None,label+" (Army civilian category)","unknown","medium",A,f"Category recorded {day}; work dates unknown",basis,
               f"The matched entry records civilian category {code}: {label.lower()}.",
               "The card names no employer, workplace, precise trade duties or last civilian employment date.",
               ("army",f"code-{im}"),("tech",)),
    ]
    if k in {ERLING,CURTIS}:
        roles.append(result("battalion","99th Infantry Battalion (Separate)","Likely preceding Army battalion","military_assignment","medium",C,
                            "Selection described during Camp Hale period; individual transfer date not established","probable_immediate",
                            "Bolland describes the Army battalion as the source of the selected group and includes this person on the roster under a matching protected reference.",
                            "The roster is an individual identity bridge, not an individual set of posting or transfer orders. The preceding battalion is probable, and service dates are not inferred from the rank in the OSS index.",
                            ("bolland",),("army",),location=("Camp Hale","Colorado","United States"),immediate=True))
    return roles


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate_baseline(db,archive)
    index,army,tech,codes=official()
    out=dict(bundle_version="b1308-box572-v1",reviewer="Before OSS: Box 572 documentary recheck",sources=[],organizations=[],
             affiliations=[],claims=[],person_updates=[],research_attempts=[])
    for page in PAGES:
        p=f"b1308-p{page}-"
        local={k:v for k,v in CASES.items() if k//100==page}
        refs={s for v in local.values() for s in v[-1]}
        docs=[
            dict(index_doc(index,p,page,min(local)%100,BOX),locator=f"Printed p. {page}; reviewed Box {BOX} rows; {LOC}"),
            dict(army,key=p+"army",locator="Pinned Army file; literal bands and protected exact or padded comparisons where eligible"),
            dict(tech,key=p+"tech",locator="Army entry and reserve-field documentation"),
            source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services","National Archives",None,
                   "Finding aid only; no direct personnel jacket consulted",A),
            source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
                   "COI, OSS establishment and disbanding dates",A),
        ]
        for im in (170,172,174):
            if f"code-{im}" in refs:
                docs.append(dict(codes,key=p+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
                                 locator=f"Image {im}; visually checked civilian category"))
        for k,url,title,creator,repo,date,loc,quality in SOURCES:
            if k in refs:
                docs.append(source(p+k,url,title,creator,repo,date,loc,quality))
        orgs=[existing_org(db,p+"army-org",ARMY_ID),
              existing_org(db,p+"battalion","a9ed25cf-8cdc-56e7-a6de-0ab28065fb8c")]
        if page==349:
            orgs.extend([existing_org(db,p+"treasury","d2e4efe8-b2f7-557b-b653-d3f32d265c2c"),
                         dict(key=p+"commerce",canonical_name="Bureau of Foreign and Domestic Commerce",
                              historical_name="Bureau of Foreign and Domestic Commerce",organization_type="federal bureau",
                              sector="federal_government",country="United States",
                              parent_organization_id="2c144ed0-23ad-5a5f-aefe-cb0473b68357",
                              normalization_notes="Historical Commerce bureau; Finance and Investment Division named in the source, not a modern substitute.")])
        cases={k%100:(v[0],BOX,v[2],2,v[3],v[4],["Iver C. Olsen","Iver Olsen"] if k==IVER else None,v[5],
                      f"Box {BOX}, {LOC}: {v[6]}",("army","hq",*v[-1]),findings(k)) for k,v in local.items()}
        part=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer=out["reviewer"])
        for s in part["sources"]:
            s["access_date"]=DATE
        for a in part["research_attempts"]:
            k=page*100+int(a["key"].rsplit("-",1)[-1])
            good,absent,wrong=BANDS.get(k,(0,0,0))
            a.update(query_text=f"{local[k][0]}: original index, eligible Army or protected comparison, exact and variant OSS, employment, and archival searches.",
                     query_variant_type="box572_documentary_recheck",rejection_reasons=local[k][5],
                     research_notes=f"Literal Army survey: {good} compatible or initial not required, {absent} missing initial, {wrong} differing initial. Counts records, not people.")
        for u in part["person_updates"]:
            prior,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if prior in {"high","critical"}:
                u["archival_review_priority"]=prior
        for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
            out[key].extend(part[key])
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
