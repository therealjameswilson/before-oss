"""Replay individual Army crosswalk reviews for 17 page 211 profiles."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import C, DATE
from scripts.generate_batch1115_page205_army import EXACT, OBSERVATION

P = "b1121-p211-army-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page211-army_batch-1121_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1121_page211_army.csv"
REVIEWER = "Before OSS page 211 Army crosswalk reviewer"

ROWS = """2|1dd51782-1b01-5e22-9a41-ac75b9e2b3c6|Finn Hoff|b7fca603-d653-5ff9-b2fb-9017271b7a79|1942-07-18|227|172, 2-27|Waiter or waitress, except private-family work
5|b34e3644-3611-5c5e-b901-b54041b4505e|Albert J. Hoffarth|176302ef-1113-587a-995f-ce3964f1d4e7|1944-04-13|992||
6|14e30910-0b7e-5ce3-9df5-91fd849fc048|Haskel L. Hoffenberg|1b14c86b-3820-5671-a2b0-bd746e1d40a8|1943-02-13|992||
7|805a65d8-4d7f-5f42-8c9c-4c08390da28d|Jennings L. Hoffenberg|211fe557-1b7a-51bf-8043-b030166aa9f5|1942-11-07|992||
8|754fd9e4-9a11-5991-8a71-9fba214d6c83|Albert J. Hoffman|8157b446-fed9-53e2-a11d-98cfefc5ad62|1944-04-13|992||
12|0070fe3f-42e9-59c9-a68d-de6def0cafcc|Dale W. Hoffman|61327dfb-8fa0-5ca1-a28b-9d0960576f96|1944-05-19|992||
13|398025ab-ca20-5e5e-9fd0-0c4265a634ed|Fred A. Hoffman|bdbe4a8e-7d7c-5a2b-9eb1-194b99caa90b|1942-10-05|788||
14|2fb4db00-0f42-5090-a946-5f0f919fdbac|George W. Hoffman|b46cd3f9-9e17-5593-94e1-042d09a16739|1942-11-12|175||
16|cfb55755-20ad-5ae0-b306-b8e7a2eade04|John W. Hoffman|22788bc4-6244-5469-b718-190af64e9b20|1942-10-02|583||
25|1d5a9a53-d04c-584a-a249-8c34cc534a08|William R. Hoffman|c2c3000c-82bf-5e2b-9480-b96b0953432e|1944-05-02|594|175, 5-94|Construction foreman
27|c8d20c03-f4fa-57db-8f34-93428b723543|Warren J. Hofstadter|31a30a61-f766-5354-8064-7bf84e7c76e5|1942-08-28|072|171, 0-72|Retail manager
28|0c9c1ac8-4940-5e9b-93a4-c61e9922819f|Lawrene L. Hofstein|9d2bcc6b-8813-5b52-99b3-9132527b3a0d|1943-09-20|019||
30|27e852e3-6105-59d4-8075-6a965eda8554|Hohn D. Hogan Jr.|eb522334-4585-5797-b814-40644f76e17e|1945-08-16|992||
33|4c3f2ee5-ff07-5f82-bc77-799f3a121e76|Warren L. Hogan|87acc792-38c5-56f3-a6fc-ee69a6746099|1943-04-09|444|173, 4-44 and skill key|Skilled compositor or typesetter
39|4ac29ac9-b495-58f5-ac22-c4bc19935d8a|Claude E. Hogue|0239428f-5bcd-548c-9071-754386347d6e|1944-04-28|993||
40|9393ab48-69d3-5506-aeae-6e2ebb36d39a|Loyal Hogue|73ca351c-2736-5dd4-bce8-72892c0ad16c|1943-10-07|992||Student (institution not named)
43|3827085f-b479-536d-a9ef-eb03edde4d2b|Lawrence Hoguet|8d0f9254-ab56-52fb-a1b0-f34672e54111|1944-05-31|097|171, 0-97|Manager or official, not elsewhere classified"""

HOLDS = {
    5: "The protected field is shared by the Hoffarth and Hoffman index filings. The Army entry spells the surname Hoffman, favoring that spelling, but the filings could be cross-references or a collision. No student claim or entity merge is authorized.",
    6: "The February 1943 entry predates the verified May instruction defining aggregate student code 992. The published appellate case lists Haskel as counsel in 1952 only; that is not evidence of an earlier law practice or firm.",
    7: "The November 1942 entry predates the verified May 1943 instruction for code 992. A wartime casualty roster names Jennings with enlisted Army service, but supplies no earlier civilian school or employer.",
    8: "The Army entry agrees with the indexed Hoffman spelling but shares its protected field with the Hoffarth filing. The adjacent variants and index annotation are not sufficient to infer that both jackets are the same individual.",
    12: "The comparison reads Hoffmann with two final n's. The protected field and other components agree, but no independent source bridges the spelling. Do not assign student status from the variant comparison.",
    13: "The comparison spells the surname HO FMAN; omitting the space also leaves a missing F. It is not a spacing-only difference. Withhold the code until a dated record corroborates the identity.",
    14: "The Army entry uses Hoffmann rather than Hoffman. The agreeing given name, initial and protected field support a candidate, not a second source establishing identity. No sales occupation is assigned.",
    16: "The protected lookup returns three same-date Army records with different names, only one of which matches John W. Hoffman. The two different-name candidates are rejected. The exact-name record is retained as plausible without attributing its code pending independent identification.",
    28: "The original first name is Lawrene; the Army entry reads Lawrence L. A later directory or newspaper name alone cannot establish the spelling bridge. No engineering role is assigned.",
    30: "The printed first name is Hohn; the Army entry reads John D. Hogan Jr. The protected field and suffix agree, but no independent record resolves the spelling difference. Neither a corrected name nor a student claim is made.",
    39: "The protected match supports identity. Civilian code 993 is not the 992 student code and provides no supported occupation or inference of unemployment.",
}
EDU = ("The October 1943 Army entry is later than the May 1943 instruction defining aggregate student code 992. "
       "This is a dated student-status observation without an institution, employer or individual OSS start date.")
EXTRAS = {
    6: ("case",),
    7: ("pa-roll", "transport"),
    43: ("fsj",),
}


def build():
    sources = [dict(s, key=P+k, access_date=DATE)
               for s, k in zip(official(), ("index", "army", "tech", "codes"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 339–340",
                      locator="Printed p. 211, name and rank; protected fields withheld",
                      rights_notes="Original indexed spellings remain unchanged.")
    sources[1]["locator"] = "ASNEF.FIN.DAT; bounded protected comparisons reviewed for p. 211"
    sources[3]["locator"] = "Physical pp. 171–175; code groups and first-digit skill legend"
    for k, url, title, publisher, day, locator in (
        ("case", "https://www.casemine.com/judgement/us/5914ca9cadd7b049347fbcbe",
         "Ruddy Brook Clothes v. British and Foreign Marine Insurance Co.", "U.S. Court of Appeals, Seventh Circuit; CaseMine",
         "1952", "Counsel line includes Haskel L. Hoffenberg; no prewar employment chronology"),
        ("pa-roll", "https://worldwartwoveterans.org/wp-content/uploads/2021/09/Pennsylvania-American-Jews-in-World-War-Two-Volume-2.pdf",
         "American Jews in World War II, volume 2: Pennsylvania", "World War Two Veterans digitization",
         None, "Hoffenberg, Jennings, Pfc., Sharon; see cited transport record as well"),
        ("transport", "https://uboat.net/allies/merchants/crews/ship3399.html",
         "Crew and passenger list from Leopoldville", "uboat.net",
         None, "Jennings L. Hoffenberg, Pfc.; secondary published list does not give earlier work"),
        ("fsj", "https://afsa.org/sites/default/files/fsj-1944-12-december_0.pdf",
         "The Foreign Service Journal, December 1944", "American Foreign Service Association",
         "1944-12", "Family service list names a Lawrence Hoguet under Navy; not conclusively linked to indexed second lieutenant"),
    ):
        sources.append(dict(source(P+k, url, title, None, publisher, day, locator, C), access_date=DATE))

    def ref(key, location=None, support="context_only"):
        return dict(source_key=P+key, locator_override=location, support_type=support)

    people, attempts, affiliations, claims, decisions = [], [], [], [], []
    for line in ROWS.splitlines():
        row, pid, name, candidate, date, code, locator, role = line.split("|")
        row = int(row)
        box = 339 if row < 20 else 340
        conflict = row in (5, 8, 16)
        variant = row in (12, 13, 14, 28, 30)
        identity = "ambiguous" if conflict else "probable" if variant else "high_confidence"
        identity_note = HOLDS[row] if conflict or variant else EXACT
        note = HOLDS.get(row, "The category does not identify an employer, specific appointment, or first OSS date. " + OBSERVATION)
        if row == 40:
            note = EDU
        elif row == 43:
            note += (" The Foreign Service Journal mentions a same-name Navy member without a protected bridge. "
                     "No branch transfer or separate civilian company is inferred from that notice.")
        refs = [ref("index", f"Printed p. 211/{row}, Box {box}"),
                ref("army", f"Army entry dated {date}; protected fields withheld", "supports" if not (conflict or variant) else "context_only"),
                ref("tech")]
        if locator:
            refs.append(ref("codes", f"Physical p. {locator}; Army category {code}", "supports"))
        if row == 40:
            refs[2] = ref("tech", "Physical p. 65; TM 12-305 (May 1, 1943) §11(b)(3)", "supports")
        refs.extend(ref(key) for key in EXTRAS.get(row, ()))
        status = ("needs_identity_review" if conflict or variant else "needs_temporal_review" if row == 40
                  else "occupation_only_found" if role else "requires_archival_review")
        action = {
            5: "Compare both Albert jackets and their filing references before linking either to the Army entry.",
            8: "Compare both Albert jackets and their filing references before linking either to the Army entry.",
            16: "Find original orders and rule out the two unrelated records before assigning any of the three Army codes.",
            43: "Verify grade, branch and first OSS appointment independently of the same-name Navy listing.",
        }.get(row, "Check original appointment and a dated employment or school record before assigning a named affiliation.")
        action = f"Review Box {box}. {action}"
        extras = {"name_variants": ["Finn E. Hoff"]} if row == 2 else {}
        people.append(dict(person_id=pid, identity_status=identity, identity_evidence=identity_note,
                           research_status=status, archival_review_priority="high" if not role else "medium",
                           manual_review_required=True, next_action=action, **extras))
        labels = ", ".join(dict.fromkeys(r["source_key"].removeprefix(P) for r in refs))
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 211/{row}: "{name}"; date, spelling and protected crosswalk; reviewed {labels}.',
                             query_variant_type="page211_army_and_occupation", attempt_number=1,
                             started_at=DATE+"T23:22:00-05:00", completed_at=DATE+"T23:26:25-05:00",
                             outcome="source_reviewed", sources_reviewed=len(refs),
                             candidate_sources_rejected=2 if row == 16 else int(row in (6,43)),
                             rejection_reasons=note if row in (6,16,43) else None,
                             research_notes=note, next_action=action, research_agent_version=VERSION))
        decisions.append((candidate, "conflicting" if row == 5 else "probable" if conflict or variant else "accepted", note))
        if row == 5:
            decisions.append(("4a2b2316-4488-5dab-b42e-4e023fe24b41", "conflicting", HOLDS[5]))
        if row == 8:
            decisions.append(("a927c38e-a035-5e0f-899d-ee21fade079c", "probable", HOLDS[8]))
        if row == 16:
            decisions.extend((cid, "rejected", HOLDS[16]) for cid in (
                "29eb6c76-44aa-5428-93b9-84da0f41cc84", "63e28b99-af85-5465-b02b-0e68babb5806"))
        if not role:
            continue
        link = P+f"affiliation-{row}"
        affiliations.append(dict(key=link, person_id=pid, role_title=role, occupation=role if row != 40 else None,
                                 relationship_type="student" if row == 40 else "unknown",
                                 start_date=date, end_date=date, date_precision="One dated Army-entry observation only",
                                 pre_oss_temporal_basis="temporal_relation_uncertain", identity_confidence=identity,
                                 claim_confidence="high", publication_status="publish_qualified", source_quality=A, research_notes=note))
        claims.append(dict(key=P+f"claim-{row}", person_id=pid, affiliation_key=link,
                           claim_type="other_pre_oss_affiliation" if row == 40 else "occupation",
                           claim_text=f"The Army entry of {date} records the civilian category: {role}.",
                           evidence_paraphrase=note, identity_match_assessment=identity_note, temporal_assessment=OBSERVATION,
                           claim_confidence="high", publication_status="publish_qualified", source_quality=A,
                           match_notes=identity_note, sources=refs))
    return dict(bundle_version=VERSION, reviewer=REVIEWER, sources=sources, person_updates=people,
                affiliations=affiliations, claims=claims, research_attempts=attempts), decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", cid, decision, note, REVIEWER, VERSION) for cid, decision, note in decisions)
