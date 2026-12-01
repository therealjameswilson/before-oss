"""Resolve the remaining page 144 source-inspection gaps without promoting namesakes."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

P = "b1205-p144-closeout-"
OUT = ROOT / "research/evidence-page144-closeout_batch-1205_2026-12-01.json"
I, R = "needs_identity_review", "requires_archival_review"
CASES = {
    3: ("Robert W Ferguson",232,(244,22),I,"Robert W. Ferguson / Robert Ferguson; exact OSS, Army census and press date screen",
        "Twenty-two of 244 literal Army names agree on W. The saved Centre Reporter item is dated 1876, outside the relevant period. The original lacks an identifying field and there is no second matching wartime or workplace marker.",
        "Obtain full W., first dated posting and a separately matching locality or employer.",()),
    4: ("Rodney C Ferguson",232,(0,0),R,"Rodney C. Ferguson / Rodney Ferguson; exact Army field and early civilian search",
        "The exact Army-field comparison and literal name census both returned no match. Related newspaper and roster results do not establish an appointment for this exact record.",
        "Read the signed name and earliest appointment and verify the protected field before attaching a separate dated occupation.",()),
    8: ("Helen E Fernald",232,(0,0),R,"Helen E. Fernald / Helen Fernald; federal civilian and period directory discovery",
        "No literal Army name. The original gives no grade or locality and same-surname directories do not connect an earlier job to this initialized filing.",
        "Verify full E., first civilian or military appointment and an independent locality.",()),
    9: ("Loys G Fernald",232,(1,1),I,"Loys G. Fernald / Loys Fernald; Army name, radio callbooks and wartime work",
        "One literal Army name agrees on G., without an exact index field. Period callbook discovery does not establish a paid role, employer, or the wartime identity. The neighboring Fernald originals are distinct.",
        "Match the first wartime appointment and signed full name to a separate period locality or dated technical record.",()),
    11: ("Vesta W Fernald",232,(1,1),I,"Vesta W. Fernald / Vesta Fernald; wartime records, directories and Army name census",
         "One literal Army name agrees on W. Local and genealogical hits do not independently date a wartime appointment or a civilian job for this ungraded filer.",
         "Recover full W., first appointment and a separately dated workplace or institutional record.",()),
    16: ("Constance J Ferraiolo",232,(0,0),R,"Constance J. Ferraiolo / Constance Ferraiolo; early New Jersey directory and civilian wartime search",
         "No literal Army name. The Belleville directory discovery did not yield an inspectable exact-name employment line and no independent wartime appointment was found.",
         "Verify the signed full J., first wartime agency and a separately corroborated prewar locality or office.",()),
    17: ("Walter B Ferrall",232,(0,0),R,"Walter B. Ferrall / Walter Ferrall / Walter B. Farrell; period directory and service discovery",
         "No literal Army name. The Champaign directory discovery and alternate surname are not independently linked to the ungraded original, and no dated employer transfers.",
         "Find the precise signed spelling, full B. and first appointment before assigning a work locality.",()),
    19: ("Robert L Ferrand",232,(2,1),I,"Capt. Robert L. Ferrand / Robert Ferrand; Army census, padded comparison and officer searches",
         "One of two literal Army records agrees on L.; the padded field comparison gives no hit. The printed captain grade does not specify branch or confirm the candidate's identity.",
         "Inspect the signed commission, full L., actual field type and a separate dated unit or locality.",()),
    20: ("Nicholas F Ferrante",232,(1,0),I,"Nicholas F. Ferrante / Nicholas Ferrante; Army, military roster and early work",
         "The one literal Army name lacks the initialized middle information. Namesake military and cemetery listings do not establish the printed F. or an earlier employer.",
         "Confirm full F. with a signed order and a separate early locality or occupation.",()),
    24: ("Michael A Ferrari",233,(4,2),I,"Michael A. Ferrari / Michael Ferrari; wartime and 1940 work discovery",
         "Two of four literal Army names match A. and one leaves the middle blank. The original supplies no qualifying service or work marker, and related name results do not resolve the overlap.",
         "Require full A. and two corroborating markers in wartime and earlier civilian records before attributing employment.",()),
    28: ("James H Ferrell",233,(78,9),I,"James H. Ferrell / James Ferrell; Army census and 1941/1944 press leads",
         "Nine of 78 literal Army names give H. The saved Washington and Wilmington newspaper pages are unresolved discovery leads; neither is verified as the indexed individual or as the person's earlier job.",
         "Check the original press columns, signed full H., first posting and a second corroborating locality.",()),
    32: ("Angelo W Ferro",233,(0,0),R,"Angelo W. Ferro / Angelo Ferro; wartime service and early civilian work",
         "No literal Army match. Modern namesakes and Italian surname hits omit a link to the exact initialized filing or an earlier employer.",
         "Find full W., initial assignment and an independently dated prewar locality; do not change spelling from discovery alone.",()),
    33: ("Simon Ferro",233,(0,0),R,"Simon Ferro / Ferro, Simon; official wartime and period publication discovery",
         "No literal Army name. Search results with Ferro as another surname or as an unrelated word do not supply an OSS appointment or earlier occupation.",
         "Check the signed full name, first known appointment and a distinct prior workplace or locality.",()),
    39: ("Mary V Fetchero",233,(0,0),I,"Mary V. Fetchero / Mary Fetchero; early directories and civilian service",
         "No literal Army name. A much later Waltham directory associates the initials with a household entry, not an independently linked wartime job. Do not infer anyone else's employer.",
         "Recover signed full V., appointment date and locality before linking any civilian work.",()),
    42: ("Sabina Feuer",233,(0,0),I,"Sabina Feuer / Feuer, Sabina; wartime archives and civil staff discovery",
         "No literal Army name. Similar-name wartime personal records do not prove a link to this OSS filing or any employment, and unrelated personal details were not retained.",
         "Use the signed first duty and independent date or locality to resolve identity; do not infer occupation from biographical context.",()),
    43: ("Solomon E Feuer",233,(1,0),I,"Solomon E. Feuer / Solomon Feuer; Archive discovery, Army and earlier work",
         "The one literal Army name does not record E. Uninitialed archival lead search does not uniquely connect the original to a workplace or unit.",
         "Verify full E., first assignment and a separately dated identity marker.",()),
    44: ("Albert J Feugas",233,(0,0),I,"Albert J. Feugas / Albert Feugas; French military and civilian archive discovery",
         "No literal Army name. French surname and given-name military discovery alone does not match the indexed J. independently or establish an earlier job.",
         "Check the signed name and nationality; compare a dated French or American posting plus a separate workplace.",()),
    45: ("Robert Edward Feulner",233,None,R,"Robert Edward Feulner / Robert E. Feulner; wartime and earlier occupational searches",
         "The complete given-name field is outside the literal census. Modern or other-middle-name leads do not establish a dated wartime appointment or prior job.",
         "Find signed full name, first appointment and a corroborated earlier locality. Retain both given names as printed.",()),
}


def build(db,comparison,census,started,completed):
    expected = CASES.keys() | {26,37}
    pin = ARMY_BULK_SHA256,ARMY_BULK_RECORDS
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    )!=(*pin,144) or datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Use the pinned page comparison and ordered review timestamps.")
    gap = select_gaps(db,page=144,limit=50)
    if {p["row_in_page"] for p in gap["people"]}!=expected or gap["people_matching"]!=len(expected):
        raise ValueError("Do not replace a later review or omit a page 144 case.")
    comparisons = {p["row"]:(p["comparison_basis"],len(p["matches"]))
                   for p in comparison["rows"] if p["page"]==144 and p["row"] in expected}
    if comparisons!={4:("exact_eight_digit",0),19:("seven_digit_zero_padded_lead",0)}:
        raise ValueError("Recheck the applicable comparison fields.")
    prior = dict((r,(adapter,outcome,n)) for r,adapter,outcome,n in db.execute("""
        SELECT s.source_row_number,a.source_adapter,a.outcome,a.sources_reviewed
        FROM source_records s JOIN person_source_links USING(source_record_id) JOIN research_attempts a USING(person_id)
        WHERE s.source_page=144 AND a.attempt_number=1
    """))
    if any(prior[r]!=("loc","candidate_found" if r in {3,28} else "no_result",0) for r in expected):
        raise ValueError("Recheck the discovery-only outcomes.")
    if db.execute("SELECT rank_raw FROM source_records WHERE source_page=144 AND source_row_number=26").fetchone()!=("Italian P",):
        raise ValueError("Do not interpret a changed Italian designation.")
    idx,army,*_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=144",
             archival_identifier="RG 226, Entry A1-224, Boxes 232–233",locator="Printed p. 144; protected fields withheld"),
        dict(army,key=P+"army",locator="Pinned literal name census and two applicable no-hit field comparisons on page 144"),
        source(P+"crimson","https://www.thecrimson.com/article/1940/12/5/fesler-to-coach-at-wesleyan-pthe/",
               "Fesler to Coach at Wesleyan",None,"The Harvard Crimson","1940-12-05",
               "Opening and penultimate paragraphs; report of Harvard coaching and announced move to Wesleyan",C),
        source(P+"shield-1947","https://www.pikearchive.org/wp-content/uploads/2017/11/PKA_SD_1947_DEC.pdf#page=48",
               "Wes Fesler coaching profile",None,"Shield and Diamond, Pi Kappa Alpha","1947-12",
               "Digital image 48, same paragraph sequence: Wesleyan coaching and leave to join OSS in 1944",C),
        source(P+"shield-1950","https://www.pikearchive.org/wp-content/uploads/2017/11/PKA_SD_1950_MAR.pdf#page=13",
               "Wes Fesler career recollection",None,"Shield and Diamond, Pi Kappa Alpha","1950-03",
               "Digital image 13, Wesleyan coaching followed by wartime OSS and later Princeton; same publisher as 1947 profile",C),
        source(P+"hall","https://www.cfbhall.com/inductees/wes-fesler-1954/",
               "Wesley Eugene Fesler",None,"College Football Hall of Fame",None,
               "Complete name and 1941–42 Wesleyan football coaching seasons",B),
        source(P+"gnosis","https://gnosis.aisi.gov.it/Gnosis/Rivista49.nsf/ServNavig/12",
               "Margot Hollis: il mistero di un nome","Giampaolo Rugarli","Gnosis, Italian intelligence service journal",None,
               "Biographical introduction: magnesium company at wartime mobilization, multiple directorships, departure after the 1943 armistice",B),
        dict(source(P+"padova","https://padovauniversitypress.it/system/files/download-count/attachments/2023-09/9788869381911.pdf#page=16",
                    "Inventario dei fondi archivistici CASREC",None,
                    "Centro di Ateneo per la storia della Resistenza e dell’età contemporanea, Università di Padova",None,
                    "Digital image 16 (provenance of the collection), and contents entry Carte Pietro Ferraro, printed p. 569",B),
             archival_identifier="CASREC, Carte Pietro Ferraro"),
        source(P+"venetica","https://edizioni.cierrenet.it/wp-content/uploads/2018/06/07-saggi-stagioni-del-mario.pdf#page=8",
               "Dal fascismo all’azionismo","Federico Bernardinello","Venetica, no. 20","2009",
               "Notes cite the published archive-based study of Pietro Ferraro’s OSS network; identity context only",C),
    ]
    orgs = [dict(supplied_organization(db,key,oid,name),key=P+key) for key,oid,name in (
        ("harvard","45ddf347-21c6-59f5-a8ae-517418adf941","Harvard University"),
        ("wesleyan","5c5be7ce-b123-5389-9904-e6eb76c98cfe","Wesleyan University"),
    )]
    orgs.append(dict(key=P+"magnesio",
        canonical_name="Società Italiana per il Magnesio e Leghe di Magnesio",
        historical_name="Società Italiana per il Magnesio e Leghe di Magnesio",organization_type="metals producer",
        sector="business_and_industry",city="Bolzano",country="Italy",
        normalization_notes="Historical name as written in Gnosis; legal form and modern successor not inferred. This is metallurgy, not petroleum."))
    outcomes = {}
    for row,(name,box,literal,status,_,note,step,refs) in CASES.items():
        counts = census["counts_by_printed_row"].get(str(row))
        actual = None if counts is None else (sum(counts.values()),counts.get("middle_agrees",0))
        if actual!=literal:
            raise ValueError(f"Recheck the literal-name count at 144/{row}.")
        outcomes[row] = (name,box,"candidate_found" if row in {3,28} else "in_progress",1,
                         "ambiguous" if status==I else "unresolved",status,None,note,f"Box {box}: {step}",
                         (("army",) if literal is not None else ())+refs,[])
    outcomes[26] = ("Pietro Ferraro",233,"in_progress",1,"probable",I,None,
        "The printed Pietro Ferraro has the unexpanded designation Italian P. The Padua papers and Italian historical accounts identify a Pietro Ferraro directing the Margot-Hollis OSS network, but the original supplies no signed rank, unit or other independent link. A same-name Army entry is not this corroboration.",
        "Box 233: verify the signed name and service duty against the Carte Pietro Ferraro. Check corporate records to separate his company role and other directorships.",
        ("army",),[
            result("magnesio","Società Italiana per il Magnesio e Leghe di Magnesio",
                   "Company delegate (probable identity match)","employment","medium",B,
                   "Held at the outbreak of World War II; departure reported after the September 1943 armistice",
                   "documented_prewar",
                   "The Italian historical profile names Pietro Ferraro as delegate of a Bolzano magnesium company when he was exempted from recall and reports that he left his civilian responsibilities after the armistice.",
                   "The business affiliation belongs to the historical candidate. The source also mentions other directorships, so neither a final single employer nor an immediate transfer to OSS is asserted.",
                   ("gnosis",),("index","padova","venetica"),field="named",location=("Bolzano",None,"Italy")),
        ])
    outcomes[37] = ("Wesley Eugen Fesler",233,"in_progress",1,"high_confidence","verified_employer_found",
        ["Wesley Eugene Fesler","Wes Fesler"],
        "The index prints Wesley Eugen Fesler. The Hall of Fame gives the unusual expanded name Wesley Eugene Fesler, and two dated fraternity accounts identify that college coach with wartime OSS. Contemporary Harvard reporting and separate institutional sports records substantiate the coaching sequence. Loren W. Fessler is a separate filing.",
        "Box 233: confirm the signed first OSS appointment and exact leave dates; distinguish football and other coaching seasons and the later Princeton job.",
        (),[
            result("wesleyan","Connecticut Wesleyan University","Athletics coach","employment","high",C,
                   "Wesleyan appointment announced in December 1940; football seasons 1941–42; OSS leave reported in 1944",
                   "explicit_immediate",
                   "The 1947 profile places Fesler at Wesleyan and reports leave in 1944 to join OSS in Washington, before the later Princeton appointment.",
                   "The source explicitly links leave from coaching to OSS. Harvard announced the move for 1941 and the Hall of Fame lists 1941 and 1942 football seasons; the 1947 profile gives 1942 for joining the staff. No exact leave day or termination date is supplied.",
                   ("shield-1947","crimson","hall"),("index","shield-1950"),immediate=True,last=True,field="named",
                   location=("Middletown","Connecticut","United States")),
            result("harvard","Harvard","Head basketball coach and assistant football coach","employment","high",C,
                   "1933 to the 1940–41 season; scheduled to leave in March 1941","documented_prewar",
                   "A December 1940 Harvard notice identifies Fesler as an established coach and reports that he was leaving for Wesleyan after the basketball season.",
                   "This is a separate earlier coaching job, not the employer he left to join OSS.",
                   ("crimson","shield-1950"),("index","hall"),start="1933",field="named",
                   location=("Cambridge","Massachusetts","United States")),
        ])
    bundle = assemble(db,started,completed,docs,orgs,outcomes,prefix=P,page=144,
                      reviewer="Before OSS: page 144 closeout with documented coaching and qualified Italian company history")
    for doc in bundle["sources"]:
        doc["access_date"] = "2026-12-01"
    for update,attempt in zip(bundle["person_updates"],bundle["research_attempts"],strict=True):
        row = int(attempt["key"].rsplit("-",1)[1])
        if row in CASES:
            attempt.update(query_text=f"Printed p. 144/{row}: {CASES[row][4]}; original and applicable Army comparison.",
                           rejection_reasons=CASES[row][5],query_variant_type="archival_and_identity_followup")
            update["archival_review_priority"] = "high" if CASES[row][3]==I else "medium"
        if row==37:
            attempt["rejection_reasons"] = "No later Princeton job was moved earlier; no exact leave date, OSS rank, or merging with Loren W. Fessler is inferred."
    return bundle


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                     args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
