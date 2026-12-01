"""Close first inspections on page 141 without conflating art, patent or service records."""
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


PAGE, DATE, P = 141, "2026-12-01", "b1252-p141-close-"
REVIEWER = "Before OSS: page 141 final first inspections, 1935 Fatseas and 1943 Fasce records"
OUT = ROOT / "research/evidence-page141-closeout_batch-1252_2026-12-01.json"
I, R, W, F = "needs_identity_review", "requires_archival_review", "in_progress", "candidate_found"
MEMO = ("https://www.elia.org.gr/userfiles/pdf_archieve/1945%205-2145%20Peloponnesus%2C%20Dyrrachio"
        "%2C%20Helot%2C%20OSS%20Missions%2C%20Fatseas%20%5B8%20pgs%5D%20226-210-WN2329%20%28Admin%29.pdf#page=1")
ROSTER = ("https://www.elia.org.gr/userfiles/pdf_archieve/1945%201-1845%20OSS%20Base%2C%20OSS%20Agents"
          "%2C%20%5B7%20pgs%5D%20226-211%20WN22856%20%28Admin%29.pdf#page=3")
MEET = ("https://img1.wsimg.com/blobby/go/0cc0cb5d-5e12-4b3a-84f2-ca7233751e66/downloads/"
        "79a677df-635a-46b3-881b-ece9471d2d38/1935%20OT.pdf?ver=1787331874471#page=7")

# Name, box, status, literal-name count and matching-middle count, search scope,
# evidence disposition, next action, and supplementary sources actually inspected.
HOLDS = {
    2:("Robert B Faries",228,I,2,0,"Robert B. Faries, register and earlier employment; preserve surname.",
       "Two literal candidates give E. and R. and different service years and occupational categories. The short indexed field has not been shown to correspond to either.",
       "Confirm signed full B. and field type; corroborate first posting and civilian locality.",()),
    3:("Angelo G Farina",228,I,3,0,"Angelo G. Farina; exact Army field and name/initial variants.",
       "No exact Army-field hit. Three literal first-and-family-name cards either give a different initial or omit it. None is attributable as the indexed man.",
       "Check the original protected field, signed G. and locality before using a military or civilian record.",()),
    5:("Bessie Farley",228,R,0,0,"Bessie Farley and Elizabeth as an unverified search expansion; wartime office and employer.",
       "No literal Army-name card and no independent record ties Bessie to a dated wartime appointment. Do not link to the neighboring Elisabeth filing or assume Bessie is a nickname in this original.",
       "Compare signed full name and dated first appointment with an earlier employer or directory record.",()),
    6:("Elisabeth M Farley",228,R,0,0,"Elisabeth/Elizabeth M. Farley, signed spelling and prewar workplace.",
       "No literal Army candidate. The source prints Elisabeth with s. No spelling crosswalk, workplace or proof of identity with the neighboring Bessie filing was found.",
       "Obtain signed M., first duty and earlier locality before pursuing alternate spelling.",()),
    7:("Charles F Farmer Jr.",228,I,62,1,"Charles F. Farmer Jr.; suffix and printed CMP designation.",
       "One of sixty-two literal Army names gives F. and Jr. The exploratory padded comparison did not match the later filing; nothing independently identifies the CMP posting with that October 1942 Army entry.",
       "Trace the signed suffix, field type and dated CMP service before attributing an occupational code.",()),
    9:("Dorothy C Farmer",228,I,1,0,"Dorothy C. Farmer, possible women’s corps record, and prior work.",
       "The only literal Army-name candidate gives A., not C., and is an auxiliary-corps entry. That card's civilian category is not attributed.",
       "Seek the signed C. and early wartime appointment, then corroborate the previous employer or school.",()),
    14:("Velma M Farmer",228,I,1,0,"Velma M. Farmer, middle initial and separate appointment.",
        "The only literal Army-name record gives T. and does not identify the unnumbered M. filing. The Army occupational code and date do not transfer.",
        "Confirm complete M., first duty and a separate dated source for earlier work.",()),
    15:("Henry O Farneden",228,R,0,0,"Henry O. Farneden, Farneden and unverified alternate search spellings.",
        "No literal Army match and no inspected dated documentary crosswalk for spelling variants or job. Similar surnames are not adopted as corrections.",
        "Obtain signed surname and O., first duty and locality before checking other spellings or employment.",()),
    17:("Harry Faro",229,I,1,0,"Harry Faro; short protected field and postwar Army candidate.",
        "One literal Army card has a March 1946 master-sergeant entry, after OSS dissolved; the padded field check did not match. It does not establish his rank at earlier service or a civilian job.",
        "Compare original wartime appointment and service-field type with the later Army record.",()),
    19:("Florence W Farquhar",229,R,0,0,"Florence W. Farquhar, first wartime and civilian appointments.",
        "No literal Army candidate or dated source independently provides W. and the earlier posting. Sources for Norman Farquhar do not establish an employer or kinship for this filing.",
        "Verify signed full W., first appointment and an independently dated earlier work record.",()),
    21:("Joselyn Farr",229,R,0,0,"Joselyn Farr, Jocelyn as a search-only variant; first posting and occupation.",
        "No literal name match in the Army corpus. Nothing establishes Jocelyn as a documented alternate spelling or identifies a pre-OSS employer.",
        "Confirm signed given name and dated first appointment; compare employment or institutional sources in the documented locality.",()),
    22:("Richard L Farr",229,F,17,3,"Richard L. Farr, lieutenant colonel and earlier occupation.",
        "Three of seventeen literal Army names give L. and are separate private-grade records with different dates. No signed field, commission or locality identifies one as the printed lieutenant colonel. One saved press pointer predates the wartime era by a century.",
        "Obtain signed full L., commissioning branch and dates; then examine the saved period newspaper leads and date prior work.",()),
    23:("Violet Farr",229,R,0,0,"Violet Farr and possible institutional or press references.",
        "No literal Army candidate or inspectable wartime record links this filing to a documented occupation. Other same-surname originals are not evidence of identity.",
        "Compare signature, dated job or wartime office and place; retain unverified possible namesakes separately.",()),
    24:("Charles P Farrar",229,I,12,0,"Charles P. Farrar, dated wartime office and corroborating employer documents.",
        "None of twelve literal Army cards gives P. The known alternative roles are not attributed through the first and last name alone.",
        "Find the signed P., branch or agency, and dated locality before using any records for Charles Farrar.",()),
    25:("Francis T Farrell",229,F,53,5,"Francis T. Farrell, Marine captain; period press and Marine assignment.",
        "Five of 53 literal Army candidates give T. None independently corroborates the printed USMC captain nor provides a link through earlier service. The saved 1945 newspaper lead is not a reviewed employer source.",
        "Check dated USMC muster and commission records, full T., and saved newspaper page before any Army or civilian attribution.",()),
    31:("Sam C Farrella",228,R,0,0,"Sam C. Farrella, Samuel spelling lead, and exact Army field.",
        "Neither exact field nor literal name produced an Army hit. No documentary alias or prior employer is established by similar Farrell-surname records.",
        "Check the signed form and protected field type; use a dated departure, unit or workplace record for the full C. identity.",()),
    33:("James S Farrior Jr.",229,I,5,0,"James S. Farrior Jr.; preserve suffix while comparing occupational and sports leads.",
        "Five literal first-and-family-name Army cards give different middle information. The unnumbered filing cannot be assigned a role from an abbreviated same-surname sports or legal lead.",
        "Confirm the complete S., suffix, first posting and a separately dated local record.",()),
    34:("Glenn D Farris",229,I,2,0,"Glenn D. Farris, exact Army field and alternative given-name spellings.",
        "No exact Army-field hit. Two literal records give S. or C., not D.; no printed name correction or employer follows from them.",
        "Compare signed D., Army field, dated locality and first role, then check occupation.",()),
    35:("Henry C Farris",229,I,15,3,"Henry C. Farris, six-character field and independent wartime service.",
        "Three of fifteen literal Army records give C. and report different dates and occupational groups. The short printed field is not treated as an exact enlisted identifier.",
        "Verify full C. and identifier type, and compare the dated service unit and workplace.",()),
    38:("Charles B Fars",226,F,0,0,"Charles B. Fars as printed; do not presume Farr or Faris; earlier civilian work.",
        "There is no literal Army hit. The saved press pointers date from 1902–1911; none has established the signed name or a dated employer for the civilian filing.",
        "Verify surname, complete B., age cohort and first civilian duty; only then assess the old newspaper leads.",()),
    39:("Egi V Fasce",229,I,0,0,"Egi V. Fasce, MIT research assistant, patent inventor and separate OSS identity.",
        "No literal Army name record. The MIT yearbook lists Egi V. Fasce as a research assistant and the April 1943 patent names the same distinctive name as assignor to Standard Oil Development Company. The later patent association was recorded after the war. Patent assignment is not payroll evidence, and none of these sources independently identifies the indexed OSS filing or dates its first duty.",
        "Confirm a signed OSS roster or personal history with research specialty and locality, then inspect MIT appointment/term records and any dated petroleum-company employment records before publishing a work claim.",("fasce-mit","fasce-patent","fasce-postwar")),
}


def documents():
    idx,army,tech,_=official()
    docs=[dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=141",
               archival_identifier="RG 226, Entry A1-224, Boxes 226, 228–229",locator="Printed p. 141; protected fields withheld"),
          dict(army,key=P+"army",locator="Pinned Army literal-name census and exact or padded field comparisons"),
          dict(tech,key=P+"tech",locator="Layout, entry-grade and occupational fields kept separate from later OSS grade")]
    refs=(
        ("fatseas-memo",MEMO,"Report on Field Conditions — Helot Mission — Greece","John S. Fatseas","OSS / Hellenic Literary and Historical Archives (ELIA)",
         "1945-05-21","Image 1; typed sender visibly reads John S. Fatseas. The narrative starts with OSS-era travel and training assignments.",A,"RG 226, Entry 210, WN2329"),
        ("fatseas-roster",ROSTER,"SI personnel in Greece as of 1 January 1945",None,"OSS / Hellenic Literary and Historical Archives (ELIA)",
         "1945-01","Image 3; civilian John Fatseas appears on the wartime list",A,"RG 226, Entry 211, WN22856"),
        ("fatseas-track",MEET,"1935 intercollegiate track meet results",None,"Intercollegiate track results, digitized scan",
         "1935","Image 7, top, second heat; printed line gives John S. Fatseas, New York University class of 1935",C,None),
        ("farquhar-army","https://arsof-history.org/articles/v3n2_det_404_page_1.html","Office of Strategic Services (OSS) Detachment 404",None,
         "U.S. Army Special Operations History",None,"Galle and Ceylon section, note 13; Captain Norman Farquhar named in Detachment 404",A,None),
        ("farquhar-post","https://www.washingtonpost.com/archive/local/1992/07/15/norman-farquhar-dies-at-71/a904dd79-9f18-4933-aa3a-c0f1bdbc7654/",
         "Norman Farquhar dies at 71",None,"The Washington Post","1992-07-15",
         "Career paragraph identifies the Army Corps of Engineers in Sri Lanka and wartime OSS without providing transfer dates",C,None),
        ("fasce-mit","https://web.mit.edu/technique/www/scans/1928_Technique.pdf#page=40","1928 Technique",None,"Massachusetts Institute of Technology",
         "1928","Image 40, printed p. 32; identifies Egi V. Fasce on the chemical engineering research assistant list, no OSS crosswalk",B,None),
        ("fasce-patent","https://patentimages.storage.googleapis.com/e9/0b/65/091a7bbaf254c8/US2384902.pdf#page=2",
         "Separation of acetylenes from hydrocarbon mixtures","Egi V. Fasce","United States Patent Office","1945-09-18",
         "Images 1–2; application filed April 9, 1943, inventor and assignor named; no date of employment or first OSS duty",A,"US 2,384,902"),
        ("fasce-postwar","https://patents.google.com/patent/US2537577A/en","Selective oxidation process for producing fatty acids and alcohols",
         "Egi V. Fasce","United States Patent Office","1951-01-09",
         "Front matter; application November 10, 1948, assigns patent rights to Standard Oil Development Company; not pre-OSS proof",A,"US 2,537,577"),
    )
    for key,url,title,author,publisher,date,locator,quality,aid in refs:
        item=source(P+key,url,title,author,publisher,date,locator,quality)
        if aid:
            item["archival_identifier"]=aid
        docs.append(item)
    return docs


def build(db,comparison,census,context,started,completed):
    pin=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started) or (
        comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"])!=(*pin,PAGE) or (
        context["payload_sha256"],context["army_records_audited"])!=pin:
        raise ValueError("Recheck the pinned source files and dates.")
    chosen=HOLDS.keys()|{20,46}
    pending=select_gaps(db,page=PAGE,limit=46)
    counts=census["counts_by_printed_row"]
    if len(counts)!=46 or pending["people_matching"]!=23 or chosen!={x["row_in_page"] for x in pending["people"]}:
        raise ValueError("Recheck exact remaining page population.")
    for r,(_,_,_,n,m,*_) in HOLDS.items():
        observed=counts[str(r)]
        if (sum(observed.values()),observed.get("middle_agrees",0))!=(n,m):
            raise ValueError(f"Recheck the literal-name collision count at {PAGE}/{r}.")
    groups=context["matches_by_printed_row"]
    expected={2,3,7,9,14,17,20,22,24,25,33,34,35,39,46}
    if {int(k) for k in groups}!=expected or any(len(v)!=sum(counts[k].values()) for k,v in groups.items()):
        raise ValueError("Recheck the selected literal Army-card groups.")
    for r,name,d in (
        (7,"FARMER CHARLES F JR","281042"),(9,"FARMER DOROTHY A","290143"),(14,"FARMER VELMA T","110143"),
        (17,"FARO HARRY","210346"),(20,"FARQUHAR NORMAN","201142"),(20,"FARQUHAR NORMAN D","230242"),
    ):
        if (name,d) not in [(v["name"],v["entry_date_code"]) for v in groups[str(r)]]:
            raise ValueError(f"Recheck the read evidence at {PAGE}/{r}.")
    compared={v["row"]:(v["comparison_basis"],len(v["matches"])) for v in comparison["rows"] if v["row"] in chosen}
    if compared!=({r:("exact_eight_digit",0) for r in (3,31,34)}
                  |{r:("seven_digit_zero_padded_lead",0) for r in (7,17,20)}):
        raise ValueError("Recheck the negative exact and padding comparisons.")
    counts_press=dict(db.execute("""SELECT s.source_row_number,COUNT(*)
        FROM candidate_matches c JOIN person_source_links USING(person_id) JOIN source_records s USING(source_record_id)
        WHERE source_page=141 AND source_row_number IN (22,25,38) AND candidate_type='source'
        AND match_assessment='unreviewed' GROUP BY 1"""))
    if counts_press!={22:5,25:1,38:3}:
        raise ValueError("Recheck the saved press leads; no candidates are treated as reviewed.")
    orgs=[dict(supplied_organization(db,k,oid,name),key=P+k) for k,oid,name in (
        ("nyu","54f70fa3-cf82-5149-84fb-72372b2e348a","New York University"),
        ("engineers","f2367526-082d-5cad-8156-c405c426f2e1","United States Army Corps of Engineers"),
    )]
    cases={r:(n,box,F if r in counts_press else W,1,"ambiguous" if s==I else "unresolved",
              s,None,ev,f"Box {box}: {follow}",("army","tech",*extra),[])
           for r,(n,box,s,_,_,_,ev,follow,extra) in HOLDS.items()}
    cases[46]=("John Stefan Fatseas",229,W,1,"high_confidence","occupation_only_found",
        ["John S. Fatseas","John Fatseas"],
        "The typed wartime memo by John S. Fatseas and the civilian John Fatseas in the January 1945 OSS roster agree with the name, middle information and Civilian designation in the index. The contemporary meet results give the same distinctive name with S. and a New York University affiliation. The printed full middle name is preserved.",
        "Box 229: obtain hiring and first duty records and seek a dated civilian occupation between his NYU attendance and first OSS assignment. Cairo duties in his own memo are already described during wartime intelligence service.",
        ("army","fatseas-memo","fatseas-roster"),[
            result("nyu","N.Y.U.","Student athlete","student","high",C,
                   "Represented NYU in 1935, identified with the class of 1935; conferral date unknown","documented_prewar",
                   "The 1935 intercollegiate meet results list John S. Fatseas for New York University with the class of 1935.",
                   "This establishes an educational and sporting affiliation, not a completed degree, employment or the last status before OSS.",
                   ("fatseas-track",),("fatseas-memo","fatseas-roster"),location=("New York","New York","United States")),
        ])
    cases[20]=("Norman Farquhar",229,W,1,"high_confidence","needs_temporal_review",None,
        "The distinctive name is explicitly linked with wartime OSS in an Army historical account and in the independent obituary; both place service in Ceylon. The two literal Army cards differ by middle information and dates, and the exploratory padded field did not match. Neither card is used for a civilian status, occupation or exact start date.",
        "Box 229: verify first engineer and OSS posting dates against his Army file, and confirm the dates of the two universities before assigning any one of them as a prior institutional affiliation.",
        ("army","farquhar-army","farquhar-post"),[
            result("engineers","Army Corps of Engineers","Reported Army Corps of Engineers service","military_assignment","medium",C,
                   "Reported during World War II, with sequence relative to OSS unresolved","temporal_relation_uncertain",
                   "Farquhar’s obituary reports U.S. Army Corps of Engineers service in Ceylon during World War II.",
                   "The Army history corroborates the person and Ceylon duty but identifies him there with OSS. Neither source establishes whether the Corps assignment preceded OSS or directly led to it.",
                   ("farquhar-post",),("farquhar-army",),location=(None,None,"Ceylon")),
        ])
    b=assemble(db,started,completed,documents(),orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    for d in b["sources"]:
        d["access_date"]=DATE
    for a in b["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        if r in HOLDS:
            a["query_text"]=f"p. {PAGE}/{r}: "+HOLDS[r][5]
            a["rejection_reasons"]=HOLDS[r][6]
    if (len(b["research_attempts"]),len(b["claims"]))!=(23,2):
        raise ValueError("Recheck first inspections and supported findings.")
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
