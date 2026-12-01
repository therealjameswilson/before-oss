"""Review 14 pinned Army hits and two independent career dossiers on page 128."""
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

P = "b1225-p128-open-"
DATE = "2026-12-01"
REVIEWER = "Before OSS: page 128 Army comparisons, wartime interview, and institutional career records"
OUT = ROOT / "research/evidence-page128-opening_batch-1225_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1225_page128_opening.csv"
ACCEPTED, PROBABLE, I = "accepted", "probable", "needs_identity_review"
CASES = {
    2: Case("Kenneth V Dunlevy",205,"171142","678",layout="enlisted_reserve_corps",prior_candidate_assessment=ACCEPTED),
    3: Case("Richard B Dunlop",205,"160243","992",prior_candidate_assessment=ACCEPTED),
    5: Case("Harold V Dunn",205,"020343","583",prior_candidate_assessment=ACCEPTED),
    8: Case("Leonard A Dunn",205,"220141","137",prior_candidate_assessment=ACCEPTED),
    14: Case("Vernon G Dunn",205,"081042","137",alignment="name_conflict",preserve_status=I,prior_attempts=1,
             prior_candidate_assessment=PROBABLE),
    18: Case("Herman E Dunning",206,"010545","170",prior_candidate_assessment=ACCEPTED,
             extra="This is a May 1945 Army entry, with no separate first OSS date. Do not backdate the civilian category."),
    23: Case("Wilbert C Duplantis",206,"070742","525",occupation="Carpenter",image=174,prior_candidate_assessment=ACCEPTED),
    27: Case("Thomas F Dupont",206,"110542","330",occupation="Fruit and vegetable grader or packer",image=172,
             prior_candidate_assessment=ACCEPTED),
    29: Case("Ernest L Dupree Jr.",206,"280244","044",occupation="Commercial artist",image=171,prior_candidate_assessment=ACCEPTED),
    32: Case("Paul A Dupuis",206,"231041","580",occupation="Airplane mechanic or repairman",image=175,
             prior_candidate_assessment=ACCEPTED),
    33: Case("Roland L Dupuis",206,"250343","678",occupation="Machine-shop and related occupation, not elsewhere classified",
             image=174,prior_candidate_assessment=ACCEPTED),
    36: Case("Maurice Durand",206,"210241","999",preserve_status=I,prior_attempts=1,
             prior_candidate_assessment=PROBABLE,
             extra="The indexed name has no middle token, and there are three literal Army name candidates. Preserve the unresolved review; the card does not warrant inferring employment status."),
    37: Case("Victor A Durand",206,"030843","627",prior_candidate_assessment=ACCEPTED,
             extra="No verified reading of this occupational code or independently dated first OSS assignment was located."),
    44: Case("John M Durbin",207,"100146","499",prior_candidate_assessment=ACCEPTED,
             extra="The January 1946 card postdates OSS; it does not support a pre-OSS claim."),
}
CENSUS = {2:(2,1,0),3:(2,1,0),5:(65,5,3),8:(16,3,4),14:(12,0,1),18:(3,1,0),23:(1,1,0),
          27:(3,1,0),29:(3,1,0),32:(6,1,0),33:(7,1,1),37:(1,1,0),44:(20,1,1)}
HOLDS = {
    3: ("The exact name and unshared protected field support the Army comparison. The memoirist's published chronology is incompatible with the matched card's birth-year code; his biography cannot be assigned to the filing.",
        "Compare the signed personnel file with the Army card and seek dated corroboration for the memoirist and his first OSS role."),
    5: ("Five of 65 literal Army names agree on V. The protected field selects a candidate but independent locality and dated first duty are unverified.",
        "Verify the signed full name, a corroborated wartime locality, first assignment and employer before publishing an occupation."),
    8: ("Three of 16 literal Army names agree on A. The protected field selects a candidate but no independent locality and job or unit establish the occupation.",
        "Compare a signed full name and contemporary local record with the Army entry, the OSS appointment and any earlier employer."),
}


def build(db, comparison, census, started, completed):
    pending = select_gaps(db,page=128,limit=46)
    expected = CASES.keys() | {24,35}
    if pending["people_matching"] != 42 or not expected <= {p["row_in_page"] for p in pending["people"]}:
        raise ValueError("Recheck the page 128 opening gap population.")
    for row,count in CENSUS.items():
        d = census["counts_by_printed_row"][str(row)]
        if (sum(d.values()),d.get("middle_agrees",0),d.get("middle_absent",0)) != count:
            raise ValueError(f"Recheck the literal Army census at 128/{row}.")
    if sum(census["counts_by_printed_row"]["36"].values()) != 3:
        raise ValueError("Recheck Maurice Durand's literal Army name count.")
    bundle,decisions = build_exact_page(db,comparison=comparison,census=census,page=128,prefix=P,cases=CASES,
        reviewer=REVIEWER,access_date=DATE,started=started,completed=completed,review_after_loc_discovery=True)
    rows = {r["row"]:r for r in comparison["rows"] if r["page"]==128 and r["comparison_basis"]=="exact_eight_digit"}
    if rows[3]["matches"][0]["private_card_context"]["birth_year_code"] != "08":
        raise ValueError("Recheck the comparator's private birth-year code.")
    docs = [
        dict(source(P+"hoover","https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=66",
                    "Office of Strategic Services board proceedings","Office of Strategic Services","Hoover Institution Library & Archives",
                    "1944-05-17","Printed p. 67, entry CXI, Kenneth Dunlevy; sequence of reserve and active OSS duty",A),
             archival_identifier="HIA-GOODFELLOW-4-A-9-9-9"),
        source(P+"nps","https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm",
               "OSS in Action: The Mediterranean and European Theaters","John Whiteclay Chambers II","National Park Service",None,
               "Dawes Mission section and notes 277 and 282; named OSS radio service, not reserve history",B),
        source(P+"dunlop-memoirist","https://midlandauthors.org/wp-content/uploads/2020/03/Literary-License-8-19-FINAL.pdf#page=9",
               "Literary License, August 2019",None,"Society of Midland Authors","2019-08",
               "PDF image 9, former Society president Richard Dunlop and his age during wartime",C),
        dict(source(P+"habs","https://tile.loc.gov/storage-services/master/pnp/habshaer/de/de0300/de0387/data/de0387data.pdf#page=11",
                    "A. I. du Pont Estate (Nemours), Historic American Buildings Survey","Historic American Buildings Survey",
                    "National Park Service / Library of Congress",None,
                    "Printed pp. 10–11, architectural training, partnership and Delaware commissions; see note 14",A),
             archival_identifier="HABS DE-283"),
        source(P+"call","https://archivesautonomies.org/IMG/pdf/nonfrenchpublications/english/warcommentary/war-commentary-volume6-cira-n25.pdf#page=4",
               "War Commentary: reprint from The Call on OSS personnel",None,"War Commentary / Archives Autonomies","1945",
               "PDF image 4, contemporary report names Alfred du Pont of Wilmington in OSS",C),
        source(P+"persico","https://www.philanthropyroundtable.org/magazine/intelligence-assets/",
               "Intelligence Assets",None,"Philanthropy Roundtable",None,
               "Discussion of recruiting Alfred du Pont, drawing on Joseph E. Persico’s research",C),
        source(P+"houghton","https://api.pageplace.de/preview/DT0400.9780300194289_A23633844/preview-9780300194289_A23633844.pdf#page=11",
               "The Victorian Frame of Mind, 1830–1870","Walter E. Houghton","Yale University Press","1957",
               "Acknowledgments, PDF image 11; Dana Durand among his Harvard College Board of Tutors colleagues",B),
        source(P+"shryock","https://www.img.unibe.ch/e40437/e40444/e153944/section154575/files154581/CorrespondenceHenryE.Sigerist-RichardH.Shryock_ger.pdf#page=31",
               "Richard H. Shryock to Henry E. Sigerist","Richard H. Shryock","University of Bern, Sigerist correspondence edition","1940-01-11",
               "PDF image 31, contemporary letter refers to Dr. Dana Durand of Harvard",B),
        source(P+"crimson","https://www.thecrimson.com/article/1925/4/28/durands-essay-wins-him-prize-of/",
               "Durand’s Essay Wins Him Prize",None,"The Harvard Crimson","1925-04-28",
               "Opening paragraph, Dana Bennett Durand identified as a 1925 student",C),
        source(P+"dissertation","https://natlib.govt.nz/records/21532171",
               "The Vienna-Klosterneuburg Map Corpus of the Fifteenth Century","Dana Bennett Durand","National Library of New Zealand",None,
               "Catalog note quoting Durand’s preface on submission of his Harvard dissertation in 1934",B),
        source(P+"ellison","https://eucmh.com/2022/06/17/frontline-intelligence-in-ww2-3-allied-t-forces-keith-ellison/2/",
               "Frontline Intelligence in World War II: Allied T-Forces","Keith Ellison","European Center of Military History","2022-06-17",
               "Section 10, identified Dana B. Durand and signed wartime counterintelligence correspondence",C),
    ]
    orgs = [dict(supplied_organization(db,"harvard","45ddf347-21c6-59f5-a8ae-517418adf941","Harvard University"),
                 key=P+"harvard")]
    for k,n,kind,sector,city,state,country,note in (
        ("signal","Signal Corps Enlisted Reserve Corps","Army reserve component","military",None,None,"United States",
         "Use the unit named in the proceedings, not an assumed local reserve station."),
        ("massena","Massena and du Pont","architectural partnership","engineering_science_and_technology",
         None,"Delaware","United States","Historical partnership of Gabriel Massena and Alfred Victor du Pont; not E. I. du Pont de Nemours, Nemours or the foundation."),
        ("beaux","École des Beaux-Arts","art and architecture school","academia_and_research","Paris",None,"France",
         "The HABS report names this school; attendance records and exact dates are not verified."),
    ):
        orgs.append(dict(key=P+k,canonical_name=n,historical_name=n,organization_type=kind,sector=sector,city=city,
                         state_or_region=state,country=country,normalization_notes=note))
    cases = {
        2: ("Kenneth V Dunlevy",205,"in_progress",1,"high_confidence","occupation_only_found",None,
            "The Army reserve entry matches the literal initialized name and exact protected field. The board OCR gives a one-digit difference in the protected field, so it is not an exact match. The uncommon name, private rank at interview, 1942 reserve history, and the NPS identification of Kenneth V. Dunlevy in OSS radio service together support a high-confidence link.",
            "Box 205: compare the signed reserve form and assignment order with the original board image to resolve the discrepancy. Seek the actual machine-shop employer and working dates.",
            ("tech",),[
            result("signal","Signal Corps Enlisted Reserve Corps","Army reservist before active duty and OSS detail",
                   "military_assignment","high",A,"Active duty and OSS assignment reported on July 28, 1943",
                   "explicit_immediate",
                   "The OSS board recorded that Dunlevy went from the Signal Corps Enlisted Reserve Corps into active Army service and was assigned to OSS the same day, July 28, 1943.",
                   "The November 1942 card records reserve entry; the July 1943 report identifies the immediately preceding component. The exact date he entered that component is not established.",
                   ("hoover",),("index","army","nps"),end="1943-07-28",immediate=True),
            result(None,None,"Machine-shop and related occupation, not elsewhere classified","unknown","high",A,
                   "Recorded November 17, 1942; actual work dates unknown","documented_prewar",
                   "Dunlevy’s November 1942 Army reserve record gives a machine-shop and related civilian occupation not elsewhere classified.",
                   "The reserve record predates the July 1943 OSS assignment identified in the board report. It does not identify an employer, specific duties, or his last civilian position.",
                   ("army","codes"),("tech","hoover","nps")),
        ]),
        24: ("Alfred V Dupont",206,"candidate_found",1,"high_confidence","documented_prewar_employer_found",
             ["Alfred Victor du Pont","Alfred V. du Pont"],
             "The official architectural survey identifies the uncommon full name Alfred Victor du Pont and the Delaware partner. Contemporary reporting identifies Alfred du Pont of Wilmington with OSS; independent historical reporting also names him in OSS recruiting. This is not the estate's founder or the chemical company's founder.",
             "Box 206: seek the first OSS appointment and signed work history. Identify the earlier company from personnel records rather than the survey’s shorthand; the last pre-OSS position remains open.",
             (),[
             result("massena","Massena and du Pont","Architectural partner","self_employment","high",A,
                    "Partnership founded in 1929; commissions documented through 1939–40",
                    "documented_prewar",
                    "The federal architectural survey identifies Alfred Victor du Pont and Gabriel Massena as the partners, dates their founding to 1929, and describes a separate hospital commission that opened in 1940.",
                    "The survey identifies the employer-equivalent partnership and not a payroll post with one of its clients. It does not establish the final work before OSS.",
                    ("habs",),("call","persico"),start="1929",location=(None,"Delaware","United States")),
             result("beaux","Ecole des Beaux Arts","Architecture student","student","high",A,
                    "Earlier than the documented partnership work; exact enrollment dates unverified","documented_prewar",
                    "The survey records that du Pont entered the École des Beaux-Arts to study architecture, where he met his future partner Gabriel Massena.",
                    "This is study, not employment. The survey does not establish a precise enrollment period.",
                    ("habs",),("call",),location=("Paris",None,"France")),
        ]),
        35: ("Dana B Durand",206,"in_progress",1,"high_confidence","documented_prewar_employer_found",
             ["Dana Bennett Durand"],
             "The indexed initial matches the distinctive full name in the Harvard record. Ellison identifies Major Dana B. Durand in wartime counterintelligence records; Harvard’s contemporary student coverage, Houghton, and a 1940 letter connect the scholar with the tutor. Keep the father’s academic and government work separate.",
             "Box 206: check the earliest OSS orders and Harvard’s dated appointment and payroll series. Investigate any intervening employment or federal assignment rather than treating a tutor role as immediate.",
             (),[
             result("harvard","Harvard College","Tutor in History and Literature","employment","high",B,
                    "Within Houghton’s 1931–40 account; documented at Harvard in January 1940","documented_prewar",
                    "Walter E. Houghton remembered Dana Durand as a colleague on Harvard College’s Board of Tutors in History and Literature. Shryock independently identified him with Harvard in January 1940.",
                    "Houghton gives the window for his own tenure, not Durand’s exact dates. The letter supports affiliation but does not independently confirm the title or the last pre-OSS employer.",
                    ("houghton",),("shryock","crimson","ellison"),location=("Cambridge","Massachusetts","United States")),
             result("harvard","Harvard","Undergraduate student","student","high",C,
                    "Documented as a member of the Class of 1925; attendance period not established","documented_prewar",
                    "The Harvard Crimson identified Dana Bennett Durand as a member of the Class of 1925 in reporting his essay prize.",
                    "The class year does not prove the graduation date or provide employment evidence.",
                    ("crimson",),("ellison",),location=("Cambridge","Massachusetts","United States")),
             result("harvard","Harvard","Doctoral researcher in history","student","high",B,
                    "Dissertation submitted in 1934; exact degree and appointment dates not established","documented_prewar",
                    "Durand’s preface, quoted in the library record, states that he submitted the dissertation to Harvard’s history department in 1934.",
                    "This documents doctoral work, not an exact degree date or paid employment during enrollment.",
                    ("dissertation",),("crimson","ellison"),end="1934",location=("Cambridge","Massachusetts","United States")),
        ]),
    }
    document = assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=128)
    for d in document["sources"]:
        d["access_date"] = DATE
    occ = next(a for a in document["affiliations"] if a["key"]==P+"2-2")
    occ["occupation"] = occ["role_title"]
    claim = next(c for c in document["claims"] if c["affiliation_key"]==P+"2-2")
    claim["claim_type"] = "occupation"
    for item in claim["sources"]:
        if item["source_key"]==P+"codes":
            item["locator_override"] = "PDF images 174 and 177, category 6-78"
    dunlevy = rows[2]["person_id"]
    bundle["person_updates"] = [u for u in bundle["person_updates"] if u["person_id"] != dunlevy]
    bundle["research_attempts"] = [a for a in bundle["research_attempts"] if a["person_id"] != dunlevy]
    for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
        bundle.setdefault(key,[]).extend(document[key])
    for row in (*HOLDS,14,36):
        item = rows[row]
        pid = item["person_id"]
        target,prior = db.execute("""SELECT candidate_match_id,match_assessment FROM candidate_matches WHERE person_id=?
            AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=?""",
            (pid,item["source_record_id"],item["matches"][0]["record_ordinal"])).fetchone()
        attempt, = (a for a in bundle["research_attempts"] if a["person_id"]==pid)
        if any(a["person_id"]==pid for a in bundle["affiliations"]):
            raise ValueError("No claim from a held case.")
        if row==36:
            if prior != PROBABLE:
                raise ValueError("Preserve the prior incomplete-name assessment.")
            decisions = [(k,d,n) for k,d,n in decisions if k != target]
        elif row==14:
            rationale, = (n for k,d,n in decisions if k==target and d=="rejected")
            bundle["person_updates"].append(dict(person_id=pid,identity_status="conflicting",identity_evidence=rationale,
                research_status="conflicting_sources",manual_review_required=True,archival_review_priority="high",
                next_action=attempt["next_action"]))
        else:
            reason,follow = HOLDS[row]
            action = f"Box {CASES[row].box}: {follow}"
            update, = (u for u in bundle["person_updates"] if u["person_id"]==pid)
            update.update(identity_status="high_confidence" if row==3 else "ambiguous",identity_evidence=reason,
                          research_status=I,next_action=action,archival_review_priority="high")
            attempt.update(research_notes=reason,rejection_reasons="No occupational category or outside biography is transferred.",
                           next_action=action)
            if row==3:
                attempt["sources_reviewed"] += 1
                attempt["query_text"] += " Compare the Society of Midland Authors memoirist chronology."
            decisions = [(k,("accepted" if row==3 else "plausible"),reason) if k==target else (k,d,n) for k,d,n in decisions]
    if len(bundle["research_attempts"])!=16 or len(bundle["claims"])!=12 or len(decisions)!=13:
        raise ValueError("Recheck the prepared inspection, claim and candidate totals.")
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
