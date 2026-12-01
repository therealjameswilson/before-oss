"""Review the eight single-log negative dispositions on printed page 44."""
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
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc

P = "b1271-p44-recheck-"
DATE = "2026-12-01"
OLD = "no_reliable_result_after_protocol"
OUT = ROOT / f"research/evidence-page44-recheck_batch-1271_{DATE}.json"
OBITUARY = "https://pubs.acs.org/cenear/article-pdf/61/18/46/11180279/cen-v061n018.p046.pdf#page=1"
COMMENCEMENT = "https://hdl.handle.net/1853/77518"
HQ = "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-folder-list.pdf#page=3"
GREEK_ROSTER = "https://ossog.info/personnel.html"
BOOTH_PAPER = "https://oregonnews.uoregon.edu/lccn/2019260070/1952-03-13/ed-1/seq-2/"
BORDEN_REFERENCE = "https://www.jstage.jst.go.jp/article/elsj/33/2/33_307/_pdf#page=33"

# Exact surname and given-name tokens; middle agrees, absent, and differs.
CASES = {
    18: ("William J Boone Sr.",68,(10,5,92),
         "The rendered row includes Sr. The literal Army band has 107 records, of which ten agree on the middle initial. This scan does not test a suffix; no record has an independently established link to this OSS file.",
         "Find the signed full name with suffix, residence and branch. If confirmed Army enlisted, compare the HQ cards in roll 2 only as a secondary name-range lead.",
         ()),
    22: ("George C Boosalis",68,(0,0,0),
         "The printed middle initial is C. A reviewed OSS roster names George G. Boosalis, but the original-field check yielded no Army hit. The roster does not bridge the initial and reference or document civilian employment.",
         "Check the signed initial, branch, unit and reference. Compare the Greek Operational Group roll and HQ roll 2 only as leads; do not merge with George G. without direct evidence.",
         ("greek",)),
    24: ("Robert O Boote",68,(0,0,0),
         "The published obituary directly ties the uncommon exact name to the Army in OSS and reports a 1941 graduation. The June commencement search did not corroborate the name; no degree subject, C.O.I. assignment, pre-service employer or date of entry into OSS is supplied.",
         "Request signed appointment and first Army and OSS orders. Check degree ledger, commencement supplements or alumni registration for term and subject. HQ roll 16 is only an officer-card name-range lead.",
         ("obit","commencement","gt-history")),
    25: ("Alfred W Booth",68,(1,0,5),
         "The index shows no suffix. The one agreeing Army middle-initial candidate carries Jr. Missing or additional suffix text can be compatible, but the index lacks a protected field and no independent corroboration supports a merge.",
         "Find the signed name and suffix if any, residence, military branch and work history. Keep the Alfred W. Booth Jr. candidate separate pending corroboration.",
         ()),
    26: ("Edwin R Booth",68,(2,1,18),
         "Two Army name candidates agree on the middle initial, but neither is linked to the printed field. The one-zero machine comparison did not return a hit; no alternative service entry or job is accepted.",
         "Verify the protected reference form, residence, branch and signed appointment. Then compare signed evidence before using either namesake.",
         ()),
    27: ("Joel C Booth",68,(0,0,0),
         "The Army name band returned no literal match. An accessible Oregon newspaper page is postwar and provides no service or archival link; it does not justify assigning the Oregon physician's occupation to the indexed person.",
         "Verify the middle name, branch, residence and location of first posting before using any Joel Clarence Booth or other record.",
         ("oregon",)),
    36: ("Arthur R Borden Jr.",69,(0,0,2),
         "Arthur, Jr., middle initial R, and Maj were visually confirmed. Both Army name-prefix returns differ on the middle initial. The matching postwar publication by Arthur R. Borden is not an officer-file or early-employment bridge.",
         "Confirm branch and commission, and compare the signed officer reference and pre-OSS posting. If Army, check HQ roll 16 as a secondary finding-aid lead only.",
         ("dictionary",)),
    38: ("Thelma Bordern",69,(0,0,0),
         "The rendered surname is Bordern. Neither Borden nor Bordner search results establish a transcription error, alternative identity or earlier role; there is no literal Army name-prefix match.",
         "Request the original application and signed name, location, affiliation, and first assignment. Keep spelling variants as search leads, not corrections.",
         ()),
}


def validate_baseline(db, archive):
    reviewed = {int(r["source_row_number"]) for r in audit_dispositions(db,limit=500,single_attempt=True)["people"]
                if r["source_page"]==44}
    if reviewed != CASES.keys():
        raise ValueError("Recheck the page 44 single-attempt selection.")
    inputs = [r for r in db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial
                                      FROM source_records WHERE source_page=44""") if r[0] in CASES]
    comparison = compare(db,archive,44,44,True,True)
    results = {i["row"]:i for i in comparison["rows"] if i["row"] in CASES}
    if results.keys() != {22,26}:
        raise ValueError("Review which fields were eligible for Army comparison.")
    for row,basis in ((22,"exact_eight_digit"),(26,"seven_digit_zero_padded_lead")):
        i = results[row]
        if i["matches"] or i["comparison_basis"]!=basis or i["shared_identifier"]:
            raise ValueError(f"The expected separate Army field gap changed at row {row}.")
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as payload:
        counts,total,digest=count_candidate_prefixes(inputs,payload)
    if (total,digest)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or counts.keys()!=CASES.keys():
        raise ValueError("The Army name census was not verified.")
    for r,count in counts.items():
        seen=tuple(count[f"middle_{t}"] for t in ("agrees","absent","differs"))
        if seen!=CASES[r][2]:
            raise ValueError(f"Recheck literal Army candidate counts at row {r}.")


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("End time precedes review start.")
    validate_baseline(db,archive)
    idx,army,tech,_=official()
    docs = [
        dict(index_doc(idx,P,44,24,68),archival_identifier="RG 226, Entry A1-224, Boxes 68–69",
             locator="Printed p. 44, rows 18, 22, 24–27, 36 and 38; protected fields withheld"),
        dict(army,key=P+"army",locator="Pinned name-band census and two eligible field comparisons; not an officer register"),
        dict(tech,key=P+"tech",locator="Images 44–46, historical Army merged-file layout"),
        source(P+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services","National Archives and Records Administration",None,
               "UD-WX1567, box 100; PDF images 2–3: roll 2 enlisted range; roll 16 begins the Army officer range; no cards inspected",A),
        source(P+"greek",GREEK_ROSTER,"OSS Operational Groups: Personnel",None,"OSS Operational Groups historical website",None,
               "Greek Operational Group roster, Sergeant George G. Boosalis; divergent initial and not a match to the indexed C.",C),
        dict(source(P+"obit",OBITUARY,"People: Deaths","Chemical & Engineering News","American Chemical Society","1983-05-02",
                    "Printed p. 46, middle column, Robert O. Boote; visual review of publication PDF image 1",C),
             archival_identifier="DOI 10.1021/cen-v061n018.p046",rights_notes="Citation and brief project paraphrase only; no scan republished."),
        dict(source(P+"commencement",COMMENCEMENT,"51st Annual Commencement","Georgia School of Technology","Georgia Tech Library, University Archives","1941-06-09",
                    "Program scans, nine PDF images; no literal Boote text hit; image 6 (printed p. 5) reviewed visually",B),
             archival_identifier="hdl:1853/77518; archival object 52234",
             rights_notes="In Copyright – Non-Commercial Use Permitted. No page is reproduced."),
        source(P+"gt-history","https://www.gatech.edu/about/history-traditions","History, Traditions, and Tech Lingo",
               "Georgia Institute of Technology","Georgia Institute of Technology",None,"Institution history, 1948 change of name",B),
        source(P+"oregon",BOOTH_PAPER,"The Sentinel (Cottage Grove, Oregon)",None,"University of Oregon, Historic Oregon Newspapers","1952-03-13",
               "Image 2, Booth result; postwar namesake discovery only, no OSS link",C),
        source(P+"dictionary",BORDEN_REFERENCE,"The Development of Negative-Initial Constructions in the History of English",None,
               "English Linguistic Society of Japan / J-STAGE",None,"PDF image 33, 1982 Arthur R. Borden dictionary reference; postwar-only",C),
    ]
    school = dict(key=P+"school",canonical_name="Georgia School of Technology",historical_name="Georgia School of Technology",
                  aliases=["Georgia Tech","Georgia Institute of Technology"],organization_type="technical college",
                  sector="academia_and_research",city="Atlanta",state_or_region="Georgia",country="United States",
                  normalization_notes="Georgia School of Technology was the institution's name in 1941; the school dates its change to Georgia Institute of Technology to 1948. The obituary uses the later name.")
    edu = result("school","Georgia Institute of Technology","College student (reported graduation)","student","medium",C,
                 "1941 graduation reported retrospectively; exact term and degree not verified","documented_prewar",
                 "A 1983 Chemical & Engineering News death notice reports that Boote graduated from Georgia Tech in 1941.",
                 "The June 1941 program did not corroborate the name; it does not cover all records and is not proof of absence. No degree subject, enrollment dates, employment, or sequence into military service is established. The reported year predates the OSS's creation.",
                 ("obit",),("index","commencement","gt-history"),end="1941",location=("Atlanta","Georgia","United States"))
    cases = {}
    for r,(name,box,counts,review,follow,context) in CASES.items():
        identity,status,findings = "unresolved","requires_archival_review",[]
        if r==24:
            identity,findings="high_confidence",[edu]
            match=("The published ACS notice names the uncommon Robert O. Boote and explicitly reports Army service as a major in the Office of Strategic Services. "
                   "That supports the index match independently of the reported college, without a confirmed private-field linkage or earlier Army assignment.")
        else:
            match=review
            if r==22:
                identity,status="ambiguous","needs_identity_review"
        cases[r]=(name,box,OLD,1,identity,status,None,match,f"Box {box}: {follow}",("army","tech","hq",*context),findings)
    out=assemble(db,started,completed,docs,[school],cases,page=44,prefix=P,
                 reviewer="Before OSS: printed row, name census, and archive follow-up")
    for d in out["sources"]:
        d["access_date"]=DATE
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        name,_,counts,review,_,context=CASES[r]
        scope="printed index image, pinned Army name band, case-specific exact and variant searches, and HQ finding aid"
        if r==24:
            scope+="; original ACS obituary scan and Georgia Tech 1941 program"
        elif context:
            scope+="; accessible alternate document"
        a.update(query_text=f"{name}: {scope}.",query_variant_type="single_log_disposition_manual_revisit",
                 research_notes=f"Reviewed {scope}. The Army comparison counted {sum(counts)} literal surname/given-name records, not uniquely identified people.",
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
