"""Review page 129 Army comparisons and independent pre-OSS education and work."""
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

P = "b1227-p129-open-"
DATE = "2026-12-01"
REVIEWER = "Before OSS: page 129 Army comparisons, newspapers, military citation, and institutional records"
OUT = ROOT / "research/evidence-page129-opening_batch-1227_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1227_page129_opening.csv"
ACCEPTED, I, R = "accepted", "needs_identity_review", "requires_archival_review"
CASES = {
    2: Case("William B Durkee",207,"040442","105",occupation="General office clerk",image=171,
            prior_candidate_assessment=ACCEPTED,extra="The Army category does not identify any employer or campus."),
    3: Case("Edward J Durkin",207,"110442","261",prior_candidate_assessment=ACCEPTED),
    4: Case("John P Durkin",207,"230244","999"),
    7: Case("Wendel D Dursenberry",207,"290443","475",alignment="name_conflict"),
    8: Case("Alfio M D'Urso",207,"130343","649",alignment="name_conflict",spacing_only=True,
            preserve_status=I,prior_attempts=1,
            extra="This comparison applies only to the Alfio original; it does not establish that the separately printed Alfred is a variant."),
    10: Case("Woodrow Durst",207,"230745","306",
             extra="The July 1945 Army card does not establish when he first had OSS duties. Do not backdate the civilian category."),
    12: Case("Albert Duryee",207,"030643","672",preserve_status=I,prior_attempts=1,
             extra="Only the second Albert Duryee original matches the Army field; retain both dossiers and do not transfer chronology to the unnumbered original."),
    13: Case("Reginald Dussaq",207,"040243","992",prior_candidate_assessment=ACCEPTED),
    28: Case("Irving Dwork",208,"280242","006",prior_candidate_assessment=ACCEPTED),
    31: Case("John T Dwyer",208,"050343","992"),
    38: Case("James H Dyas",208,"280942","992",layout="enlisted_reserve_corps"),
    39: Case("Frederick G Dyas Jr.",208,"200342","031",occupation="Secondary-school teacher or principal",image=171,
             extra="The Army code is not the academic record of the older same-name physician, and does not give the school or choose between teacher and principal."),
    42: Case("Baxter J Dye Sr.",208,"030743","079",occupation="Inspector, managerial or official category",image=171,
             extra="No individual regulator, business, exact title, or start/end dates are documented."),
}
CENSUS = {2:(8,1,0),3:(18,6,0),4:(73,14,3),7:(0,0,0),8:(0,0,0),10:(1,0,0),12:(1,0,0),13:(1,0,0),
          14:(1,1,0),22:(2,0,0),28:(1,0,0),31:(171,11,4),38:(3,2,0),39:(1,1,0),42:(1,1,0),43:(0,0,0)}
HOLDS = {
    3: ("The protected field supports the earlier accepted comparison to one card, but six Army names match J. There is no second independent locality or dated assignment to support publishing a civilian category.",
        "Identify full J., an independent locality or unit, and the named employer. Preserve the earlier Army decision without assigning a trade.", True),
    4: ("Fourteen of 73 Army names agree on P. and three omit a middle name. A protected field selects one candidate, but no independent locality or first OSS appointment confirms who the candidate was.",
        "Verify the signed full P., wartime location and first duty. Review period candidates with corroborated markers before attributing any civilian work.", False),
    31: ("Eleven of 171 Army names agree on T., four lack a middle token, and the Army record does not name a school. The nonshared field is not independent evidence of education or a second corroborating marker for this common name.",
         "Check signed full T., an independently dated locality and an actual educational or employment record. Keep newspaper candidates unreviewed until inspected.", False),
    38: ("Two of three Army names agree on H. One reserve card matches the protected field, but no separate dated locality or service landmark is tied to the indexed person; the separate James Dyas filing receives none of this evidence.",
         "Compare the signed name and reserve original with a second independently dated work or service record. Do not infer student status, school, or a merge.", False),
}


def build(db, comparison, census, started, completed):
    pending = select_gaps(db,page=129,limit=46)
    expected = CASES.keys() | {14,22,43}
    if pending["people_matching"] != 46 or not expected <= {p["row_in_page"] for p in pending["people"]}:
        raise ValueError("Recheck page 129 gap population.")
    for row,count in CENSUS.items():
        d = census["counts_by_printed_row"][str(row)]
        if (sum(d.values()),d.get("middle_agrees",0),d.get("middle_absent",0)) != count:
            raise ValueError(f"Recheck name census at 129/{row}.")
    bundle,decisions = build_exact_page(db,comparison=comparison,census=census,page=129,prefix=P,cases=CASES,
        reviewer=REVIEWER,access_date=DATE,started=started,completed=completed,review_after_loc_discovery=True)
    rows = {r["row"]:r for r in comparison["rows"] if r["page"]==129}
    if (rows[13]["matches"][0]["private_card_context"]["birth_year_code"],
        rows[14]["comparison_basis"],rows[14]["matches"]) != ("23","seven_digit_zero_padded_lead",[]):
        raise ValueError("Recheck the distinction between the two Dussaq protected fields.")
    docs = []
    records = (
      ("beaumont","https://www.beaumont-union.co.uk/WW2.html",
       "Beaumont in the Second World War","Beaumont Union","Beaumont Union",None,
       "Alphabetical list, Pte Reginald Camille Dussaq (Beaumont 1939); Princeton, then Army and secondment to OSS",B,None),
      ("princeton","https://cst.princeton.edu/sites/g/files/toruqf6481/files/media/mapping_princeton_0.pdf#page=14",
       "Remembering Princeton Veterans","Princeton University","Princeton University",None,
       "PDF image 14, World War II list: Reginald Camille Dussaq, Class of 1944; class year is not a graduation date",B,None),
      ("rg21","https://www.archives.gov/atlanta/finding-aids/rg21-1136717",
       "Petitions for Naturalization, Macon, Georgia","National Archives at Atlanta","National Archives and Records Administration",None,
       "Reginald Dussaq entry, 1943 petition; repository pointer, not evidence of naturalization outcome or civilian work",A,
       "RG 21, petition and record box 3 DO-07"),
      ("dsc","https://valor.militarytimes.com/recipient/recipient-22077/",
       "Distinguished Service Cross citation for René Alexander Dussaq","Headquarters, European Theater of Operations, U.S. Army",
       "Military Times Hall of Valor (transcription)","1945-04-08",
       "General Orders No. 56; wartime OSS detachment, grade, and protected field corroborate the printed filing",A,
       "ETOUSA General Orders No. 56, April 8, 1945"),
      ("dsclist","https://valor.defense.gov/Portals/24/Army%20DSC-%20WWII%20-%202020%2007%2002.pdf#page=43",
       "Distinguished Service Cross recipients, World War II","Department of Defense","Department of Defense","2020-07-02",
       "PDF image 43, Rene A. Dussaq, First Lieutenant",A,None),
      ("croft","https://www.schistory.net/campcroft/people/dussaq.html",
       "Who Was Who at Camp Croft: Rene Alexander Dussaq",None,"Camp Croft history",None,
       "Pre-Army and training paragraphs; dates Army entry to March 1941 and separately describes photography and paid lecturing",C,None),
      ("airedale","https://www.academia.edu/33477933/El_enigma_del_mito_y_la_historia_Basque_code_talkers_en_la_Segunda_Guerra_Mundial_La_OSS_y_el_Servicio_Vasco_de_Informaci%C3%B3n_la_Organizaci%C3%B3n_Airedale",
       "El enigma del mito y la historia: La OSS y el Servicio Vasco de Información—la Organización Airedale",None,
       "Saibigain, Asociación Sancho de Beurko Elkartea","2017",
       "Printed pp. 128–129, René A. Dussaq; gives Army enlistment as March 4, 1942, and wartime alias Anselme",C,None),
      ("review","https://digitize.gp.lib.mi.us/history/newspapers/gpreview/1940-44/40/1940-03-07.pdf#page=12",
       "Grosse Pointe Review, March 7, 1940",None,"Grosse Pointe Public Library","1940-03-07",
       "PDF image 12, World Adventure series notice: upcoming lecture and undersea film work",C,None),
      ("lethbridge","https://digitallibrary.uleth.ca/digital/api/collection/herald/id/16163/download#page=1",
       "The Lethbridge Herald, July 29, 1938",None,"University of Lethbridge Library","1938-07-29",
       "Printed p. 11, photograph caption identifies René Dussaq in preparations for a Caribbean expedition",C,None),
      ("miami","https://dpanther.fiu.edu/sobek/content/FI/14/10/33/15/00002/MB%20997_2%20pdf.pdf#page=13",
       "Committee of One: 1940–41 program",None,"Florida International University Libraries",None,
       "PDF image 13, contemporary lecture program lists Rene Dussaq; booking is not employment by the host",B,None),
      ("uncg","https://library.uncg.edu/about-us/library-departments/special-collections-university-archives/university-archives/lists-uncg-history/visitors-to-the-university/",
       "Visitors to the University","UNCG University Libraries","University of North Carolina Greensboro",None,
       "Rene Dussaq, January 9, 1941, Aycock; a visit, not university employment",B,None),
      ("dussaq-obit","https://www.latimes.com/archives/la-xpm-1996-06-15-me-15379-story.html",
       "Rene Dussaq; World War II Paratrooper Had Reenacted Airdrop in France 50 Years Later",None,
       "Los Angeles Times","1996-06-15","Career paragraphs, Army service and earlier insurance, stunt and lecture work",C,None),
      ("proust","https://www.plan-sussex-1944.net/en/plan-proust.html","The Proust Plan","Serge Desbois","Plan Sussex 1943–1944",
       None,"Midiron operations, Bernard Duval named as Charlus",C,None),
      ("duval-shd","https://museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/196.pdf#page=235",
       "Dossiers individuels des agents des réseaux","Service historique de la Défense","Musée de la Résistance en ligne",
       None,"PDF image 235, Bernard Duval inventory entry, 1943–58 file span (not career dates)",A,
       "SHD GR 28 P 4 173/113; GR 16 P 206277"),
      ("duval-chrono","https://polejeanmoulin.com/resources/HISTORIQUE-2ieme-GM-INFILTRATIONS-EN-FRANCE-rev105-31072022.pdf#page=163",
       "Historique des infiltrations en France, revision 105",None,"Pôle Jean Moulin","2022-07-31",
       "Midiron and later same-name entries; first tied to GR 28 P 4 173/113 and contemporary mission reports",C,
       "Cites NARA M1623 roll 4 and TNA HS 9/463/6"),
      ("dwork-rg","https://www.archives.gov/research/holocaust/finding-aid/civilian/rg-200",
       "Abraham G. Duker / Irving Dwork Papers","National Archives and Records Administration","National Archives and Records Administration",
       None,"RG 200 finding aid; uses both Irving Dwork and Charles Irving Dwork for the researcher in OSS",A,"RG 200"),
      ("dwork-spec","https://www.academia.edu/36873956/Ivan_G_Marcus_Review_of_European_Jewry_and_the_First_Crusade_by_Robert_Chazan_Speculum_vol_64_no_3_July_1989_685_688",
       "Review of European Jewry and the First Crusade","Ivan G. Marcus","Speculum","1989-07",
       "Bibliographical paragraph: C. Irving Dwork's 1941 USC Ph.D. dissertation",C,None),
      ("dwork-usc","https://doczz.net/doc/6864154/all-usc-dissertations-in-history---usc-dana-and-david-dor...",
       "USC Dissertations in History","University of Southern California Department of History","University of Southern California (public mirror)",
       None,"1941 row gives Irving Dwork; confirms dissertation date, not teaching or payroll",B,None),
      ("dyas-elder","https://www.trustees.uillinois.edu/trustees/minutes/1941/1941-09-26-uibot.pdf#page=12",
       "University of Illinois Board of Trustees minutes","University of Illinois Board of Trustees","University of Illinois","1941-09-26",
       "PDF image 12, older same-name professor emeritus; no evidence the junior enlisted candidate was a physician",A,None),
      ("dyer","https://paw.princeton.edu/memorial/elisha-dyer-29",
       "Elisha Dyer ’29","The Class","Princeton Alumni Weekly",None,
       "Memorial notes Princeton study, Harris Upham work, and World War II Army intelligence; not an OSS appointment",B,None),
      ("dyer-jr","https://www.ctinsider.com/news/article/elisha-dyer-79-lived-in-washington-2245851.php",
       "Elisha Dyer, 79, lived in Washington",None,"CT Insider","2011",
       "Opening chronology distinguishes the much younger same-name son, not the Army intelligence candidate",C,None),
    )
    for k,url,title,creator,pub,when,locator,grade,ident in records:
        record = source(P+k,url,title,creator,pub,when,locator,grade)
        if ident:
            record["archival_identifier"] = ident
        docs.append(record)
    orgs = [dict(supplied_organization(db,k,oid,n),key=P+k) for k,oid,n in (
       ("army-org","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),
       ("princeton-org","ad6bb38c-850a-50e4-b092-d33163c93875","Princeton University"),
       ("usc-org","3a1936cb-bf94-5240-a045-2377eae7ed4d","University of Southern California"),
    )]
    orgs.append(dict(key=P+"harris",canonical_name="Harris, Upham & Co.",historical_name="Harris, Upham & Co.",
                     organization_type="securities firm",sector="finance_and_banking",country="United States",
                     normalization_notes="The alumni memorial gives Harris Upham; the precise job and final civilian date are not given."))
    docs_cases = {
      13: ("Reginald Dussaq",207,"in_progress",1,"high_confidence","occupation_only_found",["Reginald Camille Dussaq"],
           "The uncommon literal name, exact nonshared Army field, February 1943 enlistment and 1943 federal petition corroborate the Beaumont account. Princeton supplies the full name and class. Keep the neighboring officer René separate.",
           "Box 207: verify the exact OSS transfer date and last Army unit, confirm Princeton attendance dates and check whether he had any earlier paid work.",
           ("army","rg21"),[
        result("army-org","US Army","Army enlisted man before OSS secondment","military_assignment","high",B,
               "Army entry February 4, 1943; later OSS secondment, order date unverified","explicit_immediate",
               "Beaumont records Army enlistment in February 1943 and subsequent secondment to OSS. The Army record dates the enlistment to February 4.",
               "The last documented parent institution was the Army. The record does not establish the last branch or unit or the effective OSS order date.",
               ("beaumont","army"),("index","rg21"),start="1943-02-04",immediate=True),
        result("princeton-org","Princeton Univ.","Undergraduate student","student","high",B,
               "Class of 1944; attendance before his February 1943 Army enlistment","documented_prewar",
               "Princeton’s memorial identifies Reginald Camille Dussaq with the Class of 1944; Beaumont places his Princeton study before his enlistment.",
               "The class designation is not evidence of a degree or a Princeton payroll position.",
               ("princeton","beaumont"),("army",),location=("Princeton","New Jersey","United States")),
      ]),
      14: ("Rene A Dussaq",207,"in_progress",1,"confirmed","occupation_only_found",
           ["René Alexandre Dussaq","Rene Alexander Dussaq","Anselme"],
           "The transcribed April 1945 Army general order explicitly names the OSS detachment and matches both First Lieutenant and the protected officer field, with its ordinary officer prefix. The official Defense list independently corroborates rank and name. The original index's note is retained; Reginald is separate.",
           "Box 207: reconcile the 1941 and 1942 Army entry dates using actual orders; verify the last posting, lecture agency, film-production company and early employer records.",
           ("dsclist","uncg"),[
        result(None,None,"Professional lecturer","employment","high",C,
               "Documented in 1940–41 before Army service; last before the draft in one account","documented_prewar",
               "A period newspaper notice and a lecture program document Dussaq as a speaker before Army service. The Camp Croft account calls lecturing his profession before the draft.",
               "No lecture agent, payroll employer or fixed contract is named. A venue or host is not his employer. Independent print dates document the role, not the exact final civilian day.",
               ("review","miami","croft"),("uncg","dsc"),field="unnamed",last=True),
        result(None,None,"Undersea photographer and expedition participant","employment","high",C,
               "Expedition preparation reported in July 1938; films publicized in March 1940","documented_prewar",
               "A 1938 newspaper identifies Dussaq in preparations for a Caribbean expedition, and a 1940 notice describes his West Indies underwater photography and films.",
               "The earlier item documents preparations, not completion or a contract. Neither paper names his employing film company.",
               ("lethbridge","review"),("croft","dsc"),field="unnamed"),
        result(None,None,"Insurance salesperson in Cuba","employment","medium",C,
               "Before Army service; precise dates and company unknown","documented_prewar",
               "The Camp Croft account places his insurance sales work in Cuba earlier in his career.",
               "A later obituary corroborates the trade but not the Cuban firm's name or dates; do not project his documented postwar U.S. insurance career backward.",
               ("croft",),("dussaq-obit","dsc"),field="unnamed",location=(None,None,"Cuba")),
        result("army-org","United States Army","Army service before OSS recruiting","military_assignment","high",C,
               "Army service preceded OSS; initial dates reported as March 1941 and March 4, 1942","documented_prewar",
               "The Camp Croft history and the Airedale study both place Army service before OSS and disagree on the initial Army date.",
               "The dated general order confirms OSS service by May 1944. Without the original entry and transfer orders, no exact first Army date or last pre-OSS unit is asserted.",
               ("croft","airedale"),("dsc","dsclist")),
      ]),
      22: ("Bernard Duval",208,"in_progress",1,"high_confidence",R,["Charlus"],
           "Independent Proust accounts give the same name and the Charlus alias in a French OSS-associated team, with a cross-reference to a distinct named French dossier. The French sub-lieutenant index filing is consistent. The later same-name entry with a different alias is not needed for this match.",
           "Box 208: compare SHD GR 28 P 4 173/113, GR 16 P 206277, TNA HS 9/463/6 and the OSS London reports. Verify his first attachment and earlier work; the inventory's 1943 file opening does not establish a job or transfer date.",
           ("proust","duval-shd","duval-chrono"),[]),
      28: ("Irving Dwork",208,"in_progress",1,"high_confidence","occupation_only_found",["Charles Irving Dwork","C. Irving Dwork"],
           "The Army entry matches the exact printed name and protected field. The National Archives uses Irving Dwork in the collection title and Charles Irving Dwork in its text, explicitly naming his OSS work. The dissertation bibliography uses C. Irving Dwork, and the university list uses Irving Dwork.",
           "Box 208: find his appointment and signed employment record. Confirm the undergraduate and graduate dates and identify any trade or payroll employer; do not conflate the doctorate with employment.",
           ("army","dwork-rg"),[
        result("usc-org","University of Southern California","Doctoral researcher in history","student","high",B,
               "Ph.D. dissertation in 1941; matriculation and exact award date not established","documented_prewar",
               "A scholarly bibliography cites C. Irving Dwork’s 1941 USC dissertation, and the university history dissertation list gives Irving Dwork in the same year.",
               "The dissertation predates the Army record. It is evidence of doctoral study, not a faculty appointment or an employer.",
               ("dwork-spec","dwork-usc"),("index","army","dwork-rg"),end="1941",location=("Los Angeles","California","United States")),
        result(None,None,"Authors, editors, and reporters","unknown","high",A,
               "Recorded February 28, 1942; exact work dates unknown","documented_prewar",
               "The matched Army record’s civilian category is authors, editors, and reporters.",
               "The category combines distinct trades. It does not name a publication, describe the exact work or establish employment by a publisher.",
               ("army","codes"),("dwork-rg",)),
      ]),
      43: ("Elisha Dyer",209,"candidate_found",1,"probable",I,None,
           "Princeton’s distinctive same-name alumnus worked at Harris Upham before reported World War II Army intelligence service. A much younger namesake is independently distinct. The unnumbered OSS original lacks an independent marker selecting the Princeton man or a direct OSS reference.",
           "Box 209: verify the candidate’s signed name, finance firm and Army intelligence posting. Find the first OSS appointment and a period payroll or exchange record before publishing the employer.",
           ("army","dyer-jr"),[
        result("harris","Harris Upham","Employee; title not given","employment","medium",B,
               "Earlier civilian work before reported wartime service; exact years not given","documented_prewar",
               "The Princeton memorial names Harris Upham as Dyer’s workplace before discussing his World War II Army intelligence service.",
               "This is an employer lead for the candidate, not an independently matched OSS identity or proof of the last civilian employer.",
               ("dyer",),("dyer-jr",)),
      ]),
    }
    doc = assemble(db,started,completed,docs,orgs,docs_cases,prefix=P,reviewer=REVIEWER,page=129)
    for d in doc["sources"]:
        d["access_date"] = DATE
    for item in (*doc["claims"],*doc["affiliations"]):
        if item["key"].startswith(P+"43-"):
            item["publication_status"] = "needs_review"
    occupation = next(a for a in doc["affiliations"] if a["key"]==P+"28-2")
    occupation["occupation"] = occupation["role_title"]
    claim = next(c for c in doc["claims"] if c["affiliation_key"]==P+"28-2")
    claim["claim_type"] = "occupation"
    for item in claim["sources"]:
        if item["source_key"] == P+"codes":
            item["locator_override"] = "PDF image 170; category 0-06"
    preferred = {rows[13]["person_id"],rows[28]["person_id"]}
    for key in ("person_updates","research_attempts"):
        bundle[key] = [x for x in bundle[key] if x["person_id"] not in preferred]
    for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
        bundle.setdefault(key,[]).extend(doc[key])
    for row in (*HOLDS,12,39):
        item = rows[row]
        pid = item["person_id"]
        target, = db.execute("""SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
            AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=?""",
            (pid,item["source_record_id"],item["matches"][0]["record_ordinal"])).fetchone()
        attempt, = (a for a in bundle["research_attempts"] if a["person_id"]==pid)
        if row==12:
            decisions = [(k,"plausible",n) if k==target else (k,d,n) for k,d,n in decisions]
        elif row==39:
            attempt["sources_reviewed"] += 1
            attempt["query_text"] += " Compare the 1941 University of Illinois emeritus list for an older namesake."
        else:
            reason,follow,accepted = HOLDS[row]
            if any(a["person_id"]==pid for a in bundle["affiliations"]):
                raise ValueError("No employment or occupation from a held comparison.")
            action = f"Box {CASES[row].box}: {follow}"
            update, = (u for u in bundle["person_updates"] if u["person_id"]==pid)
            update.update(identity_status="high_confidence" if accepted else "ambiguous",identity_evidence=reason,
                          research_status=I,next_action=action,archival_review_priority="high")
            attempt.update(research_notes=reason,rejection_reasons="Do not infer earlier work or schooling from the held candidate.",
                           next_action=action)
            decisions = [(k,"accepted" if accepted else "plausible",reason) if k==target else (k,d,n) for k,d,n in decisions]
    if len(bundle["research_attempts"])!=16 or len(bundle["claims"])!=12 or len(decisions)!=13:
        raise ValueError("Recheck individual inspection, claim and decisions totals.")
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
