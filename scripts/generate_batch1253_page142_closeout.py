"""Review page 142’s remaining 29 profiles without merging adjacent originals."""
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
from scripts.list_source_inspection_gaps import select_gaps


PAGE, DATE, P = 142, "2026-12-01", "b1253-p142-close-"
REVIEWER = "Before OSS: page 142, Fawcus's ski instruction and guarded name comparisons"
OUT = ROOT / "research/evidence-page142-closeout_batch-1253_2026-12-01.json"
I, R, W, F, T = "needs_identity_review", "requires_archival_review", "in_progress", "candidate_found", "needs_temporal_review"
MARINES = "https://www.ibiblio.org/hyperwar/USMC/USMC-OSS/USMC-OSS-11.html"
ARMY_SKI = "https://cgsc.contentdm.oclc.org/digital/api/collection/p4013coll8/id/4458/download#page=32"
YOSEMITE = "https://www.yosemite.ca.us/library/yosemite_sentinel/"
OSS_FAWCUS = "https://libertysquarephoto.com/2023/02/17/shadow-warriors/"
FAUST = "https://www.newtownbee.com/04182016/sonja-faust-liljengren/"
PRESS = {12:5,15:1,23:4,33:2,34:2}

# Name, box, disposition, first/family name count, agreeing middle count,
# reviewed outcome, box follow-up, and any supplementary sources inspected.
HOLDS = {
    1:("Louis Faucher",229,I,2,0,
       "The printed French Lieutenant Colonel is not identified by the two different literal Army candidates or by a French name-only wartime radio lead. No independent source establishes that lead’s rank or identity with this filing.",
       "Compare signed French full name, rank history and Allied assignment. Keep the Louis radio lead and the Roger filings separate.",("louis-lead",)),
    3:("Roger L Faucher",229,I,0,0,
       "No literal Army candidate. The neighboring Roger L.R. filing is explicitly USNR and has a distinct grade. The Marine history does not establish that this shorter ungraded original is the same person.",
       "Compare the two signed dossiers and earliest assignments before sharing their careers or merging the profiles.",("roger-marine",)),
    4:("John W Faulds",229,I,2,0,
       "Two literal Army names give H. or Jr. and private-grade entries, not independent confirmation of the printed Colonel with W. No occupation is assigned from either.",
       "Find the signed full name, branch, dated colonel commission and earlier locality.",()),
    5:("Eileen Faulkner",230,R,0,0,
       "No literal Army name or independently verified wartime role. Other Faulkner filings and variant first names do not establish this person’s occupation.",
       "Confirm signed spelling, first wartime posting and dated earlier workplace.",()),
    10:("Henry G Fauser",230,R,0,0,
        "Neither the exact field nor the literal name returned an Army card. The same surname in period directories is not evidence for the indexed Henry G.",
        "Compare signed full G., protected field type, and dated locality and posting before assigning an employer.",()),
    12:("R J Fawcett",230,F,0,0,
        "No literal name record for the initials as printed. The saved newspaper pointers do not confirm the expanded given names or date an earlier job for this filing.",
        "Verify signed full names, date and locality, then examine the saved Washington newspaper leads without assuming what R. or J. stands for.",()),
    14:("Harold C Faxon",230,R,0,0,
        "No literal Army card or inspected dated employment source identifies the indexed C. Later nominal matches do not establish earlier work.",
        "Obtain signed full name, first assignment and locality, then check appropriate employer and institutional records.",()),
    15:("Edward H Fay",230,F,21,1,
        "One of twenty-one first-and-family-name cards gives H. The unnumbered filing and saved news pointer do not corroborate its date, unit or occupation.",
        "Compare signed H. and first posting with a separately dated location; review the saved 1942 page.",()),
    16:("Harold Van V Fay",230,R,0,0,
        "No literal Army result for the compound given names. The printed Van and V. do not establish a longer surname, nor can the nearby Fay filings supply an earlier occupation.",
        "Confirm signed name order and date and place of first assignment before searching under variants.",()),
    17:("Isabel J Fay",230,R,0,0,
        "No literal Army candidate or separately dated role for the complete printed name. Isabella is not adopted as an alias without documentary support.",
        "Compare signed full J., dated locality and first appointment, and then independent workplace evidence.",()),
    18:("Mary Ellen Fay",230,R,0,0,
        "No literal Army result for both given names. Searches of the name cannot select a dated institutional or workplace record for the original.",
        "Find signed full name, duty and location and use the same chronology to verify any earlier employer.",()),
    19:("Robert J Fay",230,I,37,3,
        "The exact printed field did not match. Three of thirty-seven literal Army records give J. and no other identifying fact selects one for this filing.",
        "Confirm signed J., number type and independently dated posting or work record.",()),
    23:("John W Fearing",230,F,2,0,
        "The two literal Army cards give F. and R. and neither is attributable to the W. filing. The saved press leads and short field do not independently distinguish the identity.",
        "Check complete W. and original protected field before using the period press leads; compare the earliest assignment and locality.",()),
    25:("Frances C Fearseth",230,R,0,0,
        "The printed distinctive surname has no literal Army match or separately dated workplace that cross-references the C. filing.",
        "Use signed spelling and first posting to trace a period institutional or civilian record.",()),
    27:("Alex V Fedrigo",230,R,0,0,
        "Neither the exact field nor literal name located an Army card. The Alexander expansion and similar-family names remain unproven.",
        "Obtain the signed V., full name and field type plus earliest duty before considering any occupation.",()),
    28:("Julius H Fedynik",230,R,0,0,
        "The exact Army lookup and literal name did not match. No dated source independently confirms another spelling or an earlier job.",
        "Check signed H., surname and field type and establish the first dated posting and earlier locality.",()),
    29:("Russell A Feeback",230,I,0,0,
        "No literal name or exploratory padded-field match. The printed Second Lieutenant grade does not supply a date, Army unit or earlier work.",
        "Check the signed A., dated commission and posting, then seek the occupational statement.",()),
    30:("Molly Ann Feece",230,R,0,0,
        "No literal Army candidate or inspected dated job for both given names. Spelling alternatives and later named persons do not independently identify this filing.",
        "Verify signed names, dated service or civilian appointment, and a corresponding locality or employer record.",()),
    31:("Joseph P Feehan",230,I,8,0,
        "Eight literal Army first-and-family names do not include a P. match. Nothing in the unnumbered filing selects a different middle name or specific employer.",
        "Compare signed full P., first service or office, and a separately dated local record.",()),
    33:("Robert W Feeney",230,F,19,0,
        "Nineteen literal Army first-and-family names yield no W. match. This unnumbered filing and the adjacent short-numbered one remain separate; a newspaper lead shared between them does not distinguish or unite them.",
        "Compare both signed W. originals and dates before deciding which newspaper or prior job, if any, belongs to this one.",()),
    34:("Robert W Feeney",230,F,19,0,
        "The same literal candidates as the adjacent filing contain no W. match. The exploratory padded lookup did not match this short numbered original. Shared press leads do not justify transferring a role from one to the other.",
        "Check signed full name, type of number, dates and separate localities for both originals before any occupation or identity consolidation.",()),
    39:("Arnold L Fein",230,I,3,1,
        "One of three literal Army candidates gives L. and a July 1942 private grade. The exploratory padded field did not match and no dated commission connects that card to the printed Captain.",
        "Verify complete L., officer field and signed first commission, then check earlier military or civilian records.",()),
    41:("Alvin Feit",231,I,2,0,
        "Two literal Army cards have different dates and civilian codes. Neither has an independent crosswalk to the unnumbered filing.",
        "Use signed full name, first assignment and a second identifier such as period locality to distinguish the candidates.",()),
    42:("Constance E Feldman",231,R,0,0,
        "No literal Army-name record or separately dated career evidence ties E. to the original. Same-surname dossiers do not establish pre-OSS work.",
        "Verify the signed E., dated first posting and earlier civilian locality or employer.",()),
    45:("Leon Feldman",231,I,14,0,
        "Fourteen literal Army-name cards compete for two Leon Feldman filings. This one gives Second Lieutenant and no corroborating field. Neither the shared name nor the nearby separate filing identifies a particular employer.",
        "Compare the original commission, full name and first duty against the short-numbered ungraded original; leave the filings separate.",()),
    46:("Leon Feldman",231,I,14,0,
        "The same fourteen literal Army cards do not resolve the six-character, ungraded filing. The nearby Second Lieutenant entry does not identify this person or provide a civilian history.",
        "Verify number type, signed name and dated first duty; compare both originals without inferring duplication.",()),
}


def documents():
    idx,army,tech,codes=official()
    docs=[dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=142",
               archival_identifier="RG 226, Entry A1-224, Boxes 229–231",locator="Printed p. 142; protected fields withheld"),
          dict(army,key=P+"army",locator="Pinned exact, padded, and literal-name comparisons; protected fields withheld"),
          dict(tech,key=P+"tech",locator="Distinct Army enlistment and reserve formats; entry grades are not the later OSS grades"),
          dict(codes,key=P+"codes",locator="Image 170, category 0-06; broad civilian group, not a named employer")]
    for k,url,title,author,publisher,date,locator,quality in (
        ("louis-lead","https://www.cnd-castille.org/wp-content/uploads/2021/10/infiltrations_into_france.pdf#page=163",
         "Historique des infiltrations en France, revision 103","Marcel Treville","CND-Castille historical association","2021-07-31",
         "Image 163; Louis Faucher as a French wartime radio lead, without the printed rank or verified OSS link",C),
        ("roger-marine",MARINES,"Herringbone Cloak—GI Dagger: Marines of the OSS, chapter 11","Major Robert E. Mattingly, USMC",
         "Marine Corps Command and Staff College; HyperWar transcription","1979-05-10","Printed pp. 150–152 and 159; Petty Officer Roger Faucher on wartime OSS duty; no pre-OSS chronology",A),
        ("sonja-obit",FAUST,"Sonja Faust Liljengren",None,"The Newtown Bee","2016-04-18",
         "Career paragraphs identify Bassick graduation in 1944 and wartime OSS in Washington; no exact accession date",C),
        ("sonja-archive","https://bportlibrary.org/hc/wp-content/uploads/BHC-MSS-0163-World-War-II-Collection.pdf#page=4",
         "World War II Collection: finding aid",None,"Bridgeport History Center, Bridgeport Public Library",None,
         "BHC-MSS 0163, Series IV, folder 12, Bassick High School student war records; inventory only, not a name crosswalk",B),
        ("fawcus-army",ARMY_SKI,"Army study of the development of mountain troops",None,"U.S. Army Command and General Staff College digital library",None,
         "Image 32, section on February 1942 Mt. Rainier training; Fawcus among the instructors who helped set up the school",A),
        ("fawcus-1942",YOSEMITE+"1942.pdf#page=12","Yosemite Sentinel: The Grapevine",None,"Yosemite Park and Curry Company","1942",
         "Image 12, Grapevine 'Honored' item; names Fawcus and the Army ski manual assignment",C),
        ("fawcus-oss",OSS_FAWCUS,"Shadow Warriors",None,"Liberty Square historical photo essay","2023-02-17",
         "1944 group identification and Arnold Douglas Fawcus entry; earlier skiing and Army instruction precede reported OSS recruitment",C),
    ):
        docs.append(source(P+k,url,title,author,publisher,date,locator,quality))
    return docs


def build(db,compare,census,context,started,completed):
    pin=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started) or (
        compare["payload_sha256"],compare["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"])!=(*pin,PAGE) or (
        context["payload_sha256"],context["army_records_audited"])!=pin:
        raise ValueError("Recheck the pinned sources and review timestamps.")
    chosen=HOLDS.keys()|{2,11,13}
    pending=select_gaps(db,page=PAGE,limit=46)
    counts=census["counts_by_printed_row"]
    if len(counts)!=46 or pending["people_matching"]!=29 or chosen!={x["row_in_page"] for x in pending["people"]}:
        raise ValueError("Recheck the exact 29 first-inspection gaps.")
    for r,(_,_,_,n,m,*_) in HOLDS.items():
        observed=counts[str(r)]
        if (sum(observed.values()),observed.get("middle_agrees",0))!=(n,m):
            raise ValueError(f"Recheck the literal-name census at {PAGE}/{r}.")
    groups=context["matches_by_printed_row"]
    selected={1,2,3,4,13,15,19,23,31,33,34,39,41,45,46}
    if {int(k) for k in groups}!=selected or any(len(v)!=sum(counts[k].values()) for k,v in groups.items()) or (
        groups["33"]!=groups["34"] or groups["45"]!=groups["46"]):
        raise ValueError("Recheck selected Army comparisons, including duplicate-name originals.")
    hit,=groups["13"]
    if (hit["name"],hit["entry_date_code"],hit["occupation_code"],hit["layout"])!=("FAWCUS ARNOLD D","280241","006","enlistment"):
        raise ValueError("Recheck the name and February 1941 Army card; do not use a code as a named job.")
    checked={x["row"]:(x["comparison_basis"],len(x["matches"])) for x in compare["rows"] if x["row"] in chosen}
    if checked!=({r:("exact_eight_digit",0) for r in (10,19,27,28)} |
                 {r:("seven_digit_zero_padded_lead",0) for r in (13,29,34,39)}):
        raise ValueError("Recheck exact-field and exploratory padding outcomes.")
    for pair in ((2,3),(33,34),(45,46)):
        linked=db.execute("""SELECT DISTINCT person_id FROM person_source_links JOIN source_records USING(source_record_id)
                WHERE source_page=? AND source_row_number IN (?,?)""",(PAGE,*pair)).fetchall()
        if len(linked)!=2:
            raise ValueError("Keep the two source-linked profiles separately auditable.")
    counts_press=dict(db.execute("""SELECT s.source_row_number,COUNT(*)
        FROM candidate_matches c JOIN person_source_links USING(person_id) JOIN source_records s USING(source_record_id)
        WHERE source_page=142 AND source_row_number IN (12,15,23,33,34)
        AND candidate_type='source' AND match_assessment='unreviewed' GROUP BY 1"""))
    if counts_press!=PRESS:
        raise ValueError("Recheck saved, uninspected newspaper leads.")
    orgs=[dict(supplied_organization(db,"army-us","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),key=P+"army-us"),
          dict(key=P+"bassick",canonical_name="Bassick High School",historical_name="Bassick High School",organization_type="secondary school",
               sector="academia_and_research",city="Bridgeport",state_or_region="Connecticut",country="United States",
               normalization_notes="Name and school location as stated in the obituary and Bridgeport archive. Education only.")]
    cases={r:(name,box,F if r in PRESS else W,1,"ambiguous" if s in (I,F) else "unresolved",s,None,
              note,f"Box {box}: {follow}",("army","tech",*ctx),[])
           for r,(name,box,s,_,_,note,follow,ctx) in HOLDS.items()}
    cases[2]=("Roger L.R. Faucher",229,W,1,"high_confidence",T,["Roger Faucher"],
        "The Marine Corps history names Petty Officer Roger Faucher on wartime OSS duty, consistent with the indexed USNR specialist grade. It does not establish a service entry, previous duty or initial OSS date. It does not identify the adjacent, ungraded Roger L. filing as the same man.",
        "Box 229: compare both signed names and Navy appointment dates; seek dated USNR muster records and pre-service employment. Do not copy the tactical role into a prior affiliation.",
        ("army","roger-marine"),[])
    cases[11]=("Sonja Faust",230,W,1,"high_confidence",T,["Sonja Faust Liljengren"],
        "The obituary gives the distinctive maiden name and explicitly places her with OSS in wartime Washington. The Bridgeport finding aid documents a route to the school’s wartime student records, but the individual file and hiring date were not reviewed.",
        "Box 230: compare Bassick's wartime student records with signed OSS hiring date and dated Rhode Island State College attendance. Do not infer that her later employer was her wartime employer.",
        ("army","sonja-obit","sonja-archive"),[
            result("bassick","Bassick High School","Secondary-school student","student","medium",C,
                   "Graduation reported in 1944; first OSS date and any overlap not established","temporal_relation_uncertain",
                   "Sonja Faust’s obituary records her graduation from Bassick High School in 1944.",
                   "Education is not employment. The source reports both graduation and wartime OSS work, but does not give the exact OSS start or date her college attendance.",
                   ("sonja-obit",),("sonja-archive",),location=("Bridgeport","Connecticut","United States")),
        ])
    cases[13]=("Arnold D Fawcus",230,W,1,"high_confidence","occupation_only_found",
        ["Arnold Douglas Fawcus","Arnold Fawcus"],
        "An independently dated Army account and Yosemite’s contemporary staff newspaper identify Arnold Fawcus in Army ski instruction. The documented OSS photo history identifies Arnold Douglas Fawcus and explicitly traces the earlier military instruction to OSS. The literal February 1941 Army record agrees on the distinctive name and middle initial, but the exploratory padded field did not match.",
        "Box 230: compare the signed Army and OSS orders for dates and exact military predecessor. Seek contemporaneous paperwork for his Yosemite ski role and pay; the Army’s broad writing-category code is not substituted for a named civilian position.",
        ("army","codes","fawcus-oss","fawcus-army","fawcus-1942"),[
            result("army-us","Army ski-training cadre at Mount Rainier","Military ski instructor","military_assignment","high",A,
                   "Instructors’ school organized in February 1942; manual assignment reported in 1942","documented_prewar",
                   "Fawcus helped organize and teach the Army’s mountain ski-instructors’ school in 1942.",
                   "The Army history and local contemporary newspaper document earlier instruction and an Army manual assignment. The later full-name OSS account reports a transition to OSS; no exact transfer order or last Army billet is asserted.",
                   ("fawcus-army","fawcus-1942"),("fawcus-oss","army"),location=(None,"Washington","United States")),
        ])
    b=assemble(db,started,completed,documents(),orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    for entry in b["sources"]:
        entry["access_date"]=DATE
    for attempt in b["research_attempts"]:
        r=int(attempt["key"].rsplit("-",1)[1])
        if r in HOLDS:
            attempt["rejection_reasons"]=HOLDS[r][5]
        if r in PRESS:
            attempt["research_notes"]+=" The saved press pointers are not counted as inspected."
    if (len(b["research_attempts"]),len(b["claims"]))!=(29,2):
        raise ValueError("Recheck inspection and citation totals.")
    return b


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census","context"):
        cli.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        cli.add_argument("--"+flag,required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                json.loads(args.context.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
