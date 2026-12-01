"""Page 138 opening: documentary careers and exact Army field decisions."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import ARMY, RESERVE, Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps


PAGE, DATE, P = 138, "2026-12-01", "b1245-p138-open-"
REVIEWER = "Before OSS: page 138 opening, primary-source identity and occupation checks"
OUT = ROOT / "research/evidence-page138-opening_batch-1245_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1245_page138_opening.csv"
W, I, R, F = "in_progress", "needs_identity_review", "requires_archival_review", "candidate_found"
ARMY_CASES = {
    6: Case("Joseph E Eskell", 223, "200341", "138", occupation="Stock clerks", image=171),
    8: Case("William B Eskridge", 223, "070443", "999", alignment="middle_disagreement",
            extra="Eight literal Army records share surname and first name; none gives B."),
    12: Case("Robert G Espie", 223, "030443", "028", alignment="name_conflict",
             extra="The distinct single literal Army Espie search result has a different middle; it is not an independent confirmation."),
    14: Case("Joseph R Esposito", 223, "260443", "794", alignment="name_conflict",
             extra="One literal R. among 80 first-and-last-name records is a separate lead, not a resolution of this field collision."),
    15: Case("Edward L Essex", 223, "110344", "118", occupation="General industry clerks", image=171),
    16: Case("David J Esslinger", 223, "200742", "475", layout=RESERVE, occupation="Machinists", image=173),
    17: Case("William B Esslinger", 223, "201042", "599", occupation="Foremen, not elsewhere classified", image=175),
    18: Case("Lyle Estelle", 223, "180742", "038", alignment="name_conflict"),
    19: Case("Charles F Esterby", 223, "040343", "757", occupation="Cleaning occupations, apparel and other articles", image=176),
    23: Case("Jerry J Estes", 223, "160146", "345",
             extra="This is a January 1946 record with the indexed technical-sergeant grade. It supplies neither first entry nor a prior civilian occupation."),
    32: Case("Arvin F Ethridge", 223, "050641", "484", alignment="name_conflict",
             extra="The separate literal F. card is a lead only; the index field does not identify it."),
    37: Case("Raymond J Ettleson", 224, "051142", "061", layout=RESERVE, alignment="name_conflict",
             extra="No literal Ettleson Army name result. The field collision does not identify an earlier occupation."),
    38: Case("Pierre H Ettlinger", 224, "060743", "001", occupation="Accountants and auditors", image=170),
    43: Case("John R Eustace", 224, "240940", "999",
             extra="The 1940 card confirms Army entry; the non-specific civilian code does not establish work or lack of work."),
}
EXPECTED_CENSUS = {
    2: {}, 3: {}, 4: {}, 5: {"middle_agrees": 1}, 7: {"middle_agrees": 1}, 9: {"index_lacks_middle": 1},
    10: {}, 11: {}, 20: {}, 26: {}, 27: {}, 42: {}, 46: {"index_lacks_middle": 7},
}
# The supplied census enumerates these compound or missing given names as empty
# rows. They do not have a literal prefix under the reusable exact-page helper.
NO_LITERAL_PREFIX = {"2", "20", "26", "27"}


def documentary(db, started, completed):
    rows = [
        ("academy", "https://cdn.ymaws.com/www.medievalacademy.org/resource/resmgr/pdfs/maa_first-year_member_list.pdf#page=187",
         "First-Year Members of the Medieval Academy of America", None, "Medieval Academy of America", None,
         "Allan Evans entry, PDF image 187; Harvard appointments, editorial service and Huntington research", B),
        ("ahr", "https://doi.org/10.1093/ahr/45.3.618",
         "Review of Guglielmo Cassinese, 1190–1192", "Allan Evans", "The American Historical Review / Oxford University Press", "1940-04",
         "Vol. 45 no. 3, pp. 618–619; review byline identifies Huntington Library", C),
        ("oss-evans", "https://s3.amazonaws.com/cul-hydra/nur/nur01486/pdfs/nur01486.pdf#page=1",
         "OSS memorandum to the Director, 23 June 1945", "Office of Strategic Services", "Cornell University Library, Donovan Nuremberg Trials Collection", "1945-06-23",
         "Image 1; distribution lists Allan Evans, Research & Analysis", A),
        ("aag", "https://www.aag.org/memorial/edward-b-espenshade-jr/",
         "Edward B. Espenshade Jr.", None, "American Association of Geographers", "2008",
         "Memorial adapted from AAG Newsletter 43(4), p. 19; prewar geology and map curation; Army Map Service and later appointment", B),
        ("esperon-1953", "https://www.digifind-it.com/elizabeth/data/newspapers/Daily%20Journal/dj1936-1965/1953/1953-03-31.pdf#page=15",
         "Rahwayan Leaves for Manila Post", None, "The Daily Journal, Elizabeth, New Jersey", "1953-03-31",
         "Image 15; Eastman Kodak position and undated earlier association do not establish a pre-OSS job", C),
        ("esterline-cia", "https://nsarchive.gwu.edu/sites/default/files/2025-10/part%202-ocr.pdf#page=151",
         "Inspector General’s Survey of the Cuban Operation, supporting materials", "Central Intelligence Agency",
         "National Security Archive, George Washington University", None,
         "Image 151, printed p. 6; Jacob D. Esterline biography, 20 months of OSS service and wartime captain grade", A),
        ("esway-film", "https://www.cinematheque.fr/film/47482.html",
         "Quartier latin (1939)", None, "La Cinémathèque française", None,
         "Direction credit for Alexandre Esway; does not identify the OSS filing", B),
        ("escoute", "https://www.resistance-brest.net/IMG/pdf/infiltrations_en_francedec2024.pdf#page=118",
         "Historique 2ième GM: Infiltrations en France, rev. 110", "Pierre Tillet", "Résistance Brest", "2024-12-31",
         "Image 118; 27 January 1944, Maurice Escoute and French archival file leads", C),
        ("qst", "https://www.worldradiohistory.com/Archive-DX/QST/30s/QST-1936-11.pdf#page=51",
         "WCFT—Yacht Yankee", None, "QST / American Radio Relay League", "1936-11",
         "PDF image 51; same-name radio operator and amateur call sign", C),
        ("eurich-calls", "https://leehite.org/callbooks/Spring_1936_Radio_Amateur_Callbook.pdf#page=138",
         "Radio Amateur Call Book Magazine, Spring 1936", None, "Radio Amateur Call Book Magazine", "1936",
         "PDF image 138, printed p. 29 of section; same name and QST call sign", C),
        ("eurich-fsj", "https://afsa.org/sites/default/files/fsj-1950-04-april.pdf#page=40",
         "The Foreign Service Journal, April 1950", None, "American Foreign Service Association", "1950-04",
         "Image 40; later posting, not evidence of wartime or prewar employment", B),
        ("escowitz-va-transcription", "https://www.interment.net/united-states/new-york/suffolk-county/babylon/long-island-national-cemetery/records.php?page=952",
         "Long Island National Cemetery, combined transcription, p. 952", None, "Interment.net", None,
         "Nathan Escowitz, WWII Army corporal; secondary transcription used only for identity follow-up", "D_correlative_or_secondary"),
    ]
    docs = [source(P+k,*args) for k,*args in rows]
    orgs = [
        dict(supplied_organization(db,"harvard","45ddf347-21c6-59f5-a8ae-517418adf941","Harvard University"),key=P+"harvard"),
        organization(P+"huntington","The Huntington Library","research library",
                     city="San Marino",state_or_region="California",aliases=["Huntington Library"],
                     normalization_notes="Names the historical research library where the source places Evans; not a separate modern employer."),
        organization(P+"academy-org","Medieval Academy of America","learned society",
                     city="Cambridge",state_or_region="Massachusetts",aliases=["Medieval Academy"],
                     normalization_notes="Speculum is the Academy’s journal; the editorial role does not establish separate payroll."),
    ]
    holds = {
        2: ("Aspirant Mauri Escoute",223,I,
            "The printed name field says Aspirant Mauri. A compiled archival chronology identifies a French Maurice Escoute in a January 1944 wartime role and cites French dossiers. It does not independently give the exact printed grade or a date of association with OSS.",
            "Compare the signed first name and grade with SHD GR 16 P 210983 and the French network dossier; date any prior posting separately from the OSS index.", ("escoute",)),
        3: ("Nathan Escowitz",223,I,
            "The protected index field yielded no Army match and there was no literal Army name result. A secondary cemetery transcription gives a same-name WWII Army corporal; it does not securely match the unranked index entry or establish an earlier role.",
            "Read the original signed service and first assignment evidence before matching the cemetery entry or attributing civilian work.", ("escowitz-va-transcription",)),
        4: ("Robert M Esguenazi",223,R,
            "No literal Army card or corroborated earlier appointment. The suggested NARA directors’ file list page did not contain the surname when checked; a search hit alone is not a dossier.",
            "Check the signed spelling and full M., earlier locality, and dated civilian or military duty before accepting any alternate spelling.", ()),
        5: ("Floyd H Eshleman",223,I,
            "One literal Army card agrees on the middle initial, but the original OSS row has no protected field or grade. No independently dated posting securely corroborates an attribution.",
            "Compare the signed H. and location or first unit with the literal Army candidate before attaching a civilian category.", ()),
        7: ("Hugo N Eskildson Jr.",223,I,
            "There is one literal Army name candidate with N. The unnumbered OSS filing explicitly says Jr.; the town or dated military records have not corroborated the proposed crosswalk independently.",
            "Verify the signed Jr. suffix and a dated posting or locality before attributing the distinctive same-name Army result.", ()),
        9: ("Pedro Espada",223,I,
            "The French-indexed sous-lieutenant is not identified by the uninitialed same-name Army card. Distinct military jurisdictions and variant names require direct linkage.",
            "Locate the signed French rank, full family names and earliest unit or civilian appointment; do not import the American card without crosswalk.", ()),
        10: ("Edward B Espenshade",223,I,
             "The American Association of Geographers describes Edward B. Espenshade Jr.’s Illinois Geological Survey and University of Chicago work before Army mapping. The unnumbered OSS index omits Jr.; the source describes Army assignments but does not say that he worked for or was seconded to OSS.",
             "Compare the signed suffix and Army Map Service or Corps of Engineers assignment with the OSS dossier. If linked, verify dated Illinois and Chicago appointments.", ("aag",)),
        11: ("Richard A Esperon",223,I,
             "The 1953 newspaper identifies the same full name and a later Eastman Kodak role, with an indefinite earlier association. No line establishes that the company employed the indexed Richard before joining OSS.",
             "Find a dated wartime roster crosswalk and a pre-entry directory or Kodak appointment record; do not backdate the 1953 role.", ("esperon-1953",)),
        20: ("Jacob David Esterline",223,R,
             "The CIA profile identifies a distinctive Jacob D. Esterline and records wartime OSS service with captain’s grade. No card matches the exploratory padded field, and the compound printed given name does not qualify for the literal census. Secondary expansions of D. do not override David as printed.",
             "Obtain the full signed name and first Army assignment before Burma, and a dated prior civilian or student record. The later CIA profile does not document his prior work.", ("esterline-cia",)),
        26: ("Alexander Ezr Esway",223,I,
             "The original reads Alexander Ezr. A French film archive documents a 1939 direction credit for Alexandre Esway but does not give that middle element or independently identify the OSS filing.",
             "Compare the signed full first and middle names with film records and a dated wartime appointment before attaching an employer, credit or alias.", ("esway-film",)),
        27: ("* Etenne",223,R,
             "The original reads Etenne and puts an asterisk in the first-name field. Neither Étienne nor any given name can be adopted from independent evidence. The printed asterisk is not a person’s forename.",
             "Read the folder label, signed name and attachment list; test Étienne only as a search variant after establishing a distinct identifier.", ()),
    }
    cases = {
        r: (name,box,W,1,("high_confidence" if r==20 else "ambiguous" if state==I else "unresolved"),
            state,None,match,f"Box {box}: {follow}",("army",*refs),[])
        for r,(name,box,state,match,follow,refs) in holds.items()
    }
    cases[42] = ("Alan R Eurich",224,W,1,"probable","occupation_only_found",None,
        "QST and a contemporary call book independently join this distinctive full name and amateur call sign; the postwar foreign-service journal gives the same name. The unnumbered OSS record has no call sign, dated station or first assignment.",
        "Box 224: verify wartime communications assignment and match its signed full name and call sign. Check the ship papers for the voyage dates and terms; a crew role does not prove paid employment.",
        ("qst","eurich-calls","eurich-fsj","army"),[
            result(None,None,"Radio operator aboard the schooner Yankee (reported departure)","unknown","medium",C,
                   "November 1936 sailing announcement; service duration and compensation unknown","documented_prewar",
                   "QST reported that Alan R. Eurich was to sail from Gloucester as the schooner Yankee’s radio operator.",
                   "This is a published announcement of the 1936 role, not proof of a completed voyage or a named civilian employer. The attribution to the OSS listing remains qualified.",
                   ("qst",),("eurich-calls",)),
        ])
    cases[46] = ("Allan Evans",224,W,1,"high_confidence","documented_prewar_employer_found",["Percy Allan Evans"],
        "The Academy identifies the historian Allan Evans, born Percy Allan Evans, as a civilian wartime OSS researcher. His dated Huntington byline and the June 1945 OSS Research & Analysis distribution corroborate the institutional and wartime sides of the identified career.",
        "Box 224: seek his signed appointment record and 1941–42 correspondence. Distinguish the Coordinator of Information and OSS dates and verify Huntington payroll/end date before marking the immediate or last civilian employer.",
        ("academy","ahr","oss-evans","army"),[
            result("harvard","Harvard University","Teaching German and history","employment","high",B,
                   "Taught before leaving Harvard by 1938; appointment start not established here","documented_prewar",
                   "Allan Evans taught German and history at Harvard before he moved to Huntington Library research.",
                   "The institutional entry distinguishes his teaching from his earlier Harvard degrees; 1920 was the start of study, not teaching.",
                   ("academy",),("oss-evans",),field="named",location=("Cambridge","Massachusetts","United States")),
            result("academy-org","Speculum","Assistant managing editor and assistant editor","professional_affiliation","high",B,
                   "Year-only editorial roles, 1931–1936 and 1936–1938","documented_prewar",
                   "Evans was assistant managing editor of Speculum in 1931–1936 and assistant editor in 1936–1938.",
                   "The Academy confirms editorial appointments. This does not establish a separate salary or that it employed him immediately before OSS.",
                   ("academy",),("oss-evans",),start="1931",end="1938",location=("Cambridge","Massachusetts","United States")),
            result("huntington","Huntington Library","Researcher in medieval economic history","employment","high",B,
                   "Move described by 1938; dated 1940 affiliation; end date not confirmed","documented_prewar",
                   "Allan Evans worked as a researcher at the Huntington Library; a review from April 1940 identifies him with the library.",
                   "The Academy recounts the later wartime move but dates the London office to May 1942, before formal OSS establishment. Neither the Huntington departure nor a possible intervening appointment is documented precisely enough to label this immediate or last.",
                   ("academy","ahr"),("oss-evans",),field="named",location=("San Marino","California","United States")),
        ])
    return assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)


def build(db, comparison, census, started, completed):
    pending = select_gaps(db,page=PAGE,limit=46)
    if pending["people_matching"]!=46 or {x["row_in_page"] for x in pending["people"]}!=set(range(1,47)):
        raise ValueError("Recheck the full 46-profile starting boundary.")
    for row, counts in EXPECTED_CENSUS.items():
        if census["counts_by_printed_row"].get(str(row),{})!=counts:
            raise ValueError(f"Recheck literal Army count at {PAGE}/{row}.")
    literal_only = dict(census, counts_by_printed_row={
        k: v for k, v in census["counts_by_printed_row"].items() if k not in NO_LITERAL_PREFIX
    })
    b, decisions = build_exact_page(db,comparison=comparison,census=literal_only,page=PAGE,prefix=P,cases=ARMY_CASES,
        reviewer=REVIEWER,access_date=DATE,started=started,completed=completed,review_after_loc_discovery=True)
    extra = documentary(db,started,completed)
    for key, value in extra.items():
        if isinstance(value,list):
            b.setdefault(key, []).extend(value)
    for d in b["sources"]:
        d["access_date"] = DATE
    for attempt in b["research_attempts"]:
        if attempt["key"] == P+"attempt-43":
            attempt["last_error_redacted"] = "Two saved newspaper pages could not be opened in this pass and were not counted as inspected."
    if (len(b["research_attempts"]),len(b["claims"]),len(decisions))!=(27,10,14):
        raise ValueError("Recheck first inspections, claim count and Army dispositions.")
    return b, decisions


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        cli.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        cli.add_argument("--"+flag,required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b, decisions=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                          args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",k,s,m,REVIEWER,b["bundle_version"]) for k,s,m in decisions)
