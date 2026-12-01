"""Review page 135's Army candidates and independently documented career transitions."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import ARMY, RESERVE, Case, MultipleConflict, build_exact_page
from scripts.count_army_name_candidates import literal_name_prefix
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

P = "b1239-p135-open-"
PAGE = 135
DATE = "2026-12-01"
OUT = ROOT / "research/evidence-page135-opening_batch-1239_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1239_page135_opening.csv"
REVIEWER = "Before OSS: page 135 Army comparisons and documented civilian and military pathways"
F, I, W = "candidate_found", "needs_identity_review", "in_progress"
CASES = {
    3: Case("Jerry G Ellis",217,"080441","736"),
    4: Case("John B Ellis",217,"091045","129"),
    8: Case("Otis Homer Ellis",217,"030343","022",occupation="Lawyer or judge",image=171,
            extra="A 1948 Supreme Court admission entry names Otis Homer Ellis, corroborating name and profession but not the 1943 practice or employer."),
    16: Case("Donald H Ellison",218,"290343","992"),
    20: Case("Ray E Ellison Jr.",218,"311045","499",alignment="middle_disagreement",
             extra="The late date does not explain the different middle marker; no date or occupation transfers."),
    23: Case("Elvre F Ellsworth",218,"030646","480",alignment="name_conflict",
             extra="Do not attribute the postwar record or work category to this filing."),
    25: Case("Jacques Elmaleh",218,"110243","992",occupation="Student",image=304,
             extra="The Army category does not name a school or show that he remained enrolled when he joined OSS."),
    26: Case("Kamber Elmas",218,"230743","072",occupation="Retail manager",image=171,
             extra="The category does not name a store or establish ownership, nationality or self-employment."),
    37: Case("Robert N Elwell",218,"040843","050"),
    40: Case("Albert P Emanuel",219,"160743","226",occupation="Cook, except private-family households",image=172,
             extra="No employer, kitchen, private arrangement or defined period of civilian employment appears."),
    45: Case("Harold E Emch",219,"090642","266",alignment="name_conflict",
             extra="A substantively different recorded name with the same field does not prove a prior police or military job."),
}
CONFLICTS = {
    9: MultipleConflict("Pearce S Ellis Jr.",217,
        (("973142","699",ARMY),("061142","992",RESERVE)),
        "Compare the suffixed signed original and both Army records. One Army date is malformed; neither establishes this person's career."),
}
CENSUS = {
    3:(8,1,1),4:(315,14,34),8:(0,0,0),9:(0,0,0),16:(13,1,0),18:(12,3,1),
    20:(8,0,2),21:(0,0,0),23:(0,0,0),25:(1,0,0),26:(1,0,0),29:(1,0,0),
    33:(0,0,0),34:(1,1,0),37:(10,1,0),39:(5,0,0),40:(4,1,1),45:(3,1,0),
}
HOLDS = {
    3: ("One of eight literal Army names gives G. and one omits the middle. The exact protected field and name alone do not independently connect this PFC to a dated Army posting or civilian driving role.",
        "Find the full signed G., first unit and a dated locality or workplace before assigning the category."),
    4: ("Fourteen of 315 literal Army names give B. and thirty-four omit the middle. The exact-field candidate is dated after OSS was dissolved. That record does not establish a pre-OSS role.",
        "Compare signed full B., dated locality and first posting to clarify whether the late Army record is this person's; obtain an independent dated civilian role."),
    16: ("One of thirteen literal Army names gives H. The protected field and initial alone do not independently establish a first posting or named school.",
         "Request the signed full H., dated unit and place, and establish the separate school history before accepting the student category."),
    37: ("One of ten literal Army names gives N. The nonshared field agrees, but no additional independent marker fixes the first assignment or corroborates the laboratory category. The printed abbreviation is not an independently decoded employer.",
         "Check the note and signed full N., dated unit and locality before using the civilian category."),
}
DISCOVERY = {r:("no_result","no_result") for r in (3,8,9,16,20,23,25,26,40,45)}
DISCOVERY.update({4:("candidate_found","candidate_found"),37:("candidate_found","planned")})


def build(db,comparison,census,started,completed):
    pending=select_gaps(db,page=PAGE,limit=46)
    wanted=CASES.keys()|CONFLICTS.keys()|{18,21,29,33,34,39}
    if pending["people_matching"]!=44 or not wanted <= {x["row_in_page"] for x in pending["people"]}:
        raise ValueError("Recheck page 135's first-inspection population.")
    counts=census["counts_by_printed_row"]
    for row,want in CENSUS.items():
        d=counts[str(row)]
        if (sum(d.values()),d.get("middle_agrees",0),d.get("middle_absent",0))!=want:
            raise ValueError(f"Recheck suffix-aware literal name census at {PAGE}/{row}.")
    names=db.execute("SELECT source_row_number,last_name,first_name FROM source_records WHERE source_page=?",(PAGE,)).fetchall()
    eligible={str(r) for r,s,g in names if literal_name_prefix(s,g) is not None}
    if set(counts)!={str(r) for r,_,_ in names} or set(counts)-eligible!={"5","8","46"}:
        raise ValueError("Review which multi-token names are outside the exact-field helper census.")
    projected=dict(census,counts_by_printed_row={r:counts[r] for r in sorted(eligible)})
    rows={v["row"]:v for v in comparison["rows"] if v["page"]==PAGE}
    for r, date, code in ((18,"161145","324"),(29,"171045","114")):
        entry=rows[r]
        hit,=entry["matches"]
        if (entry["comparison_basis"],entry["shared_identifier"],hit["name_alignment"],
            hit["army_entry_date_code"],hit["civilian_occupation_code"])!=(
            "seven_digit_zero_padded_lead",False,"name_agrees",date,code):
            raise ValueError("Recheck both comparison-only padded field results.")
    bundle,decisions=build_exact_page(db,comparison=comparison,census=projected,page=PAGE,prefix=P,cases=CASES,
        reviewer=REVIEWER,access_date=DATE,started=started,completed=completed,review_after_loc_discovery=True,
        multiple_conflicts=CONFLICTS,prior_loc_discovery=DISCOVERY)
    for r,(reason,action) in HOLDS.items():
        item=rows[r]
        k,=db.execute("""SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
            AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=?
            AND match_assessment='unreviewed'""",
            (item["person_id"],item["source_record_id"],item["matches"][0]["record_ordinal"])).fetchone()
        pid=item["person_id"]
        (u,)=[v for v in bundle["person_updates"] if v["person_id"]==pid]
        (a,)=[v for v in bundle["research_attempts"] if v["person_id"]==pid]
        follow=f"Box {CASES[r].box}: {action}"
        u.update(identity_status="ambiguous",identity_evidence=reason,research_status=I,manual_review_required=True,
                 archival_review_priority="high",next_action=follow)
        a.update(research_notes=reason,rejection_reasons="No employment category is transferred from this held candidate.",
                 next_action=follow)
        decisions=[(key,"plausible",reason) if key==k else (key,state,message) for key,state,message in decisions]
    return documentary(db,bundle,decisions,rows,started,completed)


def documentary(db,bundle,decisions,rows,started,completed):
    pair=db.execute("""SELECT source_row_number,person_id,COALESCE(rank_raw,''),COALESCE(notes_raw,''),possible_duplicate_group
      FROM source_records JOIN person_source_links USING(source_record_id)
      JOIN person_entities USING(person_id) WHERE source_page=? AND source_row_number IN (21,22) ORDER BY 1""",(PAGE,)).fetchall()
    if len(pair)!=2 or pair[0][1]==pair[1][1] or pair[0][4]!=pair[1][4] or not pair[0][4] or (
        tuple(p[2:4] for p in pair)!=(("",""),("Yeoman","USNR"))
    ):
        raise ValueError("Recheck the separate Ellmann originals and their identifying index clues.")
    if rows[26]["matches"][0]["private_card_context"]["birth_year_code"]!="01":
        raise ValueError("Recheck the Elmas age marker against the 1944 interview.")
    length,=db.execute("SELECT length(serial_number_normalized) FROM source_records WHERE source_page=? AND source_row_number=34",
                       (PAGE,)).fetchone()
    if length!=7 or (rows[34]["comparison_basis"],rows[34]["shared_identifier"],rows[34]["matches"])!=(
        "seven_digit_zero_padded_lead",False,[]
    ):
        raise ValueError("Recheck the officer-prefix comparison without treating it as an exact Army enlistment hit.")
    docs=[]
    for k,url,title,creator,repo,date,loc,quality,reference in (
        ("otis-court","https://www.supremecourt.gov/pdfs/journals/scannedjournals/1947_journal.pdf#page=277",
         "Journal of the Supreme Court, October Term 1947","Supreme Court of the United States","Supreme Court of the United States",
         "1948-06-07","Printed p. 270; admission to the Bar lists Otis Homer Ellis of Nashville",A,None),
        ("ellmann-barker","https://www.thebritishacademy.ac.uk/sites/default/files/08%20Ellmann%201808.pdf#page=3",
         "Richard Ellmann, 1918–1987","Nicolas Barker","The British Academy",None,
         "Printed pp. 179–180; names the scholar, earlier Harvard appointment, Navy service and later OSS service",B,None),
        ("elmas-interview","https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=64",
         "Interview of Pvt. Kamber Elmas in a wartime board proceeding",None,"Hoover Institution Library & Archives",
         "1944-05-17","PDF image 64, paragraph CIII; older civilian restaurant work in Brooklyn and OSS recruitment; unrelated personal details omitted",
         A,"HIA-GOODFELLOW-4-A-9-9-9, image 64"),
        ("else-rutgers","https://dbcs.rutgers.edu/all-scholars/8678-else-gerald-frank","Else, Gerald Frank",
         None,"Rutgers University, Database of Classical Scholars",None,
         "Professional Experience and Notes; Harvard instruction, Cambridge Junior College, Winthrop House and captain in OSS",B,None),
        ("elsmo-roster","https://dokumen.pub/among-the-firsts-lieutenant-colonel-gerhard-l-bollands-unconventional-war-d-day-82nd-airborne-paratrooper-oss-special-forces-commander-of-operation-rype-9781636241210-9781636241227-1636241212.html",
         "Among the Firsts: Lieutenant Colonel Gerhard L. Bolland’s Unconventional War","Matthew T. Bolland",
         "Casemate Publishers (digital copy)","2022",
         "Printed pp. 105–106; lists Ralph N. Elsmo from the 99th Infantry Battalion for additional OSS training; officer field withheld",C,None),
        ("elsmo-pike","https://pikearchive.org/wp-content/uploads/2017/11/PKA_SD_1940_APR.pdf#page=44",
         "The Shield and Diamond, April 1940",None,"Pi Kappa Alpha",
         "1940-04","PDF image 44, Wisconsin Pledges Fifteen names Ralph N. Elsmo; does not establish employment or degree status",C,None),
        ("elsmo-burial","https://www.interment.net/united-states/maryland/baltimore-county/owings-mills/garrison-forest-veterans-cemetery/transcription/237.php?page=307&sort=za",
         "Garrison Forest Veterans Cemetery, page 307",None,"Interment.net transcription of veterans cemetery records",None,
         "Ralph N. Elsmo recorded as U.S. Army Captain, World War II; secondary corroboration, not a date of rank", "D_correlative_or_secondary",None),
        ("ely-shd","https://www.servicehistorique.sga.defense.gouv.fr/en/node/1488954",
         "Archives du général Ély: première partie, documents antérieurs à Washington",None,"Service historique de la Défense",None,
         "Career résumé identifies the lieutenant-colonel in the military Resistance starting December 1942 and FFI deputy director as colonel in August 1944",
         A,None),
        ("ely-rdn","https://www.defnat.com/bibliotheque/resultats_auteur.php?cauteur=%27Paul+%C3%89ly%27&cenvoi=1&cidaut=2035",
         "Paul Ély: notice d’auteur",None,"Revue Défense Nationale",None,
         "Biographical note identifies the candidate in the French Army's 4th Bureau in 1939; no OSS appointment",B,None),
    ):
        d=dict(source(P+k,url,title,creator,repo,date,loc,quality),access_date=DATE)
        if reference:
            d["archival_identifier"]=reference
        docs.append(d)
    orgs=[dict(supplied_organization(db,k,oid,n),key=P+k) for k,oid,n in (
        ("harvard","45ddf347-21c6-59f5-a8ae-517418adf941","Harvard University"),
        ("99th","a520c0e7-81d8-5aea-90d7-ddb0b2ce5eff","United States Army, 99th Infantry Battalion (Separate)"),
    )]
    for k,n,typ,sector,city,region,country,note in (
        ("cambridge-jr","Cambridge Junior College","junior college","academia_and_research",None,"Massachusetts","United States",
         "Use the name from the 1934–1935 career record; no link to a present-day institution inferred."),
        ("pike-wisc","Pi Kappa Alpha, Wisconsin chapter","collegiate fraternity chapter","labor_nonprofit_and_religion",None,"Wisconsin","United States",
         "The contemporary issue gives the Wisconsin chapter and pledge status, not a school employment relationship."),
        ("ora","Organisation de résistance de l’Armée","French military resistance organization","military",None,None,"France",
         "Preserve the French institution as named; a historically documented candidate affiliation, not proof of the OSS filing’s identity."),
    ):
        orgs.append(dict(key=P+k,canonical_name=n,historical_name=n,organization_type=typ,sector=sector,city=city,
                         state_or_region=region,country=country,normalization_notes=note))
    cases={
        18:("Harry R Ellison",218,F,2,"ambiguous",I,None,
            "The November 1945 Army record agrees in name only after a comparison-only padding of the short field. Three of twelve literal Army names give R. and one omits the middle. That date is after OSS dissolution; neither saved newspaper page opened.",
            "Box 218: verify signed full R., the original field type, date and first posting; do not attach the late Army candidate’s occupation.",
            ("army","tech"),[]),
        21:("Richard D Ellmann",218,W,2,"ambiguous",I,None,
            "The British Academy documents the scholar's Harvard teaching and Navy-to-OSS path; the separate Yeoman/USNR entry corroborates that branch. This unmarked original has no independent corroboration. Preserve both in the existing possible-duplicate group.",
            "Box 218: compare signed files, first Navy and OSS dates, and any underlying identifiers before merging or repeating career claims.",
            ("army","ellmann-barker"),[]),
        26:("Kamber Elmas",218,W,2,"confirmed","occupation_only_found",None,
            "The wartime board interview identifies the exact distinctive name, mentions recruitment by OSS and gives age 43 in May 1944, compatible with the exact-field Army entry. The interview distinguishes actual civilian restaurant work from the card’s broader classifier.",
            "Box 218: seek the civilian employer or restaurant name in the personnel statement or dated New York trade records; verify when the restaurant work ended.",
            ("army","codes","tech"),[
            result(None,None,"Restaurateur in Brooklyn (business not identified)","unknown","high",A,
                "Earlier civilian work recalled in the May 1944 board interview; actual dates unknown","documented_prewar",
                "The wartime board interview identifies Elmas as a restaurateur in Brooklyn during his civilian life before the OSS assignment discussed in the record.",
                "The source does not name the establishment, establish ownership or self-employment, or prove that this was his last civilian job. The Army's wider retail-manager code remains a separate observation.",
                ("elmas-interview",),("army","codes"),location=("Brooklyn","New York","United States")),
        ]),
        29:("Evan Elmy",218,W,2,"ambiguous",I,None,
             "The literal name agrees in one record produced by padding the short field, which is not an exact field match. The October 1945 date follows OSS dissolution and is not proof of an earlier civilian job.",
             "Box 218: recover the signed original name and field, dated location and first assignment, then check military and work chronology.",
             ("army","tech"),[]),
        33:("Gerald F Else",218,W,1,"confirmed","documented_prewar_employer_found",["Gerald Frank Else"],
            "The Rutgers scholarly biography gives the distinctive initialized name’s expansion, explicitly identifies his captaincy with OSS and documents individual teaching appointments before it. The original agrees on name and rank and separately marks USMCR.",
            "Box 218: identify the end of his academic appointment and the first Marine and OSS appointment dates. Do not treat the last documented teaching role as a proven direct transfer.",
            ("army",),[
            result("harvard","Winthrop House, Harvard University","Faculty instructor and senior tutor, Winthrop House",
                "employment","high",B,"1938–1942; last documented civilian employer before OSS service reported from 1943",
                "documented_prewar",
                "The Rutgers career record dates Else's Harvard faculty and Winthrop House senior tutor appointment to 1938–1942, before his documented OSS service.",
                "Harvard is the last named civilian employer in the reviewed chronology; Winthrop House identifies the placement within Harvard, not an independently established payroll organization. The first interim military posting is unknown.",
                ("else-rutgers",),start="1938",end="1942",field="named",last=True,
                location=("Cambridge","Massachusetts","United States")),
            result("harvard","Harvard University","Instructor in Greek and Latin and classics tutor",
                "employment","high",B,"Two listed intervals, 1930–1932 and 1935–1938","documented_prewar",
                "Rutgers records earlier Harvard instructions and classics tutorship appointments in 1930–1932 and 1935–1938.",
                "These are separate periods and duties, not a continuous position or simply attendance as a student.",
                ("else-rutgers",),field="named",location=("Cambridge","Massachusetts","United States")),
            result("cambridge-jr","Cambridge Junior College","Instructor in Greek and Latin",
                "employment","high",B,"1934–1935","documented_prewar",
                "Rutgers documents a separate appointment teaching Greek and Latin at Cambridge Junior College in 1934–1935.",
                "This is neither study at Cambridge University nor the contemporaneous Harvard appointment.",
                ("else-rutgers",),start="1934",end="1935",field="named"),
        ]),
        34:("Ralph N Elsmo",218,W,2,"high_confidence","occupation_only_found",None,
            "Bolland names the exact distinctive initialized name among 99th Battalion personnel selected for OSS training. The roster’s officer-form field agrees in substantive digits after accounting for the leading prefix difference; it is not an exact Army bulk comparison. A wartime Army captain listing and contemporary fraternity record corroborate the name and period.",
            "Box 218: confirm first OSS posting, original officer field and date of rank; verify the civilian work history separately from fraternity membership.",
            ("army","elsmo-burial"),[
            result("99th","99th Infantry Battalion (Separate)","Battalion officer selected for further OSS training",
                "military_assignment","high",C,"Wartime selection; first formal OSS duty date unknown","explicit_immediate",
                "Bolland names Ralph N. Elsmo among officers selected from the 99th Infantry Battalion for further OSS training.",
                "The documented predecessor is the Army unit; the date of formal transfer and specific earlier civilian employer are not established.",
                ("elsmo-roster",),("index","elsmo-burial"),immediate=True),
            result("pike-wisc","Pi Kappa Alpha, Wisconsin","Fraternity pledge",
                "professional_affiliation","high",C,"Listed in the April 1940 bulletin","documented_prewar",
                "The fraternity’s April 1940 issue lists Ralph N. Elsmo among pledges under its Wisconsin chapter heading.",
                "Pledge status alone proves neither degree attendance dates nor employment.",
                ("elsmo-pike",),("elsmo-roster",)),
        ]),
        39:("Paul Ely",218,F,1,"probable",I,None,
             "The exact-name French military candidate held colonel rank and has a dated Resistance career in official French holdings. The index shares French service and colonel rank, but none of the inspected item records links this particular dossier to the official career or establishes direct OSS service.",
             "Box 218: compare the signed complete name, wartime command details and agency liaison date with the French archival fonds; no role published as fact without a direct crosswalk.",
             ("army","ely-rdn"),[
            result("ora","Organisation de la Résistance de l’Armée","Officer in the organisation — candidate only",
                "military_assignment","medium",A,"Candidate associated with the organisation from December 1942",
                "temporal_relation_uncertain",
                "The French archive finding aid identifies Paul Ély in the Organisation de la Résistance de l’Armée from December 1942.",
                "The candidate’s assignment is well documented, but the French colonel and OSS filing are not independently cross-linked and the OSS sequence is unknown.",
                ("ely-shd",),("ely-rdn","index"),start="1942-12"),
        ]),
    }
    d=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    for x in (*d["affiliations"],*d["claims"]):
        if x["key"].startswith(P+"39-"):
            x["publication_status"]="needs_review"
    pid=rows[26]["person_id"]
    for key in ("person_updates","research_attempts"):
        bundle[key]=[v for v in bundle[key] if v["person_id"]!=pid]
    for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
        bundle.setdefault(key,[]).extend(d[key])
    (oa,)=[v for v in bundle["research_attempts"] if v["person_id"]==rows[8]["person_id"]]
    oa["query_text"]+=" Separately inspect the 1948 U.S. Supreme Court Bar admission entry."
    oa["sources_reviewed"]+=1
    (oc,)=[v for v in bundle["claims"] if v["key"]==P+"8-category-claim"]
    oc["sources"].append(dict(source_key=P+"otis-court",support_type="context_only"))
    for r,press_count in ((4,10),(18,2),(37,1),(39,5)):
        (a,)=[v for v in bundle["research_attempts"] if v["key"]==P+f"attempt-{r}"]
        a["last_error_redacted"]=f"{press_count} saved public newspaper page request(s) inaccessible; not counted as inspected."
    if (len(bundle["research_attempts"]),len(bundle["claims"]),len(decisions))!=(18,11,13):
        raise ValueError("Recheck 18 first inspections, cited roles and individual Army candidates.")
    return bundle,decisions


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b,decisions=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                          args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",x,state,reason,REVIEWER,b["bundle_version"]) for x,state,reason in decisions)
