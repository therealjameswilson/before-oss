"""Audited first reviews for the remaining 43 page-162 records."""
from __future__ import annotations

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source

OUTPUT = ROOT / "research/evidence-page162-gardell-garvey-review_batch-1072_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1072.csv"
P = "b1072p162-"
C = "C_reputable_contemporary_or_scholarly"
COHORT = """1|0a1b378d-9d12-5c59-a5f1-df1fd173872d|C R Gardell|261
2|fee8341c-cf7c-51c6-857c-4a51ffc662d4|Matthew Gardella|261
3|f558e545-f1de-59e7-b749-701468de4c4d|Alfred L Garden|261
4|53555e08-d96a-5fd5-8c24-adc213f8924b|Don S Garden|261
5|062787a6-d16f-561e-806e-9741c09c1b14|Jerome S Gardeski|261
6|f9bc7714-bb77-5d1d-b3dc-e6a0306e2042|Guiseppe Gardilin|261
7|92676f68-98c1-54fd-847b-4354dc3692bf|Louis Gardinale|261
8|e80f44c3-9028-5e8d-a066-55c526048e8c|Alice Gardiner|262
9|15ac43c2-fde9-51d9-9e32-47cc42e7182d|Elizabeth G Gardiner|262
10|b55cc035-6c77-5070-a520-854bdffb91be|George B Gardiner Jr.|262
11|a06a07d1-9d53-5c78-b934-0ab2359afd10|Helen Gardner|262
12|346a2414-3cae-546a-a845-3ed7523f73c6|James A Gardner|262
13|88dd7662-356f-505c-a8a5-c20624e9080f|James H Gardner|262
15|aca249c1-cc00-56dc-a1eb-4c97cf4b5a99|Lillian G Gardner|262
16|741bb459-f232-551a-b5d8-eb3686acdba9|Louis C Gardner|262
17|16138a8e-4c13-5ade-a277-5f7b9c2f8f9c|Louis G Gardner|262
18|54e7dc51-95d0-5a34-8dea-ee38dbad9dc9|Robert E Gardner|262
19|7189e63e-2cb2-5c7b-9794-397bb8d32e05|Ruth Gardner|262
20|3b30be16-26fa-542d-b3bd-1a5540758238|Francis M Garduluski|262
21|83721423-fa39-51b2-8b91-9f1ec3234269|Howard B Garey|262
22|dfd6edc5-ec6e-536a-b586-65901d148ea3|John Garfield|262
23|1b857533-d855-5c67-8b01-eb84d2bfabb8|Charles A Gargan|262
24|6eaa2c7b-d898-511b-b922-8157427f6ab4|Daniel A Garielson|262
25|85d8e00b-f187-5433-84b7-df80000df0b6|Howard M Garner|262
26|46d9ac76-cd9b-5233-a9f6-81438a73876e|Marcus C Garner|262
27|57f98b8b-8b3f-5ef3-895a-9a7d56ebb83d|John R Garnett|262
29|52c9c5ec-32b4-5c0c-9499-a7c22decbba7|Mary A Garofalo|262
30|5e1e0b4e-e06c-5510-bd5a-82e3f5aa611c|Francis Garonski|262
31|08b93288-0a5e-5979-bf7c-30fc1402a690|Henri Garoute|263
32|f9dbfa50-e94c-52c6-8079-32f18132e221|Louis W Garoutte|263
33|864db109-212b-56f5-b6a3-af7d724d6c4d|Louis F Garrard|263
34|f7cfc024-0f3f-51a8-b7b8-9d8d48283683|Carroll C Garretson|263
35|f623237e-0bd6-5948-8bd4-dfaae2dedb65|James M Garrett|263
36|4002009e-588d-57d4-83c8-074fb29e0334|H W Garrett Sr.|263
37|89d94b5d-22ff-5d74-8abe-3b8787467aa4|Frances A Garriques|263
38|15211cc4-32b2-5557-8dba-ea85a782bea8|Dorotha J Garrison|263
39|31d284c4-6a30-5ee8-8d9f-921eb52d9bff|John W Garrison|263
40|53644446-cdd2-52ef-90f0-5572b956d1f8|Thurman J Garrison|263
41|133514c5-1d2b-5dea-8746-53ae2f3bf32d|Robert E Garside|263
42|fa67f3f1-521b-56db-904b-b6e7b2581d99|James A Gartland|263
43|e3277ee7-f12f-5918-9a86-c0eaae65072d|Roger W Gartner|263
45|70ea1786-0bd7-5dff-85cf-9f0b3e1681d1|James A Garvey|263
46|914531f3-fe92-56a4-89ce-e057e461db4f|Thomas Garvey|263"""
ROWS = {int(n): (pid, name, box) for n, pid, name, box in
        (line.split("|") for line in COHORT.splitlines())}
VARIANTS = {
    1: "C. R. Gardell",
    6: "Giuseppe Gardilin",
    8: "Alice Gardiner",
    9: "Elizabeth G. Gardiner",
    10: "George B. Gardiner Jr",
    15: "Lillian G. Gardner",
    20: "Francis M Gardulski",
    21: "Howard B Carey",
    24: "Daniel A Garielson",
    27: "John R. Garnett",
    31: "Henri Félix Garoute",
    36: "H. W. Garrett Sr",
    37: "Frances A. Garriques",
    38: "Dorotha J. Garrison",
    42: "James A. Gartland",
    46: "Thomas C Garvey",
}
ARMY = {
    5: ("1942-11-04", "703", "aircraft-building occupation (not elsewhere classified)", 174),
    10: ("1944-04-25", "039", "professional occupation (not elsewhere classified)", 171),
    20: ("1943-03-02", "583", "mechanic or repair occupation (not elsewhere classified)", 175),
    25: ("1941-10-23", "170", "sales clerk", 171),
    41: ("1941-01-27", "105", "general office clerk", 171),
    42: ("1942-02-27", "057", "athlete, sports instructor, or sports official", 171),
}
ARMY_DECISIONS = [
    (2, "32d078e7-3bc0-5b14-8ad1-e5cc274179b2"),
    (5, "7e8553a8-b1d3-5645-8712-1d75ea0a820b"),
    (10, "4f7945a3-ce7c-5225-afd8-146aae22dd53"),
    (12, "f4ca84d9-41f0-5314-8008-7bf8f2104718"),
    (17, "4517de83-827b-54d8-812a-d8fb99867bcb"),
    (20, "50dfe48d-4f04-5cc2-a2e5-f532e9631960"),
    (21, "dbb15274-7293-5837-9941-2c0b761f846a"),
    (25, "a933b2fb-ff1e-5bd2-aeeb-ab4b4eaeb359"),
    (36, "2016550e-2008-5050-a2ec-85dd64cb0d49"),
    (40, "d8b97439-de74-5cf6-b19d-7b0c6c2ca92d"),
    (41, "56c487d1-aa34-5dab-8e54-4fde87ff0e64"),
    (42, "4ee9097c-8d09-5d2c-8808-a18c170df316"),
    (46, "2a587f1a-8081-5a42-89af-52d5c4be86df"),
]
MISMATCH = {2, 12, 17}
POSSIBLE_ARMY = {21, 36, 46}
IDENTITY_REVIEW = {1, 6, 8, 9, 11, 13, 15, 16, 18, 19, 21, 22, 23, 24, 26, 29,
                   30, 32, 33, 35, 36, 37, 38, 39, 43, 45, 46}
NOTES = {
    1: "The record gives only C and R. An expansion needs an independent wartime record; no employer is inferred.",
    2: "The Army candidate has materially different given names and surname despite the matching protected field. No occupation transferred.",
    3: "The L initial and exact surname Garden are needed to distinguish his file from Gardiner and Gardner records. No dated earlier organization was substantiated.",
    4: "Keep Don S. Garden distinct from Alfred L. Garden and from similar surnames; searches did not verify an earlier role.",
    5: "The Army category is the broad aircraft-building group. It names no manufacturer, plant or specialty.",
    6: "The original prints Guiseppe; Giuseppe is a search spelling only. Do not attach near-surname Italian records.",
    7: "The sergeant grade is an indexed wartime clue, not a dated previous unit or civilian occupation.",
    8: "Do not attach the career of an Alice Gardner or a later Gardiner namesake without an independent wartime match.",
    9: "The G initial and spelling Gardiner must be corroborated in a source naming an earlier role.",
    10: "The protected field, B initial and junior suffix agree. The 1944 occupation code is a broad professional category without an employer or specialty.",
    11: "Multiple Helen Gardner results lack the additional identifiers needed to connect a period job to this index row.",
    12: "The Army record at the indexed identifier has a materially different name. Do not infer unemployment or transfer a role.",
    13: "The H initial and second-lieutenant grade distinguish this row from James A. Gardner; no earlier wartime posting is established.",
    15: "Retain the G initial and keep other Lillian or Gardner records separate while examining the original folder.",
    16: "Louis C. Gardner and Louis G. Gardner are separately printed; do not attach the evidence or identifiers of either to the other.",
    17: "The Army name materially conflicts with the indexed G-initial record. The adjacent Louis C. entry is separate.",
    18: "The printed rank field holds a displaced protected identifier, not a military grade. No civilian role was substantiated.",
    19: "A common name without a middle initial needs independent confirmation before any institutional or employment record can be assigned.",
    20: "The roster and Army record both use Francis M. Gardulski; the index prints Garduluski. The Army code identifies a broad mechanic or repair group, not an employer. An amateur-radio directory is not an employment source.",
    21: "The original prints Garey. The Army reading Carey remains unconfirmed despite matching initials and the protected field. No category transferred.",
    22: "The index does not independently identify the actor of this name; no film career or employer was attached.",
    23: "Retain the A initial and review the original for another identifier; no dated earlier job was corroborated.",
    24: "Keep Garielson as printed; approximate matches to more common surnames do not establish an earlier employer.",
    25: "The Army code identifies the sales-clerk group. No company, store or merchandise is specified.",
    26: "The C initial does not settle the identity of a same-surname military or civilian lead.",
    27: "The roster and obituary converge on John Ryland Garnett, Navy service and OSS in North Africa. His 1936 Virginia degree is a student affiliation. The obituary's broad 1940s Agriculture employment date does not establish an earlier job.",
    29: "The A initial and original spelling are not enough to support a namesake's earlier role.",
    30: "Do not transfer the nearby Gardulski evidence to Francis Garonski; no corroborated workplace was found.",
    31: "French defense inventories and the museum's archive-based account identify Henri Félix Garoute in the OSS-linked Wi-Wi network. These sources document wartime identity and membership, not an earlier post or occupation.",
    32: "Garoutte is separately printed with the W initial and is not the French Garoute entry.",
    33: "Keep both the F initial and the original surname. Similar Garrard military results did not identify a pre-OSS unit.",
    34: "The captain grade helps narrow the case but does not establish a prior branch, transfer or occupation.",
    35: "Require a second archival match before associating a same-name Garrett and an earlier role with the indexed M initial.",
    36: "The Army candidate places the W and H elements in a different order. The senior suffix alone does not resolve the initial sequence; no occupational category assigned.",
    37: "Keep the A initial and exact surname; no independently identified earlier role was substantiated.",
    38: "The original prints Dorotha. Do not use nearby Dorothy results to change the name or attach an earlier workplace.",
    39: "Retain the W initial and do not transfer Army evidence from Thurman J. Garrison.",
    40: "The exact name and protected identifier agree; Army code 999 does not establish employment, an occupation or unemployment.",
    41: "The Army code identifies a general office-clerk category with no named employer or department.",
    42: "The Army category includes athletes, sports instructors and officials. It gives no team, school, employer or specific sport.",
    43: "The W initial and exact surname are retained; unrelated official-domain hits do not establish a prior role.",
    45: "The indexed technician grade is not an earlier occupation; do not attach the Army lead for Thomas Garvey.",
    46: "The Army lead adds a C initial absent from the index. The common-name case did not acquire a second distinguishing clue; no Army occupation was assigned.",
}


def ref(slug, locator=None, context=False):
    return dict(source_key=P + slug, locator_override=locator,
                support_type="context_only" if context else "supports")


def sources():
    items = [dict(base, key=P + slug, locator=loc, access_date="2026-11-29")
             for base, slug, loc in zip(official_sources(), ("index", "army", "tech", "codes"), (
               "PDF p. 162, names and ranks checked against the rendered source",
               "ASNEF.FIN.DAT; bounded private identifier comparison",
               "PDF pp. 44–46; name, date and civilian occupation fields",
               "PDF pp. 171 and 174–175; checked full three-digit codes",
             ), strict=True)]
    items[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 261–263",
                    rights_notes="Protected identifiers withheld.")
    extras = [
        ("directory", "https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full",
         "OSS Personnel Directory, Mediterranean Theater", "Office of Strategic Services",
         "Hoover Institution Library & Archives Digital Collections", "1944",
         "Physical PDF p. 7, entry 204 Francis M. Gardulski and entry 205 John Ryland Garnett", A),
        ("garnett-obit", "https://www.washingtonpost.com/archive/local/2000/02/13/john-ryland-garnett-84/3ed3b1e5-ed14-440d-8c13-9dff4613d4ce/",
         "John Ryland Garnett, 84", "The Washington Post", "The Washington Post", "2000-02-13",
         "Biographical paragraphs on 1936 University of Virginia degree, Navy and OSS in North Africa", C),
        ("french-network", "https://museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/196.pdf",
         "Dossiers des agents des réseaux", "Service historique de la Défense",
         "Service historique de la Défense; access copy, Musée de la Résistance en ligne", None,
         "GR 28 P 4 395 / 124, individual Henri Garoute dossier; cross-reference GR 16 P 244351", A),
        ("french-index", "https://museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_G.pdf",
         "Dossiers individuels de résistants, inventaire GR 16 P, lettre G", "Service historique de la Défense",
         "Service historique de la Défense; access copy, Musée de la Résistance en ligne", None,
         "Physical PDF p. 144, GR 16 P 244351, Henri Félix Garoute", A),
        ("museum", "https://museedelaresistanceenligne.org/media11552-Dossier-de-demande-du-titre-de-dport-rsistant-de-Jean-Giovanangeli",
         "Dossier de demande du titre de déporté résistant de Jean Giovanangeli", "Musée de la Résistance en ligne",
         "Musée de la Résistance en ligne", None,
         "Contexte historique, December 1943 account; names Henri Garoute and the Wi-Wi network's OSS affiliation", B),
    ]
    items.extend(dict(source(P + slug, *fields), access_date="2026-11-29") for slug, *fields in extras)
    return items


STANDARD_ARMY_MATCH = "The full printed name and nonshared protected identifier agree with the Army entry."
GARDUL_MATCH = ("The index prints Francis M. Garduluski. The Army record at the nonshared protected identifier "
               "and the separately dated wartime OSS roster both identify Francis M. Gardulski with the same initials. "
               "The spelling difference is retained as a documented variant, not rewritten in the original row.")
GARNETT_MATCH = ("The index gives John R. Garnett and a lieutenant grade. The OSS directory records John Ryland Garnett "
                 "as a naval ensign in Algiers; the obituary independently corroborates the uncommon full name, Navy service and OSS in North Africa. "
                 "The grades come from different records and are not treated as contemporaneous.")
GAROUTE_MATCH = ("The index gives Henri Garoute with a French note. The official dossier inventory links the exact uncommon name "
                 "to the Henri Félix Garoute resistance record. The museum's archive-based exhibit names Henri Garoute in the same "
                 "OSS-linked Wi-Wi network during the war. These independent clues support the identity, not a dated pre-OSS role.")


def claim(affiliation, text, paraphrase, match, timing, refs, kind):
    return dict(key=affiliation["key"], person_id=affiliation["person_id"], affiliation_key=affiliation["key"],
                claim_type=kind, claim_text=text, evidence_paraphrase=paraphrase, identity_match_assessment=match,
                temporal_assessment=timing, source_quality=affiliation["source_quality"],
                claim_confidence=affiliation["claim_confidence"], publication_status=affiliation["publication_status"],
                match_notes=match, sources=refs)


def army_observation(row, pid, idx, match):
    when, code, label, page = ARMY[row]
    timing = "This is the Army-entry observation date, not an established tenure or transfer date. The entry names no employer."
    aff = dict(key=f"{P}{row}-army", person_id=pid, role_title=label, occupation=label,
               relationship_type="unknown", start_date=when, end_date=when,
               date_precision="Army-entry observation only", pre_oss_temporal_basis="temporal_relation_uncertain",
               identity_confidence="high_confidence", claim_confidence="medium", source_quality=A,
               publication_status="publish_qualified", research_notes=timing)
    refs = [idx, ref("army", f"Dated entry {when}; protected identifier withheld"),
            ref("tech", context=True), ref("codes", f"Code No. 30, physical p. {page}, code {code}")]
    if row == 20:
        refs.append(ref("directory", "Physical PDF p. 7, entry 204; identity corroboration", True))
    return aff, claim(aff, f"The Army entry dated {when} records the civilian category {label}.",
                      f"The full code {code} is the cited civilian occupation group. No named employer is present.",
                      match, timing, refs, "occupation")


def garnett(pid, idx):
    common = dict(person_id=pid, source_quality=C, identity_confidence="high_confidence")
    student_timing = "The article dates his degree to 1936, not the whole period of attendance. A degree does not establish employment."
    student = dict(common, key=P + "garnett-uva", organization_key="uva", organization_name_as_found="University of Virginia",
                   role_title="student of French", relationship_type="student", end_date="1936", date_precision="Degree year",
                   city="Charlottesville", state_or_region="Virginia", country="United States", pre_oss_temporal_basis="documented_prewar",
                   claim_confidence="high", publication_status="published", research_notes=student_timing)
    student_fact = claim(student, "Garnett earned a bachelor's degree in French at the University of Virginia in 1936.",
                         "The obituary specifies the university, field and graduation year.", GARNETT_MATCH,
                         student_timing, [idx, ref("garnett-obit"), ref("directory", context=True)], "other_pre_oss_affiliation")
    navy_timing = "The sources document wartime Navy service and an OSS assignment in North Africa. They do not give the first Navy posting or a dated transfer into OSS."
    navy = dict(common, key=P + "garnett-navy", organization_key="navy", organization_name_as_found="Navy",
                role_title="wartime Navy officer (entry sequence unverified)", relationship_type="military_assignment",
                date_precision="World War II; Navy and OSS entry dates not stated", country="United States",
                pre_oss_temporal_basis="temporal_relation_uncertain", claim_confidence="high",
                publication_status="publish_qualified", research_notes=navy_timing)
    navy_fact = claim(navy, "Garnett joined the Navy during World War II and served with OSS in North Africa.",
                      "The obituary identifies Navy and OSS service. The wartime directory lists his ensign grade at Algiers.",
                      GARNETT_MATCH, navy_timing, [idx, ref("garnett-obit"), ref("directory")], "other_pre_oss_affiliation")
    return (student, navy), (student_fact, navy_fact)


def garoute(pid, idx):
    return dict(key=P + "garoute-identity", person_id=pid, claim_type="identity",
                claim_text="French records identify Henri Félix Garoute; an archive-based museum account names Henri Garoute in the OSS-linked Wi-Wi network by December 1943.",
                evidence_paraphrase="The defense inventories cross-reference the named individual dossier and resistance file. The museum supplies dated wartime context.",
                identity_match_assessment=GAROUTE_MATCH, match_notes=GAROUTE_MATCH,
                temporal_assessment="Wartime membership is corroborated, but the date of joining, civilian work and any preceding military assignment are not established.",
                source_quality=B, claim_confidence="high", publication_status="published",
                sources=[idx, ref("french-network"), ref("french-index"), ref("museum")])


def build_bundle():
    affiliations, claims, updates, attempts = [], [], [], []
    for row, (pid, name, box) in ROWS.items():
        idx = ref("index", f"PDF p. 162, row {row}, Box {box}; protected fields withheld", True)
        note = NOTES[row]
        identity = "ambiguous" if row in IDENTITY_REVIEW else None
        status = "needs_identity_review" if identity else "requires_archival_review"
        match, reviewed, reject, changes = None, 1, None, {}
        if row in ARMY:
            identity, status = "high_confidence", "occupation_only_found"
            match = GARDUL_MATCH if row == 20 else STANDARD_ARMY_MATCH
            aff, fact = army_observation(row, pid, idx, match)
            affiliations.append(aff)
            claims.append(fact)
            reviewed = 5 if row == 20 else 4
            if row == 20:
                changes["name_variants"] = ["Francis M. Gardulski"]
        elif row in MISMATCH:
            identity, status, match, reviewed, reject = "conflicting", "conflicting_sources", note, 2, note
        elif row in POSSIBLE_ARMY:
            match, reviewed, reject = note, 2, note
        elif row == 40:
            identity, match, reviewed = "high_confidence", STANDARD_ARMY_MATCH, 2
        elif row == 27:
            roles, facts = garnett(pid, idx)
            affiliations.extend(roles)
            claims.extend(facts)
            identity, match, reviewed = "high_confidence", GARNETT_MATCH, 3
            reject = "Agriculture work is dated only to the 1940s, not demonstrably before wartime service."
            changes.update(name_variants=["John Ryland Garnett"], personnel_category="commissioned_naval_officer",
                           commissioned_officer=True)
        elif row == 31:
            claims.append(garoute(pid, idx))
            identity, match, reviewed = "high_confidence", GAROUTE_MATCH, 4
            changes["name_variants"] = ["Henri Félix Garoute"]
        if row in {1, 6, 8, 12, 13, 16, 18, 22, 24, 29, 30, 32, 35, 38, 39, 43, 45} and not reject:
            reject = note
        action = f"Check Box {box} for a dated predecessor, named employer, or a corroborating identifier. {note}"
        if row == 27:
            action = "Compare Box 262 and the wartime directory's board reference (p. 12, item XII). Look for a dated Navy assignment and civilian workplace before the OSS posting."
        if row == 31:
            action = "Compare Box 263 with the French individual and resistance dossiers (GR 28 P 4 395 / 124; GR 16 P 244351). Seek the dates of civilian employment or a preceding assignment, not another member's chronology."
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, research_status=status,
                            archival_review_priority="critical" if row in MISMATCH | IDENTITY_REVIEW else "high",
                            manual_review_required=identity not in {"confirmed", "high_confidence"}, next_action=action,
                            **changes))
        alias = VARIANTS.get(row, name)
        attempts.append(dict(key=f"{P}row{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=(f'PDF p. 162 row {row}, Box {box}: "{name}" with OSS, wartime, occupation, employment and biography; '
                                         f'"{alias}" with archives.gov, CIA Reading Room, loc.gov and GovInfo domains.'),
                             query_variant_type="page_cohort_exact_official_and_occupation_discovery",
                             started_at="2026-11-29T01:44:05-05:00", completed_at="2026-11-29T01:49:30-05:00",
                             outcome="source_reviewed", sources_reviewed=reviewed, candidate_sources_rejected=int(reject is not None),
                             rejection_reasons=reject, research_notes=note + " Search listings alone are not evidence.",
                             next_action=action, attempt_number=1, research_agent_version="before-oss-b1072-page162-v1"))
    organizations = [
        dict(key="uva", organization_id="f3baa7be-ba28-5bc2-b57d-0681447132d4", canonical_name="University of Virginia",
             historical_name="University of Virginia", aliases=["UVA"], organization_type="university", sector="academia_and_research",
             city="Charlottesville", state_or_region="Virginia", country="United States",
             normalization_notes="Modeled as student attendance, never as employment."),
        dict(key="navy", organization_id="3960fa8e-a551-56cf-8305-b2b9e4961b9d", canonical_name="United States Navy",
             historical_name="United States Navy", aliases=["U.S. Navy", "Navy"], organization_type="military service", sector="military",
             country="United States", active_dates="1794-present",
             normalization_notes="Existing canonical organization reused; the source wording Navy is preserved on the affiliation."),
    ]
    return dict(bundle_version="batch-1072-page162-v1", reviewer="Before OSS page 162 records review",
                sources=sources(), organizations=organizations, affiliations=affiliations, claims=claims,
                person_updates=updates, research_attempts=attempts)


def write_decisions():
    with DECISIONS.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for row, cid in ARMY_DECISIONS:
            status = "conflicting" if row in MISMATCH else "plausible" if row in POSSIBLE_ARMY else "accepted"
            writer.writerow(("candidate_match", cid, status, f"PDF page 162 row {row}. " + NOTES[row],
                             "Before OSS page 162 reviewer", "army-page162-v1"))


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_decisions()
