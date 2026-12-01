"""Review the page 134 Army records and documented paths to OSS service."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import Case, RESERVE, build_exact_page
from scripts.count_army_name_candidates import literal_name_prefix
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

P = "b1237-p134-open-"
DATE = "2026-12-01"
PAGE = 134
REVIEWER = "Before OSS: page 134 Army comparisons, War Labor Board and 99th Infantry Battalion"
OUT = ROOT / "research/evidence-page134-opening_batch-1237_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1237_page134_opening.csv"
F, I, W = "candidate_found", "needs_identity_review", "in_progress"
CASES = {
    1: Case("Stephen O Elias", 216, "190341", "091",
            extra="Hold the civilian code unless independently corroborated for this person."),
    4: Case("Gus Eliopoulos", 216, "050444", "226", alignment="name_conflict",
            extra="Separate operational-group and memorial rosters list Gus in OSS, but they do not establish that the civilian job code belongs to him. Do not conflate Miltiades G. Eliopoulos with this filing."),
    5: Case("Miltiades G Eliopoulos", 216, "070442", "128", occupation="Mail carrier", image=171,
            extra="The dated Army entry does not name the postal employer, route or employing jurisdiction. The separate Gus filing is not evidence for this individual."),
    9: Case("Lionel G Elisee", 216, "070643", "964",
            extra="The residual nonprocess manufacturing group supplies no trade, factory or precise work history."),
    13: Case("Clifford Elkins", 216, "170943", "088", occupation="Ship captain, mate, pilot or engineer", image=171,
             extra="The code groups several maritime roles and does not name a ship, actual job title, operator or a merchant-service record."),
    17: Case("Max Ellenbogen", 216, "040242", "635", occupation="Planing-mill work, not elsewhere classified", image=173,
             extra="No mill, employer, job duties or start date are given."),
    18: Case("Jacobus Ellens", 216, "050243", "007", occupation="Chemist, assayer or metallurgist", image=170,
             extra="The entry cannot distinguish the three roles or name a laboratory, mine or employer."),
    19: Case("Everett M Eller", 216, "110441", "316", occupation="Farm hand on a general farm", image=172,
             extra="No farm name, ownership interest, kinship or paid arrangement can be inferred."),
    24: Case("Richard E Ellinger", 216, "131141", "002", occupation="Actor", image=170,
             extra="The category does not identify a company, contract, stage credits or a related namesake."),
    32: Case("James W Elliott", 217, "270642", "002", layout=RESERVE),
    35: Case("Robert L Elliott", 217, "180944", "992"),
    36: Case("Robert M Elliott", 217, "110643", "316",
             extra="Keep the separately printed, unnumbered Robert M. Elliot distinct."),
    39: Case("Walter Elliott", 217, "091143", "757"),
    40: Case("Warren J Elliott", 217, "151042", "932"),
    41: Case("William K Elliott", 217, "170643", "992"),
    42: Case("Albert G Ellis", 217, "140842", "410", preserve_status=F, prior_attempts=2,
             extra="The age marker would place the named candidate at roughly age ten at the recorded entry. The exact field does not resolve the internal discrepancy. No age, service chronology or occupation is asserted."),
}
CENSUS = {
    1:(6,1,2), 2:(0,0,0), 4:(1,0,0), 5:(1,1,0), 7:(1,0,0), 9:(1,1,0), 13:(5,0,0),
    17:(1,0,0), 18:(1,0,0), 19:(1,1,0), 24:(4,1,0), 32:(315,34,18), 35:(268,31,10),
    36:(268,11,10), 37:(32,4,4), 39:(49,0,0), 40:(20,1,2), 41:(306,3,15), 42:(48,3,10),
}
HOLDS = {
    1: ("Six literal Army names, one with O. and two without a middle marker; the protected field is the sole independent match.",
        "Compare the signed O., a dated first posting and independently linked work before assigning the purchasing category."),
    32: ("Thirty-four of 315 literal Army names agree on W. and eighteen omit a middle marker. A single exact field does not resolve the earlier job for this common name.",
         "Find independently corroborated full W., dated locality and first posting before assigning the performing occupation."),
    35: ("Thirty-one of 268 literal Army names give L. and ten omit a middle marker; no independent identifier beyond the protected field links the candidate.",
         "Obtain signed full L., first assignment and dated school or location evidence. An Army student code would not by itself identify a school."),
    36: ("Eleven of 268 literal Army names give M. and ten omit the middle. The indexed Robert M. Elliot is a separate, unnumbered original; neither profile inherits the candidate's work.",
         "Verify the double-t spelling on the signed record, full M., locality and first assignment before attributing farm work or considering the other original."),
    39: ("Forty-nine literal Army names and no middle marker in the OSS row leave only the one protected-field match.",
         "Find full name and a second dated identifying fact before attaching the cleaning and laundering category."),
    40: ("Twenty literal Army names include one giving J. and two without a middle marker. No independent corroboration besides the protected field ties him to the Army candidate.",
         "Verify dated place, first assignment and full J. before attributing a specific occupation; the residual construction code names none."),
    41: ("Three of 306 literal Army names give K. and fifteen omit a middle marker. The dated record and exact field alone do not identify a school or a second independent link.",
         "Find full K., dated locality and first posting before attaching the student category."),
    42: ("The exact protected field and initialized name agree, but the Army entry's age marker is inconsistent with ordinary military entry at the reported date. Three of forty-eight literal names give G. and ten omit the middle marker.",
         "Compare the original card and signed dossier, independently verify full G., birth year and first duty, and resolve the contradictory code before accepting any occupation."),
}


def build(db, comparison, census, started, completed):
    gaps = select_gaps(db, page=PAGE, limit=46)
    wanted = CASES.keys() | {2,7,37}
    if gaps["people_matching"] != 45 or not wanted <= {r["row_in_page"] for r in gaps["people"]}:
        raise ValueError("Recheck the still uninspected page 134 population.")
    for row, expected in CENSUS.items():
        d = census["counts_by_printed_row"][str(row)]
        if (sum(d.values()),d.get("middle_agrees",0),d.get("middle_absent",0)) != expected:
            raise ValueError(f"Recheck literal Army name census at {PAGE}/{row}.")
    rows = {v["row"]:v for v in comparison["rows"] if v["page"]==PAGE}
    hits = rows[37]["matches"]
    if (rows[37]["comparison_basis"] != "seven_digit_zero_padded_lead" or rows[37]["shared_identifier"]
        or [(x["name_alignment"],x["army_entry_date_code"],x["civilian_occupation_code"]) for x in hits]
        != [("name_agrees","271140","105"),("name_agrees","271145","399")]):
        raise ValueError("Recheck both padded Roy A. Elliott comparisons.")
    if rows[42]["matches"][0]["private_card_context"]["birth_year_code"] != "32":
        raise ValueError("Recheck the age-marker anomaly before withholding the card.")
    source_people = db.execute("""SELECT source_row_number,person_id,length(serial_number_normalized)
        FROM source_records JOIN person_source_links USING(source_record_id)
        WHERE source_page=? AND source_row_number IN(2,29,36) ORDER BY source_row_number""",(PAGE,)).fetchall()
    if len({x[1] for x in source_people}) != 3 or [(r,n) for r,_,n in source_people]!=[(2,7),(29,None),(36,8)]:
        raise ValueError("Preserve the short roster field and both distinct Elliot/Elliott rows.")
    # Use the suffix-aware census in the dispositions. The exact-field helper's
    # older eligibility rule excludes title-bearing and one-character givens.
    names = db.execute("""SELECT source_row_number,last_name,first_name
        FROM source_records WHERE source_page=?""",(PAGE,)).fetchall()
    eligible = {str(row) for row,last,first in names if literal_name_prefix(last,first) is not None}
    counts = census["counts_by_printed_row"]
    if set(counts) != {str(row) for row,_,_ in names} or set(counts)-eligible != {"10","28"}:
        raise ValueError("Recheck the title-bearing and initial-only census entries.")
    helper_census = dict(census, counts_by_printed_row={k:counts[k] for k in sorted(eligible)})
    bundle, decisions = build_exact_page(db, comparison=comparison, census=helper_census, page=PAGE, prefix=P,
        cases=CASES, reviewer=REVIEWER, access_date=DATE, started=started, completed=completed,
        review_after_loc_discovery=True)
    for r,(reason,follow) in HOLDS.items():
        pid=rows[r]["person_id"]
        candidate,=db.execute("""SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
            AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=?
            AND match_assessment='unreviewed'""",
            (pid,rows[r]["source_record_id"],rows[r]["matches"][0]["record_ordinal"])).fetchone()
        action=f"Box {CASES[r].box}: {follow}"
        if r == 42:
            b=db.execute("""SELECT source_adapter,outcome,sources_reviewed FROM research_attempts
                WHERE person_id=? ORDER BY attempt_number""",(pid,)).fetchall()
            if b!=[("loc","candidate_found",0),("loc","candidate_found",0)]:
                raise ValueError("Recheck the two initial discovery entries for Ellis.")
            bundle["person_updates"].append(dict(person_id=pid))
        (u,)=[v for v in bundle["person_updates"] if v["person_id"]==pid]
        (a,)=[v for v in bundle["research_attempts"] if v["person_id"]==pid]
        u.update(identity_status="ambiguous",identity_evidence=reason,
                 research_status=I,manual_review_required=True,archival_review_priority="high",next_action=action)
        a.update(research_notes=reason,rejection_reasons="No work category is transferred from the held record.",next_action=action)
        decisions=[(k,"plausible",reason) if k==candidate else (k,x,n) for k,x,n in decisions]
    return documentary(db,bundle,decisions,rows,started,completed)


def documentary(db,bundle,decisions,rows,started,completed):
    docs = []
    for k,url,title,author,repo,date,locator,quality,archive in (
        ("bolland","https://dokumen.pub/among-the-firsts-lieutenant-colonel-gerhard-l-bollands-unconventional-war-d-day-82nd-airborne-paratrooper-oss-special-forces-commander-of-operation-rype-9781636241210-9781636241227-1636241212.html",
         "Among the Firsts: Lieutenant Colonel Gerhard L. Bolland’s Unconventional War","Matthew T. Bolland",
         "Casemate Publishers (digital copy)","2022","Printed pp. 105–106; names Einar A. Eliassen in the 99th Battalion selection roster; field withheld",C,None),
        ("norso","https://www.army.mil/article/285226/operation_rype_unveiling_the_legacy_of_u_s_norwegian_cooperation_during_world_war_ii",
         "Operation Rype: Unveiling the legacy of U.S.-Norwegian cooperation during World War II",None,
         "United States Army","2025","NORSO section; organizational context, not an individual roster or evidence of civilian work",A,None),
        ("eliot-congress","https://www.govinfo.gov/content/pkg/GPO-CDOC-108hdoc222/pdf/GPO-CDOC-108hdoc222-4-5.pdf#page=15",
         "Biographical Directory of the United States Congress, 1774–2005","United States Congress",
         "U.S. Government Publishing Office","2005","Printed pp. 1009–1010, Thomas Hopkinson Eliot; government, Harvard, and wartime chronology",
         A,"H. Doc. 108-222, pp. 1009–1010"),
        ("eliot-vcu","https://socialwelfare.library.vcu.edu/people/eliot-thomas-h/","Thomas H. Eliot",None,
         "Virginia Commonwealth University Libraries, Social Welfare History Project",None,
         "Introduction and Career; the career chronology repeats the congressional directory and is not counted as independent corroboration",
         B,None),
        ("gus-roster","https://ossog.info/personnel.html","Office of Strategic Services Operational Groups: personnel",None,
         "OSS Operational Groups historical site",None,"Personnel list gives T/5 Gus Eliopoulos and G. Eliopoulos; lists OSS service but no civilian employer",C,None),
        ("gus-memorial","https://uswarmemorials.org/html/monument_details.php?MemID=1865&SiteID=1414&file=monument_details.php&page=1",
         "Greek-American OSS Operational Group memorial",None,"U.S. War Memorials Overseas",None,
         "Group memorial and linked names identify Gus; wall transcription has a spelling variation; no pre-OSS affiliation",C,None),
    ):
        d = dict(source(P+k,url,title,author,repo,date,locator,quality),access_date=DATE)
        if archive:
            d["archival_identifier"] = archive
        docs.append(d)
    orgs = [dict(supplied_organization(db,k,oid,n),key=P+k) for k,oid,n in (
        ("battalion","a520c0e7-81d8-5aea-90d7-ddb0b2ce5eff","United States Army, 99th Infantry Battalion (Separate)"),
        ("nwlb","a8ce93c2-f4e3-51c8-9793-253e96cc7160","National War Labor Board"),
        ("owi","c48b74b9-1a67-5480-bb47-8dd73d10abf4","Office of War Information"),
        ("ssb","aca9f460-8c66-5e80-ab57-c7ca9417217c","Social Security Board"),
        ("dol","feacdeca-7391-5e30-a968-6c29d8b43039","U.S. Department of Labor"),
        ("harvard","45ddf347-21c6-59f5-a8ae-517418adf941","Harvard University"),
    )]
    orgs.append(dict(key=P+"house",canonical_name="United States House of Representatives",
        historical_name="United States House of Representatives",organization_type="legislative chamber",
        sector="federal_government",city="Washington",state_or_region="District of Columbia",country="United States",
        normalization_notes="An elected congressional office is not a civilian employer in the dataset."))
    cases = {
        2: ("Einar A Eliassen",216,W,1,"confirmed","occupation_only_found",None,
            "The uncommon full initialized name and exact seven-character protected field in Bolland’s 99th Battalion selection roster agree with the printed index. The roster and index refer to different grades without establishing their dates. The separately padded Army check gave no hit; it is not the source of this identity match.",
            "Box 216: request dated 99th Battalion and OSS orders to establish grades and formal transfer, plus the signed civilian work history.",
            ("army","norso"),[
            result("battalion","99th Infantry Battalion (Separate)","Battalion member selected for further OSS training",
                "military_assignment","high",C,"Wartime selection from the battalion; effective transfer date unknown",
                "explicit_immediate",
                "Bolland identifies Eliassen among 99th Infantry Battalion personnel selected and sent for additional OSS training.",
                "This documents the military unit before selection, not a date of first OSS duty or a civilian employer.",
                ("bolland",),("index","norso"),immediate=True),
        ]),
        7: ("Thomas H Eliot",216,F,1,"confirmed","documented_prewar_employer_found",["Thomas Hopkinson Eliot"],
            "The official congressional directory gives the exact initialized name's expanded form and expressly records his 1944 OSS service. VCU reproduces the same career chronology. The official account distinguishes teaching, elected office, and government assignments.",
            "Box 216: obtain the date of the last War Labor Board work, first OSS assignment, and any evidence of an interposed role. Cross-check the separate records of Ruth M. Eliot and J. N.R. Elliot.",
            ("army","eliot-vcu"),[
            result("nwlb","National War Labor Board","Chairman of the appeals committee (possible immediate predecessor)",
                "government_assignment","medium",A,"Board role dated 1943–1944; OSS service in 1944",
                "probable_immediate",
                "The congressional biography places the National War Labor Board appeals chairmanship just before the entry for Eliot’s 1944 OSS work.",
                "The appointment is documented. The sequence suggests an immediate predecessor, but year-level dates leave the precise transition and any overlap unverified.",
                ("eliot-congress",),("eliot-vcu",),start="1943",end="1944",immediate=True),
            result("owi","Office of War Information, British Division","Director of the British Division",
                "government_assignment","high",A,"1943, London","documented_prewar",
                "The congressional career chronology records Eliot directing the Office of War Information’s British Division in London in 1943.",
                "A contemporaneous special-assistant role is also listed. Neither establishes a direct OWI-to-OSS transfer.",
                ("eliot-congress",),("eliot-vcu",),start="1943",end="1943",location=("London",None,"United Kingdom")),
            result("house","United States House of Representatives","U.S. Representative from Massachusetts",
                "government_assignment","high",A,"January 3, 1941–January 3, 1943","documented_prewar",
                "The congressional biographical directory gives Eliot’s service in the Seventy-seventh Congress from January 1941 to January 1943.",
                "This is elected office, not a civilian employer. It precedes the wartime agency assignments.",
                ("eliot-congress",),start="1941-01-03",end="1943-01-03",
                location=("Washington","District of Columbia","United States")),
            result("dol","United States Department of Labor, Wage and Hour Division","Regional director, Wage and Hour Division",
                "government_assignment","high",A,"1939–1940","documented_prewar",
                "The congressional biography identifies Eliot as a Department of Labor regional director in the Wage and Hour Division during 1939–1940.",
                "The biography does not specify the region or a direct transition from this post into wartime service.",
                ("eliot-congress",),("eliot-vcu",),start="1939",end="1940"),
            result("harvard","Harvard University","Lecturer on government",
                "employment","high",A,"Lecturer in 1937 and 1938","documented_prewar",
                "The congressional directory records a 1937 and 1938 lectureship in government at Harvard University.",
                "The teaching role is explicit and distinct from his earlier Harvard degrees. It is not designated the last civilian employer because later civil posts intervene.",
                ("eliot-congress",),("eliot-vcu",),start="1937",end="1938",field="named",
                location=("Cambridge","Massachusetts","United States")),
            result("ssb","Social Security Board","General counsel",
                "government_assignment","high",A,"1935–1938","documented_prewar",
                "The congressional biography gives 1935–1938 as his period as general counsel to the Social Security Board.",
                "This is the historical board, not a claim that the modern Social Security Administration was his employer.",
                ("eliot-congress",),("eliot-vcu",),start="1935",end="1938"),
            result("dol","United States Department of Labor","Assistant solicitor",
                "government_assignment","high",A,"1933–1935","documented_prewar",
                "The congressional directory records that Eliot served as an assistant solicitor in the U.S. Department of Labor from 1933 to 1935.",
                "Keep this legal appointment distinct from his later regional leadership in the same department.",
                ("eliot-congress",),("eliot-vcu",),start="1933",end="1935"),
        ]),
        37: ("Roy A Elliott",217,F,1,"ambiguous",I,None,
             "The two comparison-only padded Army records both give the expected literal name but different dates and civilian categories. Four of thirty-two literal names give A. and four omit the middle. The padded comparison is not a protected-field match, and the other data do not resolve it.",
             "Box 217: compare the signed field and full A., dates and documented unit with both Army records; do not adopt either civilian occupation without corroboration.",
             ("army","tech"),[]),
    }
    d = assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    for item in d["research_attempts"]:
        r = int(item["key"].rsplit("-",1)[-1])
        if r == 2:
            item["query_text"] = "p. 134/2: Einar A. Eliassen, exact roster field, published 99th Battalion selection and separate padded Army comparison."
        if r == 37:
            item["query_text"] = "p. 134/37: Roy A. Elliott, two comparison-only padded hits; distinct date and occupation values; no exact private match."
            item["rejection_reasons"] = cases[r][7]
    for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
        bundle.setdefault(key,[]).extend(d[key])
    (gus,) = [a for a in bundle["research_attempts"] if a["person_id"]==rows[4]["person_id"]]
    gus["sources_reviewed"]+=2
    gus["query_text"]+=" Also compare the named OSS group roster and memorial against the disputed Army record."
    if (len(bundle["research_attempts"]),len(bundle["claims"]),len(decisions))!=(19,14,16):
        raise ValueError("Recheck nineteen first inspections, fourteen findings and sixteen exact-field decisions.")
    return bundle,decisions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("database", "comparison", "name-census"):
        parser.add_argument("--" + flag, type=Path, required=True)
    for flag in ("started", "completed"):
        parser.add_argument("--" + flag, required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b, decisions = build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                             args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",key,d,n,REVIEWER,b["bundle_version"]) for key,d,n in decisions)
