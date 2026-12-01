"""Close page 133's first inspections without promoting namesake careers."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

P = "b1236-p133-close-"
DATE = "2026-12-01"
PAGE = 133
REVIEWER = "Before OSS: page 133 archival closeout, French reserve service and earlier occupations"
OUT = ROOT / "research/evidence-page133-closeout_batch-1236_2026-12-01.json"
I, R, W, F = "needs_identity_review", "requires_archival_review", "in_progress", "candidate_found"
PRESS = {
    5: ("sn83045324/1940-01-27/ed-1/?sp=11",),
    35: ("sn82015313/1935-03-28/ed-1/?sp=16", "sn82015313/1933-08-30/ed-1/?sp=3",
         "sn83035189/1939-06-15/ed-1/?sp=1"),
    37: ("sn82015425/1938-11-15/ed-1/?sp=2", "sn82015425/1940-01-07/ed-1/?sp=5",
         "sn82015425/1937-11-12/ed-1/?sp=6"),
}
CENSUS = {
    4:(0,0,0), 5:(8,0,0), 6:(0,0,0), 7:(6,1,0), 8:(0,0,0), 11:(0,0,0), 14:(0,0,0), 15:(0,0,0),
    17:(1,1,0), 19:(0,0,0), 22:(1,1,0), 25:(15,2,10), 26:(8,1,4), 29:None, 32:(1,0,0), 33:None,
    34:(0,0,0), 35:(4,0,0), 36:(2,0,0), 37:(8,1,1), 40:(2,1,0), 41:(7,0,0), 42:None, 44:(1,0,0), 45:(0,0,0),
}
EXACT_EMPTY = {26,32,44,45}
PADDED_EMPTY = {7,22,40,41}
HOLDS = {
    5: ("James Eichelberger",214,F,I,"Army captain, literal and initialized variants; search 1940 press and wartime service.",
        "Eight literal Army names do not identify the unnumbered captain. The general Robert Eichelberger is a different name and rank. The saved 1940 press page could not be inspected.",
        "Find the signed full name, branch and dated captain's posting; distinguish the namesake officers before adopting any civilian job.",()),
    6: ("Clifford Eichenberger",214,W,I,"Clifford and Clifford Karl Eichenberger; exact Army and dated occupation research.",
        "No literal Army record. The fuller name in a family history is a discovery lead only; it supplies no independent OSS crosswalk or reliable dated job for the original.",
        "Request full given names, service branch and first assignment; compare age and locality before using a city directory or personnel record.",()),
    7: ("Robert E Eichler Jr.",214,W,I,"Robert E. Eichler with and without Jr.; Army captain and period occupational searches.",
        "One of six literal Army candidates gives E.; no comparison-only padded field hit or second identifying marker establishes the suffix or first posting.",
        "Verify signed full E. and Jr., field type and dated branch assignment. Do not substitute other Robert Eichlers.",()),
    11: ("Richard N Eidel",214,W,R,"Richard N. and Richard Eidel; period government, service and directory searches.",
         "No literal Army name or independently attributable 1940–45 job or unit. Similar surnames in military records do not establish a variant.",
         "Find signed full N., locality, relevant first appointment, and named work in the original file.",()),
    14: ("Richard B Eigelbach",214,W,R,"Richard B. Eigelbach and spelling variants; period wartime and civilian searches.",
         "No literal Army name, and the protected index field is outside the comparison formats here. No earlier work can be attached from current surname hits.",
         "Check the signed name, nature of the short field, branch and date; seek direct occupational evidence.",()),
    15: ("Gilbert D Eiglert",214,W,R,"Gilbert D. Eiglert, Gilbert Eiglert and Eigelert discovery variation; military and civilian sources.",
         "No literal Army record. The single-letter surname variant is a query lead, not a correction or an employer link.",
         "Verify the surname on the signed dossier and request complete D., period locality and earliest posting.",()),
    17: ("Gaylord J Eimers",215,W,I,"Gaylord J./Gaylord Eimers, state military and directory sources, dated occupation.",
         "The sole literal Army name gives J. but no compared exact field and no independently connected unit or employer. Do not treat a unique search hit as a verified identity.",
         "Resolve the field type and check the signed full J., locality and first assignment against the candidate.",()),
    19: ("Laura Einstein",215,W,R,"Laura Einstein, wartime government appointment, institutional and occupation searches.",
         "No literal Army result or corroborated period assignment. Shared surname with Malcolm B. Einstein establishes neither a relationship nor a shared job.",
         "Request original signed name and early duties, then search relevant agency, institutional payroll or location records.",()),
    22: ("James H Eiselstein",215,W,I,"James H./James Eiselstein, wartime and local work searches; separately check the padded field.",
         "One literal Army name agrees on H.; the padded comparison found no record. No unit, date or independent locality identifies it as the indexed person.",
         "Verify field type, full H. and first posting, and corroborate the period employer independently.",()),
    25: ("Jack G Eisenberg",215,W,I,"Jack G./Jack Eisenberg; search exact OSS name, other given-name spellings, and occupation.",
         "Two of fifteen literal Army names give G. and ten omit a middle marker. The unnumbered OSS filing cannot identify one of these candidates.",
         "Obtain two independent identity markers (such as signed full G. and a dated posting or locality) before attributing a trade or employer.",()),
    26: ("Leonard S Eisenberg",215,W,I,"Leonard S. Eisenberg, technician grade; compare Army names and exact protected field.",
         "One of eight literal names agrees on S. and four omit the middle. The exact field retrieved no record; nothing links an earlier workplace to this technician.",
         "Find signed full S., a corroborated branch and dated locality; do not infer a technical civilian trade from the grade.",()),
    29: ("Arne Horlin Ekstrom",215,W,I,"Arne Horlin/Hörlin Ekstrom/Ekström, Army captain and period correspondence; compare dealer archives.",
         "The exact unusual full name is used for the later dealer in a scholarly history. The Philadelphia archive documents correspondence decades after the war and does not identify an earlier employer or an OSS commission.",
         "Use the signed wartime dossier and 1942 New York correspondence to confirm the identity, original appointment and first source-dated workplace.",
         ("ekstrom-pma","ekstrom-arts")),
    32: ("John Elavsky",215,W,I,"John Elavsky, wartime and Minnesota records; compare exact protected Army field.",
         "There is one literal Army name but no exact field result. The Akeley census index identifies one same-name candidate who was about eleven in 1940. No age or locality crosswalk relates him to this filing.",
         "Verify the signed field, age and location, then consult the underlying wartime roster and census image if corroborated.",("elavsky-census",)),
    34: ("Hermann Elbeling",215,W,R,"Hermann and Herman Elbeling; OSS and multilingual wartime occupation sources.",
         "No literal Army name, and the short protected field is not in a comparison format here. A spelling or linguistic resemblance does not establish country or employment.",
         "Request signed name, field type and first appointment. Use confirmed places and dates before choosing country-specific records.",()),
    35: ("Robert G Elbert",215,F,I,"Robert G./Robert Elbert, earlier job and Army checks, three saved press pointers.",
         "All four literal Army names give different middle markers. The short field has no applicable comparison and none of the three saved press images opened.",
         "Recover signed full G., field type, dated location and appointment; do not adopt another Robert Elbert's work.",()),
    36: ("Dean Elder",215,W,I,"Dean Elder and initialized variants; military and dated newspaper searches.",
         "Two literal Army names and an unnumbered filing do not identify the person. A wartime namesake or later local record without unit, age or locality crosswalk cannot establish civilian work.",
         "Request signed full name, first posting and dated locality; verify a second marker before attaching a candidate.",()),
    37: ("Lawrence H Elder",215,F,I,"Lawrence H./Lawrence Elder, Marine sergeant and Montford Point context; three saved press leads.",
         "One of eight literal Army names gives H., and one omits the middle; neither is a Marine corroborator. Three newspaper pages did not open. The printed Marine service does not establish a unit or prior employer.",
         "Use the signed Marine muster and personnel documents to identify unit, locality, first OSS assignment, and earlier civilian work.",()),
    40: ("Henry H Eldredge",215,W,I,"Henry H./Henry Eldredge, Army captain and possible period occupation; padded field.",
         "One of two literal Army names gives H. The padded short field hit nothing. No independent source establishes rank dates or a civilian business for this specific filing.",
         "Check full H., original field, date of commission and first duty; keep William F. and Pauline Lois Eldridge separate.",()),
    41: ("William F Eldredge",216,W,I,"William F./William Eldredge and spelling variants, Army dates and period occupations.",
         "None of seven literal Army names gives F. No padded field hit or independent evidence identifies the indexed original or its job.",
         "Request full F., signed field and locality; compare a second dated identity marker before reviewing an employer candidate.",()),
    42: ("Pauline Lois Eldridge",216,W,R,"Pauline Lois, Pauline L. and Pauline Eldridge, wartime agency and institutional appointment searches.",
         "The multi-token printed given name is outside the literal Army census. Results for different Pauline Eldridges do not establish the full name, dated wartime location, or earlier employment.",
         "Request signed name and recorded first assignment, then search local or institutional employment records using documented places and dates.",()),
    44: ("Randolph F Eley",216,W,I,"Randolph F./Randolph Eley, Army name and exact-field checks; compare the separately indexed Randolph D.",
         "The sole literal Army name has a different middle marker, and the exact protected field returned no record. Randolph D.'s accepted match and construction category do not belong here.",
         "Use the separately signed F. dossier and verified dates; do not merge the two similarly named files.",()),
    45: ("Bill F Elfering",216,W,R,"Bill F. Elfering and William query variant; check Army, period service and civilian sources.",
         "No literal Army name or exact-field hit. An expanded given name is unverified and no employer is linked by reliable dated evidence.",
         "Find the signed full name, field and first duty. Compare William records only after independent corroboration.",()),
}


def build(db, comparison, census, started, completed):
    pin = (ARMY_BULK_SHA256, ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"], comparison["source_records_scanned"]) != pin or (
        census["payload_sha256"], census["army_records_audited"], census["source_page"]
    ) != (*pin, PAGE) or datetime.fromisoformat(started) > datetime.fromisoformat(completed):
        raise ValueError("Use pinned sources and an ordered review interval.")
    pending = select_gaps(db, page=PAGE, limit=46)
    if (pending["people_matching"] != 25 or {x["row_in_page"] for x in pending["people"]} != CENSUS.keys()
        or HOLDS.keys() | {4,8,33} != CENSUS.keys()):
        raise ValueError("Recheck the 25 remaining profiles before closing page 133.")
    layout = {x["row"]: (x["comparison_basis"], x["shared_identifier"], len(x["matches"]))
              for x in comparison["rows"] if x["page"] == PAGE and x["row"] in CENSUS}
    if layout != ({r:("exact_eight_digit",False,0) for r in EXACT_EMPTY}
                  | {r:("seven_digit_zero_padded_lead",False,0) for r in PADDED_EMPTY}):
        raise ValueError("Recheck the exact or padded comparison basis at page 133.")
    prior = db.execute("""SELECT s.source_row_number,a.source_adapter,a.outcome,a.sources_reviewed
        FROM source_records s JOIN person_source_links USING(source_record_id)
        JOIN research_attempts a USING(person_id) WHERE s.source_page=?""", (PAGE,)).fetchall()
    for row, expected in CENSUS.items():
        d = census["counts_by_printed_row"].get(str(row))
        actual = None if d is None else (sum(d.values()), d.get("middle_agrees",0), d.get("middle_absent",0))
        if actual != expected or [(a,b,c) for r,a,b,c in prior if r == row] != [
            ("loc", "candidate_found" if row in PRESS else "no_result", 0)
        ]:
            raise ValueError(f"Recheck earlier discovery and literal Army census for {PAGE}/{row}.")
    for row, paths in PRESS.items():
        found = db.execute("""SELECT c.candidate_url,c.match_assessment FROM source_records s
            JOIN person_source_links USING(source_record_id) JOIN candidate_matches c USING(person_id)
            WHERE s.source_page=? AND s.source_row_number=? AND c.candidate_type='source'""", (PAGE,row)).fetchall()
        if sorted(found) != sorted(("http://www.loc.gov/resource/"+p, "unreviewed") for p in paths):
            raise ValueError(f"Recheck the saved newspaper pointers at {PAGE}/{row}.")
    return document(db, started, completed)


def document(db, started, completed):
    idx, army, *_ = official()
    docs = [
        dict(idx, key=P+"index", stable_url=idx["stable_url"]+"#page=133",
             archival_identifier="RG 226, Entry A1-224, Boxes 214–216",
             locator="Printed p. 133, separate original entries; private fields withheld"),
        dict(army, key=P+"army", locator="Pinned Army literal name census and separate exact or padded field comparisons"),
    ]
    for k, url, title, author, repository, date, locator, quality, archive in (
        ("eichart-chain", "https://www.cia.gov/readingroom/docs/REVIEW%20OF%200SS%20CHAIN%201942_0001.pdf#page=84",
         "Review of Chain – 1942 (HIHI)", "Suzanne Bertillon", "CIA Reading Room / Office of Strategic Services",
         "1945-06-19", "PDF image 84, section P.2, printed p. 36; André-Georges Eichart, civilian profession, reserve commission and subsequent divisional service",
         A, "RG 226, Entry 210, WN 01520"),
        ("eichart-210", "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/entry-210.pdf#page=14",
         "Records of the Office of Strategic Services, Entry 210", None, "National Archives and Records Administration",
         None, "PDF image 14; identifies Bertillon’s June 1945 report and the WN reference", A, "RG 226, Entry 210, WN 01520"),
        ("eichart-shd", "https://museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_E.pdf#page=18",
         "Dossiers administratifs de résistantes et résistants, lettre E", "Service historique de la Défense", "Musée de la Résistance en ligne (digital copy)",
         "2015", "PDF image 18, GR 16 P 207986, gives André Georges Eichart and corroborates place and birth date",
         A, "GR 16 P 207986"),
        ("eicholtz-obit", "https://www.penwellgabeltopeka.com/obituaries/george-eicholtz", "George H. Eicholtz obituary",
         None, "Penwell-Gabel", None, "Career paragraph dates 1937–1940 at Celotex, then Army service; no OSS crosswalk", C, None),
        ("eicholtz-khs", "https://www.kansashistory.gov/p/w-h-eicholtz-sons/13755", "W. H. Eicholtz & Sons collection",
         None, "Kansas Historical Society", None, "Identifies the candidate as donor of family business records; does not identify him as an employee",
         B, None),
        ("elazar-220", "https://www.archives.gov/iwg/declassified-records/rg-226-oss/entry-220.html",
         "Records of the Office of Strategic Services, Entry 220", None, "National Archives and Records Administration",
         None, "WN 27290, award records from February 1945 and October 1946 naming Charles Albert Elazar",
         A, "RG 226, Entry 220, WN 27290"),
        ("elazar-gazette", "https://www.thegazette.co.uk/London/issue/29812/supplement/10657/data.pdf#page=1",
         "Naturalization — continued", "Home Office", "The London Gazette", "1916-11-03",
         "Issue 29812, p. 10657; searchable text gives the exact name and a separately extracted British Post Office occupation; check column alignment on the original",
         A, "Issue 29812, p. 10657"),
        ("ekstrom-pma", "https://pmalibrary.libraryhost.com/agents/people/1253?page=2", "Ekstrom, Arne H.",
         None, "Philadelphia Museum of Art Archives", None, "Records describe correspondence with the Manhattan dealer in the 1960s and 1970s",
         B, None),
        ("ekstrom-arts", "https://arsfid.edu.rs/wp-content/uploads/2023/11/Prilog-13.-Stefan-Zaric-One_Study_of_High_Fashion_and_High_Art-ljubaznoscu-autora.pdf#page=26",
         "One Study of High Fashion and High Art", "Stefan Žarić", "ArsFID (digital copy)", None,
         "PDF image 26, art-world discussion gives the full name Arne Horlin Ekstrom; does not establish an OSS appointment or earlier employer",
         C, None),
        ("elavsky-census", "https://ldsgenealogy.com/MN/1940-Census-Akeley-MN.htm", "1940 U.S. Federal Census of Akeley, Hubbard, Minnesota",
         None, "LDGenealogy, census index transcription", "1940", "Names John Elavsky with a circa 1929 birth year; original image not inspected",
         "D_correlative_or_secondary", None),
    ):
        d = source(P+k, url, title, author, repository, date, locator, quality)
        if archive:
            d["archival_identifier"] = archive
        docs.append(d)

    accounts = {r:(name,box,old,1,"ambiguous" if state==I else "unresolved",state,None,reason,
                   f"Box {box}: {follow}",("army",)+context,[])
                for r,(name,box,old,state,query,reason,follow,context) in HOLDS.items()}
    accounts.update({
        4: ("Andre G Eichart",214,W,1,"confirmed","occupation_only_found",["André-Georges Eichart","André Georges Eichart"],
            "Bertillon's report names André-Georges Eichart of the Rhône Delta sector and identifies his lieutenant grade. The French Defense Historical Service register independently gives the distinctive exact expanded name and the same birth date and locality as that OSS report; the indexed nationality and grade also agree.",
            "Box 214: check the individual contact or assignment date and request a dated professional directory or licensure register to establish the dental practice and employer, not patient records.",
            ("army","eichart-shd","eichart-210"),[
            result(None,None,"French reserve lieutenant","military_assignment","high",A,
                "Bertillon reports about ten years holding a reserve lieutenant's commission as of her 1945 account",
                "documented_prewar",
                "Suzanne Bertillon reports that Eichart had held a lieutenant’s reserve commission for about ten years before her 1945 account.",
                "The report shows a pre-OSS reserve role but does not identify the exact earlier reserve unit, dates of active service, or formal transition to OSS. The later Leclerc divisional assignment is not treated as an earlier employer.",
                ("eichart-chain",),("eichart-shd","eichart-210")),
            result(None,None,"Dentist (employer not identified)","employment","medium",A,
                "Profession recalled in a June 1945 report; practice dates unknown","temporal_relation_uncertain",
                "The wartime account describes André-Georges Eichart as a dentist by profession.",
                "This is a reported civilian occupation, not a named employer, evidence of self-employment, or proof of when and where he last practiced.",
                ("eichart-chain",),("eichart-shd",),field="unnamed"),
        ]),
        8: ("George H Eicholtz",214,W,1,"probable",I,None,
            "The exact initialized architect's obituary documents an Army career and explicit civilian chronology; the Kansas collection independently corroborates the exact candidate name. Neither names his OSS assignment, the index rank at a dated point, or a shared field. The family collection does not make him an employee of the firm.",
            "Box 214: compare the signed name, rank dates and first OSS or liaison posting against the Corps of Engineers career and dated Celotex employment.",
            ("army","eicholtz-khs"),[
            result("celotex","Celotex Corp.","Employee (candidate; role not stated)","employment","medium",C,
                "Candidate employment reported 1937–1940; active U.S. Army service in 1940","documented_prewar",
                "The obituary identifies Celotex Corp. in Chicago as the architect George H. Eicholtz’s workplace from 1937 until going on active Army duty in 1940.",
                "The chronology is clear for the candidate. It is not adopted as the last civilian employer for the OSS filing until an independent identity bridge is found.",
                ("eicholtz-obit",),("eicholtz-khs",),start="1937",end="1940",field="named",
                location=("Chicago","Illinois","United States")),
        ]),
        33: ("Charles Albert Elazar",215,W,1,"confirmed","requires_archival_review",None,
             "The exact distinctive three-part name in the index reappears in the NARA Entry 220 award finding aid. The London Gazette's 1916 naturalization table gives the same name, consistent with the British index designation. The transcribed columns alone do not securely establish his occupation, and the NARA description does not identify an employer.",
             "Box 215 and WN 27290: obtain the award papers and dated first association; verify the original Gazette row alignment and seek a period postal directory or employee register.",
             ("elazar-220","elazar-gazette"),[]),
    })
    orgs = [dict(key=P+"celotex",canonical_name="The Celotex Corporation",historical_name="The Celotex Corporation",
                 organization_type="building materials manufacturer",sector="business_and_industry",country="United States",
                 normalization_notes="Candidate source names Celotex Corp. in Chicago; distinct from any modern successor or similarly named firm.")]
    b = assemble(db, started, completed, docs, orgs, accounts, prefix=P, reviewer=REVIEWER, page=PAGE)
    for d in b["sources"]:
        d["access_date"] = DATE
    for x in (*b["claims"],*b["affiliations"]):
        if x["key"].startswith(P+"8-"):
            x["publication_status"] = "needs_review"
    queries = {
        4: "Check the named French lieutenant in Bertillon’s report against the French Defense archive. Distinguish reserve service, later division, and civilian profession.",
        8: "Corps of Engineers, wartime major, contemporaneous military records, Celotex employment and Kansas architecture sources.",
        33: "Exact-name award records and Home Office naturalization listing; British, wartime and occupational cross-checks.",
    }
    for a in b["research_attempts"]:
        row = int(a["key"].rsplit("-",1)[-1])
        query = HOLDS[row][4] if row in HOLDS else queries[row]
        a.update(query_text=f"p. {PAGE}/{row}, {accounts[row][0]}: {query}",
                 query_variant_type="archival_and_identity_followup", rejection_reasons=accounts[row][7])
        if row in PRESS:
            a["last_error_redacted"] = f"{len(PRESS[row])} saved newspaper page request(s) inaccessible; not counted as inspected."
        if row == 33:
            a["last_error_redacted"] = "Gazette transcription readable; original page image unavailable for column alignment."
    if (len(b["research_attempts"]), len(b["claims"])) != (25,3):
        raise ValueError("Recheck page 133's 25 first inspections, two findings and one held claim.")
    return b


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("database", "comparison", "name-census"):
        parser.add_argument("--"+flag, type=Path, required=True)
    for flag in ("started", "completed"):
        parser.add_argument("--"+flag, required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        b = build(db, json.loads(args.comparison.read_text()), json.loads(args.name_census.read_text()),
                  args.started, args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
