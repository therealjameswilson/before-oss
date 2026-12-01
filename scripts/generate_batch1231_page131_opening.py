"""Review page 131’s exact Army comparisons and independently documented earlier roles."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

P = "b1231-p131-open-"
DATE = "2026-12-01"
OUT = ROOT / "research/evidence-page131-opening_batch-1231_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1231_page131_opening.csv"
REVIEWER = "Before OSS: page 131 Customs, earlier university attendance, truck driving, and dated Army comparisons"
I, W, CANDIDATE = "needs_identity_review", "in_progress", "candidate_found"
PAGE = 131

CASES = {
 3: Case("Herman Ebeling",211,"090843","031",alignment="name_conflict",
         extra="Two literal Army candidates likewise do not establish the identity of the printed private."),
 4: Case("Frank Eberflus",211,"030643","736"),
 5: Case("Arthur W Eberhardt",211,"100643","513",prior_candidate_assessment="accepted",
         occupation="Miscellaneous products manufacturing occupations",image=174,
         extra="The group does not identify a product, factory or exact duties."),
 8: Case("Robert P Ebner",211,"220241","727",occupation="Construction or maintenance painter",image=174,
         extra="No employer, contract or painting specialty is given."),
 13: Case("Frederick D Eckard",211,"170743","513",occupation="Miscellaneous products manufacturing occupations",image=174,
          extra="No particular factory or work date is named. The neighboring Miriam Eckard filing is separate."),
 17: Case("David S Ecker",211,"140443","992",occupation="Student",image=304,
          extra="The April 1943 code does not name a school; the unnumbered David F. Ecker filing is not evidence about this person."),
 20: Case("Ernest Eckert",211,"010343","878"),
 28: Case("Oscar F Eckhoff",212,"260144","065",occupation="Embalmer or undertaker",image=171,
          extra="The comparison gives an occupational grouping, not a funeral home or named employing business."),
 32: Case("Byron E Economou",212,"210743","992",alignment="name_conflict",
          extra="Do not transfer the other Army name’s education or the separate James Economou filing."),
 33: Case("James Economou",212,"071242","071",prior_candidate_assessment="accepted",
          occupation="Hotel or restaurant manager",image=171,
          extra="The category distinguishes neither a property nor whether this work was self-employment."),
 34: Case("Joseph F Ecsi",212,"270743","541",occupation="Locomotive engineer",image=174,
          extra="No railroad or city of employment is identified."),
 36: Case("Leroy W Eddinger",212,"210743","770",alignment="name_conflict",spacing_only=True,
          extra="Compare the signed given-name spacing with a separately dated veteran or workplace record."),
 37: Case("James W Eddy",212,"160742","105"),
 42: Case("Robert F Eden",212,"290143","641",occupation="Paper or pulp manufacturing worker",image=173,
          extra="The category does not name a mill. The 1944 Wilmington Morning Star page remains an unread lead."),
}
CENSUS = {3:(2,0,0),4:(1,0,0),5:(5,2,0),8:(6,1,0),12:(0,0,0),13:(1,1,0),14:(0,0,0),17:(4,1,1),
          20:(6,0,0),26:(1,0,0),28:(1,1,0),32:(0,0,0),33:(2,0,0),34:(1,1,0),36:(0,0,0),37:(28,5,0),
          40:(0,0,0),42:(8,1,0),43:(1,1,0)}
HOLDS = {
 20: ("One exact hit has the same full printed name, but six literal Army results have this uninitialized name and no independent occupation, locality or branch distinguishes the OSS filing.",
      "Check a signed original for middle names and locality, then test the Army date without publishing its machine-shop category."),
 37: ("The exact field and name agree. Five of 28 literal Army results give W.; no independent locality, age or dated branch bridges this Army entrant to the OSS file.",
      "Confirm full W., independent locality and first duty before using the card's clerical category."),
}

def build(db, comparison, census, started, completed):
    pending = select_gaps(db,page=PAGE,limit=46)
    if pending["people_matching"] != 45 or not CENSUS.keys() <= {p["row_in_page"] for p in pending["people"]}:
        raise ValueError("Recheck the page 131 inspection population.")
    for row, count in CENSUS.items():
        d = census["counts_by_printed_row"][str(row)]
        if (sum(d.values()),d.get("middle_agrees",0),d.get("middle_absent",0)) != count:
            raise ValueError(f"Recheck the literal Army census at {PAGE}/{row}.")
    bundle, decisions = build_exact_page(db, comparison=comparison, census=census, page=PAGE, prefix=P, cases=CASES,
        reviewer=REVIEWER, access_date=DATE, started=started, completed=completed, review_after_loc_discovery=True)
    rows = {r["row"]:r for r in comparison["rows"] if r["page"] == PAGE}
    padded = rows[26]
    if padded["comparison_basis"] != "seven_digit_zero_padded_lead" or padded["shared_identifier"] or [
        (m["name_alignment"],m["army_entry_date_code"]) for m in padded["matches"]
    ] != [("name_agrees","080339"),("name_conflict","231045")]:
        raise ValueError("Recheck the multiple padded leads for Eric Eckhardt.")
    if rows[4]["matches"][0]["private_card_context"]["birth_year_code"] != "17":
        raise ValueError("Recheck the independent match to the family chronology.")
    press, = db.execute("""SELECT candidate_url FROM candidate_matches
         WHERE person_id=? AND candidate_type='source'""",(rows[42]["person_id"],)).fetchone()
    if press != "http://www.loc.gov/resource/sn78002169/1944-04-15/ed-1/?sp=7":
        raise ValueError("Recheck the unread Eden newspaper pointer.")

    src = [
      ("eb-interview","https://pvtimes.com/community/declassified-world-war-ii-photos-remain-family-mystery/",
       "Declassified World War II photos remain family mystery","Vern Hee","Pahrump Valley Times","2017-03-03",
       "Interview with Frank Eberflus Jr.; truck driving before the war and family-held evidence of OSS service",C),
      ("eb-edition","https://www.indigo.ca/products/ill-never-tell-3",
       "I’ll Never Tell: publisher's description",None,"Indigo (publisher-supplied copy)",None,
       "Book description reports 1941 Army entry; retained as inconsistent with the dated Army record",C),
      ("eb-release","https://www.24-7pressrelease.com/press-release/433718/nevada-couple-unveils-priceless-world-war-ii-aerial-photography-book-planned",
       "Nevada Couple Unveils Priceless World War II Aerial Photography; Book Planned",None,"Family announcement via 24-7 Press Release","2017",
       "Identifies the Toledo photographer and reports 1942 Army entry; not a signed service record",C),
      ("echols-yuma","https://www.yumacountysheriff.org/sheriff-echols.htm",
       "Sheriff Lee Elmer Echols","Yuma County Sheriff's Office","Yuma County Sheriff's Office",None,
       "Career paragraph gives full name and early service as a U.S. Customs officer",B),
      ("echols-congress","https://www.govinfo.gov/content/pkg/CREC-1995-01-19/html/CREC-1995-01-19-pt1-PgE132-2.htm",
       "Tribute to the Late Lee Echols","Rep. Duncan Hunter","Congressional Record via GovInfo","1995-01-19",
       "Page E132, tribute describes OSS, Customs, Navy and 1941 Treasury Pistol Team; not a personnel order",C),
      ("echols-1941","https://www.ssusa.org/content/an-abbreviated-competition-program-1941-national-matches/",
       "An Abbreviated Competition Program: 1941 National Matches",None,"NRA Shooting Sports Journal",None,
       "1941 event retrospective corroborates distinctive contest title, not agency employment by itself",B),
      ("eckard-union","https://www.columbia.edu/cu/lweb/digital/collections/cul/texts/ldpd_6121990_000/pages/ldpd_6121990_000_00000410.html",
       "The Union Theological Seminary in the City of New York",None,"Columbia University Libraries",None,
       "Alumni list entry Miriam B. Eckard, class of 1953; postdates OSS",B),
      ("eckard-directory","https://libsysdigi.library.uiuc.edu/OCA/Books2009-06/champaigncountyd/champaigncountyd1949/champaigncountyd1949.pdf#page=137",
       "Champaign County directory, 1949",None,"University of Illinois Libraries","1949",
       "PDF image 137; same-initial university assistant entry too late to establish prior employment",C),
      ("ed-geneva","https://www.unige.ch/archives/aap/application/files/4917/3885/3635/1939_A_1943.pdf#page=90",
       "Liste des autorités, professeurs, étudiants et auditeurs, 1939–1943","Université de Genève","Université de Genève Archives",None,
       "PDF images 54 and 90, Faculty of Sciences lists; Alexandre Edeleanu, Romania, 1939 entry marker",A),
      ("ed-obit","https://www.legacy.com/us/obituaries/dailyprogress/name/alexander-edeleanu-obituary?id=10814290",
       "Alexander George Edeleanu obituary",None,"The Daily Progress (syndicated on Legacy)","2014",
       "Full obituary chronology identifies Bucharest, Geneva, Northwestern, Army in 1942 and OSS; direct public page access intermittent",C),
      ("ers-obit","https://www.legacy.com/us/obituaries/nytimes/name/maurits-edersheim-obituary?id=29159136",
       "Maurits Ernst Edersheim obituary",None,"The New York Times (syndicated on Legacy)","2008",
       "Life chronology gives interrupted Paris studies, 1940 migration, then Army and OSS",C),
      ("ers-naf","https://thenaf.org/wp-content/uploads/2026/02/NAF_90Y.pdf#page=20",
       "The Netherland-America Foundation: Celebrating 90 Years",None,"The Netherland-America Foundation",None,
       "Printed pp. 36–39 identify later Netherlands–New York institutional role; not a prewar bank employer",B),
      ("ers-school","https://www.sciencespo.fr/en/about/history/",
       "History of Sciences Po","Sciences Po","Sciences Po",None,
       "Institutional history documents the historic École libre, not individual enrollment or the obituary's precise school identification",B),
    ]
    docs = [source(P+k,url,title,author,repo,when,loc,qual) for k,url,title,author,repo,when,loc,qual in src]
    orgs = [dict(supplied_organization(db,k,oid,name),key=P+k) for k,oid,name in (
        ("customs","6c173116-ca71-53d1-b913-bf73ccd12fc2","United States Customs Service"),
        ("usa","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),
        ("geneva","85ffb109-3d33-56bc-a466-e9bed55e4559","University of Geneva"),
        ("northwestern","010d3e98-f501-58c2-a2ad-ba0dc45aaf81","Northwestern University"),
    )]

    cases = {
      4: ("Frank Eberflus",211,W,1,"confirmed","occupation_only_found",None,
          "The OSS row and the separate dated Army entry agree on the distinctive name and exact nonshared protected field. His son's interview identifies OSS service and prior truck driving; the independent Army driving category corroborates the broad occupational family, not a company.",
          "Box 211: obtain first Army and OSS orders and interview-independent truck employer records. Resolve 1941 and 1942 retrospective dates against the Army card dated June 3, 1943.",
          ("tech","eb-edition","eb-release"),[
        result(None,None,"Truck driver","employment","high",C,
            "Before wartime service according to the family interview; no start or end date established","documented_prewar",
            "The Eberflus interview identifies Frank Eberflus Sr. as a truck driver before the war. His separately dated Army entry records a broader civilian-driver category.",
            "The two accounts give no company. Later promotional texts report 1941 and 1942 Army starts, while the dated Army entry in this comparison is June 1943. None establishes his original OSS appointment date.",
            ("eb-interview","army","codes"),("eb-release","eb-edition"),field="unnamed"),
      ]),
      12: ("Lee E Echols",211,W,1,"high_confidence","documented_prewar_employer_found",["Lee Elmer Echols"],
           "The initialized lieutenant in the index agrees with the distinctive name and full middle name in Yuma County’s official account. Hunter’s Congressional tribute identifies OSS, Customs and the same career-era Treasury competition independently corroborated by the event account.",
           "Box 211: recover the signed Customs personnel action and first Navy and OSS orders. Confirm whether a Navy assignment intervened before assuming a direct Customs-to-OSS transfer or last civilian employer.",
           ("army","echols-1941"),[
        result("customs","U.S. Customs","Customs officer","employment","high",B,
            "U.S. Customs service is documented from age 21, before wartime OSS; exact appointment dates not established","documented_prewar",
            "Yuma County’s career history identifies Lee Elmer Echols as a Customs officer from age 21. The Congressional Record identifies his Customs work and separate OSS service.",
            "The 1941 competition corroborates the timeline and individual, but membership of a Treasury team is not a hiring record. These accounts do not identify his immediate predecessor assignment or the precise dates of changes in duty.",
            ("echols-yuma","echols-congress"),("echols-1941",)),
      ]),
      14: ("Miriam B Eckard",211,W,1,"ambiguous",I,None,
           "No literal Army result. Columbia's alumni record and the 1949 Champaign directory identify a Miriam B. Eckard connected with education or employment after OSS. Neither independently identifies the indexed person during wartime.",
           "Box 211: verify the signed name, wartime locality, and first assignment. Do not transfer the 1949 university position or the later class to a pre-OSS chronology.",
           ("army","eckard-union","eckard-directory"),[]),
      26: ("Eric Eckhardt",212,W,1,"ambiguous",I,None,
           "The comparison-only padded field yields two incompatible Army records. The name-compatible 1939 card’s age marker is inconsistent with adult wartime Army service; the other record has a substantively different name. Neither substantiates the printed technical-sergeant filing.",
           "Box 212: verify the short field’s type, signed full name, date and grade from the original. Do not accept the name-only or padded comparisons as service or occupation evidence.",
           ("army","tech"),[]),
      40: ("Alexander G Edeleanu",212,W,1,"high_confidence","occupation_only_found",["Alexander George Edeleanu","Alexandre Edeleanu"],
           "The obituary names Alexander George Edeleanu and links him directly to OSS, Romania and Geneva. The contemporary Geneva lists record the distinctive Alexandre Edeleanu and Romanian origin in the matching study period. No literal Army hit was available.",
           "Box 212: obtain the Army induction and first OSS posting, and independently verify term dates and whether he held paid work while studying in Illinois.",
           ("army",),[
        result("geneva","Université de Genève","Faculty of Sciences student","student","high",A,
            "Geneva record bears a 1939 entry marker; enrollment end unknown","documented_prewar",
            "The University of Geneva lists Alexandre Edeleanu in its Faculty of Sciences. Alexander George Edeleanu’s obituary identifies Geneva as the first stage of his studies before U.S. Army and OSS service.",
            "Student status is not employment, and the exact end of his Geneva attendance is not established.",
            ("ed-geneva","ed-obit"),location=("Geneva",None,"Switzerland")),
        result("northwestern","Northwestern University","Undergraduate student before Army entry","student","medium",C,
            "Obituary places study in Evanston before 1942 Army entry; individual term dates not independently verified","documented_prewar",
            "The obituary places Edeleanu at Northwestern University after his arrival in the United States and before his Army service.",
            "The source also mentions earlier and later degrees. An academic record is needed to verify term dates and degree details; no university employment is inferred.",
            ("ed-obit",),("ed-geneva",),location=("Evanston","Illinois","United States")),
      ]),
      43: ("Maurits E Edersheim",212,W,1,"high_confidence","occupation_only_found",["Maurits Ernst Edersheim"],
           "The exact distinctive initialized name, the obituary’s direct OSS reference, and the only literal Army entry’s age and Dutch nativity agree. The later foundation history corroborates the Dutch–American context without identifying an earlier employer.",
           "Box 212: verify the original Army and OSS transfer orders and the Paris enrollment record. Do not attribute a later financial employer to the prewar period.",
           ("ers-naf","tech"),[
        result(None,None,"Political studies student in Paris","student","high",C,
            "Studies interrupted by emigration in 1940; start date unknown","documented_prewar",
            "The obituary places Edersheim in political studies in Paris before he emigrated to New York in 1940. It calls the school Haute Ecole des Sciences Politique.",
            "The contemporary school name and original enrollment are not independently established. Treat the obituary's wording as found, not as confirmed nomenclature or employment.",
            ("ers-obit",),("ers-school",),end="1940",location=("Paris",None,"France")),
        result("usa","US Army","Army service before OSS assignment","military_assignment","high",A,
            "Dated Army entry, March 2, 1942; first OSS posting unknown","documented_prewar",
            "The Army entry is dated March 2, 1942. Edersheim’s obituary independently describes his joining the Army after moving to the United States and subsequent OSS assignment.",
            "The date identifies the Army entry, not the immediate preceding unit or signed OSS transfer date.",
            ("army","ers-obit"),("tech",)),
      ]),
    }
    doc = assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    for d in doc["sources"]:
        d["access_date"] = DATE
    for claim in doc["claims"]:
        if claim["affiliation_key"] == P+"4-1":
            for ref in claim["sources"]:
                if ref["source_key"] == P+"codes":
                    ref["locator_override"] = "PDF image 174; category 7-36, used only to corroborate the general work family"
        if claim["affiliation_key"] == P+"43-2":
            for ref in claim["sources"]:
                if ref["source_key"] == P+"army":
                    ref["locator_override"] = "Single literal initialized-name entry, March 2, 1942; corroborated age and Netherlands nativity, PDF code list image 159"
    for a in doc["research_attempts"]:
        row = int(a["key"].rsplit("-",1)[-1])
        if row==40:
            a["last_error_redacted"] = "Syndicated obituary text available in indexed full article, but opening the URL directly was unreliable; Northwestern alumni PDF unavailable."
        if row==26:
            a["research_notes"] += " Both comparisons remain discovery only and the substantive different-name collision is not corroboration."
    pid_eb = rows[4]["person_id"]
    for key in ("person_updates","research_attempts"):
        bundle[key] = [x for x in bundle[key] if x["person_id"] != pid_eb]
    for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
        bundle.setdefault(key,[]).extend(doc[key])
    for row in HOLDS:
        item = rows[row]
        pid = item["person_id"]
        target, = db.execute("""SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
            AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=?""",
            (pid,item["source_record_id"],item["matches"][0]["record_ordinal"])).fetchone()
        reason,follow = HOLDS[row]
        action = f"Box {CASES[row].box}: {follow}"
        update, = (a for a in bundle["person_updates"] if a["person_id"]==pid)
        attempt, = (a for a in bundle["research_attempts"] if a["person_id"]==pid)
        update.update(identity_status="ambiguous",identity_evidence=reason,research_status=I,next_action=action,archival_review_priority="high")
        attempt.update(research_notes=reason,rejection_reasons="The Army category is withheld pending independent corroboration.",next_action=action)
        decisions = [(k,"plausible",reason) if k==target else (k,d,n) for k,d,n in decisions]
    (eden,) = (a for a in bundle["research_attempts"] if a["person_id"]==rows[42]["person_id"])
    eden["last_error_redacted"] = "Saved April 1944 Library of Congress newspaper page and text unavailable; not counted as inspected."
    if len(bundle["research_attempts"]) != 19 or len(bundle["claims"]) != 14 or len(decisions) != 14:
        raise ValueError("Recheck the inspection, findings, and decisions totals.")
    return bundle, decisions


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions = build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                                 args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",encoding="utf-8",newline="") as stream:
        writer = csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",key,d,n,REVIEWER,bundle["bundle_version"]) for key,d,n in decisions)
