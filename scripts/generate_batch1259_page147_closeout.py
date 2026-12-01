"""Record the remaining first inspections on p. 147 without promoting namesakes."""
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
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

PAGE, DATE, P = 147, "2026-12-01", "b1259-p147-close-"
OUT = ROOT / "research/evidence-page147-closeout_batch-1259_2026-12-01.json"
I, R, W, F = "needs_identity_review", "requires_archival_review", "in_progress", "candidate_found"
PRESS = {1:5,2:2,3:1,4:5,12:4,16:5,17:5,25:2,29:4,32:5,35:5,36:5,38:2,46:1}
HOLDS = {
    1:("George F Fisher",236,F,236,16,
       "Sixteen of 236 literal Army names agree on F.; without a comparable indexed field, none is tied to the original or an earlier workplace.",
       "Find signed F., branch and dated locality before checking period directories.",()),
    2:("Helen Fisher",236,F,3,0,
       "The Army comparison gives three same-name cards. The index offers no middle name to select among them, and their existence does not imply military status.",
       "Verify complete signed name, first civilian or military appointment and an independent locality.",()),
    3:("James L Fisher",236,F,348,20,
       "Twenty of 348 Army name hits give L. The exact protected field did not match; a saved press pointer is not an independent identity match.",
       "Compare signed L., first assignment and two independently documented period identifiers.",()),
    4:("James E Fisher",236,F,348,45,
       "Forty-five of 348 Army name hits give E. Neither the visible name nor an indexed press result distinguishes this filing from the other James Fisher listings.",
       "Locate signed E., first assignment and a dated locality before comparing any workplace.",()),
    10:("Martha R Fisher",237,W,1,0,
        "The single literal Army candidate has a different middle initial. No independent source links the printed R. to a wartime office or earlier employer.",
        "Obtain signed full R., first office and earlier location before investigating employment.",()),
    12:("Pearl Fisher",237,F,2,0,
        "Both Army name hits lack an independently matching complete middle name, since none is printed. No army entry or press pointer identifies this filing.",
        "Confirm signed first and middle names plus earliest office and earlier locality.",()),
    13:("Richard N.F. Fisher",237,W,127,1,
        "The only N. among 127 Army candidates has no F. and gives a December 1945 entry, after OSS. It does not establish the earlier employer or expand the double initial.",
        "Compare the signed double middle initial and earlier appointment with a contemporary occupational source.",()),
    14:("Rita Ann Fisher",237,W,0,0,
        "The December 1941 Kappa Kappa Gamma journal names Rita Ann Fisher among its September 29 Delta chapter initiates at Indiana University. This is a contemporary organizational record, not an employer or an independent link to the OSS filing. No Army match for both given names.",
        "Check Box 237 for an Indiana University or Bloomington tie, earliest OSS appointment and a contemporary work record. A matching campus record would substantiate education, not paid work.",("rita-kkg",)),
    16:("Thomas L Fisher",237,F,90,2,
        "The 1944 and 1947 Senate records name Thomas Legate Fisher 2d in the Coast Artillery Corps, with his temporary-major rank dated June 1944. That agrees with the OSS index grade, but the original omits the identifier, full middle name, suffix and branch. Neither Senate record documents an OSS transfer. The family recollection is a lead only; the two private-entry Army cards cannot be assigned.",
        "Verify full signed name, suffix, branch and first OSS appointment in Box 237; compare Coast Artillery orders and any award citation before publishing the earlier service.",("fisher-congress44","fisher-congress47")),
    17:("William H Fisher",237,F,430,56,
        "Fifty-six of 430 Army name hits give H. The indexed Lt. does not identify branch, date or commission, and no earlier job is independently linked.",
        "Compare signed complete H., dated commission and theater before inspecting candidate occupations.",()),
    25:("Robert E Fitch",237,F,27,3,
        "The exact field did not match an Army card; three of twenty-seven literal names give E. That is not sufficient to choose an Army card or attach a newspaper result.",
        "Find the signed E., original field type and a dated service or civilian record connecting the same person.",()),
    27:("Brulaha A Fitzgerald",237,W,0,0,
        "No literal Army result under the printed given name. Beulah is a search variant only; no reviewed record establishes that correction, an assignment or an employer.",
        "Read the Box 237 signature, then check full A., first office and a dated resume or locality.",()),
    28:("Delbert K Fitzgerald",237,W,3,1,
        "The exploratory padded field did not match. One of three Army names gives K., on a June 1943 private-entry card; that is not an independent match to the indexed individual.",
        "Compare the original field and signed K., wartime unit and earlier locality before attributing the Army occupation.",()),
    29:("Edward J Fitzgerald",237,F,131,49,
        "Forty-nine of 131 Army names give J. The exact field returned no match, and an uninspected press pointer cannot arbitrate the namesakes.",
        "Obtain full J., correct field type and two additional identifiers from service or an earlier workplace.",()),
    30:("Elizabeth Fitzgerald",237,W,1,0,
        "The single Army result adds F. and a March 1944 private entry, neither corroborated by the uninitialled OSS filing. No branch or civilian occupation is assigned.",
        "Compare signed names, appointment date and wartime locality before assigning any Army entry.",()),
    32:("John R Fitzgerald",237,F,326,20,
        "Twenty of 326 names agree on R.; the exploratory padded field returned no match. Name and an unreviewed press pointer do not identify earlier work.",
        "Verify the original field, first unit, complete R. and independent location.",()),
    34:("Robert W Fitzhugh",238,W,4,1,
        "One of four Army candidates agrees on W. and gives a September 1942 private entry. The short protected field and the literal indexed S/Sgt., 2 do not provide a reliable crosswalk or a dated promotion. No earlier occupation is assigned.",
        "Confirm the original field type, signed W., first unit and date of staff-sergeant grade before assigning the earlier record.",()),
    35:("John F Fitzpatrick",238,F,178,27,
        "Twenty-seven of 178 literal Army names have F. The padded test did not match; there is no dated branch or locality independently tying one of them to the original.",
        "Confirm signed F., field type, first posting and earlier location before comparing newspaper leads.",()),
    36:("John L Fitzpatrick",238,F,178,3,
        "Three of 178 names have L. The padded field did not match. The adjacent John F. filing is unrelated unless further records show otherwise.",
        "Verify complete L., field type and first appointment; use independent exact locality and dates.",()),
    38:("Patrick Fitzpatrick",238,F,14,0,
        "Fourteen literal Army names, no comparable middle name, and no exact-field match. Nothing ties the saved newspaper pointers to a prior job for the filing.",
        "Obtain the complete signature, first unit or office, corrected field type and earlier locality.",()),
    39:("Marie D Fitzsimmons",238,W,0,0,
        "No literal Army result. Similar indexed and newspaper names do not confirm D., an earlier locality, or a workplace.",
        "Find signed full D., dated first duty and one contemporary workplace or directory record.",()),
    40:("Richard J Fitzsimmons",238,W,8,2,
        "Two of eight Army hits agree on J., on private-entry cards from May 1942 and April 1945. No padded match; the index instead prints MM2/c, a naval rating. No source establishes cross-service duty.",
        "Use the signed original and Navy muster or personnel records to verify the service field, rating and first ship or station.",()),
    41:("Lorena Fitzwater",238,W,0,0,
        "The 1951 Maryland marriage index has a Lorena G. Fitzwater. It is a postwar name lead, not a verified crosswalk or an employment source. No literal Army result.",
        "Obtain signed full name and first wartime office, then compare an independently documented earlier locality or workplace.",("lorena-maryland",)),
    42:("Alice Flack",238,W,0,0,
        "No literal Army result or inspected period record connecting the name to OSS and earlier work. Similar names supply no second identifier.",
        "Find the signed full name, earliest office and relevant locality before searching period directories.",()),
    44:("Lowrie S Flagg",238,W,0,0,
        "No literal Army match or independently dated appointment. The spelling Lowrie stays as indexed; a plausible variant is not an alias.",
        "Verify signed name and S., earliest engagement and dated location before comparing namesakes.",()),
    45:("Geraldine O Flaherty",238,W,0,0,
        "No literal Army result. The printed O stands in the middle column; O’Flaherty is an exploratory search spelling, not an established surname.",
        "Check the signature and name columns on the original; obtain first work and location before testing the variant.",()),
    46:("James Flaherty",238,F,64,0,
        "The exact field did not match, amid sixty-four literal Army names without a comparable printed middle initial. A newspaper pointer alone does not resolve the ambiguity.",
        "Check complete signed name, original field type and two independent period service or locality markers.",()),
}


def documents():
    idx, army, tech, _ = official()
    docs = [dict(idx, key=P+"index", stable_url=idx["stable_url"]+"#page=147",
                 archival_identifier="RG 226, Entry A1-224, Boxes 236–238", locator="Printed p. 147; protected fields omitted"),
            dict(army, key=P+"army", locator="Pinned literal-name, exact-field and exploratory shortened-field comparisons"),
            dict(tech, key=P+"tech", locator="Army entry grades alone do not establish indexed ranks or other service branches")]
    for key,url,title,creator,publisher,date,locator,quality,ident in (
        ("rita-kkg","https://wiki.kkg.org/images/b/b2/THE_KEY_VOL_58_NO_4_DEC_1941.pdf#page=98",
         "The Key of Kappa Kappa Gamma, December 1941","Janice Pope","Kappa Kappa Gamma","1941-12",
         "PDF image 98, printed p. 348, Indiana University Delta chapter; Sept. 29 initiate Rita Ann Fisher",B,None),
        ("fisher-congress44","https://www.congress.gov/78/crecb/1944/06/05/GPO-CRECB-1944-pt4-18-1.pdf#page=46",
         "Congressional Record, Senate, June 5, 1944","United States Senate","U.S. Government Publishing Office","1944-06-05",
         "PDF image 46, printed p. 5310; Thomas Legate Fisher 2d, Coast Artillery Corps, temporary captain",A,"GPO-CRECB-1944-pt4-18-1"),
        ("fisher-congress47","https://www.govinfo.gov/content/pkg/GPO-CRECB-1947-pt3/pdf/GPO-CRECB-1947-pt3-1.pdf#page=41",
         "Congressional Record, Senate, 1947, Part 3","United States Senate","U.S. Government Publishing Office","1947",
         "PDF image 41, printed p. 2883; temporary major with rank from June 11, 1944",A,"GPO-CRECB-1947-pt3-1"),
        ("lorena-maryland","https://msa.maryland.gov/megafile/msa/stagser/s1800/s1851/000000/000003/pdf/mdsa_s1851_3.pdf#page=165",
         "Maryland marriage index, 1951","Maryland State Department of Health, Division of Vital Records and Statistics",
         "Maryland State Archives","1951","PDF image 165, printed p. 1226; same-name lead only",A,"MSA S1851"),
    ):
        docs.append(dict(source(P+key,url,title,creator,publisher,date,locator,quality),archival_identifier=ident))
    return docs


def build(db, compare, census, context, started, completed):
    pin = (ARMY_BULK_SHA256, ARMY_BULK_RECORDS)
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started) or (
        compare["payload_sha256"],compare["source_records_scanned"]) != pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]) != (*pin,PAGE) or (
        context["payload_sha256"],context["army_records_audited"]) != pin:
        raise ValueError("Recheck timestamps and pinned Army sources.")
    pending = select_gaps(db,page=PAGE,limit=46)
    if pending["people_matching"] != 27 or set(HOLDS) != {p["row_in_page"] for p in pending["people"]}:
        raise ValueError("Recheck the 27 first-inspection targets.")
    counts, groups = census["counts_by_printed_row"], context["matches_by_printed_row"]
    if "14" in counts:
        raise ValueError("Recheck the compound given-name comparison.")
    for r,(_,_,_,n,m,*_) in HOLDS.items():
        obs = counts.get(str(r),{})
        if (sum(obs.values()),obs.get("middle_agrees",0)) != (n,m) or (
            str(r) in groups and len(groups[str(r)]) != n):
            raise ValueError(f"Recheck Army name counts at {PAGE}/{r}.")
    expected_groups = {1,2,3,4,10,12,13,14,16,17,25,28,29,30,32,34,35,36,38,40,46}
    if set(groups) != {str(r) for r in expected_groups}:
        raise ValueError("Recheck the inspected record groups.")
    for r,name,dates in ((13,"FISHER RICHARD N",["241245"]),(16,"FISHER THOMAS L",["031245","060443"]),
                         (28,"FITZGERALD DELBERT K",["280643"]),(30,"FITZGERALD ELIZABETH F",["310344"]),
                         (34,"FITZHUGH ROBERT W",["140942"]),(40,"FITZSIMMONS RICHARD J",["110542","260445"])):
        if sorted(v["entry_date_code"] for v in groups[str(r)] if v["name"]==name) != dates:
            raise ValueError(f"Recheck inspected Army card(s) at {PAGE}/{r}.")
    checked = {x["row"]:(x["comparison_basis"],len(x["matches"])) for x in compare["rows"] if x["row"] in HOLDS}
    if checked != ({r:("exact_eight_digit",0) for r in (3,25,29,38,46)} |
                   {r:("seven_digit_zero_padded_lead",0) for r in (28,32,35,36,40)}):
        raise ValueError("Recheck exact and exploratory protected-field results.")
    press = dict(db.execute("""SELECT s.source_row_number,COUNT(*) FROM candidate_matches c
        JOIN person_source_links USING(person_id) JOIN source_records s USING(source_record_id)
        WHERE source_page=? AND candidate_type='source' AND match_assessment='unreviewed'
        GROUP BY 1""",(PAGE,)))
    if {r:n for r,n in press.items() if r in HOLDS} != PRESS:
        raise ValueError("Recheck uninspected newspaper pointers.")
    cases = {r:(name,box,old,1,"ambiguous" if old==F or r in {13,14,28,30,34,40,41} else "unresolved",
                I if old==F or r in {13,14,28,30,34,40,41} else R,None,
                why,f"Box {box}: {follow}",("army","tech",*ctx),[])
             for r,(name,box,old,_,_,why,follow,ctx) in HOLDS.items()}
    bundle = assemble(db,started,completed,documents(),[],cases,prefix=P,
                      reviewer="Before OSS: page 147 first-inspection closeout",page=PAGE)
    for entry in bundle["sources"]:
        entry["access_date"] = DATE
    for a,u in zip(bundle["research_attempts"],bundle["person_updates"],strict=True):
        r = int(a["key"].rsplit("-",1)[1])
        a["query_text"] = cases[r][0]+": printed OSS filing, pinned Army comparisons and cited institutional follow-up where available."
        a["rejection_reasons"] = HOLDS[r][5]
        if r in PRESS:
            a["research_notes"] += " Saved newspaper pointers were not counted as inspected."
        if r in {14,16,34,40}:
            u["archival_review_priority"] = "high"
    return bundle


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census","context"):
        cli.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        cli.add_argument("--"+flag,required=True)
    args = cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                       json.loads(args.context.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
