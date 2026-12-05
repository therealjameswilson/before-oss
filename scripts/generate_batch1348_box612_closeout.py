"""Box 612: compare Army cards and recover the documented Porges transfer."""
from __future__ import annotations

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, IndexedRow, _verified_scan
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX, LOC = "2026-12-05", 612, "230/86/38/06"
PREFIX = "b1348-box612-"
OUT = ROOT / f"research/evidence-box612-closeout_batch-1348_{DATE}.json"
RANGES = ((373,23,46),(374,1,9))
U, H, X, PR, AM = "unresolved","high_confidence","conflicting","probable","ambiguous"
ID, CON, OCC = "needs_identity_review","conflicting_sources","occupation_only_found"
EARLY, UNCERTAIN, IMMEDIATE = "documented_prewar","temporal_relation_uncertain","explicit_immediate"
ENTRY, RESERVE = "enlistment","enlisted_reserve_corps"
ELI, EVA, PORGES = 37337,37338,37402
PORGES_MATCH = ("240941","1941-09-24","002","Actors and actresses",170,ENTRY)
ARMY = {
    37326: ("031042","1942-10-03","992","Students",304,RESERVE),
    37335: ("041241","1941-12-04","999",None,None,ENTRY),
    37339: ("281141","1941-11-28","484","Structural and ornamental metal workers",174,ENTRY),
    37342: ("070942","1942-09-07","736","Chauffeurs and bus, taxi, truck or tractor drivers",174,ENTRY),
    37343: ("080142","1942-01-08","903","Aircraft building occupations, not elsewhere classified",174,ENTRY),
    37345: ("061043","1943-10-06","513","Manufacturing occupations, miscellaneous products",174,ENTRY),
    37401: ("051042","1942-10-05","240","Recreation and amusement attendants, not elsewhere classified",172,ENTRY),
    37404: ("170142","1942-01-17","004","Artists, sculptors and teachers of art",170,ENTRY),
    37408: ("150642","1942-06-15","137","Stenographers and typists",171,ENTRY),
    37409: ("120243","1943-02-12","126","Paymasters, payroll clerks and timekeepers",171,ENTRY),
}
SHORT_NO_HIT = {37324,37328,37334,ELI,37340,PORGES}
EXACT_NO_HIT = {37327,37330}
DISAGREES = {37346}
PROBES = {
    37323: '"Charles A Pooler" "Office of Strategic Services"; "Charles A Pooler" advertising Benton 1938 OR 1941',
    37324: '"Charles E Pooler" "Office of Strategic Services"; "Charles E Pooler" captain Army 1944',
    37325: '"Charles G Poore" OSS wartime',
    37326: '"John Popa" "Office of Strategic Services"; "John Popa" wartime OSS Romanian 1944',
    37327: '"Arthur A Pope" "Office of Strategic Services"',
    37328: '"Charles R Pope" "Office of Strategic Services"',
    37329: '"Clem L Pope" OSS',
    37330: '"Fiore Pope" "Office of Strategic Services"; "Fiore Pope" "Army" 1944 1945',
    37331: '"Gordon A Pope" "Office of Strategic Services"; "Gordon A Pope" 1943 1944 Major Army',
    37332: '"Joseph C Pope" "Office of Strategic Services"',
    37333: '"Leslie R Pope" OSS',
    37334: '"Paul B Pope" "Vis" OSS; "Paul B Pope" U.S. Army 1941 1942 1943 lieutenant',
    37335: '"Homer W Popoff" OSS prewar; "Homer Popoff" 1940 1942 labor California',
    37336: '"Radovan Popovic" "Office of Strategic Services"',
    ELI: '"Eli Popovich" "82nd" 1942 OR 1943 joined; "Eli Popovich" "road brigade"; "Eli Popovich" "Popovich Brothers" OSS',
    EVA: '"Eva M Popovich" OSS occupation; "Eva Popovich" "recruited" OSS "university" Paris',
    37339: '"William B Popovich" "Office of Strategic Services"; "William B Popovich" "Steel" 1940',
    37340: '"William I Popper" OSS Captain',
    37341: '"Valentina C Poppescu" OSS; "Valentina Poppescu" Romanian 1944 1945',
    37342: '"Robert E Poppie" OSS WWII; "Robert Poppie" 1942 1943 Wisconsin',
    37343: '"Edmund S Porada" OSS; "Edmund Porada" "Boeing" OR "aircraft" Connecticut',
    37344: '"Edward S Porada" OSS',
    37345: '"Fred J Poremba" OSS employment; "Fred J Poremba" prewar Milwaukee',
    37346: '"Armando Poretta" OSS',
    37401: '"Menelaos Porfiris" OSS Greek; "Menelaos" "Porfiris" 1940 OR 1942 OR 1944',
    PORGES: '"Karl G Porges" "Office of Strategic Services"; "Karl Porges" "OSS" mountain officer Austria occupation refugee before war memoir; "Karl Porges" actor Chicago 1939 1940 1941 stage theatre',
    37403: '"Inez Port" OSS; "Inez Port" "Washington" 1940 1942 wartime',
    37404: '"Jack Porte" OSS World War; "Jack Porte" artist 1920 1930 1940 painting',
    37405: '"Charles A Porter" OSS Colonel; "Charles Albert Porter" "Office of Strategic Services" army colonel',
    37406: '"Doris S Porter" OSS',
    37407: '"Florence Porter" "Office of Strategic Services" Polish; "Florence Porter" "Polish Army" 1941 OR 1943 OR OSS',
    37408: '"Frank H Porter" "Office of Strategic Services"',
    37409: '"George H Porter" OSS military',
}
CASES = {
    37323: ("Charles A Pooler",U,ARCHIVE,"Broadcast trade notices for Charles Pooler do not bridge the advertising research executive to this indexed A initial and One fold note. The other Charles Pooler filing remains separate.","Read the whole folder and compare a dated signature and application before attaching a trade history.",()),
    37324: ("Charles E Pooler",U,ARCHIVE,"No zero-padded Army comparison hit. The neighboring Charles A entry and same-name trade notices do not identify this captain.","Confirm both full officer field and first assignment in the original jacket.",()),
    37325: ("Charles G Poore",AM,ID,"Combat, period, and cemetery name hits do not establish the G initial and the OSS posting together.","Confirm full name and the appointment before adding any military or civilian role.",()),
    37326: ("John Popa",H,TEMPORAL,"The equivalent Army name and exact protected field document Enlisted Reserve Corps entry and student status; the card does not name a school. The specific CIA lead redirected to a maintenance page.","Verify the original school and reserve activation and earliest OSS reporting date.",("popa-cia",)),
    37327: ("Arthur A Pope",X,CON,"The protected field is shared by differently spelled original index rows and the merged Army comparison has no hit. No biography or merger follows.","Compare original jackets for all linked competing spellings and retain separate rows.",()),
    37328: ("Charles R Pope",U,ARCHIVE,"Zero-padding comparison produces no Army hit; no independent document bridges the indexed captain to a dated earlier role.","Verify rank, branch, and wartime posting from the jacket.",()),
    37329: ("Clem L Pope",U,ARCHIVE,"The forestry publication hit is postwar and does not bridge the listed person. The printed short field is not automatically converted into an Army identifier.","Find original appointment and prior career statement.",()),
    37330: ("Fiore Pope",U,ARCHIVE,"No exact protected-field hit in the Army bulk file. Italian-American wartime background results are not person-specific evidence.","Compare the full signed name with a service record; search Piore or Fiore variants only as leads.",()),
    37331: ("Gordon A Pope",U,ARCHIVE,"The wartime major and fragment Also 032 do not connect either the modern namesake or the general archival topic hits to this file.","Recover the full cross-reference and officer record to find a prior unit.",()),
    37332: ("Joseph C Pope",U,ARCHIVE,"Earlier-job and OSS searches did not establish a documented match to the Extract fr entry. No parent document confirmed.","Request the preceding extract and compare date, signature and unit.",()),
    37333: ("Leslie R Pope",U,ARCHIVE,"Modern exact-name results are not historical evidence. There is no reliable link to this unnumbered wartime index row.","Confirm a fuller name and first recorded duty from the original personnel folder.",()),
    37334: ("Paul B Pope",PR,ID,"The Hoover interview index lists a wartime second lieutenant of the same exact name at Vis. The indexed row has no rank and the short field yielded no Army comparison match, so the roster alone is not a personnel-record bridge.","Read the Hoover entry XXIV and original commission, check the match, then identify earlier work independently.",("hoover-interviews",)),
    37335: ("Homer W Popoff",H,TEMPORAL,"The exact Army card dates entry before OSS existed. Hoover corroborates the uncommon exact name and wartime private grade. The Army code does not establish a civilian trade.","Find his civilian career and first unit; the Algiers roster only describes wartime context.",("hoover-interviews",)),
    37336: ("Radovan Popovic",U,ARCHIVE,"The unnumbered name and Popović/Popovic search context do not establish placement or distinguish unrelated regional namesakes.","Recover identifiers from the original signed filing; compare variant spellings only with corroboration.",()),
    ELI: ("Eli Popovich",H,TEMPORAL,"Hoover and the obituary corroborate the named OSS veteran. The obituary names the 82nd Airborne Division without dating it relative to the reported pre-OSS engineering assignment. A 1975 account describes ironwork as his then-current occupation. The Chicago ensemble has no independent identity bridge.","Locate pre-OSS engineering and training orders, and verify a civilian employer without borrowing the ensemble namesake or later ironwork.",("eli-hoover","eli-obit","eli-esquire","eli-ensemble","eli-cia")),
    EVA: ("Eva M Popovich",H,OCC,"The veterans association's original August 1994 issue explicitly places her in university at recruitment. London secretarial work follows recruitment and does not identify the university or an earlier civilian job.","Retain student status separately; find the admission or university name and a dated application in Box 612.",("eva-bugle",)),
    37339: ("William B Popovich",H,TEMPORAL,"The exact card places Army entry and the structural or ornamental metalworking category before OSS existed. It does not identify a steel company or clarify Also 030.","Find first assignment and a named civilian employer; follow the complete archive cross-reference.",()),
    37340: ("William I Popper",U,ARCHIVE,"Officer comparison has no hit; publisher or scholar namesakes lack a middle initial and service connection.","Confirm his full name and commission before attributing an earlier affiliation.",()),
    37341: ("Valentina C Poppescu",U,ARCHIVE,"Romanian spelling variants yield insufficient corroboration of the C initial or early work. Preserve the printed double p.","Recover the original spelling, context and full name from the personnel jacket.",()),
    37342: ("Robert E Poppie",H,TEMPORAL,"The exact linked Army card gives the September 1942 date and broad transportation group, not a specific employer or vehicle.","Locate first dated OSS duty and the employer, if recorded, on a career statement.",()),
    37343: ("Edmund S Porada",H,TEMPORAL,"The matching Army card dates entry to January 1942 and records the aircraft-building category. It does not name a manufacturer. Edward S Porada lacks a matching field and remains separate.","Confirm the named factory and the original first service posting; compare Edward's file separately.",()),
    37344: ("Edward S Porada",U,ARCHIVE,"The unnumbered Edward row is distinct from Edmund. Spelling resemblance and the same initial are not proof of a duplicate or a shared occupational history.","Compare both jackets and signed identities without a name-only merger.",()),
    37345: ("Fred J Poremba",H,TEMPORAL,"The exact Army card supplies an October 1943 entry and miscellaneous manufacturing category. An honor roll for a different Poremba does not name his firm.","Recover the factory and the dated individual OSS assignment.",()),
    37346: ("Armando Poretta",PR,ID,"The prior probable Poretta/Porretta lead is retained, but the exact Army field produces a substantive name difference and no usable civilian occupational group. An unsourced tree is not an identity bridge.","Check both originals and a second corroborating identifier before using the Army date.",()),
    37401: ("Menelaos N Porfiris",H,TEMPORAL,"The matching Army card gives an October 1942 entry and a broad recreation-attendant group. The same-name later DOT mention does not establish an earlier employer.","Find the named civilian amusement workplace and the first OSS posting.",()),
    PORGES: ("Karl G Porges",H,"completed","The LBG research biography links the matching officer field, grade, and separately verified 1941 enlisted card, and explicitly dates transfer from Company K at Camp Hale to OSS in February 1944. The Denver roster independently confirms the regiment and company.","Request the original transfer order and the Library of Congress memoir to refine exact dates; check 1938–41 Chicago records for civilian work, not the later career.",("porges-bio","porges-freezing","army-data")),
    37403: ("Inez Port",U,ARCHIVE,"The CAF-6 row lacks a corroborated civilian identity. Contemporary search hits do not verify the appointment.","Request the signed grade and prior-work paperwork, then compare the fuller name.",()),
    37404: ("Jack Porte",H,TEMPORAL,"The matched Army card puts January 1942 entry and the combined artists, sculptors and art-teachers classification before OSS existed. It does not identify a particular profession or a workplace.","Find a signed career statement or independently dated credit with a wartime link.",()),
    37405: ("Charles A Porter",U,ARCHIVE,"The printed colonel grade cannot identify any exact-name namesake from an earlier generation. No compatible official field match established.","Compare the commission and dated individual assignments in Box 612.",()),
    37406: ("Doris S Porter",U,ARCHIVE,"The unnumbered CAF-3 entry cannot be linked at present to a compatible same-name historical record.","Recover the signed appointment with full name and employment history.",()),
    37407: ("Florence Porter",U,ARCHIVE,"The literal Polish Ar note and CAF-3 are not proof of Polish Army service or nationality. No independently corroborated person is assigned.","Read the complete note and original paperwork; confirm whether it refers to service, records, or something else.",()),
    37408: ("Frank H Porter",H,TEMPORAL,"The exact card gives June 15, 1942, just after OSS was established, and a stenographers or typists category. Neither source supplies his personal OSS entry date or employer.","Locate the named office and dated transfer; do not label the Army entry immediate or pre-OSS without a personal date.",()),
    37409: ("George H Porter",H,TEMPORAL,"The exact card verifies February 1943 Army entry and the payroll and timekeeping category, not a company. Common-name service hits leave the individual OSS start open.","Find original posting and work information before linking another George Porter document.",()),
}


def check_scope(db, archive):
    keys = [r for p,lo,hi in RANGES for r in range(p*100+lo,p*100+hi+1)]
    actual = db.execute("SELECT source_page*100+source_row_number FROM source_records WHERE box_number=? ORDER BY 1",(BOX,))
    if [x for x, in actual] != keys or set(keys) != set(CASES) or set(CASES) != set(PROBES):
        raise ValueError("Box 612 scope changed.")
    hits = {r["page"]*100+r["row"]:r for r in compare(db,archive,373,374,True,True)["rows"]
            if r["page"]*100+r["row"] in CASES}
    if set(hits) != set(ARMY)|SHORT_NO_HIT|EXACT_NO_HIT|DISAGREES:
        raise ValueError("Box 612 comparison set changed.")
    for key, item in hits.items():
        expected = "seven_digit_zero_padded_lead" if key in SHORT_NO_HIT else "exact_eight_digit"
        if (item["comparison_basis"],item["shared_identifier"]) != (expected,key==37327):
            raise ValueError(f"Changed protected-field comparison basis at {key}.")
        seen = [(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
                for m in item["matches"]]
        if key in ARMY:
            raw,_,code,_,_,layout = ARMY[key]
            if seen != [("name_agrees",raw,code,layout)]:
                raise ValueError(f"Changed Army card at {key}.")
        elif key in DISAGREES:
            if [m[0] for m in seen] != ["name_conflict"]:
                raise ValueError(f"Changed name discrepancy at {key}.")
        elif seen:
            raise ValueError(f"Recheck earlier unmatched filing at {key}.")


def check_porges_enlisted(db, archive, field):
    """Recheck the bridge with a privately supplied field from the LBG study."""
    if not (len(field)==8 and field.isascii() and field.isdigit()):
        raise ValueError("An eight-digit protected field is required.")
    pid,rid,family,given,middle = db.execute("""
        SELECT person_id,source_record_id,last_name,first_name,middle_name_or_initial
        FROM source_records JOIN person_source_links USING(source_record_id)
        WHERE box_number=612 AND source_page=374 AND source_row_number=2
    """).fetchone()
    key=field.encode("ascii")
    matches,*_ = _verified_scan(archive,{key:[IndexedRow(pid,rid,374,2,family,given,middle,key,False)]},ARMY_BULK_SHA256)
    raw,_,code,_,_,layout = PORGES_MATCH
    if [(m.alignment,m.entry_date_code,m.occupation_code,m.card_layout) for m in matches] != [("name_agrees",raw,code,layout)]:
        raise ValueError("The published bridge does not reproduce the reviewed Army card.")


def army_roles(row):
    if row not in ARMY and row!=PORGES:
        return []
    _,day,code,label,img,layout = PORGES_MATCH if row==PORGES else ARMY[row]
    earlier = day < "1942-06-13"
    basis = EARLY if earlier else UNCERTAIN
    reserve = layout==RESERVE
    title = "Enlisted Reserve Corps entry" if reserve else "U.S. Army enlistment"
    note = ("Reserve entry does not establish activation or first posting." if reserve else
            "The card documents Army entry, not the individual transfer or first OSS assignment.")
    extra = ("porges-bio",) if row==PORGES else ()
    roles = [result("army","U.S. Army",title,"military_assignment","high" if earlier else "medium",A,
                    "day",basis,f"The linked Army card records {title} on {day}.",note,
                    ("army-data","tech",*extra),start=day)]
    if label:
        roles.append(result(None,None,label+" (Army civilian category)","student" if code=="992" else "unknown",
                    "medium",A,"unknown",basis,f"The matched Army card records civilian category {code}: {label}.",
                    "The category does not identify a named employer or school, particular duties, or dates of employment.",
                    ("army-data",f"code-{img}"),("tech",*extra)))
    return roles


def roles(row):
    records=army_roles(row)
    if row!=PORGES:
        return records
    for org,as_found,title,when,statement,note,place in (
        ("roberts","Infantry Replacement Training Center at Camp Roberts","Infantry basic trainee",
         "After September 1941 entry, before early 1942 signal training",
         "The LBG biography places Porges at the Infantry Replacement Training Center at Camp Roberts after Army entry.",
         "The sequence is documented; dates of attendance are not supplied.",(None,"California","United States")),
        ("signal-504","Reporting Company B, Reporting Battalion, 504th Signal Aircraft Warning Regiment","Signal trainee",
         "Early 1942","The LBG biography records training at Camp Haan with the regiment's Reporting Company B in early 1942.",
         "The biography gives a period, not the appointment and release dates.",(None,"California","United States")),
        ("signal-654","654th Signal Aircraft Warning Reporting Company, Frontier","Signal trainee",
         "Early 1942","The LBG biography places Porges in the 654th Signal Aircraft Warning Reporting Company during early 1942 signal training.",
         "This is a separate Army unit, not a civilian employer. Exact training dates are not established.",(None,"California","United States")),
        ("signal-school","Signal Corps Officer School at Fort Monmouth","Signal Corps officer student",
         "After early 1942 training and before the November 1943 mountain posting",
         "The LBG biography reports that Porges attended the Signal Corps Officer School at Fort Monmouth.",
         "No exact term or separate completion date is supplied.",(None,"New Jersey","United States")),
    ):
        records.append(result(org,as_found,title,"military_assignment","high",B,when,EARLY,statement,note,("porges-bio",),
                              location=place))
    return records


def upgrade_existing(bundle):
    """Keep the original stable claim and affiliation IDs, replacing stale assessments."""
    def load(name):
        return json.loads((ROOT/"research"/name).read_text(encoding="utf-8"))
    old = load("evidence-page374-porfiris-posey-review_batch-768_2026-10-13.json")
    eva = load("evidence-page373-pooler-poretta-review_batch-767_2026-10-13.json")
    pkey,ekey = PREFIX+"374-",PREFIX+"373-"
    a = next(x for x in old["affiliations"] if x["key"]=="karl-porges-10th-mountain-b768")
    person = next(x for x in bundle["person_updates"] if x["person_id"]==a["person_id"])
    basis = person["identity_evidence"]
    timing = "The research biography explicitly places this unit immediately before the February 1944 OSS transfer. Month precision only; no civilian employment."
    bundle["affiliations"].append(dict(a,organization_key=pkey+"mountain",
        organization_name_as_found="Company K, 85th Mountain Infantry Regiment, Camp Hale",
        role_title="First lieutenant; assistant ski-instruction supervisor",start_date="1943-11",end_date="1944-02",
        date_precision="month; transfer in February 1944",state_or_region="Colorado",immediate_pre_oss=True,
        pre_oss_temporal_basis=IMMEDIATE,identity_confidence=H,claim_confidence="high",publication_status="published",
        research_notes=timing))
    for claim in (x for x in old["claims"] if x["key"] in {"identity-karl-porges-b768","assignment-karl-porges-b768"}):
        is_identity=claim["claim_type"]=="identity"
        statement=("The LBG biography and original index agree on Karl G Porges's name, first-lieutenant grade and protected officer identifier. The Denver roster verifies Company K."
                   if is_identity else "Porges served as first lieutenant in Company K, 85th Mountain Infantry Regiment, at Camp Hale from November 1943 until transfer to the OSS in February 1944.")
        refs=[dict(source_key=pkey+"porges-bio"),dict(source_key=pkey+"porges-freezing")]
        refs += [{k:v for k,v in r.items() if k!="excerpt_override"} for r in claim["sources"]]
        bundle["claims"].append(dict(claim,
            claim_type="identity" if is_identity else "immediate_pre_oss_affiliation",
            claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,identity_match_assessment=basis,
            temporal_assessment=timing,claim_confidence="high",publication_status="published",match_notes=basis,sources=refs))
    bundle["sources"].extend(d for d in old["sources"] if d["key"] in {"nara-index-b768","denver-10th-mountain-b768"})
    eva_keys={"identity-eva-popovich-b767","immediate-eva-popovich-student-b767"}
    for claim in (x for x in eva["claims"] if x["key"] in eva_keys):
        refs=[dict(source_key=ekey+"eva-bugle")]
        refs += [dict(r,support_type="context_only") for r in claim["sources"]]
        bundle["claims"].append(dict(claim,sources=refs,evidence_excerpt=None))
    bundle["affiliations"].append(next(x for x in eva["affiliations"] if x["key"]=="eva-popovich-student-b767"))
    bundle["sources"].extend(d for d in eva["sources"] if d["key"] in {"nara-index-b767","bulge-bugle-eva-popovich-b767"})


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes research.")
    db.execute("PRAGMA temp_store=MEMORY")
    check_scope(db,archive)
    idx,army,tech,codes=official()
    reviewer="Before OSS: Box 612 documentary review"
    out={k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    for page,lo,hi in RANGES:
        p=f"{PREFIX}{page}-"
        images=sorted(({170} if page==374 else set())|{m[4] for r,m in ARMY.items() if r//100==page and m[4]})
        docs=[
            dict(index_doc(idx,p,page,lo,BOX),locator=f"Printed p. {page}, rows {lo}–{hi}; protected fields withheld"),
            dict(army,key=p+"army-data",locator="Box 612 private protected-field comparison with exact or independently bridged name matches"),
            dict(tech,key=p+"tech",locator="Army entry, reserve layout, and civilian-classification fields"),
            *[dict(codes,key=p+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                   locator=f"Physical codebook image {img}") for img in images],
        ]
        def doc(key,url,title,author,publisher,date,locator,quality,archival=None):
            docs.append(dict(source(p+key,url,title,author,publisher,date,locator,quality),archival_identifier=archival))
        orgs=[existing_org(db,p+"army",ARMY_ID)]
        if page==373:
            doc("hoover-interviews","https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full#page=15",
                "Index of Personnel Interviewed in the North African Theater of Operations",None,"Hoover Institution Library & Archives",
                None,"PDF image 15; entries 437–438, operational context and not previous civilian work",A,"HIA-GOODFELLOW-4-A-9-10-7")
            doc("popa-cia","https://www.cia.gov/readingroom/docs/BISHOP%2C%20ROBERT%20%20%20VOL.%202_0008.pdf#page=23",
                "Bishop, Robert, vol. 2 (candidate pointer)",None,"CIA Reading Room",None,
                "PDF image 23 was a discovery lead; the live URL redirected to system maintenance when checked.",A)
            doc("eli-cia","https://www.cia.gov/readingroom/docs/OSS%20LTC%20ELLERY%20HUNTINGTON%5B16182511%5D.pdf#page=40",
                "OSS LTC Ellery Huntington (candidate pointer)",None,"CIA Reading Room",None,
                "PDF image 40 was a discovery lead; the live document was not accessed.",A,"C02730858")
            doc("eli-hoover","https://digitalcollections.hoover.org/internal/media/dispatcher/266796/full#page=40",
                "Interviews and research on OSS Special Operations",None,"Hoover Institution Library & Archives",None,
                "PDF image 40, Balkan discussion naming Lt. Eli Popovich; wartime context only",A)
            doc("eli-obit","https://www.washingtonpost.com/archive/local/2000/02/02/deaths-elsewhere/48d6cb24-0fbe-4c28-88a9-cbd91ccf4418/",
                "Deaths Elsewhere: Eli Popovich",None,"The Washington Post","2000-02-02",
                "World War II service paragraph; Army and OSS sequence not dated",C)
            doc("eli-esquire","https://classic.esquire.com/article/1975/6/1/six-good-spies",
                "Six Good Spies","Lynn Davis","Esquire","1975-06-01",
                "Eli Popovich profile; ironwork is described as the then-current occupation, not pre-OSS",C)
            doc("eli-ensemble","https://ojs.zrc-sazu.si/twohomelands/article/download/13134/11478/36477#page=3",
                "»Popovich Brothers«: Tamburitza in the Life of Serbian Community in Chicago","Mirjana Pavlovič","Dve domovini / Two Homelands",
                "2001","Issue 14, pp. 143–149; reviewed as an unbridged namesake lead",C)
            doc("eva-bugle","https://www.veteransofthebattleofthebulge.org/vbob/wp-content/uploads/2011/03/1994-Aug.pdf#page=16",
                "The Bulge Bugle, Volume XIII, Number 3","Veterans of the Battle of the Bulge, Inc.","Veterans of the Battle of the Bulge, Inc.",
                "1994-08","Printed p. 16, Eva M. Popovich candidate profile; issue PDF from original publisher",C)
        else:
            doc("porges-bio","https://mountaintroops.lbg.ac.at/bio/karl-g-porges/?lang=en",
                "Karl G. Porges","Mountain Troops research project","Ludwig Boltzmann Gesellschaft",None,
                "Career chronology; linked enlisted card, officer grade, Company K at Camp Hale and OSS transfer in February 1944",B)
            doc("porges-freezing","https://mountaintroops.lbg.ac.at/essay/frieren-im-verschneiten-kiefernwald/",
                "Frieren im verschneiten Kiefernwald","Mountain Troops research project","Ludwig Boltzmann Gesellschaft",None,
                "Company K, first-lieutenant rank, and account of volunteering for OSS; based in part on Porges's Veterans History Project memoir",B,
                "Memoir cited by project: AFC/2001/001/50310")
            for key,oid in (("mountain","03496176-10b8-5ed6-bd73-d96782f0107f"),
                            ("roberts","b2902806-0d67-52c1-9190-3de1230faff0")):
                orgs.append(existing_org(db,p+key,oid))
            for key,name,kind,region in (
                ("signal-504","504th Signal Aircraft Warning Regiment","Army regiment","California"),
                ("signal-654","654th Signal Aircraft Warning Reporting Company, Frontier","Army company","California"),
                ("signal-school","Signal Corps Officer School, Fort Monmouth","military training school","New Jersey"),
            ):
                orgs.append(dict(key=p+key,canonical_name=name,historical_name=name,organization_type=kind,sector="military",
                                 state_or_region=region,country="United States",normalization_notes="Historical military designation in the LBG narrative."))
        rows={}
        for r in range(page*100+lo,page*100+hi+1):
            name,identity,target,assessment,follow,context=CASES[r]
            if r in ARMY or r in SHORT_NO_HIT or r in EXACT_NO_HIT or r in DISAGREES:
                context=tuple(dict.fromkeys((*context,"army-data")))
            old=CON if r==37327 else OCC if r in (ELI,EVA) else ARCHIVE
            n={37324:4,37327:1,37346:4}.get(r,2 if page==373 else 3)
            rows[r%100]=(name,BOX,old,n,identity,target,None,assessment,f"Box {BOX}, {LOC}: {follow}",context,roles(r))
        batch=assemble(db,started,completed,docs,orgs,rows,page=page,prefix=p,reviewer=reviewer)
        for d in batch["sources"]:
            d["access_date"]=DATE
        for attempt in batch["research_attempts"]:
            r=page*100+int(attempt["key"].rsplit("-",1)[-1])
            attempt.update(query_text=PROBES[r],query_variant_type="box612_documentary_review",
                           research_notes=CASES[r][3],rejection_reasons=CASES[r][3])
        for update in batch["person_updates"]:
            update["archival_review_priority"],update["manual_review_required"]=db.execute(
                "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",
                (update["person_id"],)).fetchone()
            if update["research_status"]=="completed":
                update["archival_review_priority"]="high"
        for key in out:
            out[key].extend(batch[key])
    upgrade_existing(out)
    return dict(bundle_version=PREFIX+"v1",reviewer=reviewer,**out)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--check-bridge",action="store_true",help="Read the Army bridge privately without echoing")
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        if args.check_bridge:
            from getpass import getpass
            check_porges_enlisted(db,args.army_zip,getpass("Protected enlisted reference: "))
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
