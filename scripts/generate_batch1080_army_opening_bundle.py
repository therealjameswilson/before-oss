"""Replay the first nine Army-supported page 170 research decisions."""
import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1078_gilboy_bundle import DATE

P = "b1080-p170-army-"
OUTPUT = ROOT / "research/evidence-page170-army-opening_batch-1080_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1080_opening.csv"
ROWS = [
    (5, "cac5495f-d938-575b-a72b-f82434315fe4", "Vernon E. Gingras", 274, "120b416d-105c-5f6d-9732-1f51eac3d108", "1942-06-25", "002",
     "actor or actress", 175, "Other Gingras military and railroad biographies give distinct names; no theater, station or studio is identified."),
    (10, "b0658a8f-7107-5b24-a177-01e7dec7cbc6", "Donald W. Ginter", 274, "d89fefae-6dbd-5e50-8686-b3174384d814", "1941-03-05", "736",
     "chauffeur or driver of a bus, taxi, truck, or tractor", 174, "A later obituary is compatible with wartime Army service, but its postwar job does not identify an earlier workplace."),
    (13, "5e482f8f-265a-598f-b91a-45624fea55d1", "Felix M. Giordano", 274, "b02ec0fc-5819-5bd5-8f01-373a3d869430", "1941-06-06", "772",
     "stationary engineer", 175, "The Army category does not name a plant, firm or license; different names in the New York military index are not attributed."),
    (18, "4e56d7ea-d117-5746-976c-8599ad48f777", "Ugo L. Giovannelli", 274, "86018744-6bb9-53c4-8a24-719774927ea8", "1942-05-15", "678",
     "machine shop and related work, not elsewhere classified", 174, "No shop or trade specialty is named, and similarly named Italian military results are unlinked."),
    (31, "b0085729-cd4e-554c-8648-1666a6d8d247", "Nicholas P. Giuselis", 275, "3dbd609a-46e2-536f-9835-a1faeaa0fb0f", "1942-09-15", "185",
     "sales agent, except sales to consumers", 175, "Later burial leads supply no dated workplace. The Army category does not name the business or goods."),
    (38, "e939bca9-c9ee-5a08-83f3-8448aafa9b76", "Nicholas T. Glakas", 275, "4155c513-86b2-5d25-a11c-becc74b982e6", "1943-03-30", "794",
     "machinist's apprentice", 175, "No firm, shop, union or apprenticeship provider is named."),
    (42, "e1844838-bc6d-51be-bd37-6b28d7ed4739", "John G. Glaros", 275, "1d1656f7-febc-5d94-8114-ba453919b76a", "1940-08-30", "227",
     "waiter or waitress, other than private household service", 172, "A wartime OSS roster independently corroborates the index name and protected identifier. It does not name an earlier restaurant or other employer."),
    (44, "6e0b778c-d4f5-541a-a38c-b8f0fad9041f", "Ezra Glaser", 275, "8e01be50-77b5-5305-a2f9-ac04b09bf6ff", "1944-03-27", "039",
     None, 171, "The Army category states professional occupations not elsewhere classified, not statistician. The education and later statistical work do not prove a particular pre-OSS employer."),
    (45, "58b006bc-db51-57f6-bf63-ce3c92524bcd", "Frederick E. Glaser", 275, "3c424ba7-a146-547d-b3aa-e6cb09955b13", "1942-11-18", "048",
     None, 171, "The Army name adds Junior; no independent source connects the suffix to the index entry. The Army occupation is not carried into this record until corroboration."),
]
MATCH = "The indexed name and a nonshared protected field agree with the Army record."
TIMING = "The date is the Army-entry observation, not an employment interval or proof of the immediate OSS predecessor."
ROSTER = ("https://www.elia.org.gr/userfiles/pdf_archieve/1944%209-1544%20Date%20Estimated%2C%20OSS%20Missions%2C%20SOE%2C%20Train%20Sabotage%2C%20"
          "Katerini%2C%20Tsirmulas%2C%20226-99-45-5%20%28Admin%29.pdf")


def build_bundle():
    sources = [dict(item, key=P + slug, access_date=DATE, locator=loc)
               for item, slug, loc in zip(official_sources(), ("index", "army", "tech", "code"), (
                   "PDF p. 170, selected rows, Boxes 274–275; original name stays unchanged",
                   "ASNEF.FIN.DAT; date, name and protected field compared privately",
                   "Physical PDF pp. 44–46; name, date and civilian occupation fields",
                   "Code No. 30, numeric and alphabetical listings, physical PDF pp. 171–175",
               ), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 274–275",
                      rights_notes="All 46 printed rows remain separately preserved. Original spellings remain recoverable. Full protected identifiers remain private.")
    sources.append(dict(source(P + "roster", ROSTER, "OSS Group VI report and personnel roster", "Office of Strategic Services",
                               "Hellenic Literary and Historical Archive (ELIA–MIET)", "1944",
                               "Physical PDF p. 17, roster, Technical Sergeant John G. Glaros, RG 226, entry 99, box 45, folder 5; protected field withheld", A),
                        access_date=DATE))
    affiliations, claims, updates, attempts = [], [], [], []
    for row, pid, name, box, _cid, date, code, role, loc, note in ROWS:
        key = P + str(row)
        identity = "probable" if row == 45 else "high_confidence"
        evidence = note if row in (42, 45) else MATCH
        status = "occupation_only_found" if role else "requires_archival_review" if row == 44 else "needs_identity_review"
        action = f"Compare Box {box} and dated civilian or military records for the employer and prior posting. Preserve printed identifiers and initials."
        if role:
            affiliations.append(dict(key=key, person_id=pid, relationship_type="unknown", role_title=role, occupation=role,
                                     start_date=date, end_date=date, date_precision="Army-entry observation only",
                                     pre_oss_temporal_basis="temporal_relation_uncertain", identity_confidence=identity, claim_confidence="medium",
                                     source_quality=A, publication_status="publish_qualified", research_notes=TIMING))
            refs = [(P + "index", "context_only", f"PDF p. 170 row {row}, Box {box}"),
                    (P + "army", "supports", f"Army entry {date}; protected field withheld"),
                    (P + "tech", "context_only", None), (P + "code", "supports", f"Physical PDF p. {loc}, group {code}")]
            if row == 42:
                refs.append((P + "roster", "context_only", None))
            claims.append(dict(key=key, person_id=pid, affiliation_key=key, claim_type="occupation",
                               claim_text=f"The {date} Army entry gives the civilian category: {role}.",
                               evidence_paraphrase=f"Army category {code} does not name an employer.", identity_match_assessment=evidence,
                               temporal_assessment=TIMING, match_notes=evidence, source_quality=A, claim_confidence="medium",
                               publication_status="publish_qualified",
                               sources=[dict(source_key=s, support_type=t, locator_override=l) for s, t, l in refs]))
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=evidence, research_status=status,
                            manual_review_required=row == 45, archival_review_priority="high", next_action=action))
        attempts.append(dict(key=key, person_id=pid, source_adapter="manual_primary_source_review", query_variant_type="army_and_civilian_source_discovery",
                             query_text=f'PDF p. 170, row {row}; "{name}" with wartime service and occupation; private Army comparison and codebook.',
                             started_at=DATE + "T04:25:54-05:00", completed_at=DATE + "T04:27:00-05:00",
                             outcome="source_reviewed", sources_reviewed={10: 5, 42: 5, 44: 5, 45: 2}.get(row, 4),
                             candidate_sources_rejected=int(row in {5, 10, 13, 18, 44, 45}), rejection_reasons=note if row in {5, 10, 13, 18, 44, 45} else None,
                             research_notes=note, next_action=action, attempt_number=1, research_agent_version="before-oss-b1080-p170-army-v1"))
    return dict(bundle_version="batch-1080-page170-army-opening-v1", reviewer="Before OSS page 170 Army reviewer",
                sources=sources, affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    data = build_bundle()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for row, _, _name, _box, cid, _date, _code, _role, _loc, note in ROWS:
            writer.writerow(("candidate_match", cid, "plausible" if row == 45 else "accepted",
                             note if row in (42, 44, 45) else MATCH, "Before OSS page 170 reviewer", "army-page170-opening-v1"))
