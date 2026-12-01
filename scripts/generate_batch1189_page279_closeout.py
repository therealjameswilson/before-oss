"""Finish the first source reviews for page 279 without transferring namesakes' work."""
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
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1189-p279-close-"
OUT = ROOT / "research/evidence-page279-closeout_batch-1189_2026-12-01.json"
I, R = "needs_identity_review", "requires_archival_review"

# Source spelling, all literal military names and matching initials, status,
# review focus, adjudication, and the next discriminating record.
CASES = {
    2: ("Jean A Linsley", (0,0), R, "Jean A. Linsley / Jean Linsley; SP-6 and period civilian work",
         "The pin has no literal Army name. Official and civilian-period results do not identify an A. who held the indexed SP-6 grade and had a dated earlier job.",
         "Check complete A., the first signed appointment and an earlier work declaration."),
    3: ("Robert E Linsley", (3,0), I, "Robert E. Linsley / Robert Linsley; wartime identity and earlier job",
         "All three literal Army names have inconsistent middle initials; military archive and namesake results do not resolve E. An ungraded original cannot select a unit or employer.",
         "Check signed full E. and a separately documented first locality or assignment."),
    4: ("Roy H Lintner", (0,0), I, "Roy H. Lintner / Roy Lintner; 1940 occupation, Army and civilian sources",
         "No literal Army name. Differently initialized Lintners from military and occupation searches do not establish this H. or a dated job.",
         "Read the full H., confirm Lintner spelling and locate a dated pre-OSS appointment or work statement."),
    5: ("Page K Linton", (1,1), I, "Page K. Linton / Paige K. Linton; separate ungraded original",
         "The one matching Army literal name does not establish which original belongs to its occupational entry. This ungraded Page and the second-lieutenant Paige originals share a short protected field. The padded comparison returned no card. The third, separately filed Paige has a different printed field.",
         "Compare the three signed Box 455 originals, name spelling, initial field and any change-of-rank chronology. Do not transfer the driving category."),
    7: ("Paige K Linton", (0,0), I, "Paige K. Linton / Page K. Linton; second lieutenant versus ungraded filings",
         "The exact spelling has no literal Army name and the short field returned no padded result. This grade belongs to this original only. Page with shared short field and the other, ungraded Paige remain separately indexed.",
         "Compare the signed commission and the other two Box 455 dossiers before attributing an occupation or joining the profiles."),
    10: ("Rubye M Linville", (0,0), R, "Rubye M. Linville / Rubye Linville; unusual spelling and civilian chronology",
          "No literal Army name. The 2020 notice for Rubye Branon Linville gives a birth in 1929 and a different full pre-marriage identity; it does not link to the wartime M. original. Later retail work cannot be used.",
          "Verify the complete M., signed name and earliest wartime locality in the original dossier."),
    11: ("Barbara A Linz", (0,0), R, "Barbara A. Linz / Barbara Linz; CAF-3 and prewar civilian work",
          "No literal Army name. Modern publication hits and records for the city of Linz are not evidence for this CAF-3 person; no period occupational source corroborates A.",
          "Read signed full A., first CAF appointment and dates of previous employment."),
    12: ("Joseph Lipa", (2,0), I, "Joseph Lipa / Josef Lipa / Josef Lípa; US and Central European names",
          "Two literal Army names occur, but the uninitialized original gives no independent locality or unit to choose either one. Alternate-language military searches did not resolve employer or service order.",
          "Find the signed full name and any documented nationality, spelling, or initial assignment; then compare dated work."),
    13: ("Nicholas F Lipanovich", (0,0), I, "Nicholas F. Lipanovich / Nicholas Lipanovich; June 1944 microfilm cross-reference",
          "No literal Army name. The director's microfilm list includes a matching initialized name in the mentioned-person column of a June 1944 report. That corroborates the wartime lead but does not say what he did, establish a transfer, or identify an earlier employer.",
          "Request the June 19, 1944 report referenced on image 173 and the signed Box 456 identity and work statement."),
    15: ("Linne M Lippert", (0,0), R, "Linne M. Lippert / Linne Lippert; spelling, directory and prior work",
          "There is no literal Army name and surname/directories without the distinctive given name and M. do not corroborate the original or an earlier occupation.",
          "Confirm the letter order in Linne and complete M., then pursue dated work from the first locality."),
    18: ("Irving Lippman", (3,0), I, "Irving Lippman / Irving Isadore Lippman; Army PFC and motion-picture leads",
          "There are three literal Army names. The original's printed field is rounded scientific notation, not a full matchable identifier. Museum photography credit and the Los Angeles obituary document a namesake career but do not link it to the indexed PFC. Checking a surfaced award image did not corroborate the name.",
          "Get the original unrounded field, signed first unit and independent workplace corroboration before adopting photography or studio work."),
    19: ("Olaf L Lippman", (0,0), I, "Olaf L. Lippman / Olav Lippmann; Allied major and Scandinavian records",
          "No literal Army name. Scandinavian biographical or military surname leads use other initials or given names; no record establishes this L., nationality, first unit or earlier employer.",
          "Verify the Allied service, complete L. and signed name before seeking a national military or civil file."),
    20: ("James W Lipscomb", (35,7), I, "James W. Lipscomb; S SGT, exact field and contemporaneous Army rosters",
          "The exact comparison returned no card; seven of 35 literal Army names agree on W. Army orders, rosters and regional sources with a James Lipscomb do not independently resolve this W., grade and immediate predecessor.",
          "Get signed complete W., unit and protected field from the dossier; require another independent marker before adopting an earlier occupation."),
    21: ("Walter A Lipscomb", (3,0), R, "Walter A. Lipscomb; CAF-11 versus Army and later professional names",
          "None of three literal Army names corroborates A. The civilian grade cannot identify trade, institution, or civilian appointment date; focused work and roster searches leave these unresolved.",
          "Read full A. and dated hiring or transfer form; seek the previous organization independently."),
    22: ("Alexander S Lipsett", (0,0), "occupation_only_found", "Alexander S. Lipsett; copyright, Labor Section files and Bureau chronology",
          "The distinctive initialized name matches the OSS personnel index, Labor Section finding aid, and 1941 copyright entry. NARA names the Bureau role in the wartime window. It does not say that the role began before OSS reporting. No employment by the book's publisher is inferred.",
          "Request WN 15159 and WN 14931 and signed Box 456 appointments; establish date the Bureau role began, whether it overlapped reporting, and whether the role was paid."),
    25: ("Mario A Lisella", (1,1), I, "Mario A. Lisella; first lieutenant, early work and wartime records",
          "The short field returned no padded match and one literal Army entry matches A. Informal service or genealogical mentions are not independent documentary confirmation or dated work evidence.",
          "Compare full A., initial posting and signed protected field; use a contemporary service or work record before assigning employer."),
    27: ("Raymond E Lisle", (0,0), "documented_prewar_employer_found", "Raymond E. Lisle / Raymond Everett Lisle; City College and Navy chronology",
          "The State Department biographical record agrees with the distinctive initialized name and overseas Navy lieutenant commander rank. It provides independently dated Navy service and City College teaching; the period cited for teaching overlaps wartime service. Brooklyn Law School records support only the later 1946 appointment.",
          "Get the effective first OSS order and City College employment or leave records. Verify any intervening service and do not presume a last civilian appointment date."),
    28: ("Ralph Liss", (1,0), I, "Ralph Liss / Ralph Lis; wartime name and civilians in period sources",
          "One literal Army name is not enough for the ungraded original. Literature about intelligence and period film or regional work contains namesake or adjacent entries without a matching unit, locality or signed work link.",
          "Read signed spelling and locality, then match a dated unit or institution independently."),
    33: ("Joseph G Litalten", (0,0), I, "Joseph G. Litalten / Litalien / Litaten; original spelling and service",
          "The original prints Litalten. No literal Army name and no padded match; alternate surnames were discovery variants only. None establishes a signed spelling or earlier affiliation.",
          "Verify the printed middle and terminal letters against the signed dossier and a separately dated civil or military source."),
    36: ("Ann S Little", (0,0), R, "Ann S. Little / Anne S. Little; exact CAF-5 work search",
          "No literal Army name. Search results for Ann Little and Anne Little lack a specific middle name, corroborated locality and dated employer for the indexed CAF-5 person.",
          "Get signed full S., first wartime office and previous work declaration before choosing a candidate."),
    37: ("Clyde T Little", (10,2), I, "Clyde T. Little; WWII service, prior occupation and namesake profiles",
          "Two of ten literal Army names match T. Military and regional sources do not narrow them to the ungraded original or establish a date-bounded employer.",
          "Require full T. and two separate unit, place, or employer markers before using either Army name."),
    39: ("Harry W Little", (21,1), I, "Harry W. Little; lieutenant colonel, Army service and earlier work",
          "One of 21 literal Army names matches W. The short field returned no padded result. Wartime grade and an initialized entry alone cannot establish identity or employment.",
          "Confirm full W., initial assignment and protected field with signed orders; locate independent work corroboration."),
    40: ("Herbert S Little", (10,0), I, "Herbert S. Little; lieutenant colonel and officer roster chronology",
          "None of ten literal Army names corroborates S. The short field returned no padded result, and period military results do not resolve the rank or earlier work of this original.",
          "Verify full S., field and grade progression separately from the adjacent Little filings."),
    41: ("Mary W Little", (4,0), R, "Mary W. Little / Mary Little; CAF-5, directory and earlier work",
          "None of four literal Army names agrees on W. Local records and uninitialized names do not identify the first CAF appointment or a pre-OSS employer.",
          "Verify signed full W., first civil office and a dated independent workplace; do not transfer Ann Little's grade context."),
    43: ("Sidney W Little", (4,0), I, "Sidney W. Little; officer original versus architect and education leads",
          "All four literal Army names have other middle initials and the short field returned no padded match. Architectural leads and the institutional account of a later Oregon dean do not establish the indexed major's wartime identity.",
          "Verify signed complete W., branch and earlier city from first orders before using architectural work or teaching."),
    46: ("Joseph N Littlefield", (1,1), I, "Joseph N. Littlefield; Captain and exact Army comparison",
          "The exact field returned no card. The one literal military name agrees on N.; roster and war-service searches do not independently verify the indexed captain or a named pre-OSS employer.",
          "Review signed full N., commission and first wartime assignment, then cross-check independent period work sources."),
}


def validate(db, comparison, census):
    pin = ARMY_BULK_SHA256, ARMY_BULK_RECORDS
    if (comparison["payload_sha256"],comparison["source_records_scanned"]) != pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    ) != (*pin,279):
        raise ValueError("Recheck the pinned Army comparison and name census.")
    pending = {row for row, in db.execute("""
        SELECT s.source_row_number FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=279 AND p.research_status='not_started'
    """)}
    if pending != CASES.keys():
        raise ValueError("Recheck the page 279 first-review population.")
    for row, (_, counts, *_) in CASES.items():
        v = census["counts_by_printed_row"][str(row)]
        if (sum(v.values()),v.get("middle_agrees",0)) != counts:
            raise ValueError(f"Recheck namesake totals at 279/{row}.")
    exact, short = "exact_eight_digit", "seven_digit_zero_padded_lead"
    if {(r["row"],r["comparison_basis"],r["shared_identifier"],len(r["matches"]))
        for r in comparison["rows"] if r["page"] == 279 and r["row"] in pending} != {
        (5,short,True,0),(7,short,True,0),(20,exact,False,0),(25,short,False,0),(33,short,False,0),
        (39,short,False,0),(40,short,False,0),(43,short,False,0),(46,exact,False,0)
    }:
        raise ValueError("Recheck exact and short-field nonhits.")
    pair = db.execute("""
        SELECT s.source_row_number,s.box_number,p.person_id FROM source_records s
        JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.source_page=279 AND p.possible_duplicate_group='p279-page-paige-k-linton-b620' ORDER BY 1
    """).fetchall()
    if [r[:2] for r in pair] != [(5,455),(6,455),(7,455)] or len({r[2] for r in pair}) != 3:
        raise ValueError("Preserve the three separate Linton originals.")


def build(db, comparison, census, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    validate(db, comparison, census)
    idx, army, *_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=279",
             archival_identifier="RG 226, Entry A1-224, Boxes 455–457",locator="Printed p. 279; protected fields withheld"),
        dict(army,key=P+"army",locator="Literal names and selected exact and padded nonhits; neither name matches nor nonhits alone establish career"),
        source(P+"linville","https://www.hayworth-miller.com/obituaries/rubye-linville","Rubye Linville obituary",None,
               "Hayworth-Miller Funeral Homes","2020-04-03","Opening biography; differently identified namesake and chronology",C),
        source(P+"lippman","https://www.moma.org/artists/63028-irving-lippman","Irving Lippman",None,
               "The Museum of Modern Art",None,"Artist record; occupational lead without Army or OSS identity link",B),
        dict(source(P+"microfilm","https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/directors-microfilm-roll-list.pdf#page=173",
                    "Director’s Office microfilm roll list",None,"National Archives and Records Administration",None,
                    "Image 173, mentioned-person column, Van Beuren to M. Mook, 19 June 1944",A),
             archival_identifier="RG 226, Director’s Office microfilm"),
        dict(source(P+"lipsett-bureau","https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/entry-210.pdf#page=131",
                    "Records of the Office of Strategic Services, Entry 210",
                    "National Archives and Records Administration","National Archives and Records Administration",None,
                    "PDF images 129 and 131: Bureau title, June 1942 correspondence, and 1942–44 files",A),
             archival_identifier="RG 226, Entry 210, WN 15159 and WN 14931"),
        dict(source(P+"copyright","https://upload.wikimedia.org/wikipedia/commons/6/6d/Catalog_of_Copyright_Entries_1941_Books_New_Series_Vol_38_Pt_1_%28IA_catalogofcopyri38lib%29.pdf#page=84",
                    "Catalog of Copyright Entries, 1941: Books, New Series, Volume 38",
                    "U.S. Copyright Office","Library of Congress, Copyright Office; digitized scan","1941",
                    "PDF image 84, Lipsett entry; February 6, 1941 copyright, not employment by the publisher",A),
             archival_identifier="U.S. Copyright Office registration A 150081"),
        dict(source(P+"lisle","https://www.nixonlibrary.gov/sites/default/files/virtuallibrary/documents/whsfreturned/WHSF_Box_20/WHSF20-09.pdf#page=29",
                    "State Department biographical record: Raymond Everett Lisle","U.S. Department of State",
                    "Richard Nixon Presidential Library and Museum",None,
                    "PDF image 29; career entry lists C.C.N.Y. history teaching 1930–48 and overseas Navy service 1941–45",A),
             archival_identifier="White House Special Files, Box 20, Folder 9"),
        source(P+"brooklyn","https://brooklynworks.brooklaw.edu/bjil/vol3/iss2/1",
               "Tributes to Dean Raymond E. Lisle","William P. Rogers and Jerome Prince","Brooklyn Journal of International Law","1977",
               "Tribute lists Brooklyn Law School faculty service 1946–48; later work only",B),
        source(P+"oregon","https://scholarsbank.uoregon.edu/server/api/core/bitstreams/cdf5ccdf-a1c6-4b2a-82db-2e0be4c47ab4/content#page=66",
               "Oregon Quarterly: historical timeline",None,"University of Oregon Libraries",None,
               "PDF image 66: 1951 entry for dean Sidney Little; does not document a wartime identity match",B),
    ]
    known = {
        "ccny":("712fb18c-4920-5bec-ba7f-c4736c829bb7","City College of New York"),
        "navy":("3960fa8e-a551-56cf-8305-b2b9e4961b9d","United States Navy"),
    }
    orgs = [dict(supplied_organization(db,k,*v),key=P+k) for k,v in known.items()]
    orgs.append(dict(key=P+"bureau",canonical_name="Public and Labor Relations Service Bureau",
                     historical_name="Public and Labor Relations Service Bureau",organization_type="labor relations bureau",
                     sector="unknown",normalization_notes="Title follows NARA. Legal form, precise location and employment terms have not been verified."))
    refs = {10:("linville",),13:("microfilm",),18:("lippman",),22:("lipsett-bureau","copyright"),
            27:("lisle","brooklyn"),43:("oregon",)}
    claims = {
        22: [
            result(None,None,"Author","unknown","high",A,"Copyright registration dated February 6, 1941",
                   "documented_prewar","The U.S. Copyright Office credits Alexander S. Lipsett with Famine Stalks Europe, registered in 1941.",
                   "The contemporary entry supports authorship before the located June 1942 correspondence. Registration is not an employment contract; Craft Union Publishers is not listed as his employer.",
                   ("copyright",),("lipsett-bureau","index")),
            result("bureau","Public and Labor Relations Service Bureau","Executive director","professional_affiliation","medium",A,
                   "Referenced in records dated approximately June 1942 to December 1944","temporal_relation_uncertain",
                   "The National Archives finding aid identifies Alexander S. Lipsett as executive director of the Public and Labor Relations Service Bureau.",
                   "The file window overlaps OSS reporting; it supplies no beginning date or employment terms. The title is not evidence of the last civilian or immediate pre-OSS role.",
                   ("lipsett-bureau",),("index",)),
        ],
        27: [
            result("ccny","C.C.N.Y.","History instructor","employment","high",A,
                   "Biographical record lists the appointment as 1930–1948; actual classroom service during the war not established",
                   "documented_prewar","The State Department career record dates Raymond Everett Lisle’s City College of New York history teaching to 1930–1948.",
                   "The appointment begins before the recorded Navy service. No start or end of possible leave or last civilian workday is reported.",
                   ("lisle",),("brooklyn","index"),start="1930",end="1948",field="named",location=("New York","New York","United States")),
            result("navy","U.S. Navy","Naval officer","military_assignment","high",A,
                   "Navy service 1941–1945; lieutenant commander and overseas duty listed",
                   "documented_prewar","The State Department lists U.S. Navy service for Raymond Everett Lisle in 1941–1945, with overseas duty and lieutenant commander rank.",
                   "The service began before OSS existed. The record does not give his rank at entry, dates of first OSS duty, or an immediate transfer.",
                   ("lisle",),("index",),start="1941",end="1945"),
        ],
    }
    outcomes = {}
    for row,(name,_,status,_,reason,action) in CASES.items():
        box = 455 if row <= 7 else 456 if row <= 28 else 457
        identity = "high_confidence" if row in {22,27} else "probable" if row == 13 else (
            "unresolved" if status == R else "ambiguous")
        outcomes[row] = (name,box,"not_started",0,identity,status,{27:["Raymond Everett Lisle"]}.get(row),
                         reason,f"Box {box}: {action}",("army",)+refs.get(row,()),claims.get(row,[]))
    b = assemble(db,started,completed,docs,orgs,outcomes,prefix=P,page=279,
                 reviewer="Before OSS: page 279 individual reviews, period copyright, State Department register, and archival context")
    for d in b["sources"]:
        d["access_date"] = "2026-12-01"
    for a in b["research_attempts"]:
        row = int(a["key"].rsplit("-",1)[1])
        _,_,_,query,reason,_ = CASES[row]
        a.update(query_text=f"Printed p. 279/{row}: {query}; exact-name OSS/NARA and available CIA or institutional discovery; Army census where applicable.",
                 rejection_reasons=reason,query_variant_type="archival_research_and_disambiguation")
    return b


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("database","comparison","name-census"):
        parser.add_argument("--"+key,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                       args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
