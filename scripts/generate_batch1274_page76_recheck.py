"""Review the 26 one-log negative dispositions on printed page 76."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc

DATE = "2026-12-01"
P = "b1274-page76-"
OUT = ROOT / f"research/evidence-page76-recheck_batch-1274_{DATE}.json"
OLD = "no_reliable_result_after_protocol"
HAYASHI = "https://www.konan-u.ac.jp/souken/wp-content/uploads/2015/02/c862d92851678fdb21da1dbafe00cdc9.pdf"
MOCA = "https://ohms.mocanyc.org/viewer/render.php?cachefile=2007_006_071_1695668205.xml"
CHANNING = "The Lenox municipal cemetery register gives Aleid Kathleen Channing, and the Stonington service roster gives A Kathleen Channing. This connects the name forms, not the two OSS jackets: neither source identifies an OSS appointment, a dated earlier role, or both indexed references."

# Row -> printed display name, box, agreeing (or no initial required) /
# absent / different middle counts in the literal Army name band, and notes.
CASES = {
    1: ("Maurice Chamberlain",116,(2,0,0),
        "Two Army surname/given-name returns have no printed initial or reference with which to choose between them. Variant and directory discovery did not connect a dated role to this row.",
        "Obtain a signed full name and watch for namesake service records. Request the application and earliest work or assignment chronology.",()),
    4: ("Dreama I Chambers",116,(0,0,0),
        "The render confirms the I initial. The nearby Dreama Elizabeth form does not agree on the name and has no identifying link to this OSS row.",
        "Check the signed middle name, wartime name variants, prior occupation and the date of entry. Keep I as printed.",()),
    6: ("Margit H Chambers",116,(0,0,0),
        "The original prints Margit H. Expanded Margit, Margret and Margaret searches did not yield a signed or wartime bridge. The empty Army band does not establish a civilian or foreign status.",
        "Request the signed given and family names, branch or civilian grade and pre-appointment history. Treat spelling alternatives as searches only.",()),
    7: ("William P Chambers",116,(5,7,161),
        "Five literal-name Army records agree on P; the comparison-only leading-zero field returned none. An initial is not sufficient to choose a common-name match or its civilian category.",
        "Verify the signed service field, full middle name and unit before rechecking the five candidates.",()),
    8: ("William E Chambers Jr.",116,(26,7,140),
        "The render confirms Jr. and initial E. Middle-initial agreement does not check the suffix; no candidate in the Army name band is identified. The six-character printed field was not arbitrarily expanded.",
        "Obtain the signed name with the suffix and independent branch, date or posting evidence. Check the original protected field separately from William P.",()),
    9: ("William J Chambreau",116,(1,0,0),
        "The pinned Army name band contains one agreeing J record. The indexed field is not an eligible eight-digit Army field, and matching initials do not establish the earlier occupation.",
        "Compare the signed full name and branch or dated unit to the single Army lead. Do not infer service branch from the field format.",()),
    10: ("Ben Chamish",116,(0,0,0),
         "The literal Army band and eligible exact field yielded no match. Alternate Ben and Benjamin searches did not produce a corroborated earlier role.",
         "Use the signed application to test Ben versus a longer given name and record the prior work and dates.",()),
    13: ("Roger J Champagne",116,(1,0,4),
         "One of five Army name returns agrees on J. The later names and variant discovery do not supply an independent identifier, source-level employer or dated before-OSS assignment.",
         "Request the full middle name and initial assignment; compare any signed identifiers with the Army candidate. Do not use a later namesake occupation as the earlier job.",()),
    15: ("Commandate E Champeau",116,(0,0,0),
         "The rendered index puts Commandate in the first-name column and E in the middle-initial column. A French title is a search possibility; the checked variants did not supply a verified name or assignment.",
         "Read the jacket and any cross-reference for the actual forename, rank, nationality and sending unit. Do not replace the printed text with Commandant.",()),
    19: ("Virginia F Champlin",116,(0,0,0),
         "The rendered F initial is clear. Exact, initial and spelling-variant searches did not connect an institutional or directory candidate to this filing.",
         "Obtain a signed name, any documented alternate surname, employment application and first OSS assignment.",()),
    20: ("Rene C Champollon",116,(0,0,0),
         "The print gives Champollon without the extra i. Neither the literal Army name band nor the comparison-only leading-zero field returned a hit. Champollion is a search alias, not a correction.",
         "Confirm the surname and any diacritics or transliteration on original documents; establish branch, nationality and work dates before using alternate-name records.",()),
    21: ("Gustave Chan",116,(0,0,0),
         "The render supplies Gustave with no middle initial. Searches using alternate order and spelling did not tie a dated civilian or military role to the source row.",
         "Look for signed alternate name forms, location, language and appointment chronology in the jacket; do not assign a nationality from the surname.",()),
    23: ("Mary Chan",116,(1,0,0),
         "Hayashi cites her wartime personnel file and places her first OSS hiring in Kunming in June 1944. The article establishes no prior employer or status. An Army same-name return with no matching index field is not tied to this person.",
         "Request RG 226, Entry A1-224, Box 116, File 39. Inspect the hiring correspondence and initial application for employment or education before June 1944; do not treat the article as a fresh original file inspection.",("hayashi","hayashi-note")),
    24: ("Stanley H Chan",116,(0,0,0),
         "The printed H is present. Exact, reordered and initial-only searches did not distinguish a dated role for the correct person from other Stanley Chan records.",
         "Seek a full name or signed variant and posting date; distinguish Chan from Chang before researching previous work.",()),
    25: ("James R Chance",116,(3,1,29),
         "Three Army returns agree on R. The nine-character printed field was not trimmed to force a match. The online discovery lacks independent information that distinguishes the index entry from these candidates.",
         "Compare the original field, full middle name, geographical clue at the time of hiring and unit before assigning any Army card.",()),
    26: ("Barbara G Chandler",116,(0,0,0),
         "The print supports Barbara G. Exact and middle-initial variants did not establish a dated earlier post; same-name institutional references without the middle name or OSS connection remain unassigned.",
         "Read the signed appointment and application for a full middle name, contemporary name variants and last civilian employer.",()),
    28: ("Harold P Chandler",117,(0,3,26),
         "No Army surname/given-name candidate agrees with P; three omit an initial and 26 disagree. The printed short field was not padded. A record for a different initial cannot define a role here.",
         "Request the signed middle name and protected reference. Compare branch and first duty station before considering candidates with an absent middle initial.",()),
    30: ("William K Chandler",117,(1,9,135),
         "Exactly one Army record agrees on K in a broad name band. Nothing in the index links it to that candidate independently of the name or licenses borrowing the Army civilian category.",
         "Compare the signed middle name, branch and dated military assignment with the K candidate before using its record.",()),
    33: ("Elsie I Chang",117,(0,0,0),
         "The MOCA oral-history index describes an Elsie Chang associated with Portland and reports a 1935 graduation. Pacific Union College documents an Elsie F.S. Chang graduating in 1943. Neither source supplies the index's I or an OSS bridge; the dates differ and the files are not combined.",
         "Seek the full signed name, wartime location and school history in the jacket. The MOCA interview title does not make Pacific University this person's employer or college.",("moca","puc")),
    38: ("Jacques L Changeux",117,(0,0,0),
         "Neither the literal Army name band nor the eligible exact field returned a match. The digitized French resistance dossier listing under Changeux has other given names, not this one. That listing is not an exhaustive test of nationality or service.",
         "Request full middle name, wartime service and sending institution in the original jacket. Only pursue specific French records after confirming a connection.",("shd",)),
    39: ("Aleid K Channing",117,(0,0,0),CHANNING,
         "Request printed row 39 and the distinct row 41 jacket. Compare signatures and dated appointments against the full-name leads. Keep both records and entities separate pending a documented match.",("lenox","stonington")),
    40: ("Hayden Channing",117,(0,0,0),
         "Harvard's 1936 student newspaper names a Hayden Channing in the class of 1937; a declassified CIA page is signed Hayden Channing in 1952. The records do not establish an identity bridge through this specific OSS filing or show his last work before OSS.",
         "Request the signed Box 117 application and first assignment. Compare full name, class year and wartime duties before making an education claim or relating the later CIA document.",("harvard","cia")),
    41: ("Kathleen Channing",117,(0,0,0),CHANNING,
         "Request the row 41 jacket separately from row 39. Check whether the signed full name, branch and appointment date support a duplicate rather than a distinct filing; do not normalize it to Aleid yet.",("lenox","stonington")),
    42: ("Bessie T Chapek",117,(0,0,0),
         "The original prints Bessie T. Full-name and given-name variants did not connect any dated occupation, school or military assignment to this row.",
         "Request the signed given and middle names and hiring papers. Do not expand Bessie to Elizabeth without evidence.",()),
    45: ("Helen B Chapin",117,(0,0,0),
         "Yale's finding aid assigns the first name Helen to a June 1936 letter and gives Burwell only as a bracketed uncertain expansion. It does not identify an OSS appointment, employer or match to the Box 117 jacket.",
         "Compare Beinecke YCAL MSS 1100, Box 8, Folder 311 and the signed OSS application, including the full middle name and dated prior work.",("yale",)),
    46: ("Howard M Chapin",117,(0,0,2),
         "The Rhode Island Historical Society documents that Howard Millar Chapin died in September 1940, before OSS and COI existed. Both Army surname/given-name candidates have different initials. The known Rhode Island curator is not assigned to this OSS filing.",
         "Verify the index field, name and chronology in the original jacket. Ask whether it contains a wartime appointment or a correspondence cross-reference before accepting any alternative Howard Chapin.",("rihs",)),
}
IDENTITY_REVIEW = {7,8,9,25,30,33,39,40,41,45}


def validate_baseline(db, archive):
    rows={r["source_row_number"] for r in audit_dispositions(db,limit=500,single_attempt=True)["people"]
          if r["source_page"] == 76}
    if rows != CASES.keys():
        raise ValueError("The one-log page-76 selection changed.")
    fields={r["row"]:r for r in compare(db,archive,76,76,True)["rows"] if r["row"] in CASES}
    expected={7:"seven_digit_zero_padded_lead",10:"exact_eight_digit",
              20:"seven_digit_zero_padded_lead",38:"exact_eight_digit"}
    if fields.keys()!=expected.keys() or any(
        data["comparison_basis"]!=expected[r] or data["matches"] or data["shared_identifier"]
        for r,data in fields.items()
    ):
        raise ValueError("Recheck the four eligible private field comparisons.")
    inputs=[r for r in db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial
                                    FROM source_records WHERE source_page=76""") if r[0] in CASES]
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as payload:
        counts,total,digest=count_candidate_prefixes(inputs,payload)
    if (total,digest)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256):
        raise ValueError("Unverified Army input.")
    for row in CASES:
        band=counts[row]
        if (band["middle_agrees"]+band["middle_not_required"],band["middle_absent"],
            band["middle_differs"])!=CASES[row][2]:
            raise ValueError(f"Recheck literal name band for page 76, row {row}.")


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("End time precedes review start.")
    validate_baseline(db, archive)
    idx,army,_,_=official()
    docs=[
        dict(index_doc(idx,P,76,1,116),locator="Printed p. 76, Boxes 116–117, 26 selected rows; names visually checked with protected fields off-frame"),
        dict(army,key=P+"army",locator="Pinned literal name-band census; no matching exact field or machine-only zero-padded lead for the compared rows"),
        source(P+"hayashi",HAYASHI+"#page=52","Asian American Mata Hari: Gender, Race, and the OSS during World War II",
               "Brian Masaru Hayashi","Konan University Research Institute","2018-02-23",
               "Physical PDF image 52; June 1944 hiring in Kunming, not prior work",C),
        source(P+"hayashi-note",HAYASHI+"#page=69","Asian American Mata Hari: Gender, Race, and the OSS during World War II",
               "Brian Masaru Hayashi","Konan University Research Institute","2018-02-23",
               "Physical PDF image 69, note 3; RG 226, Entry 224, Box 116, File 39",C),
        source(P+"moca",MOCA,"Oral History Interview with Elsie Chang and Professor Jeffrey Barlow at Pacific University",
               None,"Museum of Chinese in America",None,
               "2007.006.071, interview summary and 09:09 segment index; name lead, not an OSS link",B),
        source(P+"puc","https://www.puc.edu/_media/pdf/alumni/viewpoint/2009/Viewpoint_Spring_09.pdf#page=9",
               "No Lightweight","Lainey S. Cronk","Pacific Union College","2009",
               "ViewPoint, Spring 2009, physical PDF image 9; Elsie F.S. Chang, class date 1943, compared as a candidate only",B),
        source(P+"shd","https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_C.pdf#page=345",
               "Dossiers individuels de résistants, lettre C","Service historique de la Défense","Musée de la Résistance en ligne",None,
               "GR 16 P, physical PDF image 345; Changeux surname band, no given name Jacques",A),
        source(P+"lenox","https://www.townoflenox.com/DocumentCenter/View/255/Church-on-the-Hill-Cemetery-Burials#page=10",
               "Church on the Hill Cemetery Burials",None,"Town of Lenox",None,
               "Physical PDF image 10; Channing, Aleid Kathleen name, no wartime posting",A),
        source(P+"stonington","https://www.stoningtonveteransmonument.org/search.html",
               "Search the Stonington Veterans Monument",None,"Stonington Veterans Monument",None,
               "Search surname Channing; A Kathleen name entry without branch or dates",B),
        source(P+"harvard","https://www.thecrimson.com/article/1936/9/26/glen-cunningham-to-greet-cross-country/",
               "Glen Cunningham to Greet Cross Country Runners on Tuesday",None,"The Harvard Crimson","1936-09-26",
               "Text naming Hayden Channing, class of 1937; student namesake pending identity",C),
        source(P+"cia","https://www.archives.gov/files/research/jfk/releases/2022/104-10225-10000.pdf#page=13",
               "Record 104-10225-10000, CIA document release","Central Intelligence Agency","National Archives and Records Administration","1952-11-26",
               "Physical PDF image 13, dated document signed Hayden Channing; postwar identity lead only",A),
        source(P+"yale","https://ead-pdfs.library.yale.edu/5845.pdf#page=17",
               "Guide to the William Rose Benét Papers","Michael L. Forstrom","Beinecke Rare Book and Manuscript Library","2017",
               "YCAL MSS 1100, p. 17, Box 8, Folder 311; June 27, 1936 letter; bracketed expansion uncertain",B),
        source(P+"rihs","https://www.rihs.org/dear-howard/","Dear Howard","Phoebe Bean","Rhode Island Historical Society","2016-03-29",
               "Howard Millar Chapin, September 1940 date; namesake exclusion, not a match",B),
    ]
    cases={r:(name,box,OLD,1,"high_confidence" if r==23 else "ambiguous" if r in IDENTITY_REVIEW else "unresolved",
              "needs_identity_review" if r in IDENTITY_REVIEW else "requires_archival_review",
              None,review,f"Box {box}: {follow}",("army",*context),[])
           for r,(name,box,_,review,follow,context) in CASES.items()}
    out=assemble(db,started,completed,docs,[],cases,page=76,prefix=P,
                 reviewer="Before OSS: page 76 source and earlier-career review")
    for d in out["sources"]:
        d["access_date"]=DATE
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        name,_,counts,review,_,context=CASES[r]
        scope="rendered index, pinned Army name band and eligible references, and case-specific exact and variant searches"
        if context:
            scope+="; inspected the cited alternate sources or finding aids"
        a.update(query_text=f"{name}: {scope}.",query_variant_type="single_log_disposition_manual_revisit",
                 research_notes=f"Reviewed {scope}. Literal Army surname/given-name band: {sum(counts)} records, not identified people.",
                 rejection_reasons=review)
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
