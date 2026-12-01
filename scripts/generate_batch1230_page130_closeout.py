"""Review the remaining page 130 filings without transferring namesake careers."""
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
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

P = "b1230-p130-close-"
DATE = "2026-12-01"
OUT = ROOT / "research/evidence-page130-closeout_batch-1230_2026-12-01.json"
REVIEWER = "Before OSS: separate officer and numbered filings, dated radio and music leads, and page 130 dossier follow-up"
I, R, W, F = "needs_identity_review", "requires_archival_review", "in_progress", "candidate_found"
PAGE = 130
PRESS = {
 1: "sn83045462/1940-06-09/ed-1/?sp=72 sn83045462/1940-08-10/ed-1/?sp=8 sn84020422/1940-11-07/ed-1/?sp=8 sn87062224/1955-11-11/ed-1/?sp=6 sn96077289/1945-07-06/ed-1/?sp=7",
 3: "sn83016586/1940-03-29/ed-1/?sp=7 sn83045462/1958-11-16/ed-1/?sp=78",
 19: "sn78000533/1940-10-10/ed-1/?sp=1 sn83045462/1942-04-02/ed-1/?sp=24 sn86075284/1940-12-12/ed-1/?sp=2 sn92073203/1937-07-01/ed-1/?sp=3 sn92073203/1940-09-26/ed-1/?sp=11",
 22: "sn83020847/1938-03-03/ed-1/?sp=7",
 25: "sn83020847/1936-10-01/ed-1/?sp=4 sn83045462/1941-06-07/ed-1/?sp=36 sn83045462/1941-06-21/ed-1/?sp=34",
 30: "sn83045462/1941-07-06/ed-1/?sp=11 sn83045462/1941-11-25/ed-1/?sp=3 sn83045462/1948-10-18/ed-1/?sp=19 sn85040614/1893-11-30/ed-1/?sp=2",
 31: "sn83045462/1944-10-02/ed-1/?sp=16 sn83045462/1946-01-22/ed-1/?sp=31 sn83045462/1952-05-20/ed-1/?sp=5 sn93062828/1947-08-23/ed-1/?sp=1 sn97063183/1944-05-08/ed-1/?sp=5",
 37: "sn83045462/1945-12-13/ed-1/?sp=24",
}
CENSUS = {
 1:(20,0,1),3:(20,0,1),4:(1,0,0),6:(1,1,0),7:(1,1,0),8:(0,0,0),9:(0,0,0),13:(0,0,0),
 16:(0,0,0),17:(0,0,0),18:(0,0,0),19:(0,0,0),20:(0,0,0),22:(4,1,0),23:(0,0,0),25:(29,2,1),
 28:(0,0,0),29:(0,0,0),30:(45,4,8),31:(17,0,2),32:(0,0,0),37:(0,0,0),38:(0,0,0),
 42:(0,0,0),43:(1,0,0),44:(2,0,0),45:(13,0,0),
}
# Field and namesake checks do not establish a person's work. Access failures remain separate.
HOLDS = {
 1: ("John A Dykes",209,I,I,"John A. and John Dykes, exact OSS context, contemporary press and Army.",
     "None of 20 literal Army names gives A.; one lacks a middle marker. This original is unnumbered and the same-initial original has a distinct short field. The five saved newspaper images did not open.",
     "Order both signed folders; verify full A., independent location, dated first duty and whether the unnumbered original is the same person.",()),
 3: ("John A Dykes",209,I,I,"Second John A. Dykes; short index field, exact name, Army and two saved newspaper images.",
     "The six-character field is outside these Army comparison formats. The literal name census does not distinguish this filing from the unnumbered John A.; do not import the nearby John R. Dykes result. Neither newspaper image opened.",
     "Verify the six-character field type, branch and signed full A. before comparing the three distinct originals or accepting a workplace.",()),
 4: ("Joseph Dyla",209,W,I,"Joseph Dyla; alternate given-name search, 1942–43 Army and contemporary commission sources.",
     "One literal Army result cannot be linked to the unnumbered filing. The May 1943 Army nomination names Bernard Joseph Dyla, not Joseph as the first given name; a separate university war list gives a different initial.",
     "Obtain the signed given names, branch and first appointment, then check Army and university comparators independently.",("dyla-senate","dyla-varsity")),
 6: ("Edward A Dyro",209,I,I,"Edward A./Edward Anton Dyro, second lieutenant, Signal Corps training and the Polish Specialists School.",
     "The Signal Corps OCS roster gives Edward Anton Dyro in the class graduating December 31, 1942. Grabowski names a U.S. lieutenant Edward Dyro at the Polish Specialists School in London after its formation in September 1944. The graded original fits an officer lead, but the class listing and history do not distinguish which box 209 filing it concerns or establish a first OSS date.",
     "Check both signed files, the officer appointment order, and the Polish Specialists School assignment; do not merge these filings or treat OCS as civilian employment.",("dyro-ocs","dyro-ipn")),
 7: ("Edward A Dyro",209,I,I,"Numbered Edward A. Dyro; comparison-only padded field, initial variant and wartime class roster.",
     "The comparison-only padded field returned no hit. One literal Army entry agrees on A., and the Signal Corps OCS roster supplies a candidate's full middle name, but neither links the numbered original to the separately graded second lieutenant. The Polish military-school account does not resolve the filing.",
     "Identify the protected field type from the signed original and compare it with the commission and first assignment. Do not transfer the rank from the other row.",("dyro-ocs","dyro-ipn")),
 8: ("Martha E Dyson",209,W,R,"Martha E./Martha Dyson, 1940–43 institutional and civilian occupation checks.",
     "No literal Army match. The index and accessible period searches give no dated employer independently linked to the initialized name. The next Dyson filing does not identify Martha.",
     "Find signed full E. and the initial wartime appointment; use a documented locality to distinguish period institutional and city-directory records.",()),
 9: ("Ruth U Dyson",209,W,R,"Ruth U./Ruth Dyson, first-name and U. variants, period institutional and work records.",
     "No literal Army match. A name-only match without the U. or another identifier cannot establish the person's prior employment.",
     "Verify the signed letter and full middle name, first assignment and wartime locality before attributing an occupation.",()),
 13: ("Leonard Dziczkowski",209,W,I,"Leonard Dziczkowski; initialized variants, contemporary Polish-American press and State Department register discovery.",
      "No literal Army hit. A contemporary Polish newspaper names Leonard Dziczkowski without an independently matched military or civilian office. A 1946 State Department register search points to a Leonard H. Dziczkowski but is a postwar discovery lead; no earlier appointment sequence was established.",
      "Check signed full name and dated first assignment. Consult the original State Department register and personnel action before treating the 1946 listing as continuous wartime employment.",("dziczkowski-press",)),
 16: ("Dean F Eade",210,W,R,"Dean F./Dean Eade; Eades spelling comparison, wartime index and civilian work.",
      "The exact Army field comparison returned no hit, as did the literal name census. Eade and Eades are not established as interchangeable spellings for this filing.",
      "Verify field type, signed family name and full F., then use the dated first posting to select military or civilian sources.",()),
 17: ("Peggy Eagle",210,W,R,"Peggy Eagle; Margaret only as a search variant, dated institutional and employment sources.",
      "No literal Army match or period occupation uniquely linked to this filing. Peggy does not prove that the signed given name was Margaret.",
      "Seek signed full name, first assignment and location; check an independently dated employer or student record.",()),
 18: ("Forrest G Eakman",210,W,I,"Forrest G./Forrest Eakman, period radio registers, exact OSS context and protected-field comparison.",
      "The Department of Commerce lists Forrest G. Eakman in its 1921 amateur-radio register; the 1923 call book repeats the call sign, and a 1933 issue lists a Forrest Eakman. These do not establish paid work or a wartime match. The comparison-only padded Army result gives a substantively different name. The index note ‘also AS’ does not identify a branch or employer by itself.",
      "Read the signed application and the context of ‘also AS’; compare the original locality and occupation with the radio records before linking them.",("eakman-commerce","eakman-1923","eakman-1933")),
 19: ("J D Earl",210,F,I,"J. D. Earl, punctuation and Earle discovery; wartime work, Army context and five saved press pages.",
      "No usable given name for a literal Army census. The five initial-only newspaper pointers could not be opened; neither a search hit nor the neighboring Earle spelling selects a person.",
      "Recover the full signed given names and dated locality before reopening the press pages or attributing a career.",()),
 20: ("Cordelia K Earle",210,W,R,"Cordelia K./Cordelia Earle; Earl spelling search and period city directories.",
      "No literal Army hit. A San Diego directory search returns other people named Cordelia, not a contemporaneous employer independently linked to Cordelia K. Earle.",
      "Confirm the signed K., surname spelling, initial appointment and first locality; look for an independently dated local record.",()),
 22: ("Lawrence W Earle",210,F,I,"Lawrence W./Lawrence Earle, Earl discovery, Army card and 1938 press pointer.",
      "One of four literal Army names agrees on W.; the comparison-only padded field did not match and the 1938 image did not open. No independent branch or location selects the Army candidate.",
      "Verify the protected field, signed W. and locality, then read the 1938 image without borrowing any nearby Earle biography.",()),
 23: ("Pierce Earle",210,W,I,"Pierce Earle, captain, American Federation of Musicians notices and 1938 recording records.",
      "Two issues of International Musician name Pierce Earle. The 1938 recording discography names a trombonist of that name in Larry Clinton’s recording personnel. None ties the musician to the OSS captain; a recording credit is not an employment contract.",
      "Check the captain's signed name, branch, residence locality and civilian work history before assigning the AFM or recording trail.",("earle-1936","earle-1942","earle-discography")),
 25: ("James W Earley",210,F,I,"James W./James Earley, Early spelling comparison, Army and three period newspaper pointers.",
      "Two of 29 literal Army names agree on W.; one omits the middle. None of the three saved period images opened. The similarly initialized Early filing has a separate surname and candidate set.",
      "Compare signed spellings, locality and first duty from both folders; require independent corroboration before linking people or jobs.",()),
 28: ("Crystal Early",210,W,R,"Crystal Early, Earley variant, 1930–43 work and institutional checks.",
      "No literal Army result or securely identified period employer. Later same-name hits and similarly named people are not evidence for this wartime filing.",
      "Find a signed given name, alternate surname only if documented, first assignment and wartime locality.",()),
 29: ("Harriet M Early",210,W,R,"Harriet M./Harriet Early, Harriett and Earley search variants, wartime civilian institutions.",
      "No literal Army match or dated workplace connected to the initialized original. The variant spellings do not establish a match.",
      "Verify signature, full M., dated locality and first assignment before matching institutional or newspaper evidence.",()),
 30: ("James W Early",210,F,I,"James W./James Early, separate Earley filing, Army census and newspaper pointers.",
      "Four of 45 literal Army records agree on W.; eight omit the middle. Four newspaper pages could not be opened, one dated 1893. None independently identifies this original or makes Early an alias for Earley.",
      "Verify signed full W., locality and earliest assignment. Inspect accessible newspaper copies and distinguish the earlier generational lead.",()),
 31: ("Thomas G Early",210,F,I,"Thomas G./Thomas Early, colonel; Earley variant, 1945 Official Army Register and saved 1944–52 press.",
      "None of 17 literal Army names agrees on G.; two omit the middle. The short protected field is outside these comparisons. No corroborated exact officer match in the 1945 Army Register and five newspaper pages did not open; the original alone does not establish a service branch.",
      "Obtain signed full G., field type, branch and colonel appointment. Compare two 1944 articles once readable and check a dated pre-service civilian record.",("army-register",)),
 32: ("Benjamin R Easlick",210,W,R,"Benjamin R./Benjamin Easlick and Easlik spelling discovery; service comparison and prewar work.",
      "No literal Army result and no hit on the comparison-only padded field. A shortened spelling or uncorroborated surname does not select an employer.",
      "Check signed name, full R., field type and branch or grade; seek dated work in the documented locality.",()),
 37: ("Francis R Eastlake",210,F,I,"Francis R./Francis Eastlake and Frank discovery, official wartime military lists and single 1945 newspaper pointer.",
      "No literal Army hit and the 1945 newspaper image did not open. An Australian war memorial listing gives differently named Frank John Abbott Eastlake; it does not support Francis R. as a variant or establish nationality.",
      "Find the signed given names and first appointment; confirm nationality only in the dossier or other linked records and reopen the 1945 press lead.",("eastlake-australia",)),
 38: ("Reginald W Eastlake",211,W,R,"Reginald W./Reginald Eastlake, wartime military and UK official gazette searches.",
      "No literal Army hit. The Gazette names Roy Jennings Eastlake, whose given names do not establish a match to Reginald W. or an Allied classification.",
      "Confirm signed full W., branch or civilian grade and nationality; then request a dated first assignment.",("eastlake-gazette",)),
 42: ("Lucius R Eastman Jr.",211,W,I,"Lucius R. Eastman Jr., suffix and generation disambiguation; wartime services and institutional records.",
      "No literal Army hit. A University of Virginia archival letter identifies Lucius R. Eastman Jr. in 1864, demonstrating a same-name earlier generation. The mapped 1991 obituary concerns a fourth-generation namesake and did not open. Neither supplies a wartime employment link for this filing.",
      "Verify the signed generation, dates and locality; require an independent service link before assigning any Eastman business affiliation.",("eastman-uva",)),
 43: ("Martin H Easton",211,W,I,"Martin H./Martin Easton, World War II war directories and earlier occupational sources.",
      "The one literal Army name gives a different middle initial. Without an independently linked institution or wartime posting, the difference cannot be treated as a variant.",
      "Recover signed full H. and first appointment; use branch and dated locality to select contemporary sources.",()),
 44: ("Francis E Eastwood",211,W,I,"Francis E./Francis Eastwood, exact protected-field check, Army register and wartime occupation search.",
      "Neither of two literal Army names agrees on E. and the exact field returned no hit. Separate Eastwood officers in the Army Register have different given names, not established variants.",
      "Verify the field type, full signed E. and branch; request original work history without borrowing another Eastwood officer’s career.",("army-register",)),
 45: ("Albert V Eaton",211,W,I,"Albert V./Albert Eaton, military rosters, neighbor Albert W. comparison and pre-service occupations.",
      "None of 13 literal Army names gives V. The numbered record in the preceding batch applies to the distinct Albert W. filing. The name similarity and same box do not establish a link.",
      "Verify signed full V., age or locality and first posting before comparing the two Eaton originals or assigning civilian work.",()),
}

def build(db, comparison, census, started, completed):
    pin = (ARMY_BULK_SHA256, ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"], comparison["source_records_scanned"]) != pin or (
        census["payload_sha256"], census["army_records_audited"], census["source_page"]
    ) != (*pin, PAGE) or datetime.fromisoformat(started) > datetime.fromisoformat(completed):
        raise ValueError("Use pinned page 130 inputs and ordered timestamps.")
    pending = select_gaps(db, page=PAGE, limit=46)
    if pending["people_matching"] != 27 or {p["row_in_page"] for p in pending["people"]} != HOLDS.keys():
        raise ValueError("Recheck the page 130 closeout population.")
    before = db.execute("""SELECT s.source_row_number,a.source_adapter,a.outcome,a.sources_reviewed
        FROM source_records s JOIN person_source_links USING(source_record_id)
        JOIN research_attempts a USING(person_id) WHERE s.source_page=?""", (PAGE,)).fetchall()
    for row in HOLDS:
        d = census["counts_by_printed_row"].get(str(row), {})
        prior = [(engine, outcome, n) for r, engine, outcome, n in before if r == row]
        expected = [("loc", "candidate_found" if row in PRESS else "no_result", 0)]
        if row in (1, 7):
            expected += [("loc", "planned", 0)]
        if (sum(d.values()), d.get("middle_agrees", 0), d.get("middle_absent", 0)) != CENSUS[row] or sorted(prior) != sorted(expected):
            raise ValueError(f"Recheck literal Army census or previous discovery at {PAGE}/{row}.")
    compared = {r["row"]: (r["comparison_basis"], len(r["matches"]))
                for r in comparison["rows"] if r["page"] == PAGE and r["row"] in HOLDS}
    if compared != {7:("seven_digit_zero_padded_lead",0),16:("exact_eight_digit",0),
                    18:("seven_digit_zero_padded_lead",1),22:("seven_digit_zero_padded_lead",0),
                    32:("seven_digit_zero_padded_lead",0),44:("exact_eight_digit",0)}:
        raise ValueError("Recheck applicable protected-field comparisons.")
    collision = next(r for r in comparison["rows"] if (r["page"], r["row"]) == (PAGE, 18))
    if collision["matches"][0]["name_conflict_class"] != "substantive_name_difference":
        raise ValueError("Recheck the name conflict for the comparison-only Eakman lead.")
    shorts = db.execute("""SELECT source_row_number,length(serial_number_normalized) FROM source_records
        WHERE source_page=? AND source_row_number IN (1,3,6,7,31) ORDER BY 1""", (PAGE,)).fetchall()
    if shorts != [(1,None),(3,6),(6,None),(7,7),(31,6)]:
        raise ValueError("Distinguish the original protected fields in the duplicate-looking or graded listings.")
    for row, paths in PRESS.items():
        found = db.execute("""SELECT c.candidate_url,c.match_assessment FROM source_records s
            JOIN person_source_links USING(source_record_id) JOIN candidate_matches c USING(person_id)
            WHERE s.source_page=? AND s.source_row_number=? AND c.candidate_type='source'""", (PAGE, row)).fetchall()
        if sorted(found) != sorted(("http://www.loc.gov/resource/"+p,"unreviewed") for p in paths.split()):
            raise ValueError(f"Recheck the saved press pointers at {PAGE}/{row}.")
    idx, army, *_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=130",
             archival_identifier="RG 226, Entry A1-224, boxes 209–211",
             locator="Printed p. 130, original names, separate Dykes and Dyro filings, boxes and notes; protected fields withheld"),
        dict(army,key=P+"army",locator="Pinned Army literal name census and applicable exact and comparison-only field checks"),
    ]
    for k, url, title, author, repo, when, loc, qual in (
        ("dyla-senate","https://www.govinfo.gov/content/pkg/GPO-CRECB-1943-pt4/pdf/GPO-CRECB-1943-pt4-4.pdf#page=5",
         "Congressional Record, Senate, May 19, 1943","United States Senate","GovInfo","1943-05-19",
         "Printed p. 4614; Regular Army nominations name Bernard Joseph Dyla",A),
        ("dyla-varsity","https://libraries.udmercy.edu/digital_collections/varsity_news_vn/1942-1943/vn_1942-11-18.pdf#page=2",
         "1,128 in the Armed Services",None,"University of Detroit Mercy Libraries","1942-11-18",
         "Varsity News, PDF image 2, Dyla with a different given-name initial",C),
        ("dyro-ocs","https://www.armysignalocs.com/classes/ww2/42_13.html",
         "Signal Corps Officer Candidate School, Class 13-42",None,"Army Signal Corps OCS Association",None,
         "Roster entry for Edward Anton Dyro; class graduation December 31, 1942",B),
        ("dyro-ipn","https://przystanekhistoria.pl/download/166/75499/Biuletyn8-92011popr.pdf#page=105",
         "Polscy spadochroniarze w okupowanej Europie","Waldemar Grabowski","Institute of National Remembrance","2011",
         "Biuletyn IPN no. 8–9, PDF image 105; Edward Dyro at the Polish Specialists School in London",C),
        ("dziczkowski-press","https://jbc.bj.uj.edu.pl/Content/953304/NDIGCZAS102119_1932_129.pdf#page=2",
         "Czas, 1932, no. 129",None,"Jagiellonian Digital Library","1932",
         "PDF image 2; exact uninitialized name, no verified link to the OSS folder",C),
        ("eakman-commerce","https://leehite.org/callbooks/Amateur_Radio_Stations_of_the_US_June_1921.pdf#page=183",
         "Amateur Radio Stations of the United States","United States Department of Commerce","Government Printing Office (digital scan)","1921-06",
         "PDF image 183; Forrest G. Eakman in amateur-station register",A),
        ("eakman-1923","https://www.worldradiohistory.com/Archive-Early-Radio/Call-Book-1923-Nov.pdf#page=116",
         "Citizens Radio Call Book, November 1923",None,"World Radio History","1923-11",
         "Printed p. 112; same name and amateur call sign, no paid employment shown",C),
        ("eakman-1933","https://www.leehite.org/callbooks/Spring_1933_Radio_Amateur_Callbook.pdf#page=119",
         "Radio Amateur Call Book Magazine, Spring 1933",None,"Radio Amateur Callbook (digital scan)","1933",
         "Printed p. 128; Forrest Eakman under a different call sign, no military link",C),
        ("earle-1936","https://www.worldradiohistory.com/Archive-All-Music/International-Musician/30s/International-Musician-1936-11.pdf#page=19",
         "International Musician, November 1936","American Federation of Musicians","World Radio History","1936-11",
         "PDF image 19; union claim entry names Pierce Earle",C),
        ("earle-1942","https://www.worldradiohistory.com/Archive-All-Music/International-Musician/40s/International-Musician-1942-03.pdf#page=26",
         "International Musician, March 1942","American Federation of Musicians","World Radio History","1942-03",
         "PDF image 26; Pierce Earle in transfer listings, not in the neighboring column's military-service notice",C),
        ("earle-discography","https://mainspringpress.org/wp-content/uploads/2026/01/RUST_JRR-6.pdf#page=352",
         "Jazz and Ragtime Records (1897–1942), 6th edition","Brian Rust","Mainspring Press",None,
         "PDF image 352; Pierce Earle, trombone, Larry Clinton personnel, March 31, 1938",C),
        ("army-register","https://archive.org/details/officialarmyregi1945unit",
         "Official Army Register for 1945","U.S. War Department","Government Printing Office (Internet Archive scan)","1945",
         "Exact name and initial checks; no independently matched Early colonel or Francis E. Eastwood",A),
        ("eastlake-australia","https://vwma.org.au/explore/people/1297346",
         "Frank Eastlake biography","Chris Buckley","Virtual War Memorial Australia",None,
         "The Australian veteran's biography names his father Francis (Frank) John Abbott Eastlake; not Francis R.",C),
        ("eastlake-gazette","https://www.thegazette.co.uk/London/issue/37380/supplement/5989/data.pdf#page=1",
         "The London Gazette, supplement 37380",None,"The London Gazette","1945",
         "Printed p. 5989; Roy Jennings Eastlake, different given names",A),
        ("eastman-uva","https://community.village.virginia.edu/lettershome/node/5508",
         "Edgar L. Bumpus to Lucius R. Eastman Jr., 23 March 1864","Edgar L. Bumpus","University of Virginia","1864-03-23",
         "Archival letter; exact suffixed name in a much earlier generation",B),
    ):
        docs.append(source(P+k,url,title,author,repo,when,loc,qual))
    cases = {r:(name,box,old,2 if r in (1,7) else 1,"ambiguous" if state==I else "unresolved",
               state,None,reason,f"Box {box}: {follow}",("army",)+context,[])
             for r,(name,box,old,state,query,reason,follow,context) in HOLDS.items()}
    bundle = assemble(db,started,completed,docs,[],cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    for d in bundle["sources"]:
        d["access_date"] = DATE
    for a in bundle["research_attempts"]:
        row = int(a["key"].rsplit("-",1)[1])
        a.update(query_text=f"p. {PAGE}/{row}, {cases[row][0]}: {HOLDS[row][4]}",
                 query_variant_type="archival_and_identity_followup",rejection_reasons=cases[row][7])
        if row in PRESS:
            a["last_error_redacted"] = f"{len(PRESS[row].split())} public newspaper page request(s) inaccessible; not counted as reviewed."
        elif row == 42:
            a["last_error_redacted"] = "One obituary page inaccessible; not counted as reviewed."
    if len(bundle["research_attempts"]) != 27 or bundle["claims"]:
        raise ValueError("Expected exactly 27 first inspections and no new public findings.")
    return bundle


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db, json.loads(args.comparison.read_text()), json.loads(args.name_census.read_text()),
                       args.started, args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
