"""Revisit ten page-77 dispositions and document Howard M. Chapin's earlier work."""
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
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc

DATE = "2026-12-01"
P = "b1275-page77-"
Q = "b1275-howard-chapin-"
OUT = ROOT / f"research/evidence-chapin-chapman-recheck_batch-1275_{DATE}.json"
NEGATIVE = "no_reliable_result_after_protocol"
ARCHIVE = "requires_archival_review"
REVIEW = "needs_identity_review"
DARTMOUTH = "https://archive.dartmouthalumnimagazine.com/article"
ENTRY214 = "https://www.archives.gov/iwg/declassified-records/rg-226-oss/entry-214.html"
ENTRY210 = "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/entry-210.pdf#page=127"

# Row, printed name, box, literal Army first/last-name band (agreement or
# no initial required / initial absent / initial different), disposition, notes.
CASES = {
    2: ("James Chapin",117,(13,0,0),REVIEW,
        "The other Box 117 row prints James P. Chapin. The Entry 210 Congo dossier WN 14241 also uses James P. Chapin. That reinforces the initialed reference and has no cross-reference to the separate uninitialed row. Thirteen literal Army returns cannot be assigned from the name alone.",
        "Request both indexed jackets separately and the relevant identifying cover or appointment pages in WN 14241. Compare signed name, dates and any cross-reference before copying the museum career or merging.",("congo",)),
    3: ("Albert H Chapman",118,(0,2,24),ARCHIVE,
        "No pinned Army exact field match and no literal candidate with H. The language-school directory lead was a row collision, not this name. Initial-less Army candidates lack a corroborating identifier.",
        "Request the application and verify the original protected field and full middle name. Establish service or civilian status and first posting before pursuing the Army namesakes.",()),
    4: ("Donald F Chapman",118,(3,2,59),REVIEW,
        "Three literal records agree on F, but the leading-zero comparison was not an exact identifier check and returned no match. Dartmouth's war directory shows a Don H. Chapman, not Donald F.",
        "Check full middle name, branch and first assignment in the Box 118 jacket before selecting any Army candidate. Do not conflate Donald F. with Don H.",("dart-war",)),
    5: ("Dwight W Chapman Jr.",118,(0,0,0),ARCHIVE,
        "Jr. is printed in the given-name cell. Harvard's repository identifies Dwight Westley Chapman for a 1927 psychology thesis without the suffix or any OSS connection; a separate later bank-employment lead likewise lacks a bridge. These are not evidence of the indexed person's education or employment.",
        "Compare signed full name and Jr. with the thesis author or other candidates only if the personnel file supplies independent school, occupation or posting evidence.",("harvard",)),
    7: ("Frank M Chapman",118,(0,4,28),ARCHIVE,
        "The literal Army band gives no agreeing M. The ornithologist Frank Michler Chapman is a same-initial candidate, not a verified identity; James P. Chapin's museum connection supplies no link. CIA material for Frank M. Chapin spells a different surname.",
        "Confirm the surname and full middle name using the original jacket. Separate Chapin, Chapman and the museum candidate unless additional identifying evidence links them.",("cia-chapin",)),
    8: ("George K Chapman",118,(1,6,97),REVIEW,
        "One Army name-band entry agrees on K, but there is no protected identifier for this index row. The dated Illinois namesake notice and other George Chapmans do not link the Army evidence to the wartime filing.",
        "Use the signed middle name, location at hiring and first duty station to compare the one Army K lead and any other George K. Chapman candidate.",()),
    10: ("Horace L Chapman",118,(0,0,3),REVIEW,
         "All three Army name returns have a different initial. A Cleveland Public Library directory lists a Horace L. Chapman among Squire, Sanders & Dempsey personnel, but neither the dated career sequence nor an OSS match is established. An incorporation listing is a lead, not evidence of employment.",
         "Obtain full signed identity and job history in Box 118. If it identifies the Ohio lawyer, check pre-1942 bar and firm directories and request the original corporate filing separately.",("cleveland",)),
    11: ("Jack F Chapman",118,(1,4,33),REVIEW,
         "One Army return agrees on F; there is no protected index identifier. John and Jack cannot be treated as aliases without evidence, and the namesake burial lead does not establish an OSS connection.",
         "Confirm signed forename and full middle name plus a unit or location before using the Army F record or expanding Jack to John.",()),
    15: ("Lois Chapman",118,(0,0,0),ARCHIVE,
         "The index has no middle initial. The empty Army name band cannot distinguish civilian service, different surnames or omissions. Directory and wartime exact-name variants did not link any previous role.",
         "Seek the signed full name and documented alternate surname, appointment date and application with last civilian work.",()),
    16: ("Mae J Chapman",118,(0,0,0),ARCHIVE,
         "The original prints Mae J. Exact and May spelling variations did not give a corroborated wartime identity; general name directories are not sufficient evidence. The Army band is empty.",
         "Confirm actual given and middle names, location at initial appointment, and earlier occupation. Keep Mae as printed pending signed evidence.",()),
}


def validate_baseline(db, archive):
    rows={row["source_row_number"] for row in audit_dispositions(db,limit=500,single_attempt=True)["people"]
          if row["source_page"]==77}
    if rows!=CASES.keys():
        raise ValueError("The one-log page-77 selection changed.")
    fields={r["row"]:r for r in compare(db,archive,77,77,True)["rows"] if r["row"] in CASES}
    expected={3:"exact_eight_digit",4:"seven_digit_zero_padded_lead"}
    if fields.keys()!=expected.keys() or any(
        data["comparison_basis"]!=expected[r] or data["matches"] or data["shared_identifier"]
        for r,data in fields.items()
    ):
        raise ValueError("Recheck eligible page-77 fields.")
    inputs=[r for r in db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial
                                     FROM source_records WHERE source_page=77""") if r[0] in CASES]
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as payload:
        counts,total,digest=count_candidate_prefixes(inputs,payload)
    if (total,digest)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256):
        raise ValueError("Unverified Army input.")
    for r in CASES:
        group=counts[r]
        if (group["middle_agrees"]+group["middle_not_required"],group["middle_absent"],
            group["middle_differs"])!=CASES[r][2]:
            raise ValueError(f"Recheck literal Army band, row {r}.")


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("End time precedes review start.")
    validate_baseline(db, archive)
    idx,army,_,_=official()
    war_dir_args=(DARTMOUTH+"/1943/8/1/dartmouth-war-directory","Dartmouth War Directory",
                  None,"Dartmouth Alumni Magazine","1943-08")
    docs=[
        dict(index_doc(idx,P,77,2,117),archival_identifier="RG 226, Entry A1-224, Boxes 117–118",
             locator="Printed p. 77, rows 2–5, 7–8, 10–11, 15–16; names visually checked"),
        dict(army,key=P+"army",locator="Pinned name bands; no exact or leading-zero comparison hits for the two eligible rows"),
        source(P+"congo",ENTRY210,"Records of the Office of Strategic Services, Entry 210",
               "National Archives and Records Administration","National Archives and Records Administration",None,
               "PDF image 127, WN 14241 beginning and conclusion; James P. Chapin, no bridge to the uninitialed row",A),
        source(P+"dart-war",*war_dir_args,"Class of 1928; Don H. Chapman has a different middle initial",B),
        source(P+"harvard","https://hollisarchives.lib.harvard.edu/download_collection_pdf/hua27024.pdf#page=11",
               "Harvard and Radcliffe theses in psychology",None,"Harvard University Archives",None,
               "PDF image 11, Chapman, Dwight Westley, AB 1927; no Jr. or OSS identifier",B),
        source(P+"cleveland","https://cplorg.contentdm.oclc.org/digital/api/collection/p16014coll29/id/59058/download#page=1",
               "Cleveland city directory, Squire, Sanders & Dempsey listing",None,"Cleveland Public Library",None,
               "Item 59058, firm list; exact displayed name but no pre-OSS date or identity link",B),
        source(P+"cia-chapin","https://www.archives.gov/files/research/jfk/releases/2025/0318/104-10222-10000.pdf",
               "Record 104-10222-10000, CIA document release","Central Intelligence Agency",
               "National Archives and Records Administration",None,
               "Clearance correspondence names Frank M. Chapin, not Frank M. Chapman; no pre-OSS finding",A),
    ]
    cases={r:(name,box,NEGATIVE,1,"ambiguous" if status==REVIEW else "unresolved",status,
              None,notes,f"Box {box}: {follow}",("army",*refs),[])
           for r,(name,box,_,status,notes,follow,refs) in CASES.items()}
    out=assemble(db,started,completed,docs,[],cases,page=77,prefix=P,
                 reviewer="Before OSS: Chapin and Chapman documentary review")
    for a in out["research_attempts"]:
        row=int(a["key"].rsplit("-",1)[1])
        name,_,counts,_,notes,_,refs=CASES[row]
        scope="visually verified index, pinned Army name band and eligible references, and case-specific exact and variant discovery"
        a.update(query_text=f"{name}: {scope}.",query_variant_type="single_log_disposition_manual_revisit",
                 research_notes=f"Reviewed {scope}. Literal Army surname/given-name band: {sum(counts)} records, not identified people.",
                 rejection_reasons=notes)

    howard_sources=[
        index_doc(idx,Q,76,46,117),
        source(Q+"1946",DARTMOUTH+"/1946/1/1/1928","Class Notes: 1928","Osmun Skinner and Bruce M. Lewis",
               "Dartmouth Alumni Magazine","1946-01","Legion of Merit citation for Howard M. Chapin, AUS, 2677th Regiment, OSS; return to General Foods",B),
        source(Q+"1939",DARTMOUTH+"/1939/10/1/1928","Class Notes: 1928","Osmun Skinner",
               "Dartmouth Alumni Magazine","1939-10","Class note on cereal-group advertising manager since August 1",B),
        source(Q+"1932",DARTMOUTH+"/1932/2/1/class-of-1928","Class of 1928","LeRoy C. Milliken",
               "Dartmouth Alumni Magazine","1932-02","Class note lists Chapin in General Foods advertising, New York",B),
        source(Q+"obit",DARTMOUTH+"/1953/11/1/deaths","Deaths: Class of 1928",None,
               "Dartmouth Alumni Magazine","1953-11","Class of 1928 obituary, earlier civilian posts and OSS service; associated portrait caption supplies full name",B),
        source(Q+"trade","https://www.worldradiohistory.com/Archive-Sponsor-Magazine/1948/Sponsor-1948-05-1.pdf#page=14",
               "Sponsor: profile of Howard Chapin",None,"Sponsor (scan at World Radio History)","1948-05-01",
               "PDF image 14, first hire by General Foods in 1929, Dartmouth background",B),
        source(Q+"war-dir",*war_dir_args,"Class of 1928; Howard M. Chapin listed as Captain, Army of the United States",B),
        dict(source(Q+"entry214",ENTRY214,"Records of the Office of Strategic Services, Entry 214",
                    "National Archives and Records Administration","National Archives and Records Administration",None,
                    "Box 3, WN 24501: Horace Andrews to Howard Chapin, August 9, 1944; finding aid, not file inspection",A),
             archival_identifier="RG 226, Entry 214, Box 3, WN 24501"),
    ]
    employers=[
        organization(Q+"general-foods","General Foods Corporation","food_manufacturer","business_and_industry",
                     aliases=["General Foods","General Foods Corp."],
                     normalization_notes="Use the historical corporation named in the 1930s sources, not a current brand or successor."),
        organization(Q+"silver-burdett","Silver, Burdett & Co.","book_publisher","business_and_industry",
                     normalization_notes="Historical publisher named in the Dartmouth obituary; no successor relation inferred."),
    ]
    notes=("The January 1946 Dartmouth article reproduces the official citation for exact-name Howard M. Chapin of OSS "
           "and reports his return to General Foods. The wartime directory corroborates his Army commission, Entry 214 "
           "dates his wartime correspondence, and the obituary and caption tie Howard Mulford Chapin to the Dartmouth "
           "class and the same wartime command. The Rhode Island librarian Howard Millar Chapin, who died in 1940, is a different person.")
    roles=[
        result("general-foods","General Foods Corp.","Advertising and marketing; cereal-group advertising manager by 1939",
               "employment","high",B,"Company entry year; 1939 position dated by the October issue; departure date unknown",
               "documented_prewar",
               "Howard M. Chapin joined General Foods in 1929 and was its cereal-group advertising manager by August 1939. It is his last documented civilian employer before wartime service.",
               "Contemporary class notes and the trade profile establish prewar employment; the obituary places the company's advertising and marketing work before wartime duty and reports a return afterward. The exact military entry, civilian leave and first OSS assignment dates are unverified. No direct civilian-to-OSS transfer is asserted.",
               ("1932","1939","obit","trade"),("1946","war-dir","entry214"),start="1929",
               location=("New York","New York","United States"),last=True),
        result("silver-burdett","Silver, Burdett & Co.","Assistant to the advertising manager","employment","high",B,
               "After college and before the documented 1929 move; month unknown","documented_prewar",
               "Before joining General Foods in 1929, Chapin worked for book publisher Silver, Burdett & Co. as assistant to the advertising manager.",
               "The institutional obituary gives the sequence and title; the independent trade profile corroborates the 1929 beginning of the subsequent job. No precise date of hire with the publisher is established.",
               ("obit",),("trade","1946")),
    ]
    follow=("Box 117: request the signed early employment and service chronology, including the date he left General Foods, "
            "first Army assignment, and transfer or appointment into OSS. Compare Entry 214 Box 3, WN 24501; do not imply "
            "that the operational letter is the original personnel jacket.")
    extra=assemble(db,started,completed,howard_sources,employers,
                   {46:("Howard M Chapin",117,ARCHIVE,2,"high_confidence","verified_employer_found",
                        ["Howard Mulford Chapin","Howie Chapin"],notes,follow,("1946","war-dir","entry214"),roles)},
                   page=76,prefix=Q,reviewer=out["reviewer"])
    extra["person_updates"][0].update(personnel_category="commissioned_army_officer",commissioned_officer=True)
    extra["research_attempts"][0].update(
        query_text="Howard M Chapin: paired prewar employment notices with the wartime Army directory, OSS finding aid and transcribed citation.",
        query_variant_type="documentary_identity_and_civilian_sequence",
        rejection_reasons="Rejected the pre-OSS-deceased Rhode Island librarian. Did not infer a direct transfer from General Foods or date of first OSS duty.")
    for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
        out[key].extend(extra[key])
    for d in out["sources"]:
        d["access_date"]=DATE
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
