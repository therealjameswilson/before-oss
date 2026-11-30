"""Save 15 individualized Army comparisons for PDF p. 224, without naming employers."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT

DATE = "2026-11-30"
P = "b1134-p224-army-"
OUTPUT = ROOT / "research/evidence-page224-army_batch-1134_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1134_page224_army.csv"
REVIEWER = "Before OSS page 224 documentary comparison reviewer"
EXACT = "The nonshared protected field, surname, forename and available initials match the official Army entry."

# row | box | stable person ID | stable candidate ID | observation day | code | codebook PDF page | role
ROWS = """4|362|fc3cd2dc-8a65-5ed4-a358-b25c5ba97d99|d7b582e7-6d92-57e2-b05a-bbad44e0afd5|1943-05-18|513||
5|362|ec741170-0f2e-5e40-865a-07d0d591bdfa|515d95c7-7131-5d0c-9799-fc234d456335|1942-09-12|444|173|Skilled compositor or typesetter
10|362|74898767-faef-579f-bae2-e0b85755c2f7|16beb6ae-51d0-56a7-86be-a2937cf45976|1942-10-22|703|174|Semiskilled occupation in aircraft construction
11|363|6328cded-fc27-55a1-b7b1-8c005d4657b7|661f8ee6-5b69-5bb6-8089-67864131f1b2|1942-05-09|781|175|Semiskilled motor vehicle mechanic or repairer
16|363|acc522fc-4870-5392-a42c-05416daabf06|5e6cb530-56f5-5f70-9450-58a78e79b4d3|1942-06-15|999||
17|363|7c20b5ec-4930-5f0d-a9ff-c51b29c49978|7c08aed3-847b-5ac5-a0e8-c609be4a636e|1942-12-01|685|174|Semiskilled welder or flame cutter
18|363|5a0cf2d3-6845-51c9-9cc2-472fe89fd6d6|1da0ae21-d394-506b-a116-dcc459682c2a|1942-12-11|118|171|General industry clerk
26|363|2094fa0b-341e-5e18-8a3f-a06400c760ec|3eb4b614-ca7f-508f-b92e-6bf9387c9d33|1942-11-02|768|174|Packing, filling, labeling, bottling, or related work
27|363|648a94b6-2316-57c7-a001-df267ed20761|55ff2476-6da5-53cc-a101-489014b82c3e|1943-07-26|736||
28|363|eb7f2559-eb00-59c6-befa-79180aa904b5|e3659506-dbc4-546d-8030-fe93f2d83bd3|1942-10-31|137|171|Stenographer or typist
40|363|b1c5e083-0ddb-5912-83de-b8e8fff3e2f0|d694f350-5425-5793-84f8-4e049f7aef0f|1942-04-15|226|172|Cook, excluding private households
42|363|b7644de0-8624-59d6-8e1b-cf9e52c3dc57|91f65d1e-dc7c-5a2d-8c8c-81772ca36d67|1943-07-15|583||
43|363|b555132c-c69a-5744-b28c-733180ab36b6|be9eb47a-4d32-5c17-ad14-f42ba0b25aff|1942-11-19|105|171|General office clerk
44|363|d1688b3c-5b56-58e8-b4d5-7eac3f1a4376|09777dd1-0a8c-5b82-83bd-8d20269805d8|1943-06-02|221||
45|363|ff3bfff9-65b3-52ef-87bb-20d23d717cea|235241f9-e749-5544-ad1a-9114162abc6a|1942-07-03|001|170|Accountant or auditor"""
LIMITS = {
    4: "The PDF prints Michel S. Imbrunnone; the Army record uses Michael S. Imbrunnone. "
       "The nonshared protected field and distinctive surname make a plausible lead, but no signed bridge or independently bounded date was found.",
    5: "The category names neither a print shop nor a newspaper. The Army private grade does not establish the later promotion date.",
    10: "The codebook distinguishes aircraft construction from automobile manufacture and aircraft mechanic. The Finnish namesake discovery is not assigned.",
    11: "The code is motor vehicle maintenance, not airplane repair, and it names no garage or manufacturer.",
    16: "Code 999 supplies no usable occupation. It is not proof of unemployment or student status.",
    17: "The rendered codebook groups welding and flame cutting. It does not support the neighboring boilermaker category or name a plant.",
    18: "The Army middle initial agrees with the printed George for the same protected field. Neither the index nor the Army field confirms an added Jr. suffix.",
    26: "The field covers several packaging roles and does not specify a product, including petroleum, or an employing plant.",
    27: "The 1943 driving code is kept in review; no dated earlier employer or corroborating OSS entry order establishes sequence.",
    28: "The code groups two clerical roles. The later indexed staff-sergeant grade does not identify the office or unit.",
    40: "The category excludes private-family cooks but does not identify a restaurant or an organization.",
    42: "The PDF prints Constantine Ioannides; the Army record uses Ioannidis. The field and forename make the variant plausible, "
        "but the spelling is not linked by a second signed record. The public index spelling is not replaced and no career is attached.",
    43: "The broad office category names no agency or firm.",
    44: "The name and field match a 1943 entry, but this name needs further corroboration and the civilian category is not temporally bounded against OSS.",
    45: "The code does not resolve which of the two accounting occupations he practiced or identify his employer.",
}


def build():
    index, army, _, codes = official()
    sources = [
        dict(index, key=P+"index", access_date=DATE, archival_identifier="RG 226, Entry A1-224, Boxes 362–363",
             locator="Printed p. 224; row and box are specified on claims"),
        dict(army, key=P+"army", access_date=DATE, locator="ASNEF.FIN.DAT; pinned-file exact field comparisons on printed p. 224"),
        dict(codes, key=P+"codes", access_date=DATE, locator="Physical pp. 170–175, three-digit occupational groups"),
    ]
    updates, attempts, claims, affiliations, decisions = [], [], [], [], []
    for line in ROWS.splitlines():
        row, box, pid, cid, day, code, page, role = line.split("|")
        n = int(row)
        limit = LIMITS[n]
        identity, decision, status = (
            ("probable", "probable", "needs_identity_review") if n in {4, 42, 44} else
            ("high_confidence", "accepted", "occupation_only_found" if role else
             "needs_temporal_review" if n == 27 else "requires_archival_review")
        )
        ident = limit if n in {4, 42} else EXACT
        action = (f"Review Box {box}. Obtain a signed variant and date-matched record before attaching work."
                  if identity == "probable" else
                  f"Review Box {box} for a named employer, service sequence and exact OSS start.")
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=ident,
                            research_status=status, next_action=action, manual_review_required=True,
                            archival_review_priority="medium" if role or n == 27 else "high"))
        attempts.append(dict(
            key=P+f"attempt-{n}", person_id=pid, source_adapter="manual_primary_source_review", attempt_number=1,
            started_at=DATE+"T04:08:00-05:00", completed_at=DATE+"T04:12:00-05:00",
            query_text=f"Page 224/{row}, Box {box}: exact protected Army comparison and documentary occupation check.",
            query_variant_type="protected_field_and_dated_civilian_code", outcome="source_reviewed",
            sources_reviewed=3 if page else 2, research_notes=f"Army entry dated {day}, civilian field {code}. {limit}",
            rejection_reasons=limit, next_action=action, research_agent_version=P+"v1",
        ))
        decisions.append((cid, decision, ident+" "+limit if ident != limit else limit))
        if not role:
            continue
        before_oss_exists = day < "1942-06-13"
        basis = "documented_prewar" if before_oss_exists else "temporal_relation_uncertain"
        confidence = "high" if before_oss_exists else "medium"
        pub = "published" if before_oss_exists else "publish_qualified"
        timing = f"The date {day} is the Army entry observation, not a job start, end, or transfer date. {limit}"
        if not before_oss_exists:
            timing += " No document yet establishes that this observation preceded his individual OSS entry."
        key = P+f"coded-{n}"
        affiliations.append(dict(
            key=key, person_id=pid, occupation=role, role_title=role, relationship_type="unknown",
            start_date=day, date_precision="Observation at Army entry, not a job start date",
            pre_oss_temporal_basis=basis, identity_confidence=identity,
            claim_confidence=confidence, source_quality=A, publication_status=pub, research_notes=timing))
        claims.append(dict(
            key=key+"-claim", person_id=pid, affiliation_key=key, claim_type="occupation",
            claim_text=f"The {day} Army entry records the civilian occupation category: {role}.",
            evidence_paraphrase=f"The official Army row gives code {code}, defined by the contemporary codebook.",
            identity_match_assessment=ident, temporal_assessment=timing, match_notes=ident,
            claim_confidence=confidence, source_quality=A, publication_status=pub,
            sources=[dict(source_key=P+"index", locator_override=f"Printed p. 224/{row}, Box {box}", support_type="context_only"),
                     dict(source_key=P+"army", locator_override=f"Army entry dated {day}; protected number omitted"),
                     dict(source_key=P+"codes", locator_override=f"Physical p. {page}; code {code}")]))
    return dict(bundle_version=P+"v1", reviewer=REVIEWER, sources=sources, person_updates=updates,
                affiliations=affiliations, claims=claims, research_attempts=attempts), decisions


if __name__ == "__main__":
    data, decisions = build()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", cid, decision, reason, REVIEWER, P+"v1") for cid,decision,reason in decisions)
