"""Review page 126 exact-field Army candidates and targeted archival evidence."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

P = "b1219-p126-opening-"
DATE = "2026-12-01"
REVIEWER = "Before OSS: page 126 originals, Army candidates, and American and French archival sources"
OUT = ROOT / "research/evidence-page126-opening_batch-1219_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1219_page126_opening.csv"
ACCEPTED = "accepted"
I, R = "needs_identity_review", "requires_archival_review"

CASES = {
    4: Case("Maynard J Ducharme", 202, "030742", "727",
            occupation="Painters in construction and maintenance", image=174, prior_candidate_assessment=ACCEPTED),
    5: Case("Howard C Ducker", 202, "240940", "316",
            occupation="Farm hands on general farms", image=172, prior_candidate_assessment=ACCEPTED),
    11: Case("William H Dudley", 202, "130542", "819", prior_candidate_assessment=ACCEPTED),
    17: Case("Duane M Duff", 202, "121242", "017", layout="enlisted_reserve_corps",
             occupation="Electrical engineers", image=170, prior_candidate_assessment=ACCEPTED,
             extra="Keep this exact match distinct from the separately printed Duane M. Duffy. A similar name does not establish a spelling variant."),
    19: Case("William Duff", 202, "051143", "992", prior_candidate_assessment=ACCEPTED),
    22: Case("Harold J Duffney", 202, "130543", "999", prior_candidate_assessment=ACCEPTED,
             extra="The literal name and J. occur once. The card does not establish a workplace, school, or an absence of employment."),
    24: Case("Duane M Duffy", 202, "130442", "229",
             occupation="Kitchen workers in hotels, restaurants, railroads, steamships and related establishments, not elsewhere classified",
             image=172, prior_candidate_assessment=ACCEPTED,
             extra="Two Army names agree on M. The nonshared field selects one. Do not conflate with Duane M. Duff or assign one of the listed workplace types."),
    31: Case("Walter N Dugan", 202, "290444", "517", prior_candidate_assessment=ACCEPTED),
    32: Case("Vincent J Dugas", 202, "241142", "992", occupation="Students", image=304,
             prior_candidate_assessment=ACCEPTED, extra="The amended code list establishes the category, not a school or verified term of study."),
    34: Case("George S Duggar", 202, "130445", "039", prior_candidate_assessment=ACCEPTED,
             extra="The one literal Army name agrees on S. and the nonshared field. The broadly coded professional group is not a specific occupation or employer."),
    39: Case("Charles N Duke", 203, "211042", "071", prior_candidate_assessment=ACCEPTED),
    43: Case("Abraham G Duker", 203, "081043", "006", occupation="Authors, editors, and reporters",
             image=170, prior_candidate_assessment=ACCEPTED,
             extra="The exact field and sole initialized name agree. The group does not distinguish the three occupations or identify a publisher."),
    46: Case("Stevens Dukson", 203, "150543", "993", shared_field=True,
             preserve_status="conflicting_sources", prior_attempts=2, prior_candidate_assessment="conflicting"),
}

# Literal Army counts: total / middle agrees / middle omitted.
CENSUS = {3:(0,0,0),4:(1,1,0),5:(1,1,0),11:(72,10,4),17:(2,1,0),19:(39,0,0),
          22:(1,1,0),23:(0,0,0),24:(2,2,0),31:(12,1,1),32:(1,1,0),34:(1,1,0),
          39:(54,1,1),43:(1,1,0),46:(1,0,0)}

HOLDS = {
    11: ("Ten of 72 literal Army names give H. and four have no middle token. The exact nonshared field is useful but the earlier newspaper discovery does not corroborate separate locality and service details for this candidate.",
         "Find the signed H., dated unit and independent locality before transferring any occupational category."),
    19: ("Thirty-nine Army records give William Duff; the printed row has no middle marker. The exact comparison applies only to this filing. The other William Duff prints a second-lieutenant grade and another, shorter field.",
         "Keep both filings separate pending the signed full name, locality, and first duty. Do not assign a student category or commission from either filing to the other."),
    31: ("Of 12 literal Army names, one gives N. and one has no middle token. The field and N. identify a strong candidate but independently matched locality and earlier work are still missing.",
         "Check the signed full N., locality, and first duty; verify the actual prior trade and workplace against a separate record."),
    39: ("Of 54 literal Army names, one gives N. and one has no middle token. The exact field is not a second corroborating identifier beyond the name; the newspaper lead lacks a securely matched locality and unit.",
         "Confirm the signed N., locality and dated posting. Do not assign the hotel or restaurant category or connect the other Duke filings based on surname."),
}


def build(db, comparison, census, started, completed):
    pending = select_gaps(db, page=126, limit=50)
    reviewed = set(CENSUS) - {46}
    if pending["people_matching"] != 43 or not reviewed <= {p["row_in_page"] for p in pending["people"]}:
        raise ValueError("Recheck the page 126 opening population.")
    for row, count in CENSUS.items():
        d = census["counts_by_printed_row"][str(row)]
        if (sum(d.values()), d.get("middle_agrees", 0), d.get("middle_absent", 0)) != count:
            raise ValueError(f"Recheck the literal Army count at 126/{row}.")
    if any(d["page"] == 126 and d["row"] in {3,23} for d in comparison["rows"]):
        raise ValueError("Recheck the documentary-only originals.")
    bundle, decisions = build_exact_page(db, comparison=comparison, census=census, page=126, prefix=P,
        cases=CASES, reviewer=REVIEWER, access_date=DATE, started=started, completed=completed,
        review_after_loc_discovery=True)
    rows = {r["row"]:r for r in comparison["rows"] if r["page"]==126}
    collision = rows[46]
    if not db.execute("SELECT 1 FROM research_attempts WHERE person_id=? AND sources_reviewed>0", (collision["person_id"],)).fetchone():
        raise ValueError("Do not discard the earlier protected-field collision review.")
    bundle["research_attempts"] = [a for a in bundle["research_attempts"] if a["person_id"]!=collision["person_id"]]
    decisions = [(k,d,n) for k,d,n in decisions if d!="plausible"]
    docs = [
        source(P+"thesis", "https://www.terrastories.com/holyoke/french-canadians.html",
               "From Main to High: Consumers, Class, and the Spatial Reorientation of an Industrial City",
               "Jonathan Haeber", "University of Massachusetts Amherst M.A. thesis / author's edition", "2013-05",
               "Chapter 4, notes 106–107 in printed text: 1940 La Justice editorial and Ducharme’s first-person account of selling the paper", C),
        source(P+"eric", "https://files.eric.ed.gov/fulltext/ED192567.pdf#page=90",
               "Les Franco-Américains de la Nouvelle-Angleterre: Compte-rendu de livres et monographies actuellement disponibles",
               "Madeleine Giguère", "Université Laval, Identité culturelle et francophonie dans les Amériques III / ERIC", "1980",
               "Printed p. 75, identifies the novelist of The Delusson Family as former editor of La Justice in Holyoke", C),
        source(P+"shd", "https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_D.pdf#page=678",
               "Dossiers individuels de Résistants, GR 16 P: noms commençant par D",
               "Service historique de la Défense", "Service historique de la Défense / Musée de la Résistance en ligne", None,
               "PDF image 678: GR 16 P 197629, Duffourc, Pierre of Bayonne, recognized resistance service; no prior occupation", B),
        source(P+"bancroft", "https://cdn.calisphere.org/data/13030/tj/tf487003tj/files/tf487003tj.pdf#page=53",
               "Catherine Bauer Wurster papers, 1931–1964", "The Bancroft Library",
               "University of California, Berkeley / Calisphere", None,
               "PDF image 53: George S. Duggar correspondence spans 1944–1961; later affiliation described without a start date", B),
        source(P+"duggar1949", "https://www.usmodernist.org/AECA/AECA-1949-01-12.pdf#page=92",
               "Architect and Engineer: A.I.A. Activities", None, "Architect and Engineer / USModernist", "1949",
               "Printed p. 33: names George S. Duggar, Chief of Planning and Research, in San Francisco; postwar context only", C),
    ]
    org = dict(key=P+"justice", canonical_name="La Justice (Holyoke)", historical_name="La Justice",
               organization_type="French-language weekly newspaper", sector="journalism_and_media",
               city="Holyoke", state_or_region="Massachusetts", country="United States",
               normalization_notes="The newspaper, not a modern printing-business successor; no separate legal employer is inferred.")
    documentary = assemble(db, started, completed, docs, [org], {
        3: ("Jacques Ducharme",201,"candidate_found",1,"probable",I,None,
            "Two studies match the writer Jacques Ducharme and his Holyoke editorial work. The OSS index agrees on the distinctive name but gives no middle marker, grade or independent locality. No signed wartime record yet ties this career to the filing.",
            "Box 201: verify signed full name, wartime affiliation and appointment date. Check Holyoke newspaper mastheads and the original Springfield Republican bylines and contract or payroll before naming another job.",
            (),[
              result("justice","La Justice","Editor and newspaper proprietor (probable identity match)","self_employment","medium",C,
                     "Editorial activity documented in 1940; acquisition and sale dates not independently established",
                     "documented_prewar",
                     "The Holyoke study dates an editorial by Jacques Ducharme to 1940 and reports his ownership of La Justice; the Université Laval proceedings identify the writer as the paper’s former editor.",
                     "The article dates earlier work before OSS existed, not the end of employment. The source index match remains probable. Neither the last civilian job nor the immediate affiliation is established.",
                     ("thesis","eric"),("index",), location=("Holyoke","Massachusetts","United States")),
            ]),
        23: ("Pierre Duffourc",202,"in_progress",15,"probable",R,None,
             "The French defense archive reference gives the same full name and records recognized resistance service. The OSS index records a lieutenant and the note French, but neither source supplies an initial appointment order or earlier employer.",
             "Box 202 and French Service historique de la Défense GR 16 P 197629: verify the original commission, first OSS linkage and earlier occupation. Do not treat a wartime resistance listing as a prior employer.",
             ("shd",),[]),
    }, prefix=P, reviewer=REVIEWER, page=126)
    for d in documentary["sources"]:
        d["access_date"] = DATE
    for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
        bundle.setdefault(key, []).extend(documentary[key])
    for row,(reason, follow) in HOLDS.items():
        item = rows[row]
        pid = item["person_id"]
        change, = (u for u in bundle["person_updates"] if u["person_id"]==pid)
        attempt, = (u for u in bundle["research_attempts"] if u["person_id"]==pid)
        key, = db.execute("""SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
          AND json_extract(evidence_json,'$.source_record_id')=?
          AND json_extract(evidence_json,'$.bulk_record_ordinal')=?""",
          (pid,item["source_record_id"],item["matches"][0]["record_ordinal"])).fetchone()
        if any(a["person_id"]==pid for a in bundle["affiliations"]):
            raise ValueError("A held candidate cannot transfer an occupation.")
        action = f"Box {CASES[row].box}: {follow}"
        change.update(identity_status="ambiguous", research_status=I, identity_evidence=reason,
                      archival_review_priority="high", next_action=action)
        attempt.update(research_notes=reason, rejection_reasons="No earlier role transferred from this held candidate.", next_action=action)
        decisions = [(k,"plausible",reason) if k==key else (k,d,n) for k,d,n in decisions]
    duggar = rows[34]["person_id"]
    attempt, = (a for a in bundle["research_attempts"] if a["person_id"]==duggar)
    action = "Box 202: obtain the signed work history. Date the early letters and first city-planning appointment independently; do not backdate the 1949 San Francisco role."
    attempt.update(sources_reviewed=attempt["sources_reviewed"]+2, next_action=action,
        research_notes=attempt["research_notes"]+" The Bancroft finding aid mixes wartime and postwar letters. A 1949 trade journal independently documents the later San Francisco role only.")
    update, = (a for a in bundle["person_updates"] if a["person_id"]==duggar)
    update["next_action"] = action
    if len(bundle["research_attempts"]) != len(reviewed) or len(decisions)!=12:
        raise ValueError("Recheck the number of reviews written.")
    return bundle, decisions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle, decisions = build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",encoding="utf-8",newline="") as stream:
        writer = csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",key,d,n,REVIEWER,bundle["bundle_version"]) for key,d,n in decisions)
