"""Revisit all 24 single-log negative dispositions on printed page 75."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, _card_context
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc

DATE = "2026-12-01"
P = "b1273-p75-recheck-"
OUT = ROOT / f"research/evidence-page75-recheck_batch-1273_{DATE}.json"
OLD = "no_reliable_result_after_protocol"
REVIEW = "requires_archival_review"
IDENTITY = "needs_identity_review"
HQ = "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-folder-list.pdf"
SENATE = "https://www.govinfo.gov/content/pkg/GPO-CRECB-1971-pt14/pdf/GPO-CRECB-1971-pt14-5-1.pdf#page=54"
HOPKINS = "https://jscholarship.library.jhu.edu/bitstream/handle/1774.2/36755/commencement1936.pdf?sequence=1#page=6"

CASES = {
    1: ("Florence M Cederrberg",114,REVIEW,
        "The rendered surname is Cederrberg, with two r's. The Cederberg and Cedarberg variants did not establish a signed-name or wartime link.",
        "Request the signed name, grade, dates and earlier civilian employer. Do not silently correct the spelling.",()),
    4: ("Robert F Cell",114,REVIEW,
        "The eligible exact protected field and complete literal Army name returned no match. No role can be adopted from a Cell, Cello or other namesake.",
        "Check the signed full name and reference, branch, unit and earliest posting; compare with the separate Cello jacket only if the first file gives a reason.",()),
    6: ("Ethel R Center",115,REVIEW,
        "The rendered index confirms the middle initial R. The surname is a common word; exact and variant discovery cannot distinguish a dated same-person source.",
        "Find the signed name, grade and hiring history in the original application or attachment.",()),
    8: ("Attilio S Cerasi",115,REVIEW,
        "The complete literal name and eligible exact Army field returned no hit; other Cerasi spellings lack the middle initial and original filing link.",
        "Verify signed surname, service branch and possible language variants, plus the first appointment and earlier work.",()),
    9: ("Paul Ceresol",115,REVIEW,
        "The index prints Ceresol. Searches using Cérésole, Ceresole and Ceresoli did not link the named foreign-archive candidates to this person.",
        "Verify original spelling, nationality and assignment before adopting a foreign archive's biography.",()),
    10: ("Dr. Cerik",115,REVIEW,
         "The initials column is blank; Dr. is printed in the given-name field, but does not supply a forename or a medical occupation. Fragment and language-variant searches did not identify the person.",
         "Identify the signed given name, title, nationality and assignment. Do not infer a profession from the printed title.",()),
    11: ("Elmer Cerin",115,IDENTITY,
         "The two literal Army returns are byte-for-byte duplicates of one July 1942 record, not two independent witnesses. Its Washington, D.C. residence and broad professional category fit the later biographies but do not bridge the blank OSS field. The indexed 1936 commencement and previous name-change lead do not yet justify assigning a degree date.",
         "Verify the 1941 name-change order, the Hopkins degree record and the signed OSS jacket; seek the named early federal agency, tenure and appointment order. The Army category does not identify a lawyer, employer or pre-OSS job.",
         ("cty","codes","senate","obit","hopkins")),
    13: ("Rose A Cerne",115,REVIEW,
         "The rendered printed surname and middle initial were confirmed. The literal Army band is empty, and newspaper, directory and name-variant leads did not supply an OSS identity.",
         "Find the signed full name, hiring office and employment dates; distinguish Cerne from similarly spelled surnames.",()),
    16: ("Florindo V Cerreta",115,"occupation_only_found",
         "The exact-name, exact-field November 1942 reserve record carries category 9-92, printed as students in the amended codebook. It supplies no institution, degree, work agreement, or first OSS date. A search in Fordham's yearbook collection did not corroborate enrollment dates.",
         "Box 115 and Fordham: verify enrollment and any pre-service employment, separate from the November 1942 Army entry and the initial OSS assignment.",("codes","fordham","iowa","folger")),
    18: ("Louis A Cerutti",115,IDENTITY,
         "Two Louis A. Army name candidates have distinct dates and earlier histories; neither is securely connected to the six-character printed field. An enlisted file is not a general officer register.",
         "Verify the printed reference's original form, signed name and service branch before comparing the two candidate cards. Do not extend the short reference.",()),
    20: ("Mario P Cervone",115,IDENTITY,
         "One agreeing Army name band entry dates to June 1943, but that is not an exact field comparison or identifier agreement. Its otherwise unexplained civilian field was not interpreted.",
         "Inspect the signed reference and branch alongside the Army name lead. Establish earlier work or schooling independently.",()),
    21: ("Paul B Cesan",115,REVIEW,
         "The rendered surname and middle initial match the printed row, but the rare exact name and spelling-variant discovery did not produce an identity bridge.",
         "Request the signed name and first assignment, then search the earlier workplace using confirmed spellings.",()),
    24: ("Francisco S Cespedes",115,REVIEW,
         "The printed row supplies S. as a middle initial. Unaccented and accented searches yielded namesakes, not a verified wartime link; nationality is not inferred from the name.",
         "Verify full signed names, service or civilian status, relevant country and earlier affiliation before wider archive searches.",()),
    25: ("Frederic E Chaar",115,REVIEW,
         "Neither the eligible exact Army field nor the complete printed literal name returned a hit. Frederick and Frédéric remain search variants only.",
         "Confirm exact given name, branch or civilian status and the source of the printed reference before adopting a same-surname record.",()),
    27: ("Ruth A Chaconas",115,REVIEW,
         "The A. initial is printed. Results for later Chaconas names or other household members did not identify a wartime assignment for this profile.",
         "Seek the signed full name, locality, role and civilian chronology; do not use relatives as the principal identity anchor.",()),
    33: ("Lewis P Chadwick",115,IDENTITY,
         "The Army literal-name lead is a September 1942 reserve record. The OSS HQ finding aid uses the same name as its roll 17 starting boundary, but the individual officer card or a matching protected reference was not verified.",
         "Request the first card on HQ roll 17 (UD-WX1567, Box 100) and the Box 115 jacket. Compare commissioned service, first posting and reserve history before using the 1942 record.",()),
    34: ("Rufus E Chadwick",115,REVIEW,
         "The sole agreeing literal Army return is dated June 1946 and cannot establish a pre-OSS role or date. The blank printed reference does not bridge even the later same-name record.",
         "Find the signed name and any wartime assignment, and distinguish the 1946 record from pre-OSS work.",("timeline",)),
    35: ("Mae Chaffee",115,REVIEW,
         "The rendered given name is Mae. The literal Army name band is empty. A May spelling and similarly named people lack an archival link.",
         "Seek signed given name or other documented names and the first appointment, without rewriting Mae or adopting a May namesake.",()),
    38: ("Nathan Chaikin",115,IDENTITY,
         "The literal Army name band gives a December 1942 candidate, not a bridge to the blank OSS reference. The neighboring William row is a separate file; unrelated commercial records do not corroborate either identity.",
         "Request official full name, residence and branch and check the exact Army card before using any reported work or occupation.",()),
    39: ("William Chaikin",115,REVIEW,
         "The index gives no middle initial. William F. broadcasting-industry results do not link a specific person to the earlier OSS jacket and are not projected onto the index row.",
         "Check middle name, application, exact entry date and pre-OSS firm in Box 115; keep the Nathan row separate.",()),
    41: ("Helen H Chakwin",115,REVIEW,
         "The H. initial and Chakwin spelling were visually checked. Later same-surname records and relative links do not establish wartime identity or earlier work.",
         "Verify signed name, wartime office, hiring date and earlier work history in the original personnel application.",()),
    42: ("Susan A Chalmers",116,IDENTITY,
         "One literal Army return records an August 1943 auxiliary grade for a Susan A. Chalmers, but the OSS row has no field to bridge it. Do not assign that grade or the card's civilian category to the index row.",
         "Request signed full name, residence, rank or civilian status and first posting before accepting the auxiliary candidate.",()),
    44: ("Louis Chamard",116,REVIEW,
         "The printed S/Lt was visually confirmed. French-language and military discovery did not independently connect an overseas file to this index row; the abbreviation is not used to infer a branch or nationality.",
         "Verify exact national service, branch and rank in the jacket, then identify the relevant military archive and last pre-OSS order.",()),
    46: ("John R Chamberlain",116,IDENTITY,
         "Four Army name-prefix candidates agree on the middle initial. Public evidence for journalist John Rensselaer Chamberlain does not itself connect his wartime employers to this personnel file.",
         "Compare full signed name, service or civilian status, first posting and earlier job. Do not attribute the journalist's employers based on a name and his later writings about OSS.",()),
}

# Literal surname and given-name counts, including non-identifications.
# The title in the Cerik row is not submitted as a given name.
TOTALS = {r:0 for r in CASES if r!=10} | {
    11:2,16:1,18:2,20:1,33:1,34:1,38:1,42:1,46:51,
}


def validate_baseline(db, archive):
    targets = {r["source_row_number"] for r in audit_dispositions(db,limit=500,single_attempt=True)["people"]
               if r["source_page"]==75}
    if targets!=CASES.keys():
        raise ValueError("Recheck the bounded page-75 cohort.")
    inputs=[r for r in db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial
                                  FROM source_records WHERE source_page=75""") if r[0] in TOTALS]
    comparison=compare(db,archive,75,75,True,True)
    fields={r["row"]:r for r in comparison["rows"] if r["row"] in CASES}
    if fields.keys()!={4,8,16,25} or any(
        r["shared_identifier"] or r["comparison_basis"]!="exact_eight_digit" or len(r["matches"])!=int(n==16)
        for n,r in fields.items()
    ):
        raise ValueError("Recheck the four eligible exact Army fields.")
    cerreta,=fields[16]["matches"]
    if (cerreta["name_alignment"],cerreta["army_entry_date_code"],cerreta["civilian_occupation_code"],
        cerreta["private_card_context"]["layout"])!=("name_agrees","161142","992","enlisted_reserve_corps"):
        raise ValueError("Recheck Cerreta's reserve card and civilian category.")
    elmer = []
    def records(payload):
        for r in payload:
            if r[8:32].split()==[b"CERIN",b"ELMER"]:
                elmer.append(r)
            yield r
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as payload:
        counts,total,digest=count_candidate_prefixes(inputs,records(payload))
    if (total,digest)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or {
       row:sum(c.values()) for row,c in counts.items()}!=TOTALS:
        raise ValueError("Page 75 literal Army name counts changed.")
    if len(elmer)!=2 or elmer[0]!=elmer[1] or (
        elmer[0][32:37],elmer[0][41:47],_card_context(elmer[0])[-1]
    ) != (b"34001", b"110742", "039"):
        raise ValueError("Recheck Cerin's duplicate transcription and 1942 context.")


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("End time precedes review start.")
    validate_baseline(db,archive)
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,P,75,16,115),archival_identifier="RG 226, Entry A1-224, Boxes 114–116",
             locator="Printed p. 75; the selected names and rank cells were visually checked"),
        dict(army,key=P+"army",locator="Pinned Army name bands and four exact fields, Cerreta reserve record; references withheld"),
        dict(tech,key=P+"tech",locator="PDF images 44–46, regular and reserve card layouts"),
        dict(codes,key=P+"codes",locator="Code No. 30, image 304, 9-92 students; image 171, 0-39 professional occupations not elsewhere classified"),
        dict(codes,key=P+"cty",stable_url=codes["stable_url"]+"#page=10",
             locator="Army codebook image 10, District of Columbia; date-limited identity lead"),
        source(P+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives and Records Administration",None,
               "OSS established June 13, 1942 and terminated in fall 1945; wartime dates alone do not establish sequence",A),
        source(P+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services","National Archives and Records Administration",None,
               "UD-WX1567, Box 100, roll 17 begins Chadwick, Lewis P.; individual card not inspected",A),
        source(P+"senate",SENATE,"Direct Testimony of Elmer Cerin","Elmer Cerin","U.S. Government Printing Office","1971-06-09",
               "Congressional Record, Senate, printed pp. 18896–18897; biographical note, degree claims undated",A),
        source(P+"obit","https://www.washingtonpost.com/archive/local/1995/07/28/former-dc-tax-official-william-b-hartlage-dies/65ab1943-ddc6-4f2b-95d3-b7d8d84c4729/",
               "Elmer Cerin, Postal Official",None,"The Washington Post","1995-07-28",
               "Cerin subsection; 1930s move to Washington and broadly dated federal work, no named early assignment",C),
        source(P+"hopkins",HOPKINS,"Johns Hopkins 1936 commencement, candidate lead","Johns Hopkins University","Johns Hopkins University Libraries","1936",
               "Search-indexed scan image 6 under Elmer Cherinsky; direct scan unavailable, discovery only","E_discovery_only"),
        source(P+"fordham","https://www.library.fordham.edu/digital/collection/YEARBOOK","The Maroon Yearbook","Fordham University Libraries",
               "Fordham University Libraries",None,"Collection search did not corroborate dates; no item used as enrollment proof",B),
        source(P+"iowa","https://www.lib.uiowa.edu/scua/archives/guides/rg01.15.03.c.htm","Faculty and Staff Vertical Files: C",
               "University of Iowa Libraries","University of Iowa Libraries",None,"Florindo V. Cerreta file listed; no file contents inspected",B),
        source(P+"folger","https://catalog.folger.edu/record/42892","Bibliographic authority for Florindo Cerreta",None,
               "Folger Shakespeare Library",None,"Associated-name entry: birth-year corroboration only",B),
    ]
    role=result(None,None,"Student (Army civilian category)","student","medium",A,
                "Recorded on November 16, 1942; institution and term unknown","temporal_relation_uncertain",
                "An identifier-linked Army reserve entry records the civilian category of student for Florindo V. Cerreta.",
                "The dated Army card supplies a category, not a named school or enrollment period. OSS already existed; his first OSS date and any earlier work remain unestablished.",
                ("army","codes"),("index","tech","timeline","folger","fordham"))
    cases={}
    for r,(name,box,status,notes,follow,context) in CASES.items():
        identity="high_confidence" if r==16 else "ambiguous" if status==IDENTITY else "unresolved"
        cases[r]=(name,box,OLD,1,identity,status,None,notes,
                  (follow if r==16 else f"Box {box}: {follow}"),("army","tech","hq",*context),[role] if r==16 else [])
    out=assemble(db,started,completed,docs,[],cases,page=75,prefix=P,reviewer="Before OSS: page 75 documentary recheck")
    for d in out["sources"]:
        d["access_date"]=DATE
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        name,_,_,notes,_,context=CASES[r]
        scope="rendered OSS index, case-specific literal and variant discovery, and OSS finding aid"
        if r!=10:
            scope+=f"; pinned Army surname/given-name band, {TOTALS[r]} historic records, not identified people"
        if context:
            scope+="; inspected cited records or collection coverage, with inaccessible items treated only as leads"
        a.update(query_text=f"{name}: {scope}.",query_variant_type="single_log_disposition_manual_revisit",
                 research_notes=f"Reviewed {scope}.",rejection_reasons=notes)
    return out


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
