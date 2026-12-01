"""Finish the first reviews on page 280 with dated, distinguishable career evidence."""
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

P = "b1190-p280-close-"
OUT = ROOT / "research/evidence-page280-closeout_batch-1190_2026-12-01.json"
I, R, O = "needs_identity_review", "requires_archival_review", "occupation_only_found"

# Printed name, literal Army names and matching initials, outcome, search focus,
# reviewed result and the next document needed. Search aliases do not rename rows.
CASES = {
    1: ("Louise B Littlefield",(0,0),R,"Louise B. Littlefield; CAF-5, 1940 directory and civilian employment",
        "No literal Army name. Period Littlefield entries and occupation leads do not support the complete B. or link a dated job to the CAF-5 filing.",
        "Check complete B., signed first wartime appointment and a prior-work declaration."),
    2: ("Macka Littman",(0,0),I,"Macka Littman / Macka Littmann; distinctive spelling and CAF-11",
        "The original prints Macka. No literal Army name or independent period employment source matches this spelling and grade. Alternatives are search aliases only.",
        "Verify the written civilian name and first hiring office before assigning any namesake's work."),
    5: ("Adolf Lium",(1,0),I,"Adolf Lium / Adolf J. Lium / Adolf J. Livim; two separately indexed second lieutenants",
        "The literal Army name count is one, but the protected exact comparison returned no card. The FCCJ article identifies Adolf J. Lium in wartime OSS service without first-duty or earlier work dates. It is not a signed link to both index filings.",
        "Compare both signed lieutenant records and the effective appointment, written surname and any intervening service before merging or assigning earlier work."),
    6: ("Josephine L Livermore",(0,0),R,"Josephine L. Livermore; CAF-3 and earlier civilian work",
        "No literal Army name and no independently dated workplace for this initialized civilian filing. The other Livermore profiles do not establish her appointment or employment.",
        "Check signed full L., hiring office and an earlier work record independently of the other dossiers."),
    7: ("Russell B Livermore",(1,0),O,"Russell Blake Livermore; New York law, legislature and Army aviation",
        "The NPS history names the indexed colonel and places his New York legal work before the war. Dartmouth independently confirms the full name, colonel rank and OSS service and dates his Assembly service. One differently initialized Army name and a padded nonhit do not contradict the documentary match.",
        "Request the signed work and military chronology. Identify the actual prewar law firm and first date of assignment instead of treating work with Donovan or a later board affiliation as a named employer."),
    9: ("Adolf J Livim",(0,0),I,"Adolf J. Livim / Adolf J. Lium; printed Livim and earlier work",
        "There is no literal Army name for Livim. The same given name, rank and similar surname create a lead to Adolf J. Lium, not a verified variant or a link between signed records. The two originals remain separate.",
        "Verify the signed surname and J., dates, and assignment against the distinct Adolf Lium original."),
    11: ("Charles D Livingston",(42,3),I,"Charles D. Livingston; earlier occupation and independently corroborated identity",
         "Three of 42 literal Army names agree on D.; the short field returned no padded hit. Military and period Livingston sources do not establish this original's first assignment or a dated job.",
         "Read signed full D., first locality and a second independent service or employment marker."),
    12: ("Earl J Livingston Jr.",(11,0),I,"Earl J. Livingston Jr.; middle name and Jr. suffix in period records",
         "None of eleven literal Army names corroborates J. Available candidate occupation and roster results do not match both the initialized name and suffix to a dated institution.",
         "Verify the full J. and signed suffix, then locate a separately dated civilian or military role."),
    14: ("Johnston R Livingston",(0,0),I,"Johnston R. Livingston / Johnston Livingston; Army commission and earlier job",
         "There is no literal Army name or padded-field hit. Dissimilar Livingston and Johnston matches do not establish identity or a named employer; the neighboring Livingston dossiers are independent.",
         "Verify the complete R., effective commission and the earlier work or service record."),
    15: ("Oliver C Livingston",(5,1),I,"Oliver C. Livingston; technician grade, Army screen and industrial records",
         "The exact comparison returned no card; one of five literal names agrees on C. Industrial-training and local historical results do not independently connect a dated workplace to the indexed technician.",
         "Verify signed full C., unit and industrial locality against a separate work record."),
    16: ("Wheaton F Livingston",(1,1),I,"Wheaton F. Livingston; full name, directory and wartime confirmation",
         "One literal Army name agrees on F., but there is no comparable printed field or independently attested assignment and prior occupation for the ungraded original.",
         "Read signed full F., initial service or civil hiring date and workplace."),
    17: ("Maurice C Lizee",(1,1),I,"Maurice C. Lizee / Maurice C. Lizée; wartime captain and French-language work searches",
         "One literal Army name agrees on C. and the shortened comparison returned no result. An accent restoration is only a search variant. No independent rank chronology confirms the candidate's work.",
         "Confirm the signed spelling, branch, complete C. and separately dated first appointment or job."),
    18: ("Eduardo D Llerena Jr.",(1,1),I,"Eduardo D. Llerena Jr. / Eduardo Llerena; wartime and Spanish-language employment",
         "One literal Army name agrees on D., but the alpha-bearing printed field is not comparable in the bounded exact comparison. The suffix and a signed earlier employer remain independently unverified.",
         "Verify the full D., suffix, originally printed field and any documented nationality or first employer."),
    19: ("Charles W Lloyd Jr.",(68,7),I,"Charles W. Lloyd Jr.; corporal, suffix, occupation and first unit",
         "Seven of 68 literal Army names agree on W. The exact comparison returned no card. Period directories and service lists lack independent linkage to this particular corporal and suffix.",
         "Establish complete W., the signed suffix, and two corroborating service or locality markers."),
    20: ("John H Lloyd",(131,13),I,"John H. Lloyd; common-name roster, exact field and early occupation",
         "Thirteen of 131 literal Army names agree on H. This original's printed number is not eligible in the bounded comparison. Directory and roster candidates do not supply enough identifiers.",
         "Compare the original field and full H. with a first known locality and unit independently before adopting a job."),
    21: ("Laurence H Lloyd",(0,0),I,"Laurence H. Lloyd / Lawrence H. Lloyd; Army lieutenant and earlier role",
         "No literal Army name and no padded hit. An alternative given-name spelling is not enough to use an officer or employer record without full H. and independent service chronology.",
         "Read the signed spelling, full H., first rank and prior-work statement."),
    22: ("Rita H Lloyd",(0,0),R,"Rita H. Lloyd; CAF-7 and period civilian employment",
         "No literal Army name. Wartime civilian and occupation searches did not connect a full H. or an earlier employer to the CAF-7 filing.",
         "Read signed full H., first wartime office and any prior employment form."),
    24: ("Mary Ann Lloyd-Jones",None,I,"Mary Ann Lloyd-Jones / Mary Ann Lloyd Jones; wartime British and U.S. filing",
         "The multiword given name is outside the single-given Army census. The supplemental multicomponent name screen has no literal match. Available period results do not independently connect the hyphenated name to a first appointment or job.",
         "Confirm the signed compound name and first location, and then verify dated independent institutional work."),
    25: ("Clara F Lloyd-Smith",(0,0),I,"Clara F. Lloyd-Smith / Clara Lloyd Smith; hyphenation and earlier work",
         "No literal Army name. Results with Smith or Lloyd alone cannot corroborate the signed compound surname, full F. or dated employer.",
         "Read the signed combined surname and first wartime appointment; confirm a separate dated employer."),
    27: ("David K Loa",(0,0),I,"David K. Loa; P-4 and earlier U.S. and Pacific employment",
         "No literal Army name. Similar surnames, regional and later career results do not independently confirm the full K., P-4 appointment or earlier work.",
         "Check the signed name and first wartime location without inferring nationality or work from the surname."),
    28: ("Cecilia H Lobach",(0,0),R,"Cecilia H. Lobach; CAF-2 and civilian occupation",
         "No literal Army match. Directory and period work results do not supply a corroborated full H., prior job or hiring office for the CAF-2 original.",
         "Request the signed name, earlier work history and first civilian appointment."),
    31: ("John L Locascio",(3,0),I,"John L. Locascio / John L. Lo Cascio; rank notation, Navy sources and prior work",
         "None of three literal Army names agrees on L. and the padded comparison returned no match. Naval namesakes and the printed grade do not prove a civilian pharmacy employer or a specific appointment.",
         "Verify the first signed naval or civilian assignment and complete L. before identifying an earlier workplace."),
    32: ("Joseph Lochard",(0,0),O,"Joseph Lochard / Joseph Lochart; French officer and earlier military assignment",
         "The original names a French lieutenant colonel. The French service association combines the same rank and uncommon complete name in a dated organizational history. Bergès identifies his manuscripts at the Service historique de la Défense. The separate educator-journalist is not used.",
         "Read the French signed service file and OSS liaison records for effective dates and any intervening assignment; do not infer a civilian job for the officer."),
    33: ("Richard P Lochner",(3,1),I,"Richard P. Lochner and Richard P. Lockner; corporate spelling and rank distinction",
         "One of three literal Army names corroborates P., but the protected shared match field returns no card. The spelling and grade difference between this corporal and the ungraded Lockner are not erased.",
         "Compare the two signed dossiers for complete P., spelling, protected field and wartime service before linking work."),
    34: ("Alexander M Lochwitzky de",(0,0),I,"Alexander M. Lochwitzky de / Alexander Michael Lochwitzky; prewar state roster and patent",
         "The unusual core name and M. correspond to a 1936 New York officer entry and 1923 patent inventor. No signed OSS appointment or independent first-duty record matches the longer index surname. These earlier records are qualified, not evidence of immediate work.",
         "Locate the formal signed surname, militia status after 1936, any pre-OSS civilian work and actual effective appointment."),
    35: ("George L Lockard Jr.",(9,1),I,"George L. Lockard Jr.; PFC, suffix and first employer",
         "One of nine literal Army names agrees on L. The exact protected comparison returned no card; neither local military sources nor period directories independently establish the complete suffix and a previous workplace.",
         "Read the signed initials, suffix and first unit before selecting a separately dated civilian source."),
    38: ("James R Locke",(37,6),I,"James R. Locke; unresolved rank abbreviation, Army field and earlier employment",
         "Six of 37 literal names agree on R., but the exact comparison returned no card. Ambiguous grade and contemporary same-name service or work results cannot be assigned without multiple other markers.",
         "Verify the original grade, complete R., signed field and first chronology, using a separate local work record."),
    39: ("Justin N Locke",(0,0),R,"Justin N. Locke; CAF-2 and wartime civilian sources",
         "No literal Army name. Uninitialized Locke leads do not corroborate full N., the first CAF appointment or a dated earlier workplace.",
         "Request the dated prior civil appointment and signed complete name."),
    40: ("Elizabeth H Lockhart",(0,0),R,"Elizabeth H. Lockhart; CAF-4 and earlier work",
         "No literal Army name. Similar civilian historical and directory names do not independently identify full H., hiring office and earlier work together.",
         "Check the complete signed H., location of first appointment and earlier work declaration."),
    42: ("Blanka K Lockling",(0,0),I,"Blanka K. Lockling / Blanca Lockling; CAF-5, printed spelling and prior work",
         "No literal Army name. Variant civil records do not attest to the full K. or link an earlier job to the original CAF-5 filing.",
         "Verify both signed name spellings, full K. and dated first employment; retain the printed Blanka."),
    43: ("Richard P Lockner",(3,0),I,"Richard P. Lockner / Richard P. Lochner; ungraded original and shared field",
         "None of three literal Lockner Army names corroborates P. The field shared with the differently spelled corporal produced no exact result. That is a duplicate lead, not a merger or occupation claim.",
         "Read this signed ungraded original independently and compare rank, spellings and dated career to the corporal's file."),
    44: ("Leo F Lockrem",(0,0),I,"Leo F. Lockrem / Leo F. Lockrum / Lockren; sergeant and early work",
         "No literal Army name and no exact match. A later Lockrum index is not independent evidence for the indexed spelling and service dates, and names no substantiated earlier employer.",
         "Verify the surname's final letters, full F., first unit and signed work statement."),
    46: ("Harold G Lockwood",(34,0),I,"Harold G. Lockwood; lieutenant colonel, wartime work and oil-industry lead",
         "None of 34 literal Army names corroborates G. The shorter field yielded no padded result. A history that merely mentions Lockwood or a company cannot establish this officer's name, dates or employer.",
         "Verify complete G., first wartime posting and a dated corporate or government personnel source before adopting the industry lead."),
}


def validate(db, comparison, census, compound):
    pin = ARMY_BULK_SHA256, ARMY_BULK_RECORDS
    for literal in (census, compound):
        if (literal["payload_sha256"],literal["army_records_audited"],literal["source_page"]) != (*pin,280):
            raise ValueError("Recheck the pinned name census.")
    if (comparison["payload_sha256"],comparison["source_records_scanned"]) != pin:
        raise ValueError("Recheck the pinned Army field comparison.")
    pending = {row for row, in db.execute("""
        SELECT s.source_row_number FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=280 AND p.research_status='not_started'
    """)}
    if pending != CASES.keys():
        raise ValueError("Recheck the page 280 first-review population.")
    for row, (_,counts,*_) in CASES.items():
        if counts is None:
            if str(row) in census["counts_by_printed_row"] or compound["counts_by_printed_row"][str(row)]:
                raise ValueError(f"Recheck multi-token names at 280/{row}.")
            continue
        got = census["counts_by_printed_row"][str(row)]
        if (sum(got.values()),got.get("middle_agrees",0)) != counts:
            raise ValueError(f"Recheck name counts at 280/{row}.")
    exact,short = "exact_eight_digit","seven_digit_zero_padded_lead"
    if {(r["row"],r["comparison_basis"],r["shared_identifier"],len(r["matches"]))
        for r in comparison["rows"] if r["page"]==280 and r["row"] in pending} != {
        (5,exact,False,0),(7,short,False,0),(11,short,False,0),(14,short,False,0),(15,exact,False,0),
        (17,short,False,0),(19,exact,False,0),(21,short,False,0),(31,short,False,0),(33,exact,True,0),
        (35,exact,False,0),(38,exact,False,0),(43,exact,True,0),(44,exact,False,0),(46,short,False,0)
    }:
        raise ValueError("Recheck the exact and padded Army nonhits.")
    for group,wanted in (
        ("p280-adolf-lium-livim-b620",[(5,457),(9,458)]),
        ("p280-richard-p-lochner-lockner-b620",[(33,458),(43,458)]),
    ):
        originals = db.execute("""
            SELECT s.source_row_number,s.box_number,p.person_id FROM source_records s
            JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
            WHERE s.source_page=280 AND p.possible_duplicate_group=? ORDER BY 1
        """,(group,)).fetchall()
        if [r[:2] for r in originals] != wanted or len({r[2] for r in originals}) != 2:
            raise ValueError("Keep both printed originals independently linked.")


def build(db, comparison, census, compound, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    validate(db,comparison,census,compound)
    idx, army, *_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=280",
             archival_identifier="RG 226, Entry A1-224, Boxes 457–459",locator="Printed p. 280; protected fields withheld"),
        dict(army,key=P+"army",locator="Literal name census and selected exact and padded nonhits; bounded discovery only"),
        source(P+"fccj","https://www.fccj.or.jp/number-1-shimbun-article/he-knew-too-much","He knew too much",None,
               "Foreign Correspondents’ Club of Japan",None,"Declassified records discussion identifies Adolf J. Lium's OSS service but not his earlier employment",C),
        source(P+"nps","https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm",
               "OSS in Action: The Mediterranean and European Theaters","John Whiteclay Chambers II",
               "National Park Service",None,"Italy section names Colonel Russell B. Livermore as a New York lawyer before the war",B),
        source(P+"dartmouth","https://archive.dartmouthalumnimagazine.com/article/1958/7/1/deaths",
               "Deaths: Russell Blake Livermore ’15",None,"Dartmouth Alumni Magazine","1958-07",
               "Livermore entry confirms Assembly service 1922–23, service rank and OSS role; undated later directorship is not used as prewar evidence",B),
        source(P+"aassdn","https://www.aassdn.org/POSTES.pdf#page=6",
               "Les Postes du Service de Renseignements",None,"Amicale des Anciens des Services Spéciaux de la Défense Nationale",None,
               "PDF images 5–6; June 1940 to November 1942 organizational chart, Section Russe with Lt. Col. Lochard until successor in March 1941",B),
        dict(source(P+"berges","https://cf2r.org/wp-content/uploads/2025/05/RR-35-Rivet-1.pdf#page=19",
                    "Le général Louis Rivet, maître du renseignement français de 1936 à 1944", "Michel Bergès",
                    "Centre Français de Recherche sur le Renseignement","2025-04",
                    "PDF image 19, note 2 cites Lochard's manuscripts in the Rivet dossier; additional context about French service",C),
             archival_identifier="Service historique de la Défense, GR 29/P 3"),
        source(P+"guard","https://museum.dmna.ny.gov/application/files/7916/1141/3450/AG_Report_1936.pdf#page=108",
               "Annual Report of the Adjutant-General for 1936","New York State Adjutant General",
               "New York State Military Museum","1936","Printed p. 108, Military History of Casual Officers; Alexander M. Lochwitzky, New York cavalry reserve and retired list",A),
        source(P+"patent","https://texashistory.unt.edu/ark:/67531/metapth1640291/",
               "Shoe", "Alexander Michael Lochwitzky", "U.S. Patent Office; University of North Texas Libraries digital copy",
               "1923-06-12","Patent item credits Alexander Michael Lochwitzky as inventor; publication is not an employer record",A),
    ]
    known = {
        "assembly":("75278776-1d9a-5da4-9a36-1c18cb5c72b4","New York State Assembly"),
        "guard":("3cc32a4b-bb5c-5047-a2d9-fa3b46632938","New York National Guard"),
    }
    orgs = [dict(supplied_organization(db,k,*v),key=P+k) for k,v in known.items()]
    orgs.append(
        dict(key=P+"french",canonical_name="Service de Renseignements (French Army)",historical_name="Service de Renseignements",
             organization_type="military intelligence service",sector="military",country="France",
             normalization_notes="Use the period title for the French Army organization, not the later successor services."))
    claims = {
        7: [
            result(None,None,"New York lawyer","employment","high",B,"Before wartime OSS service; exact practice dates unstated",
                   "documented_prewar","The National Park Service identifies Russell B. Livermore as a New York lawyer who worked with William Donovan before the war.",
                   "The history does not name a firm, establish joint practice, or prove who employed Livermore. The later Link-Belt board position cannot be dated backward.",
                   ("nps",),("dartmouth","index"),field="unnamed",location=("New York","New York","United States")),
            result("assembly","New York State Assembly","State assemblyman for Westchester","government_assignment","high",B,
                   "1922–1923 in the alumni memorial","documented_prewar",
                   "Dartmouth’s memorial records Russell Blake Livermore as a Westchester assemblyman in 1922–1923.",
                   "This earlier elected position is distinct from later legal work and is not described as his immediate pre-OSS affiliation.",
                   ("dartmouth",),("nps","index"),start="1922",end="1923",location=(None,"New York","United States")),
        ],
        32: [
            result("french","Service de Renseignements","French Army officer, Russian Section","military_assignment","high",B,
                   "In the 1940–41 structure; successor noted March 1941","documented_prewar",
                   "The French military intelligence organizational history identifies Lieutenant Colonel Joseph Lochard with the Russian Section before a successor took over in March 1941.",
                   "The rank, name, nationality and chronology match the indexed French officer. French and U.S. liaison dates and any intervening posting are not established.",
                   ("aassdn",),("berges","index"),end="1941-03",location=(None,None,"France")),
        ],
        34: [
            result("guard","National Guard of the State of New York","Cavalry major on the retired list (qualified identity)",
                   "retired","medium",A,"1936 roster; retired-list date reported as 1935","documented_prewar",
                   "The 1936 Adjutant-General report lists Alexander M. Lochwitzky as a cavalry major with a retired-list entry dated 1935.",
                   "The distinctive core name and the patent support a plausible match only. This state military status does not establish his immediate status or unemployment before OSS.",
                   ("guard",),("patent","index"),location=(None,"New York","United States")),
            result(None,None,"Named patent inventor (qualified identity)","unknown","medium",A,
                   "Patent dated June 12, 1923","documented_prewar",
                   "The U.S. Patent Office credits Alexander Michael Lochwitzky with a 1923 shoe patent.",
                   "The patent corroborates the unusual initial and surname. It documents an invention, not self-employment, firm ownership, or a direct OSS identity link.",
                   ("patent",),("guard","index")),
        ],
    }
    refs = {5:("fccj",),7:("nps","dartmouth"),9:("fccj",),32:("aassdn","berges"),34:("guard","patent")}
    cases = {}
    for row,(name,_,status,_,reason,action) in CASES.items():
        box = 457 if row<=7 else 459 if row>=44 else 458
        identity = "high_confidence" if row in {7,32} else (
            "probable" if row==34 else "unresolved" if status==R else "ambiguous")
        cases[row] = (name,box,"not_started",0,identity,status,{7:["Russell Blake Livermore"]}.get(row),
                      reason,f"Box {box}: {action}",("army",)+refs.get(row,()),claims.get(row,[]))
    b = assemble(db,started,completed,docs,orgs,cases,prefix=P,page=280,
                 reviewer="Before OSS: page 280 individual reviews, official career records and compound-name disambiguation")
    for doc in b["sources"]:
        doc["access_date"] = "2026-12-01"
    for a in b["research_attempts"]:
        row = int(a["key"].rsplit("-",1)[1])
        _,_,_,query,reason,_ = CASES[row]
        a.update(query_text=f"Printed p. 280/{row}: {query}; exact-name OSS/NARA, available CIA and period sources; Army census where applicable.",
                 rejection_reasons=reason,query_variant_type="archival_research_and_disambiguation")
    return b


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for label in ("database","comparison","name-census","compound-census"):
        parser.add_argument("--"+label,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b = build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                  json.loads(args.compound_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
