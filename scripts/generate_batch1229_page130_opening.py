"""Review pinned page 130 Army hits, the Dymbe transition, and unresolved documentary leads."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

P = "b1229-p130-open-"
DATE = "2026-12-01"
REVIEWER = "Before OSS: page 130 Army cards, 99th Battalion and published OSS roster, and held civilian candidates"
OUT = ROOT / "research/evidence-page130-opening_batch-1229_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1229_page130_opening.csv"
ACCEPTED, I = "accepted", "needs_identity_review"
CASES = {
    2: Case("John R Dykes",209,"040442","862"),
    5: Case("Siewert Dymbe",209,"280842","339"),
    11: Case("Nicholas Dziadyk",209,"071142","849",
             occupation="Printing and publishing occupations, not elsewhere classified",image=173,
             extra="The Army code does not identify a publisher, a press, or an actual job title."),
    12: Case("Edward J Dziczkowski",209,"260341","065",occupation="Embalmer or undertaker",image=171,
             extra="A later obituary for Edward J. Diskowski concerns a younger Army namesake; none of his employers is transferred."),
    14: Case("Frank W Dzielski",209,"071142","677",occupation="Metal filer, grinder, buffer or polisher",image=174,
             extra="The category groups several trades and does not identify a factory or determine the actual tasks."),
    15: Case("Edward R Dzierzgowski",209,"250342","170",occupation="Sales clerk",image=171,
             prior_candidate_assessment=ACCEPTED,
             extra="No employing store, merchandise or branch is named."),
    24: Case("William S Earle",210,"200142","105",alignment="surname_given_only",
             extra="One of 30 literal Army names agrees on S., while four have no middle marker. The exact hit itself lacks the printed S."),
    26: Case("William L Earley Jr.",210,"180842","030",alignment="name_conflict"),
    27: Case("Charles H Earlwine",210,"040943","736",alignment="name_conflict"),
    33: Case("Nicholas B Eassa",210,"160942","992",layout="enlisted_reserve_corps",alignment="name_conflict"),
    34: Case("James N East",210,"110543","992"),
    35: Case("Joseph A Easter",210,"051245","111",
             extra="The December 1945 card postdates OSS. Do not project a job from that date into his pre-OSS career."),
    36: Case("Raymond Eastham",210,"030543","874",occupation="Electroplating, galvanizing or related occupation",image=173,
             extra="The group does not distinguish the particular work or identify an employer. His first OSS date is not stated."),
    39: Case("George T Eastland Jr.",211,"201042","553",layout="enlisted_reserve_corps",prior_candidate_assessment=ACCEPTED,
             occupation="Telegraph, telephone or power lineman or serviceman",image=174,
             extra="The reserve card does not establish which utility, trade or employer the person worked for."),
    40: Case("Rex R Eastman",211,"250341","006",occupation="Authors, editors, and reporters",image=170,
             extra="The category does not establish a publisher, paper, book, or his exact role. An Army history's differently initialized Rex W. Eastman is separate."),
    46: Case("Albert W Eaton",211,"101142","031",layout="enlisted_reserve_corps",
             occupation="Secondary-school teacher or principal",image=171,
             extra="The Army age code agrees with the WWII veteran record, not the different Albert Eaton index filing. The code does not name the school."),
}
CENSUS = {2:(20,3,1),5:(1,0,0),11:(1,0,0),12:(1,1,0),14:(1,1,0),15:(1,1,0),
          24:(30,1,4),26:(31,2,4),27:(0,0,0),33:(0,0,0),34:(35,2,1),35:(4,1,1),
          36:(1,0,0),39:(3,1,0),40:(3,1,0),41:(37,0,0),46:(13,2,0)}
HOLDS = {
    2: ("The exact field returns one card, but three of 20 same-name Army entries give R. and one omits a middle marker. No independent locality, dated unit or workplace confirms the candidate.",
        "Verify the full R., signed field and independently dated locality or posting before claiming a leather-products trade or naming a workplace."),
    34: ("The exact field returns one card, but two of 35 literal Army entries give N. and one omits the middle. The card has no named school, and the first OSS date and independent locality remain unverified.",
         "Check signed full N., locality and first duty; identify education and its date from a school record before publishing.")
}


def build(db, comparison, census, started, completed):
    pending = select_gaps(db,page=130,limit=46)
    expected = CASES.keys() | {10,41}
    if pending["people_matching"] != 45 or not expected <= {p["row_in_page"] for p in pending["people"]}:
        raise ValueError("Recheck the page 130 opening gap population.")
    for row,count in CENSUS.items():
        d = census["counts_by_printed_row"][str(row)]
        if (sum(d.values()),d.get("middle_agrees",0),d.get("middle_absent",0)) != count:
            raise ValueError(f"Recheck the literal Army census at 130/{row}.")
    if "10" in census["counts_by_printed_row"]:
        raise ValueError("Do not treat the first initial as a complete literal given name.")
    bundle,decisions = build_exact_page(db,comparison=comparison,census=census,page=130,prefix=P,cases=CASES,
        reviewer=REVIEWER,access_date=DATE,started=started,completed=completed,review_after_loc_discovery=True)
    rows = {r["row"]:r for r in comparison["rows"] if r["page"]==130}
    if (rows[5]["matches"][0]["private_card_context"]["birth_year_code"],
        rows[46]["matches"][0]["private_card_context"]["birth_year_code"]) != ("04","08"):
        raise ValueError("Recheck age markers against the community biography and veteran record.")
    docs = []
    records = (
      ("dymbe-roster","https://history.denverlibrary.org/sites/history/files/10th%20Mountain%20Division%20Name%20Index_1.pdf#page=199",
       "10th Mountain Division Name Index","Denver Public Library","Denver Public Library",None,
       "PDF image 199, Siewert Dymbe, headquarters, 99th Infantry Battalion; exact protected field",B,None),
      ("bolland","https://dokumen.pub/among-the-firsts-lieutenant-colonel-gerhard-l-bollands-unconventional-war-d-day-82nd-airborne-paratrooper-oss-special-forces-commander-of-operation-rype-9781636241210-9781636241227-1636241212.html",
       "Among the Firsts: Lieutenant Colonel Gerhard L. Bolland’s Unconventional War","Matthew T. Bolland","Casemate Publishers (digital copy)","2022",
       "Chapter 12, printed pp. 105–106, selection from the 99th Infantry Battalion and named list for OSS training",C,"ISBN 9781636241210"),
      ("army-history","https://www.army.mil/article/285226/operation_rype_unveiling_the_legacy_of_u_s_norwegian_cooperation_during_world_war_ii",
       "Operation Rype: Unveiling the legacy of U.S.–Norwegian cooperation during World War II",None,"United States Army",None,
       "Unit paragraph describes the 99th Infantry Battalion recruitment pathway; not individual evidence",A,None),
      ("voss-46","https://www.vosselag.org/vossingen-1946-28thyr-no34-trans.pdf#page=38",
       "Vossingen, 1946, no. 34","Vosselag","Vosselag archive","1946",
       "PDF image 38, Norwegian text and English translation, Sjur Ivarson Dymbe: earlier gardening and park work, then ski battalion and paratroops",B,None),
      ("voss-50","https://www.vosselag.org/vossingen-1950-may-trans.pdf#page=113",
       "Vossingen, May 1950","Vosselag","Vosselag archive","1950-05",
       "PDF image 113, Milwaukee member named Siewert/Sievert in Norwegian and translation; identity corroboration only",B,None),
      ("diskowski","https://www.legacy.com/us/obituaries/ctpost/name/edward-diskowski-obituary?id=17678602",
       "Edward J. Diskowski obituary",None,"Connecticut Post","2013",
       "Career chronology for a younger same-name candidate; not the 1941 Army card individual",C,None),
      ("rex-w","https://history.army.mil/portals/143/Images/Publications/catalog/10-16.pdf#page=251",
       "The Signal Corps: The Emergency",None,"United States Army Center of Military History",None,
       "PDF image 251, source note cites Lt. Col. Rex W. Eastman, separate middle marker",A,None),
      ("eaton-vet","https://www.interment.net/data/us/mn/hennepin/ftsnelling/fort-snelling-eacobacci-eagan.htm",
       "Fort Snelling National Cemetery transcription",None,"Interment.net",None,
       "Eaton, Albert W. entry gives WWII U.S. Army service and agrees with the reserve age code; no school named",C,None),
      ("dyx-report","https://www.planviewer.nl/imro/files/NL.IMRO.0537.BPVLKplvherz-ON01/b_NL.IMRO.0537.BPVLKplvherz-ON01_tb13.pdf#page=160",
       "Historical survey, Valkenburg and Leiden area",None,"Planviewer.nl (municipal planning record)",None,
       "PDF image 160, May 1940 entries, a Dutch Lieutenant Dyxhorn; initials not supplied",B,None),
      ("dyx-chronology","https://www.mei1940.nl/Meidagen/13_mei_1940.htm",
       "Vliegveld Valkenburg: 13 mei 1940",None,"Vliegveld Valkenburg: mei 1940",None,
       "May 13 chronology, lieutenant named by surname only; does not supply OSS assignment or first initials",C,None),
      ("radio-43","https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1943/1943-03-15-BC.pdf#page=33",
       "Broadcasting, March 15, 1943",None,"Broadcasting / World Radio History","1943-03-15",
       "PDF image 33, personnel notice names Robert Eastman leaving Blue sales for John Blair & Co.",C,None),
      ("radio-daily","https://www.worldradiohistory.com/Archive-Radio-Daily/RD-1943/RA-1943-03.pdf#page=42",
       "Radio Daily: Eastman Joins Blair",None,"Radio Daily / World Radio History","1943-03-08",
       "PDF image 42, reports the same civilian move; no file number or later OSS link",C,None),
    )
    for k,url,title,creator,pub,when,locator,grade,ident in records:
        record = source(P+k,url,title,creator,pub,when,locator,grade)
        if ident:
            record["archival_identifier"] = ident
        docs.append(record)
    orgs = [dict(supplied_organization(db,"battalion","a520c0e7-81d8-5aea-90d7-ddb0b2ce5eff",
                                      "United States Army, 99th Infantry Battalion (Separate)"),key=P+"battalion")]
    orgs.extend((
        dict(key=P+"dutch",canonical_name="Royal Netherlands Army",historical_name="Koninklijke Landmacht",
             organization_type="military",sector="military",country="Netherlands",
             normalization_notes="The printed Dutch Ar note is preserved verbatim; the exact officer identity remains open."),
        dict(key=P+"blair",canonical_name="John Blair & Co.",historical_name="John Blair & Co.",
             organization_type="radio station representative",sector="advertising_and_public_relations",country="United States",
             normalization_notes="Name in period trade reports. The case is a research lead, not a verified OSS match."),
    ))
    docs_cases = {
      5: ("Siewert Dymbe",209,"in_progress",1,"confirmed","occupation_only_found",
          ["Sjur Ivarson Dymbe","Sievert Dymbe"],
          "The original, battalion roster, and Army enlistment record agree on the distinctive name and protected field. The 1946 Norwegian-American account agrees on earlier trade, Army unit and birth-year evidence. The separate 1950 issue corroborates the Milwaukee name variants.",
          "Box 209: verify his individual transfer order from the 99th and the exact duties. Seek a named Milwaukee employer and clarify whether the 1940 training reference was separate from formal Army entry.",
          ("army","voss-50","tech"),[
       result("battalion","99th Infantry Battalion (Separate)","Battalion headquarters before selection for OSS training",
              "military_assignment","high",B,"Army enlisted August 1942; later selection for OSS training; exact effective transfer unknown",
              "explicit_immediate",
              "The battalion roster lists Dymbe in headquarters. Bolland describes OSS selection from the 99th and names Dymbe among the men sent for further training.",
              "The cited recruitment sequence establishes the preceding unit but not a signed transfer date or a particular operational role after recruitment.",
              ("dymbe-roster","bolland"),("index","army-history","voss-46"),immediate=True),
       result(None,None,"Gardener and landscape worker","employment","high",B,
              "Described as earlier work in Milwaukee; corresponding civilian category recorded August 28, 1942",
              "documented_prewar",
              "The Vosselag account describes gardening and park work in Milwaukee. The later Army enlistment record gives a nursery and landscaping labor category.",
              "The 1946 account mentions volunteering for training in 1940, separate from the recorded 1942 enlistment. Neither source identifies the employer or proves a licensed architectural title or exact end of the work.",
              ("voss-46","army","codes"),("voss-50","tech","dymbe-roster"),field="unnamed",
              location=("Milwaukee","Wisconsin","United States")),
      ]),
      10: ("A H Dyxhorn",209,"in_progress",1,"probable",I,None,
           "The distinctive surname and printed Dutch-Army note are compatible with the Dutch Lieutenant Dyxhorn in a May 1940 chronology. The two histories supply no first initials or separately linked OSS date. The match is kept for review.",
           "Box 209: obtain full initials, original Dutch unit and a signed Allied liaison record; compare the specific 1940 roster before publishing an assignment.",
           ("dyx-chronology",),[
       result("dutch","Dutch Army","Dutch lieutenant — candidate only","military_assignment","medium",B,
              "Candidate appears in a May 1940 chronology","documented_prewar",
              "A Dutch historical survey names a Lieutenant Dyxhorn in the May 1940 Valkenburg chronology.",
              "The candidate’s surname and branch agree with the index context, but the initials and OSS linkage are not independently confirmed.",
              ("dyx-report",),("dyx-chronology","index"),location=(None,None,"Netherlands")),
      ]),
      41: ("Robert Eastman",211,"candidate_found",1,"unresolved",I,None,
           "Two March 1943 trade notices name a Robert Eastman moving from Blue network sales to John Blair & Co. Neither the notices nor the unnumbered index row supplies a stable, independent link between that candidate and OSS.",
           "Box 211: establish signed full name, branch and first date. Compare New York employment and the other archived candidates before assigning broadcasting work.",
           ("army","radio-daily"),[
       result("blair","John Blair & Co.","Radio sales staff — candidate only","employment","medium",C,
              "Trade press reported the move by March 1943; relation to the indexed person's OSS date unknown",
              "temporal_relation_uncertain",
              "Period radio trade notices place a man named Robert Eastman on the New York sales staff of John Blair & Co. in March 1943.",
              "This is a documented employer for an unresolved namesake, not a settled pre-OSS claim. Neither trade notice corroborates any military appointment.",
              ("radio-43","radio-daily"),("index",),location=("New York","New York","United States")),
      ]),
    }
    doc = assemble(db,started,completed,docs,orgs,docs_cases,prefix=P,reviewer=REVIEWER,page=130)
    for d in doc["sources"]:
        d["access_date"] = DATE
    for item in (*doc["claims"],*doc["affiliations"]):
        if item["key"].startswith((P+"10-",P+"41-")):
            item["publication_status"] = "needs_review"
    dymbe_claim = next(c for c in doc["claims"] if c["affiliation_key"]==P+"5-2")
    for ref in dymbe_claim["sources"]:
        if ref["source_key"]==P+"codes":
            ref["locator_override"] = "PDF image 172, category 3-39; occupational group, not an employer"
    pid_dymbe = rows[5]["person_id"]
    for key in ("person_updates","research_attempts"):
        bundle[key] = [x for x in bundle[key] if x["person_id"]!=pid_dymbe]
    for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
        bundle.setdefault(key,[]).extend(doc[key])
    for row in (*HOLDS,12,40,46):
        item = rows[row]
        pid = item["person_id"]
        target, = db.execute("""SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
            AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=?""",
            (pid,item["source_record_id"],item["matches"][0]["record_ordinal"])).fetchone()
        attempt, = (a for a in bundle["research_attempts"] if a["person_id"]==pid)
        if row in HOLDS:
            reason,follow = HOLDS[row]
            if any(a["person_id"]==pid for a in bundle["affiliations"]):
                raise ValueError("No occupational category from a held case.")
            action = f"Box {CASES[row].box}: {follow}"
            update, = (a for a in bundle["person_updates"] if a["person_id"]==pid)
            update.update(identity_status="ambiguous",identity_evidence=reason,research_status=I,
                          next_action=action,archival_review_priority="high")
            attempt.update(research_notes=reason,rejection_reasons="No work or schooling is transferred from the held comparison.",
                           next_action=action)
            decisions = [(k,"plausible",reason) if k==target else (k,d,n) for k,d,n in decisions]
        else:
            source_key,what = {12:("diskowski","a separately dated Edward J. Diskowski obituary"),
                               40:("rex-w","the Army Signal Corps history’s differently initialized officer"),
                               46:("eaton-vet","the WWII veteran transcription and corroborated age code")}[row]
            attempt["sources_reviewed"] += 1
            attempt["query_text"] += " Compare " + what + "."
            if row==46:
                (claim,) = (c for c in bundle["claims"] if c["person_id"]==pid)
                claim["sources"].append(dict(source_key=P+source_key,support_type="context_only"))
                claim["match_notes"] += " The Fort Snelling transcription corroborates WWII Army service and the Army card’s age code."
    if len(bundle["research_attempts"])!=18 or len(bundle["claims"])!=12 or len(decisions)!=16:
        raise ValueError("Recheck personnel inspection, claim and review decision totals.")
    return bundle,decisions


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions = build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                                 args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",encoding="utf-8",newline="") as stream:
        writer = csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",key,d,n,REVIEWER,bundle["bundle_version"]) for key,d,n in decisions)
