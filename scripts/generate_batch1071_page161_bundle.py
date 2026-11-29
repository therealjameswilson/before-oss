"""Page 161 first reviews, with the two earlier outcomes preserved."""
from __future__ import annotations

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, ROOT, source

OUTPUT = ROOT / "research/evidence-page161-gallovich-gardallin-review_batch-1071_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1071.csv"
P = "b1071p161-"
C = "C_reputable_contemporary_or_scholarly"
COHORT = """1|d70958ba-bcd6-57bd-95cf-f15553505d96|Elmer Gallovich|260
2|f15d89f3-1972-5026-907c-c5781a5cf403|Donald H Galloway|260
3|62ab3ee4-1e89-5175-a60d-84f9dd8a7db1|Gordon H Galloway|260
4|2603c5dc-e0aa-50be-b63b-314676fb69a8|John C Galloway|260
5|9a2d6471-aa15-5c4c-83f2-ff804d71c0af|John C Galloway Jr.|260
6|b71c6b84-8071-5d6b-a2af-0087cbeae938|Nina Gallucci|260
7|c844fcc4-5fa1-5269-a984-e84bcfbdaa1e|Sameal Gallucci|260
8|eabd2ee9-5ad2-5a78-90db-738c436a6a3d|James T Galluzi|260
9|b6d7b4de-72c1-5482-87e9-a3b750ad74c2|Harry T Galor|260
10|51e9df59-3326-57c0-8266-3475cb53a929|John O Galor|260
11|21407faf-7f31-5531-851c-0bc811466fdd|Stephen K Galpin|260
12|561b8f5a-df0d-5b17-981a-af7e3f740353|John A Galski|260
13|ecdad699-402b-515d-ba3e-ed9b89f6213e|Mary M Galt|260
14|310096c9-6132-55b3-b65b-54d6c05c674f|Anton Galun|260
15|881d9a16-3157-526a-8136-636af1ef99be|Toney G Galvan|260
16|bf636e7b-e88f-5137-b667-5a6cee038aae|Tony A Galvan|260
17|c3c85cfd-1f04-5031-9e32-a58e9915be2a|Margaret Galvin|260
18|36e91407-e7fb-5bd3-914d-67e8fd03fd6e|Mary E Galvin|260
19|dc71836a-32b4-51ae-8086-edb6edd501e2|Vincent G Galvin|260
20|0f2edeb2-d452-5b6a-a854-8123ad3b9151|Ann I Gamber|260
21|1abccab2-2584-5b53-a48a-d104f58311d9|James P Gambill|260
22|aa0fc6c1-c79f-56e5-a27c-6466098fa27d|Jamese C Gambill|260
23|cfd46bef-521c-5e36-999c-3b6d81ba1f11|Ralph M Gamble|261
25|eafb47ca-8dea-5551-a9f3-3617163d758b|Edward W Gamble Jr.|261
26|67687b84-fad3-5929-a228-b79df5d47472|David J Gandelman|261
27|9c52501a-8e7d-51cf-8c29-ebd18aee7f65|Julius Gang|261
28|eff5eb23-8d6f-52cf-824f-5c427bbf46c9|Edward R Gann|261
29|4cc596b4-284f-548e-89e9-6d5ca8a36d46|David Gannon|261
31|73a91035-f452-5fbd-b844-2dac917492f0|Raymond M Ganoe|261
32|62cde6a4-4c00-50ea-bab5-e8045e11f0c2|James G Ganoss|261
33|02ac904b-15b5-5f12-88d0-08eecb11e4d5|Glen A Ganow|261
34|2934eb7b-b096-5258-9e80-05b0131ba23c|H C Gantz|261
35|a187f552-1330-52cd-b51a-1c614a4d9504|Faust Garaffa|261
36|cecedf54-95ea-522e-8caa-ef66414dcc8b|B S Garat de Nedd|261
37|e506ac87-e403-5f9e-854a-e1dfed53fb39|Edward E Garber|261
38|9bc7eae4-da50-5625-b3de-2ee2d9a059c2|Siegfriede Garbuny|261
39|cece20c3-4e96-548a-b1d0-572bcd8a4e7f|Elaine G Garceau|261
40|870b6405-9bda-52d8-a7b6-5185fd5a978e|Irving G Garcelon|261
41|62cccaad-3e5d-5fc6-8350-49a59ece0bcd|Leopoldo Garcia|261
42|8fb53dda-8072-5fc5-b176-860e8d1f4571|Oscar M Garcia|261
43|b4188dfb-c1e2-5429-818e-bb4470bfc7db|Solomon S Garcia|261
44|133e4963-22ff-5d4e-b28d-fae561b25e3f|Hilda Gard|261
45|be076c5a-d787-592e-a998-b0e44a2fb445|Richard A Gard|261
46|29b7da33-d497-5377-a557-045cf69dc929|Joseph Gardallin|261"""
ROWS = {int(n): (pid, name, box) for n, pid, name, box in
        (line.split("|") for line in COHORT.splitlines())}
VARIANTS = {
    4: "John C. Galloway",
    5: "John C. Galloway Jr.",
    7: "Samuel Gallucci",
    8: "James T Gallucci",
    14: "Anton Galún",
    15: "Toney Galvan",
    16: "Tony A. Galvan",
    20: "Ann I. Gamber",
    22: "James C Gambill",
    25: "Edward W Gamble",
    26: "David J Gundelman",
    34: "H. C. Gantz",
    36: "Garat de Nedd",
    38: "Siegfried Garbuny",
    40: "Irving G. Garcelon",
    46: "Joseph Gardalin",
}
ARMY = {
    12: ("1943-06-04", "992", "student", 304),
    19: ("1942-12-07", "001", "accounting or auditing occupation", 170),
    23: ("1942-04-21", "128", "mail carrier", 171),
    31: ("1942-01-31", "678", "machine-shop or related occupation", 174),
    32: ("1942-11-27", "222", "bell attendant or related occupation", 172),
    42: ("1942-08-15", "103", "checker (clerical and related group)", 171),
}
ARMY_DECISIONS = [
    (1, "9ad98d41-0228-57ee-bc69-baca9a15aa57"),
    (3, "3642dd45-c3f3-5dd5-bd9d-1b8463253b07"),
    (7, "ce74fa8e-3353-5b13-9bb0-1dcc9fc0d6bd"),
    (12, "7db0053d-0916-54ab-88b9-8823d81bd83c"),
    (19, "f4773c16-d7be-5feb-ae97-8fe147516666"),
    (23, "23a4a10e-11b3-5450-a85d-9565b5f7cd81"),
    (26, "ebe9d77f-67b1-5468-8f39-69d1b391f7c1"),
    (27, "0bd1ba9b-a09b-5956-84cc-4fa8dfbda0b6"),
    (31, "2cb2df1b-dfdc-500e-85d3-c83665580373"),
    (32, "b91da91b-bb72-5726-8da1-b5c3bf3a5a30"),
    (38, "a9aa2632-4a44-5632-bc6f-1bde9421cda3"),
    (42, "1bfb63c9-9a2f-5236-8963-3b969403861c"),
]
MISMATCH = {1, 3, 27}
POSSIBLE_ARMY = {7, 26}
IDENTITY_REVIEW = {4, 5, 6, 7, 8, 9, 10, 13, 15, 16, 17, 18, 20, 21, 22, 25, 26, 28, 29, 34,
                   36, 37, 39, 40, 41, 43, 44, 45}
NOTES = {
    1: "The Army record at the protected field has a materially different name. No occupation transferred.",
    2: "Later material about Colonel Donald H. Galloway does not independently connect the indexed filing to a dated pre-OSS post. Check military rosters and the personnel folder.",
    3: "The Army name materially conflicts with the index. No occupational or unit evidence transferred.",
    4: "The index lists a second lieutenant. The adjacent junior-suffix filing lacks a printed rank; do not combine the two.",
    5: "The index explicitly gives the junior suffix; the adjacent same-box John C. Galloway lacks it. No evidence was shared between the filings.",
    6: "The printed Nina name was retained. Similar Gallucci records do not connect a prior institution or job to this filing.",
    7: "The original prints Sameal. The Army entry renders the first name differently. Samuel is a search variant only; no Army occupation transferred without corroboration.",
    8: "The index prints Galluzi; Gallucci is only a search variant. Similar names and an initial are insufficient to assign a role.",
    9: "Retain the T initial and compare the separately indexed John O. Galor. No documentary identity bridge or workplace was established.",
    10: "Retain the O initial; the Harry T. Galor row in the same box is separate.",
    11: "A social-register lead is not a dated record of pre-OSS employment or evidence of the wartime identity.",
    12: "The date is an Army entry and the civilian category is student. There is no named institution or established academic tenure.",
    13: "Retain the M initial; name resemblance alone does not identify an employer, government office or institution.",
    14: "The archive-based study names Galun in the ten-person cohort selected at a British prison camp and posted temporarily to the Royal Yugoslav Guard Battalion before entering OSS. No earlier civilian employer is identified.",
    15: "The given name is Toney and the middle initial is G; Tony A. Galvan is separately indexed.",
    16: "The given name is Tony and middle initial is A; Toney G. Galvan is separately indexed.",
    17: "Name-only results are not reliable identification of a pre-OSS post, employer, or the adjacent Galvin profiles.",
    18: "The E initial is part of the search key. No result with a date and sufficient independently corroborated identity was accepted.",
    19: "The code covers accounting and auditing, but no employer, appointment, or professional credential was identified.",
    20: "Retain the I initial. Check the original for a date and another corroborating clue before attaching a same-name workplace.",
    21: "The P initial and printed given name distinguish this record from Jamese C. Gambill; no evidence was shared between them.",
    22: "The original prints Jamese; James is a variant search only. Do not merge this file or its evidence with James P. Gambill.",
    23: "The Army record gives the civilian occupation mail carrier, not a specific post office or employer. The indexed staff-sergeant rank is not the civilian role.",
    25: "The suffix, middle initial and colonel rank are needed to distinguish this filing; no posting was corroborated solely from same-surname military references.",
    26: "The printed name is Gandelman and the Army entry reads Gundelman. Preserve the original and do not assign the Army category until another identifier supports the match.",
    27: "The Army name is materially different. Compare the original record and do not transfer any occupation.",
    28: "A first-lieutenant index grade does not establish an earlier posting; preserve the R initial while comparing same-name leads.",
    29: "No middle initial is printed. The name alone cannot tie a dated earlier affiliation to the OSS record.",
    31: "The Army category names a machine-shop or related occupation, not a company, individual shop, or particular trade.",
    32: "The Army category covers bell attendants and related occupations. No hotel, employer or place of work is specified.",
    33: "Neither the biography search nor official-domain discovery established a dated role and corroborating identity.",
    34: "The original gives two initials and a major grade; aggressive expansion of the initials could attach a namesake's service.",
    35: "The name is distinctive but the dated links retrieved do not establish that a given role belongs to this filing.",
    36: "Preserve both initials, the complete surname and the French note. The abbreviated index grade does not establish an earlier unit.",
    37: "Same-name materials after the war do not establish that the earlier employment belonged to the person indexed with the E initial.",
    38: "The Army and the contemporary paper use forms of Siegfried, while the printed index has Siegfriede. His obituary links Army and OSS service and expressly documents earlier postdoctoral work at Columbia University, without a faculty appointment or employment claim.",
    39: "The original G initial remains necessary to disambiguate civil leads. No dated earlier employer was corroborated.",
    40: "Preserve both initials and the indexed captain grade; neither establishes an earlier unit or civilian job.",
    41: "The indexed name lacks a middle initial. Career leads do not meet the two-corroborator rule for a common name.",
    42: "The Army entry gives the broad civilian checker category. It does not identify the industry, workplace, or previous posting.",
    43: "No surname-only role can be attached to Solomon S. Garcia; retain his full indexed name and look for an independent wartime identifier.",
    44: "Earlier work or study was not tied to a wartime identity from the sources reviewed. Keep separate from Richard A. Gard.",
    45: "Later publications by Richard A. Gard do not identify an earlier workplace or independently connect the scholarly namesake to this personnel entry.",
    46: "Preserve the printed double-l surname. The similar Gardalin spelling is a search variant only; no employment inferred.",
}

def ref(slug, locator=None, context=False):
    return dict(source_key=P + slug, locator_override=locator,
                support_type="context_only" if context else "supports")


def sources():
    records = [dict(base, key=P + slug, locator=loc, access_date="2026-11-29")
               for base, slug, loc in zip(official_sources(), ("index", "army", "tech", "codes"), (
                   "PDF p. 161, name and rank columns verified against original render",
                   "ASNEF.FIN.DAT; reviewed Army-entry observations only",
                   "PDF pp. 44–46; original name, date and occupation fields",
                   "PDF pp. 170–172, 174 and 304; full three-digit groups",
               ), strict=True)]
    records[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 260–261",
                      rights_notes="Protected identifiers withheld.")
    extras = [
        ("torkar", "https://zdjp.si/wp-content/uploads/2015/08/Acta-Histriae_20_2012_4_TORKAR.pdf",
         "Delovanje jugoslovanskih sekcij ameriške obveščevalne službe OSS v severni Afriki in južni Italiji",
         "Blaž Torkar", "Acta Histriae, vol. 20, no. 4", "2012",
         "Printed pp. 819–820, note 35 cites NARA RG 226 E 144, Box 97, folder 107, July 16, 1943", C),
        ("garbuny", "https://www.washingtonpost.com/archive/local/1997/10/13/john-j-grady-rental-firm-founder-dies/08023704-fa10-4f88-9a51-7d9b4bcc01f7/",
         "John J. Grady, Rental Firm Founder, Dies (includes Siegfried Garbuny obituary)", "The Washington Post",
         "The Washington Post", "1997-10-13",
         "Siegfried Garbuny subsection; prewar postdoctoral work after 1938 immigration, then wartime Army and OSS service", C),
        ("herald", "https://bloximages.newyork1.vip.townnews.com/postandcourier.com/content/tncms/assets/v3/editorial/2/9a/29ac25d4-9087-11ee-9953-0724d561d315/656a4179b1e20.pdf.pdf",
         "Daily Herald (published as The Spartanburg Herald), June 19, 1943", "Daily Herald",
         "Spartanburg Herald; preserved by The Post and Courier", "1943-06-19",
         "Printed p. 8; German-born Camp Croft personnel list uses Sigfried Garbuny", C),
        ("hearing", None, "Strategy and Tactics of World Communism, Part 8: Second Session on Strategy and Tactics of World Communism",
         "U.S. Senate Internal Security Subcommittee", "U.S. Government Printing Office", "1954",
         "Printed pp. 172–173; Siegfried Garbuny testimony, academic economics and OSS service", A),
    ]
    records.extend(dict(source(P + slug, *params), access_date="2026-11-29")
                   for slug, *params in extras)
    records[-1]["archival_identifier"] = "83rd Congress, 2nd session, Part 8, May 18 and 27, 1954; GPO 47769; pp. 172–173"
    return records


def claim(aff, text, paraphrase, match, timing, refs, kind=None):
    return dict(key=aff["key"], person_id=aff["person_id"], affiliation_key=aff["key"],
                claim_type=kind or ("occupation" if aff.get("occupation") else "other_pre_oss_affiliation"),
                claim_text=text, evidence_paraphrase=paraphrase, identity_match_assessment=match,
                temporal_assessment=timing, source_quality=aff["source_quality"],
                claim_confidence=aff["claim_confidence"], publication_status=aff["publication_status"],
                match_notes=match, sources=refs)


def army_observation(row, pid, index, match):
    when, code, label, page = ARMY[row]
    student = code == "992"
    timing = "This is the date of the Army-entry observation, not the actual tenure or an established date of transfer to OSS."
    aff = dict(key=f"{P}{row}-army", person_id=pid, role_title=label, occupation=None if student else label,
               relationship_type="student" if student else "unknown", start_date=when, end_date=when,
               date_precision="Army-entry observation only", pre_oss_temporal_basis="temporal_relation_uncertain",
               identity_confidence="high_confidence", claim_confidence="medium", source_quality=A,
               publication_status="publish_qualified", research_notes=timing)
    return aff, claim(aff, f"The Army entry dated {when} records the civilian category {label}; no {'school' if student else 'employer'} is named.",
                      f"The complete code {code} identifies this civilian category.",
                      match, timing, [index, ref("army", f"Dated entry {when}; protected identifier withheld"),
                                       ref("tech", context=True), ref("codes", f"Code No. 30, physical p. {page}, code {code}")])


def external_affiliation(row, pid, index):
    if row == 14:
        match = ("The exact uncommon full name appears in a named group of OSS recruits, with a dated selection, temporary posting and later training sequence. "
                 "The original index has only one Anton Galun. The historical study identifies the underlying OSS transfer record.")
        timing = "After selection in 1943 and before the cohort's August 7 departure for OSS training. The exact beginning and end of each individual's posting are not established."
        evidence = ("The same named cohort was temporarily sent to the Royal Yugoslav Guard Battalion after selection from British captivity, "
                    "then entered OSS with the permission of the Yugoslav government-in-exile.")
        aff = dict(key=P + "galun-guard", person_id=pid, organization_key="royal-guard",
                   organization_name_as_found="Jugoslovanski kraljevi gardni bataljon", role_title="temporary battalion assignment",
                   relationship_type="military_assignment", date_precision="1943; before the August 7 departure for training",
                   immediate_pre_oss=True, pre_oss_temporal_basis="strongly_date_bounded",
                   identity_confidence="high_confidence", claim_confidence="high", source_quality=C,
                   publication_status="published", research_notes=timing)
        fact = claim(aff, "Anton Galun was temporarily posted to the Royal Yugoslav Guard Battalion before entering OSS in 1943.",
                     evidence, match, timing, [index, ref("torkar")], kind="immediate_pre_oss_affiliation")
    else:
        match = ("The protected identifier and rare Garbuny name agree with the Army entry, which uses Siegfried, not the index's Siegfriede. "
                 "A contemporary Army-context newspaper uses Sigfried. The obituary and his Senate testimony independently connect the economist to OSS.")
        timing = "The obituary places the postdoctoral work after 1938 immigration and before the wartime Army/OSS account. It supplies no appointment dates, salary or endpoint."
        evidence = "The obituary expressly places his postdoctoral economics work at Columbia after his 1938 move to the United States."
        aff = dict(key=P + "garbuny-columbia", person_id=pid, organization_key="columbia",
                   organization_name_as_found="Columbia University", role_title="postdoctoral work in economics", occupation=None,
                   relationship_type="professional_affiliation", city="New York", state_or_region="New York", country="United States",
                   date_precision="After 1938; exact research dates not given", pre_oss_temporal_basis="documented_prewar",
                   identity_confidence="high_confidence", claim_confidence="high", source_quality=C,
                   publication_status="published", research_notes=timing)
        fact = claim(aff, "Siegfried Garbuny did postdoctoral economics work at Columbia University after coming to the United States in 1938.",
                     evidence, match, timing, [index, ref("garbuny"), ref("army", "February 25, 1943; protected identifier withheld", True),
                                              ref("herald", context=True), ref("hearing", context=True)])
    return aff, fact, match


def build_bundle():
    affiliations, claims, updates, attempts = [], [], [], []
    for row, (pid, name, box) in ROWS.items():
        idx = ref("index", f"PDF p. 161, row {row}, Box {box}; protected identifiers withheld", True)
        note = NOTES[row]
        identity = "ambiguous" if row in IDENTITY_REVIEW else None
        status = "needs_identity_review" if identity else "requires_archival_review"
        match, reviewed, rejection, update = None, 1, None, {}
        if row in ARMY:
            identity = "high_confidence"
            match = "The exact name and nonshared protected identifier agree between the original index and the dated Army entry."
            aff, fact = army_observation(row, pid, idx, match)
            affiliations.append(aff)
            claims.append(fact)
            reviewed = 4
            if row != 12:
                status = "occupation_only_found"
        elif row in MISMATCH:
            identity, status, match, reviewed, rejection = "conflicting", "conflicting_sources", note, 2, note
        elif row in POSSIBLE_ARMY:
            match, reviewed, rejection = note, 2, note
        elif row in {14, 38}:
            aff, fact, match = external_affiliation(row, pid, idx)
            affiliations.append(aff)
            claims.append(fact)
            identity, reviewed = "high_confidence", 2 if row == 14 else 5
            if row == 38:
                update["name_variants"] = ["Siegfried Garbuny", "Sigfried Garbuny"]
        if row in {2, 4, 5, 8, 9, 10, 11, 15, 16, 17, 22, 25, 37, 41, 45, 46}:
            rejection = note
        action = f"Check Box {box} for a dated earlier affiliation or civilian job and an independent identity clue. {note}"
        if row == 14:
            action = "Compare Box 260 with the July 16, 1943 movement record in NARA RG 226 Entry 144. Seek a prior civilian occupation; no civilian employer is yet identified."
        if row == 38:
            action = "Check Box 261 and Columbia calendars or personnel files to date the postdoctoral affiliation and establish whether the university employed him."
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, research_status=status,
                            archival_review_priority="critical" if row in MISMATCH | IDENTITY_REVIEW else "high",
                            manual_review_required=identity not in {"confirmed", "high_confidence"},
                            next_action=action, **update))
        alias = VARIANTS.get(row, name)
        attempts.append(dict(key=f"{P}row{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=(f'PDF p. 161 row {row}, Box {box}: "{name}" with OSS, wartime, occupation, employment and biography; '
                                         f'"{alias}" with archives.gov, CIA Reading Room, loc.gov and GovInfo domains; follow-up on plausible documentary leads.'),
                             query_variant_type="page_cohort_exact_official_and_occupation_discovery",
                             started_at="2026-11-29T01:28:00-05:00", completed_at="2026-11-29T01:32:00-05:00",
                             outcome="source_reviewed", sources_reviewed=reviewed, candidate_sources_rejected=int(rejection is not None),
                             rejection_reasons=rejection, research_notes=note + " Search listings are not final sources.",
                             next_action=action, attempt_number=1, research_agent_version="before-oss-b1071-page161-v1"))
    organizations = [
        dict(key="royal-guard", canonical_name="Royal Yugoslav Guard Battalion",
             historical_name="Jugoslovanski kraljevi gardni bataljon", aliases=["Yugoslav Royal Guard Battalion"],
             organization_type="wartime Allied military battalion", sector="military",
             normalization_notes="Unit of the Yugoslav government-in-exile. Do not equate it with the Yugoslav partisans."),
        dict(key="columbia", organization_id="87e3d52a-9ace-512a-9677-e966b7fbd5e5",
             canonical_name="Columbia University", historical_name="Columbia University", aliases=[],
             organization_type="university", sector="academia_and_research", city="New York",
             state_or_region="New York", country="United States", normalization_notes="Existing historical institution reused."),
    ]
    return dict(bundle_version="batch-1071-page161-v1", reviewer="Before OSS page 161 records review",
                sources=sources(), organizations=organizations, affiliations=affiliations, claims=claims,
                person_updates=updates, research_attempts=attempts)


def write_decisions():
    with DECISIONS.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for row, cid in ARMY_DECISIONS:
            decision = "conflicting" if row in MISMATCH else "plausible" if row in POSSIBLE_ARMY else "accepted"
            writer.writerow(("candidate_match", cid, decision, f"PDF page 161 row {row}. " + NOTES[row],
                             "Before OSS page 161 reviewer", "army-page161-v1"))


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_decisions()
