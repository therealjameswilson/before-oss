"""The remaining page 157 reviews, separate from the Frye and Fuchs checkpoint."""
from __future__ import annotations

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as prior_official_sources
from scripts.generate_batch1064_opening_bundle import ROOT, source

OUTPUT = ROOT / "research/evidence-page157-frodesen-fuger-review_batch-1067_2026-11-29.json"
P = "b1067p157-"
A = "A_direct_official"
B = "B_authoritative_institutional"
C = "C_reputable_contemporary_or_scholarly"
D = "D_correlative_or_secondary"
COHORT = """1|ed0f3ef3-8649-5178-8560-714f321e6919|Anne M Frodesen
2|940f224c-1da1-54b2-a3bb-d79825b52576|Hans H Froehlich
3|7acdae6b-f8eb-5ddb-9629-2219c70cb041|Robert T Froelich
4|5b0574ea-b917-50c7-96d0-ac1b8326327d|Otto R Froelicher
5|340f4d07-6aeb-526f-bbdc-b0b565457b9f|Lawrence Frohlinger
6|91d74a64-ab9b-557c-a317-31c12ac79dc9|Elizabeth P Frohose
7|310a724b-0587-5115-8d90-11ad53d97346|Lucien Froissant
8|04dc40c6-89f0-5fd3-9dce-8f764e134c69|Allan Fromme
9|388bee6a-a419-5235-ad3a-0c5ad82efbfb|Howard A Fromson
10|5423b311-3cfb-51ef-abfe-09a8e9b2981a|Folger W Frost
11|00195aca-71e4-5730-bcf1-c2f48bf234d4|James W Frost
12|81a76850-78f5-5359-bcfb-ed5e4957096b|Leslie S Frost
13|095366cc-93d3-5aab-bab1-8fcf343a1aab|Mary E Frost
14|5c716866-5d20-593c-9a56-28f128dab659|Mario F Frova
15|217e4aa6-af58-5bcb-9152-a75001ec3c8c|Gerard J Frunzi
16|7d305299-6655-52fa-bc81-692967713221|John M Frusci
17|b2a10942-5557-5ffe-a218-08d9ffca4e62|Herbert Frutkin
18|f5bd6df9-e66c-50a7-8464-9417f3bf4317|Richard L Fry
19|01b7ae3d-9c98-5445-bdd9-0207f2db18ad|Robert P Fry
20|5242909a-ed3c-5e29-b736-b0ff1510dec5|Zacharias J Fry
21|fc3772ee-7e84-5ace-81e5-86d92246a232|Betty L Frye
22|6b312166-1f71-5741-bbb9-dcc0665ec75f|Captolia P Frye
23|93a966a1-a2f1-51e8-abf6-a5534dcd06b2|Donald L Frye
24|551a561f-1e46-54c6-9273-003d1a87fe44|Edward B Frye
25|618a35de-77d2-5382-83b0-84e6ff84fa37|Harold E Frye
26|a94b7451-16fe-565d-897e-96d1657172b4|Marion C Frye
27|825fc044-05ae-5540-93a9-5828e0ee6583|Mary E Frye
29|1ea74bdb-9ccc-5296-92a9-6881258607b3|Thomas L Frye
30|e6f486f2-3ad0-5018-b680-f12399a97aca|Virgil R Frye
31|cff04f25-b969-533c-adcd-acd5aa9637c8|Joseph Fryger
32|ecb3559b-a752-5d58-9262-61309184af63|Betty J Fryman
33|eeef46d6-cd36-5c09-8428-82864660d54b|Robert E Fryman
34|4c0e181b-1f02-5e31-adc9-20cf224aa6e3|Nicholas Ftikas
35|b8859136-d0c7-5032-84ee-fad14e692636|Holden Fuber
37|5a976418-1e58-54a5-bdc2-03f0cf53c43d|Myron Fuchs
38|21e7a15b-5f76-5aa0-8dc9-1d290c4f4745|William G Fuchs
39|0720cdca-75ff-5596-bcd8-e4b860ddfbd2|Joseph Fucile
40|431295f9-fc52-5ccf-93d2-824f5703abb0|Carl Fuehrer
41|94da9c08-3648-5585-8556-27810ba4753d|Karl Fuehrer
42|61cd8163-896e-54f7-ae9d-8ac7d171a28f|Hector Fuente
43|2240d0e8-d20a-579e-9b50-9e0a76285a1d|Harold D Fuerst
44|ed573e14-13ea-512f-b646-dfbeae291522|Eleanor J Fuesslin
45|eddfa996-bce6-5d2d-b84a-bb6a2ea4a3c7|John Fugazy
46|48b0df1c-d591-5ad2-8265-2daffa34a3ec|Stanley T Fuger"""
ROWS = {int(row): (pid, name) for row, pid, name in (line.split("|") for line in COHORT.splitlines())}

ARMY = {
    2: ("1943-03-12", "476", "toolmaker or die sinker and setter", 173),
    5: ("1942-10-14", "066", "technician, except laboratory technician", 171),
    11: ("1942-04-27", "105", "general office clerk", 171),
    14: ("1943-03-04", "992", "student", 304),
    15: ("1942-08-14", "227", "waiter or waitress, except in a private family", 172),
    16: ("1942-07-11", "935", "route worker", 174),
    25: ("1942-07-27", "402", "bakery production occupation, not elsewhere classified", 173),
    33: ("1942-10-10", "583", "mechanic or repair worker, not elsewhere classified", 175),
    39: ("1942-11-09", "768", "packing, filling, labeling, bottling or related work", 174),
    42: ("1941-08-13", "736", "chauffeur or bus, taxi, truck, or tractor driver", 174),
}
AMBIGUOUS = {1, 3, 7, 8, 12, 13, 20, 22, 23, 26, 27, 29, 32, 34, 35, 37, 38, 40, 41, 45, 46}
NOTES = {
    1: "The school foundation and matching obituary put university study before women's Army service and a summer 1943 OSS assignment. Neither names a civilian employer.",
    2: "The 1943 Army occupational category identifies tool or die work, not an employer or the exact trade within the group.",
    3: "Do not attach German, Austrian, or U.S. same-surname records without a corroborating identifier; retain the single e spelling.",
    4: "The final r distinguishes this entry from Froelich and Froehlich; no separately corroborated early job found.",
    5: "The Army code gives a non-laboratory technician group. Later litigation does not establish the wartime employer.",
    6: "Use the full middle name when a contemporary source establishes it. No name-only U.S. directory hit supplies a Box 253 bridge.",
    7: "The printed lieutenant grade guides French and Allied discovery; no unit or employer can be assigned from the rank alone.",
    8: "Public accounts document a same-name psychologist's later clinical practice and wartime Army service, but lack a corroborated link to this OSS entry and an exact prior school or employer chronology.",
    9: "The exact full name is independently documented in a scholarly study of OSS personnel. The later company must not be treated as a prewar employer.",
    10: "Folger is the given name and W the middle initial. No independently dated employment record and matching wartime identity were established.",
    11: "The 1942 Army record gives a clerk category. It does not specify a firm or a military branch before OSS.",
    12: "Do not collapse Leslie S Frost with James W Frost based on surname or fill the missing job from the indexed second-lieutenant grade.",
    13: "The Frost surname and E initial do not distinguish this entry from all other civil records. Require a second identifier.",
    14: "The Army record documents student status on its entry date but names no school or term.",
    15: "The Army code is a food-service occupation, not a restaurant employer. A 255th Infantry roster uses Junior; comparison does not establish when the assignment occurred relative to OSS.",
    16: "Army code 935 is the route-worker category. The code does not identify a product, employer, or fuel business.",
    17: "Later and younger same-name leads do not identify the Box 253 subject. Do not substitute another Frutkin's biography.",
    18: "The exact Army identity match is dated September 1946. It is not evidence of occupation before wartime OSS service.",
    19: "The exact Army identity match gives civilian code 993; the reviewed printed code references do not establish a safe interpretation. The code is not published as an occupation.",
    20: "Keep the J initial and the Fry spelling; no early workplace supported by an independently connected record.",
    21: "Retain the L initial and do not attach the adjacent Betty J Fryman or any later namesake.",
    22: "Do not publish personal data from genealogy or people-search pages. No independent early employment and OSS identity bridge established.",
    23: "Use a documented locality, unit, or full middle name before attaching a Donald Frye civil or service record.",
    24: "The search did not establish which B-initial same-name records, if any, correspond to Box 253.",
    25: "Full code 402 identifies a skilled bakery-production group. No company, store, or particular bakery trade is inferred.",
    26: "Indexed military-format context helps locate the file but does not establish a branch posting before OSS.",
    27: "Keep Mary E Frye separate from Mary E Frost. Neither spelling supports copying another person's civilian evidence.",
    29: "The L initial alone does not distinguish service and civil namesakes. Seek a second record unique to Box 254.",
    30: "The eligible Army bulk identifier returned no result. This is not evidence against service or prior employment.",
    31: "The same identifier yields an unrelated given name, initial and surname in the Army file. Withhold that entry's entire civilian category and examine both images.",
    32: "Do not transfer a same-name marriage, family, or job entry to the wartime index without an independent identity link.",
    33: "Published Army evidence is a grouped mechanic or repair occupation, not a company, vehicle subtype, or military assignment.",
    34: "Army uses ETIKAS while the index clearly prints FTIKAS. A possible letter variant is insufficient without an independent matching source.",
    35: "Box 256 is printed out of the local sequence. Preserve Fuber as printed and do not silently substitute Huber.",
    37: "Contemporary tournament coverage names a Myron Fuchs, but neither bridge competition nor a shared name establishes an employer or OSS identity.",
    38: "The G initial and separate Box 254 record mean no evidence from Daniel or Myron Fuchs is assigned here.",
    39: "The code covers packing and related work, not the commodity or employer. A later obituary name alone is not an independent match.",
    40: "Carl and Karl remain separate indexed rows. A same-name squadron roster lacks an independent link and gives no pre-OSS date.",
    41: "Karl and Carl remain separate indexed rows. Do not copy service or employment data without matching original personnel documents.",
    42: "The grouped driver category does not identify a vehicle, carrier, employer, or a workplace in another country.",
    43: "The D-initial spelling matters; do not attach legal or arbitration references without a corroborating wartime identification.",
    44: "Search spelling variants as leads only. The exact J-initial entry has no safely corroborated named civilian employer.",
    45: "Later travel-business and sports citations are not a matching prewar employment record. Require a distinctive wartime identifier.",
    46: "The same-name junior in later Coast Guard records is not evidence of the indexed person's wartime employer or assignment.",
}


def ref(key, locator=None, context=False):
    return dict(source_key=P + key, locator_override=locator,
                support_type="context_only" if context else "supports")


def sources():
    result = [dict(base, key=P + key, locator=loc, access_date="2026-11-29")
              for base, key, loc in zip(prior_official_sources(), ("index", "army", "tech", "codes"), (
                  "PDF p. 157, rows 1–46; spelling and row order visually checked",
                  "ASNEF.FIN.DAT; decoded dates and qualified three-digit categories, private identifiers withheld",
                  "Physical pp. 44–46; field layout for names, dates and occupations",
                  "Physical pp. 171–175, 304; authorized three-digit civilian code groups including students",
              ), strict=True)]
    result[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 253, 254 and 256",
                     rights_notes="Protected identifiers withheld.")
    additional = [
        ("frodesen-ballard", "https://ballardhighschoolfoundation.org/wall-of-recognition/frodesen-steiner-37/",
         "Anne Marie Frodesen Murphy Steiner ’37", None, "Ballard High School Foundation", None,
         "Wall of Recognition (2002 inductee); University of Washington, women's Army service, and 1943 OSS assignment", B),
        ("frodesen-obit", "https://www.legacy.com/us/obituaries/seattletimes/name/anne-steiner-obituary?id=13263861",
         "Anne Marie Frodesen Murphy Steiner obituary", None, "The Seattle Times obituary notice hosted by Legacy",
         "2014", "Biographical paragraphs on university attendance and women's Army service in the wartime sequence", D),
        ("wac-context", "https://transportation.army.mil/museum/AOTM/2019/nov_2019.html",
         "WAC Poster", None, "United States Army Transportation Museum", "2019-11",
         "Official context for May 1942 auxiliary establishment and July 1943 conversion; not an individual order", A),
        ("army-roster", "https://www.63rdinfdiv.com/files/255th_Infantry_Regiment_Roster2.pdf",
         "Headquarters and Headquarters Company, 2d Battalion, 255th Infantry Regiment", None,
         "63rd Infantry Division history collection", None, "Alphabetical entry for Gerard J. Frunzi, Jr.; timing unverified", D),
        ("fromme-obit", "https://www.legacy.com/us/obituaries/nytimes/name/allan-fromme-obituary?id=29759318",
         "Allan Fromme obituary", None, "The New York Times, obituary notice hosted by Legacy", "2003",
         "Paragraphs identifying education, wartime Army service, and a practice beginning in 1945; identity link unverified", D),
        ("fromson-oss", "https://www.zobodat.at/pdf/MGSL_139_0117-0222.pdf",
         "Salzburg nach dem Krieg: Beobachtungen des US-Geheimdienstes OSS/SSU über Österreich 1945/46", "Siegfried Beer",
         "Mitteilungen der Gesellschaft für Salzburger Landeskunde; ZOBODAT", "1999",
         "Printed p. 121, names Howard A. Fromson in R&A; the source does not name an earlier job", C),
        ("fromson-library", "https://www.hplct.org/assets/uploads/files/HPL-annual-report-2016-final-2i.pdf",
         "Hartford Public Library Annual Report 2016", "Hartford Public Library", "Hartford Public Library", "2016",
         "Generous Neighbors profile; graduate and veteran status without chronology; company founded in 1957", B),
        ("fromson-congress", "https://www.govinfo.gov/content/pkg/CREC-2006-09-25/html/CREC-2006-09-25-pt1-PgE1819-5.htm",
         "Honoring Howard A. Fromson", "John B. Larson", "Congressional Record", "2006-09-25",
         "Extensions of Remarks, p. E1819; corroborates inventor and later business career", A),
        ("fuchs-bridge", "https://newspapers.swco.ttu.edu/bitstreams/4326220f-7022-4206-b65a-2b77b399676f/download",
         "McKenney on Bridge", "William E. McKenney", "The Reporter-Telegram; Texas Tech University Libraries",
         "1940-11-29", "Printed p. 4, same-name tournament participant; no employer or identity beyond the name", C),
        ("fuger-uscg", "https://www.dcms.uscg.mil/Portals/10/APPROVED%20-%202025%20Register%20of%20Officers%20%2827Mar25%29_1.pdf",
         "Register of Officers, 2025", "United States Coast Guard", "United States Coast Guard", "2025",
         "Retired commander listing for Stanley T. Fuger Jr.; not a confirmed match to the OSS entry", A),
    ]
    return result + [dict(source(P + key, *args), access_date="2026-11-29") for key, *args in additional]


ORGS = [
    dict(key="uw", organization_id="594f9bda-f97b-5210-9d92-b622487fbf34", canonical_name="University of Washington",
         historical_name="University of Washington", aliases=["UW"], organization_type="university",
         sector="academia_and_research", city="Seattle", state_or_region="Washington", country="United States",
         normalization_notes="Existing organization reused; McKillop's status is student, never employment."),
    dict(key="wac", organization_id="6de4acc9-1159-53e0-b9aa-887ba656b902", canonical_name="Women's Army Corps",
         historical_name="Women's Army Corps", aliases=["WAC"], organization_type="military service",
         sector="military", country="United States",
         normalization_notes="Military assignment is not civilian employment; its exact temporal relation to OSS remains unresolved."),
]
ANNE = ("The unusual Anne M Frodesen index name is expanded consistently in the high-school foundation profile and the obituary. "
        "Both explicitly identify her London OSS assignment and her earlier University of Washington and women's Army service.")


def anne_affiliations(index):
    pid = ROWS[1][0]
    package = []
    for org, raw, rel, role, conf, basis, timing, statement, evidence in (
        ("uw", "University of Washington", "student", "university student", "high", "documented_prewar",
         "Both biographies place attendance before her military service. Neither supplies exact dates, a degree, or a university job.",
         "Anne Marie Frodesen was a student at the University of Washington before her wartime service.",
         "The school foundation profile and obituary sequence her University of Washington attendance before her military service."),
        ("wac", "Women's Army Corps", "military_assignment", "women's Army service", "medium", "probable_immediate",
         "The biographies use Women's Army Corps for the preceding service. Exact dates and formal auxiliary or Army status during the 1943 conversion remain unverified.",
         "Frodesen served in the Army's women's corps before her summer 1943 assignment to OSS in London.",
         "The biographies put women's Army service before her overseas assignment. The Army's institutional history dates the auxiliary-to-Army reorganization to July 1943."),
    ):
        key = P + "frodesen-" + org
        publication = "published" if conf == "high" else "publish_qualified"
        aff = dict(key=key, person_id=pid, organization_key=org, organization_name_as_found=raw,
                   relationship_type=rel, role_title=role, date_precision="Retrospective sequence only; exact dates unknown",
                   pre_oss_temporal_basis=basis, identity_confidence="high_confidence", claim_confidence=conf,
                   source_quality=B, publication_status=publication, research_notes=timing)
        refs = [index, ref("frodesen-ballard"), ref("frodesen-obit")]
        if org == "wac":
            refs.append(ref("wac-context", context=True))
        claim = dict(key=key, person_id=pid, affiliation_key=key, claim_type="other_pre_oss_affiliation",
                     claim_text=statement, evidence_paraphrase=evidence, identity_match_assessment=ANNE,
                     temporal_assessment=timing, match_notes=ANNE, source_quality=B,
                     claim_confidence=conf, publication_status=publication, sources=refs)
        package.append((aff, claim))
    return package


def occupational(row, index, match):
    pid, _ = ROWS[row]
    date, code, category, page = ARMY[row]
    key = f"{P}row{row}-army"
    student = code == "992"
    timing = ("The date identifies the Army-entry observation, not when the activity began or ended. "
              "The sequence to OSS has not been established.")
    aff = dict(key=key, person_id=pid, role_title=category, occupation=None if student else category,
               relationship_type="student" if student else "unknown", start_date=date, end_date=date,
               date_precision="Army-entry observation only", pre_oss_temporal_basis="temporal_relation_uncertain",
               identity_confidence="high_confidence", claim_confidence="medium", source_quality=A,
               publication_status="publish_qualified", research_notes=timing)
    citations = [index, ref("army", f"Army entry dated {date}; identifier withheld"),
                 ref("tech", context=True), ref("codes", f"Code No. 30, physical p. {page}, code {code}")]
    claim = dict(key=key, person_id=pid, affiliation_key=key,
                 claim_type="other_pre_oss_affiliation" if student else "occupation",
                 claim_text=f"The Army entry dated {date} gives the civilian category {category}; no {'school' if student else 'employer'} is named.",
                 evidence_paraphrase=f"The field contains code {code}; the checked code list defines the group as {category}.",
                 identity_match_assessment=match, temporal_assessment=timing, match_notes=NOTES[row],
                 claim_confidence="medium", source_quality=A, publication_status="publish_qualified", sources=citations)
    return aff, claim


def build_bundle():
    affiliations, claims, updates, attempts = [], [], [], []
    leads = {8: ("fromme-obit", D), 15: ("army-roster", D), 37: ("fuchs-bridge", C), 46: ("fuger-uscg", A)}
    for row, (pid, name) in ROWS.items():
        box = 253 if row < 25 else 256 if row == 35 else 254
        index = ref("index", f"PDF p. 157, row {row}, Box {box}; protected identifier withheld", True)
        identity = "ambiguous" if row in AMBIGUOUS else None
        status = "needs_identity_review" if identity else "requires_archival_review"
        count, match, rejection, aliases = 1, None, None, None
        if row == 1:
            identity, status, match, count = "high_confidence", "requires_archival_review", ANNE, 4
            aliases = ["Anne Marie Frodesen", "Anne Marie Frodesen Murphy Steiner", "Anne Marie Steiner"]
            for aff, claim in anne_affiliations(index):
                affiliations.append(aff)
                claims.append(claim)
        if row in ARMY:
            match = "The original index and the official Army entry agree in name and nonshared private identifier."
            identity, count = "high_confidence", 4
            status = "requires_archival_review" if ARMY[row][1] == "992" else "occupation_only_found"
            aff, claim = occupational(row, index, match)
            affiliations.append(aff)
            claims.append(claim)
        if row in {18, 19}:
            identity, count = "high_confidence", 4
            match = "Exact indexed name and nonshared private Army identifier agree; no earlier employment claim is inferred from the bulk entry."
            status = "needs_temporal_review" if row == 18 else "requires_archival_review"
        if row in {30, 31, 34}:
            count += 1
        if row in {31, 34}:
            rejection = NOTES[row]
            match = NOTES[row]
        if row == 31:
            identity, status = "conflicting", "conflicting_sources"
        if row == 9:
            identity, count = "high_confidence", 4
            match = ("The archival study lists the exact unusual first name, middle initial and surname in OSS; "
                     "the Congressional Record corroborates the same full name in later civic life. "
                     "The library biography dates the company to the postwar period.")
            claims.append(dict(key=P + "fromson-identity", person_id=pid, claim_type="identity",
                               claim_text="An archival study identifies Howard A. Fromson among economists who served in the OSS.",
                               evidence_paraphrase="The study names Fromson in its account of OSS personnel. The latter institutional biographies do not date an employer before the war.",
                               identity_match_assessment=match, temporal_assessment="Wartime identity, not evidence of a job or school before OSS.",
                               match_notes=NOTES[row], claim_confidence="high", source_quality=C, publication_status="published",
                               sources=[index, ref("fromson-oss"), ref("fromson-library", context=True), ref("fromson-congress", context=True)]))
        if row in leads:
            key, quality = leads[row]
            count += 1
            rejection = NOTES[row]
            claims.append(dict(key=f"{P}row{row}-withheld", person_id=pid, claim_type="identity",
                               claim_text="A documentary lead remains below the publication threshold for this indexed entry.",
                               evidence_paraphrase=rejection, identity_match_assessment="The source does not independently resolve this claim for this index row.",
                               temporal_assessment="The candidate does not establish a dated earlier employer or assignment.",
                               match_notes="Private comparison only. Do not transfer the affiliation to the public profile.",
                               source_quality=quality, claim_confidence="low", publication_status="withheld_low_confidence",
                               sources=[ref(key)]))
        action = f"Examine Box {box} for corroborating identity and dated civilian employment or earlier wartime assignment. {NOTES[row]}"
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, name_variants=aliases, research_status=status,
                            manual_review_required=identity != "high_confidence", archival_review_priority=(
                                "critical" if row in AMBIGUOUS or row == 31 else "high"), next_action=action))
        variants = {7: " French Allied and resistance sources", 15: " Gerard J Frunzi Jr and 255th Infantry roster",
                    18: " exclude 1946 entry from earlier role", 31: " compare original nominal discrepancy",
                    34: " Nicholas Etikas as discovery only", 35: " Fuber and Huber kept separate",
                    40: " separate Carl from Karl", 41: " separate Karl from Carl", 46: " distinguish the junior in postwar records"}.get(row, "")
        attempts.append(dict(key=f"{P}row{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'PDF p. 157 row {row}, Box {box}: "{name}" with wartime, OSS, obituary and employment or occupation discovery; NARA/CIA/library context.{variants}',
                             query_variant_type="page_cohort_exact_official_and_occupation_discovery",
                             started_at="2026-11-29T00:13:00-05:00", completed_at="2026-11-29T00:19:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, candidate_sources_rejected=int(rejection is not None),
                             rejection_reasons=rejection, research_notes=NOTES[row] + " Search listings alone are not employment evidence.",
                             next_action=action, attempt_number=1, research_agent_version="before-oss-b1067-page157-v1"))
    return dict(bundle_version="batch-1067-page157-v1", reviewer="Before OSS page 157 records review",
                sources=sources(), organizations=ORGS, affiliations=affiliations, claims=claims, person_updates=updates,
                research_attempts=attempts)


if __name__ == "__main__":
    result = build_bundle()
    EvidenceBundle.model_validate(result)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
