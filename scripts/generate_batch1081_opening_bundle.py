"""Reproduce the first independently reviewed cases on index page 171."""
import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1078_gilboy_bundle import C, DATE

P = "b1081-p171-opening-"
REVIEWER = "Before OSS page 171 opening reviewer"
OUTPUT = ROOT / "research/evidence-page171-gleason-army-opening_batch-1081_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1081_opening.csv"
GLEASON = "08827b11-60dd-5b93-b92c-c3b77b4be8be"
GLEYSTEEN = "2edc48de-1616-595c-8ad4-65431b7c00ff"
ARMY = (
    (3, "fb989fc1-f719-5e78-86ce-61fe61e6e7de", "George W. Glass Jr.", 275, "bc510250-23d6-5edd-8cac-04cf6750ea5c",
     "1942-05-26", "002", 175, "actor or actress", "No theater, studio, station, contract or corroborating performance is named."),
    (5, "7f714f57-1357-53a1-bde8-3803c9bbd428", "Joseph H. Glass", 276, "c1771099-19e0-5b0b-a43e-738ac3b72903",
     "1943-04-30", "022", 171, "lawyer or judge", "The category does not distinguish private practice, a law firm, a government law office or a judicial appointment."),
    (34, "efbf8a14-4816-582a-bbe7-65387c0451e0", "Paul A. Gliottone", 277, "bafa9a65-df6e-5047-87e5-ccb32ed56b42",
     "1943-02-05", "619", 173, "textile manufacturing work, not elsewhere classified", "No textile mill, company, product or exact trade is named."),
    (35, "e1b696e9-370f-5e80-8c56-e7d286730adc", "Miecislaus S. Glodek", 277, "ea74250c-9d9a-5763-9a91-f53c80e72f19",
     "1941-08-08", "226", 172, "cook outside private household service", "No kitchen, restaurant, hotel or other employer is named. The rare printed name remains unchanged."),
    (41, "4a37fe0b-cde6-56c2-8f9b-1303290e884e", "Howard S. Glover", 277, "6a623282-fcaf-583d-9766-48cc1ebcef03",
     "1942-04-24", "798", 175, "apprentice to a printing trade", "No print shop, publisher, union, school or apprenticeship sponsor is named."),
)
MATCH = "The indexed name and a nonshared protected field agree with the Army entry. The protected field stays private."
TIMING = "This is a civilian occupation category at the time of Army entry. It does not date the start of work or establish the immediate predecessor to OSS."
GLEASON_MATCH = ("The 1930 campus paper uses the complete uncommon name Sarell Everett Gleason Jr. The Truman Library's papers and biographical sketch give the same S. Everett Gleason, Army lieutenant-colonel grade and explicit OSS assignment.")
GLEASON_ACTION = ("Compare Box 276 with the Truman Library's Army commission application and Box 3 military orders and OSS folder to date the Air Forces consultancy, commission, and OSS attachment separately.")


def ref(slug, context=False, locator=None):
    return dict(source_key=P + slug, support_type="context_only" if context else "supports", locator_override=locator)


def attempt(row, pid, query, note, action, checked, rejected=0):
    return dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review", query_text=query,
                query_variant_type="dated_archival_and_occupation_review", started_at=DATE + "T04:42:00-05:00",
                completed_at=DATE + "T04:46:35-05:00", outcome="source_reviewed", sources_reviewed=checked,
                candidate_sources_rejected=rejected, rejection_reasons=note if rejected else None, research_notes=note,
                next_action=action, attempt_number=1, research_agent_version="before-oss-b1081-page171-opening-v1")


def build_bundle():
    sources = [dict(item, key=P + key, access_date=DATE) for item, key in
               zip(official_sources(), ("index", "army", "technical", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 275–277", locator="Printed PDF p. 171, selected rows",
                      rights_notes="Original indexed spellings and the full printed row count are preserved. Protected fields are withheld from public artifacts.")
    sources[1].update(locator="ASNEF.FIN.DAT; name, protected field and date checked privately")
    sources[3].update(locator="Code No. 30, numeric and alphabetical listings, physical PDF pp. 171–175")
    sources.extend(dict(source(P + slug, *args), access_date=DATE) for slug, *args in (
        ("truman", "https://www.trumanlibrary.gov/library/personal-papers/s-everett-gleason-papers", "Gleason, S. Everett Papers",
         "Harry S. Truman Presidential Library", "National Archives and Records Administration", None,
         "Biographical Sketch (1930–1946); Boxes 2–3, Army application, military orders and OSS file", A),
        ("crimson", "https://www.thecrimson.com/article/1930/12/2/baxter-announces-adams-house-staff-pthe/", "Baxter Announces Adams House Staff",
         None, "The Harvard Crimson", "1930-12-02", "Resident tutors list; Sarell Everett Gleason Jr., instructor in History", C),
    ))
    organizations = [
        dict(key="harvard", organization_id="45ddf347-21c6-59f5-a8ae-517418adf941", canonical_name="Harvard University", historical_name="Harvard University",
             organization_type="university", sector="academia_and_research", city="Cambridge", state_or_region="Massachusetts", country="United States",
             normalization_notes="Existing canonical organization reused; student and employment relationships remain separate."),
        dict(key="amherst", organization_id="4f158144-b353-5193-8278-33ac97a701e2", canonical_name="Amherst College", historical_name="Amherst College",
             organization_type="college", sector="academia_and_research", city="Amherst", state_or_region="Massachusetts", country="United States"),
    ]
    affiliations, claims, updates, attempts = [], [], [], []
    for org, name, role, start, end, last, timing, text, evidence, refs in (
        ("harvard", "Harvard University", "history instructor", "1930", "1938", False,
         "The finding aid dates the instruction to 1930–1938; the campus newspaper independently documents the 1930 appointment as an instructor and resident tutor.",
         "Sarell Everett Gleason Jr. was a history instructor at Harvard University before joining the Amherst faculty.",
         "Harvard's 1930 newspaper gives both his full name and appointment; the Truman Library chronology supplies the teaching interval.", [ref("truman"), ref("crimson")]),
        ("amherst", "Amherst College", "assistant and associate professor of history", "1938", "1942", True,
         "The finding aid places Amherst in 1938–1942, followed by a grouped 1942–1946 wartime chronology. It does not date the immediate OSS transfer.",
         "Amherst College was Gleason's last documented civilian employer before his wartime government and military work.",
         "The presidential library dates his Amherst history appointments before the period it describes as Army Air Forces consulting, Army service and OSS.", [ref("truman"), ref("crimson", True)]),
    ):
        key = P + org
        common = dict(key=key, person_id=GLEASON, source_quality=A, claim_confidence="high", publication_status="published")
        affiliations.append(dict(common, organization_key=org, organization_name_as_found=name, role_title=role, relationship_type="employment",
                                 employer_name_status="named", start_date=start, end_date=end, date_precision="Year boundaries; exact dates are not established",
                                 last_civilian_pre_service=last, pre_oss_temporal_basis="strongly_date_bounded" if last else "documented_prewar",
                                 identity_confidence="high_confidence", research_notes=timing))
        claims.append(dict(common, affiliation_key=key, claim_type="last_civilian_pre_service" if last else "other_pre_oss_affiliation",
                           claim_text=text, evidence_paraphrase=evidence, temporal_assessment=timing, identity_match_assessment=GLEASON_MATCH,
                           match_notes=GLEASON_MATCH, sources=[*refs, ref("index", True, "Printed PDF p. 171 row 19, Box 276")]))
    updates.append(dict(person_id=GLEASON, identity_status="high_confidence", identity_evidence=GLEASON_MATCH,
                        name_variants=["Sarell Everett Gleason Jr.", "S. Everett Gleason"], research_status="verified_employer_found",
                        manual_review_required=False, archival_review_priority="high", next_action=GLEASON_ACTION))
    attempts.append(attempt(19, GLEASON, '"Sarell Everett Gleason Jr." and "S. Everett Gleason" with OSS, Harvard teaching, Amherst College and Army Air Forces, 1930–1946.',
                            "The contemporary university paper and presidential library independently support the name and Harvard work. The finding aid substantiates Amherst but groups wartime appointments without dating the OSS transition.",
                            GLEASON_ACTION, 3))

    note = ("A 1946 Broadcasting trade-journal search lead appears to name a Gleysteen with wartime OSS service. The original PDF is access-blocked and the lead does not establish when his advertising work began. The Yale family papers do not make the indexed lieutenant an employee of his parents' mission.")
    action = "Inspect the July 29, 1946 Broadcasting issue through a library and compare Box 276 and the original correspondence before assigning a pre-OSS employer or service branch."
    updates.append(dict(person_id=GLEYSTEEN, identity_status="ambiguous", identity_evidence=note, research_status="needs_identity_review",
                        manual_review_required=True, archival_review_priority="high", next_action=action))
    attempts.append(attempt(30, GLEYSTEEN, '"Theodore C. Gleysteen", "Theodore Gleysteen" and "Theodore Carter Gleysteen" with the OSS, Navy, advertising, and Yale Divinity Library correspondence.',
                            note, action, 2))

    for row, pid, name, box, _cid, when, code, page, role, note in ARMY:
        k = P + f"army-{row}"
        common = dict(key=k, person_id=pid, source_quality=A, claim_confidence="medium", publication_status="publish_qualified")
        affiliations.append(dict(common, relationship_type="unknown", role_title=role, occupation=role, start_date=when, end_date=when,
                                 date_precision="Army-entry observation only", pre_oss_temporal_basis="temporal_relation_uncertain",
                                 identity_confidence="high_confidence", research_notes=TIMING))
        claims.append(dict(common, affiliation_key=k, claim_type="occupation", claim_text=f"The {when} Army entry gives the civilian category: {role}.",
                           evidence_paraphrase=f"Civilian classification {code}. {note}", temporal_assessment=TIMING, identity_match_assessment=MATCH,
                           match_notes=MATCH, sources=[ref("index", True, f"Printed PDF p. 171 row {row}, Box {box}"),
                                                      ref("army", locator=f"Army entry {when}; protected field withheld"),
                                                      ref("technical", True), ref("code", locator=f"Physical PDF p. {page}, category {code}")]))
        action = f"Compare Box {box} with a dated work record, contemporary directory or personnel document to identify the prior employer and sequence."
        updates.append(dict(person_id=pid, identity_status="high_confidence", identity_evidence=MATCH, research_status="occupation_only_found",
                            manual_review_required=False, archival_review_priority="high", next_action=action))
        attempts.append(attempt(row, pid, f'"{name}" with OSS, wartime Army and {role}; private enlistment comparison and official codebook.', note, action, 3))
    return dict(bundle_version="batch-1081-page171-opening-v1", reviewer=REVIEWER, sources=sources, organizations=organizations,
                affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    result = build_bundle()
    EvidenceBundle.model_validate(result)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for _row, _pid, _name, _box, cid, *_ in ARMY:
            writer.writerow(("candidate_match", cid, "accepted", MATCH, REVIEWER, "army-page171-opening-v1"))
