"""Reusable, fail-closed review for exact eight-digit Army comparisons.

Callers supply page-specific, independently reviewed names, dates and codebook
locators. This helper never converts a name index or padded lead into a claim.
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Literal

from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256, historical_entry_date
from scripts.count_army_name_candidates import literal_name_prefix
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A

ARMY = "enlistment"
RESERVE = "enlisted_reserve_corps"


@dataclass(frozen=True)
class Case:
    name: str
    box: int
    raw_date: str
    code: str
    layout: Literal["enlistment", "enlisted_reserve_corps"] = ARMY
    alignment: Literal["name_agrees", "name_conflict", "surname_given_only", "middle_disagreement"] = "name_agrees"
    occupation: str | None = None
    image: int | None = None
    extra: str = ""
    shared_field: bool = False
    preserve_status: str | None = None
    prior_attempts: int = 0
    spacing_only: bool = False
    # An earlier imported identity-only decision can coexist with a zero-
    # inspection discovery attempt. Require the exact prior decision when
    # performing a new manual review rather than pretending it is unreviewed.
    prior_candidate_assessment: Literal["unreviewed", "accepted", "plausible", "probable", "conflicting", "rejected"] = "unreviewed"


@dataclass(frozen=True)
class MultipleConflict:
    """An exact field with multiple inspected, substantively incompatible records."""
    name: str
    box: int
    # Dated entries and code/layout tuples are used only as private assertions.
    records: tuple[tuple[str, str, str], ...]
    next_action: str
    # A mixed collision may keep a same-name card as plausible, but never
    # accepts it. The caller must attest which dated entry actually agrees.
    agreeing_records: tuple[tuple[str, str, str], ...] = ()


def _loc_discovery_prior(db, person_id, status, page, row, expected_outcomes=None):
    previous = db.execute("""
        SELECT attempt_number,source_adapter,outcome,sources_reviewed FROM research_attempts
        WHERE person_id=? ORDER BY attempt_number
    """, (person_id,)).fetchall()
    claims_before = db.execute("SELECT 1 FROM claims WHERE person_id=? LIMIT 1", (person_id,)).fetchone()
    discovery_results = {"candidate_found", "no_result"}
    if expected_outcomes is None:
        valid = previous in [[(1,"loc",state,0)] for state in discovery_results]
    else:
        states = set(expected_outcomes)
        valid = bool(states & discovery_results) and states <= discovery_results | {"planned"} and previous == [
            (n,"loc",state,0) for n,state in enumerate(expected_outcomes,1)
        ]
    if status not in {"in_progress", "candidate_found"} or claims_before or not valid:
        raise ValueError(f"This is not an unreviewed LoC discovery record at {page}/{row}.")
    return len(previous)


def build_exact_page(db, *, comparison, census, page, prefix, cases, reviewer, access_date, started, completed,
                     review_after_loc_discovery=False, multiple_conflicts=None, prior_loc_discovery=None):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pin = (ARMY_BULK_SHA256, ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    )!=(*pin,page):
        raise ValueError("Use the expected pinned comparison and name census.")
    rows = {v["row"]:v for v in comparison["rows"] if v["page"]==page and v["comparison_basis"]=="exact_eight_digit"}
    multiple_conflicts = multiple_conflicts or {}
    prior_loc_discovery = prior_loc_discovery or {}
    if prior_loc_discovery and (not review_after_loc_discovery or not prior_loc_discovery.keys() <= (
        {r for r,c in cases.items() if not c.preserve_status} | multiple_conflicts.keys()
    )):
        raise ValueError("Specify discovery histories only for exact-field first inspections.")
    if cases.keys() & multiple_conflicts.keys() or (
        {r for r,v in rows.items() if v["matches"]} != cases.keys() | multiple_conflicts.keys()
    ):
        raise ValueError("Review the entire exact-field hit set before building.")
    cols = db.execute("SELECT source_row_number,last_name,first_name FROM source_records WHERE source_page=?",(page,))
    eligible = {str(r) for r,surname,given in cols if literal_name_prefix(surname,given) is not None}
    if eligible != set(census["counts_by_printed_row"]):
        raise ValueError("Recheck the population for the name census.")
    idx,army,tech,codes = official()
    boxes = sorted({c.box for c in (*cases.values(), *multiple_conflicts.values())})
    docs = [
        dict(idx,key=prefix+"index",stable_url=idx["stable_url"]+f"#page={page}",
             archival_identifier=f"RG 226, Entry A1-224, boxes {', '.join(map(str,boxes))}",
             locator=f"Printed p. {page}; protected fields withheld"),
        dict(army,key=prefix+"army",locator="Pinned Army field comparisons, entry dates, and historical civilian categories"),
        dict(tech,key=prefix+"tech",locator="PDF images 44–46; separate enlistment and reserve-entry layouts"),
        dict(codes,key=prefix+"codes",locator="Historical civilian groups; claim-level image locators"),
    ]
    affiliations,claims,updates,attempts,decisions = [],[],[],[],[]
    for r,case in sorted(cases.items()):
        item = rows[r]
        hit, = item["matches"]
        src,pid,name,box,status,prior = db.execute("""
            SELECT s.source_record_id,p.person_id,p.display_name,s.box_number,p.research_status,p.research_attempt_number
            FROM source_records s JOIN person_source_links l USING(source_record_id)
            JOIN person_entities p USING(person_id) WHERE s.source_page=? AND s.source_row_number=?
        """,(page,r)).fetchone()
        if (case.preserve_status is None) != (case.prior_attempts == 0):
            raise ValueError(f"Specify the exact prior state for a follow-up at {page}/{r}.")
        if case.alignment not in ("name_agrees", "name_conflict", "surname_given_only", "middle_disagreement"):
            raise ValueError(f"Unknown name alignment at {page}/{r}.")
        if (case.shared_field or case.preserve_status) and case.occupation:
            raise ValueError(f"Review context separately before adding a claim at {page}/{r}.")
        if case.preserve_status:
            prior_status = case.preserve_status
            prior_attempts = case.prior_attempts
        elif review_after_loc_discovery:
            prior_attempts = _loc_discovery_prior(db,pid,status,page,r,prior_loc_discovery.get(r))
            prior_status = status
        else:
            prior_status = "not_started"
            prior_attempts = 0
        if (src,pid,name,box,status,prior)!=(
            item["source_record_id"],item["person_id"],case.name,case.box,prior_status,prior_attempts
        ) or (item["shared_identifier"],hit["name_alignment"],hit["army_entry_date_code"],hit["civilian_occupation_code"],
              hit["private_card_context"]["layout"])!=(case.shared_field,case.alignment,case.raw_date,case.code,case.layout):
            raise ValueError(f"Recheck the pinned name, layout, box and prior status at {page}/{r}.")
        matches = db.execute("""
            SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
            AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment=?
        """,(pid,src,hit["record_ordinal"],case.prior_candidate_assessment)).fetchall()
        if len(matches) != 1:
            raise ValueError(f"Recheck the saved candidate assessment at {page}/{r}.")
        candidate = matches[0][0]
        if (case.occupation is None)!=(case.image is None) or case.occupation and case.alignment!="name_agrees":
            raise ValueError(f"An occupation requires both an exact name and a codebook image at {page}/{r}.")

        evidence = ("index","army","tech")
        day = historical_entry_date(case.raw_date)
        disposition, identity_status = "requires_archival_review","high_confidence"
        decision = "accepted"
        identity = "The full printed name and exact nonshared protected field agree with the separate Army record."
        reason = "A historical category does not establish a named employer or the first date of OSS service."
        timing = f"Army entry dated {day}; the code does not warrant publishing an interpretable occupation."
        action = "Request the signed career statement and exact first duty; do not infer employment or unemployment from the code."
        if case.shared_field:
            disposition,identity_status,decision = "needs_identity_review","ambiguous","plausible"
            identity = "This exact field is shared with another original filing; it cannot be assigned from the printed index and the Army comparison alone."
            reason = "No military or civilian role is transferred from the shared-field candidate."
            timing = "Do not assign either service or employment dates to a particular filing yet."
            action = "Compare both signed dossiers with the Army record before accepting or consolidating a match."
        elif case.alignment=="name_conflict":
            expected = "spacing_or_punctuation_only" if case.spacing_only else "substantive_name_difference"
            if hit["name_conflict_class"]!=expected:
                raise ValueError(f"Recheck the conflicting name at {page}/{r}.")
            if case.spacing_only:
                disposition,identity_status,decision = "needs_identity_review","ambiguous","plausible"
                identity = "The exact field and the name without spaces or punctuation agree, but the literal source forms differ."
                reason = "The spacing variant is a plausible lead, not independent corroboration."
                timing = "No date or occupation is assigned from the spelling variant alone."
                action = "Compare the signed name and a separate dated workplace or military source."
            else:
                disposition,identity_status,decision = "conflicting_sources","conflicting","rejected"
                identity = "The exact protected field retrieves a substantively different literal name in the Army records."
                reason = identity
                timing = "The conflicting record supplies no date or occupation for the indexed person."
                action = "Compare original Army and OSS signed forms, date and locality before accepting a candidate."
        elif case.alignment=="surname_given_only":
            disposition,identity_status,decision = "needs_identity_review","ambiguous","plausible"
            identity = "The exact protected field and given and family names agree, but the Army record omits the printed middle information."
            reason = "The candidate is not sufficiently corroborated to publish its work category."
            timing = "No date or role transfers from the incomplete match alone."
            action = "Verify the full middle name and find independent service and employment records."
        elif case.alignment=="middle_disagreement":
            disposition,identity_status,decision = "conflicting_sources","conflicting","rejected"
            identity = "The exact protected field and first and family names agree, but the two sources record different middle information."
            reason = "Do not treat a different middle initial as an omitted initial or assume either original source is correct."
            timing = "No occupation or Army entry date transfers from the conflicting record."
            action = "Compare the original signed name, service field, locality and work records before accepting the match."
        elif case.preserve_status:
            if not case.extra:
                raise ValueError(f"Explain the follow-up without replacing existing chronology at {page}/{r}.")
            reason = "Consider this comparison in light of the earlier documentary review; no new pre-OSS claim is made."
            timing = f"Army entry is dated {day}, but the comparison does not prove a pre-OSS occupation."
            action = "Retain the previous documentary chronology and compare the signed dates."
        elif case.occupation:
            disposition = "occupation_only_found"
            evidence += ("codes",)
            bounded = day < "1942-06-13"
            confidence,visible = ("high","published") if bounded else ("medium","publish_qualified")
            card = "Army Reserve entry" if case.layout==RESERVE else "Army entry"
            student = case.code=="992"
            timing = (f"The category was recorded at {card} on {day}. " +
                ("This predates OSS formation. " if bounded else "It does not establish this person’s first OSS day. ") +
                ("The category does not name a school or establish current enrollment." if student else
                 "It gives neither an employer nor a date range for the actual work."))
            action = ("Find the full school, student record and dated posting." if student else
                      "Request the signed occupation or personnel history to name the actual employer, duties and dates.")
            key = prefix+str(r)+"-category"
            statement = f"The {card} dated {day} records the civilian category: {case.occupation.lower()}."
            affiliations.append(dict(key=key,person_id=pid,role_title=case.occupation,occupation=case.occupation,
                relationship_type="student" if student else "unknown",date_precision=f"Recorded {day}; actual duration unknown",
                pre_oss_temporal_basis="documented_prewar" if bounded else "temporal_relation_uncertain",
                identity_confidence=identity_status,claim_confidence=confidence,source_quality=A,publication_status=visible,research_notes=timing))
            claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,claim_type="occupation",claim_text=statement,
                evidence_paraphrase=statement,identity_match_assessment=identity,match_notes=identity,temporal_assessment=timing,
                source_quality=A,claim_confidence=confidence,publication_status=visible,sources=[
                    dict(source_key=prefix+"index",support_type="context_only",locator_override=f"Printed p. {page}, row {r}, Box {box}"),
                    dict(source_key=prefix+"army",locator_override=f"Dated {card}, {day}"),
                    dict(source_key=prefix+"tech",support_type="context_only"),
                    dict(source_key=prefix+"codes",locator_override=f"PDF image {case.image}; category {case.code[0]}-{case.code[1:]}"),
                ]))
        if case.extra:
            identity += " " + case.extra
        action = f"Box {box}: {action}"
        decisions.append((candidate,decision,identity))
        if not case.preserve_status:
            updates.append(dict(person_id=pid,identity_status=identity_status,identity_evidence=identity,research_status=disposition,
                manual_review_required=True,archival_review_priority="medium" if decision=="accepted" else "high",next_action=action))
        attempts.append(dict(key=prefix+f"attempt-{r}",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=prior_attempts+1,started_at=started,completed_at=completed,
            query_text=f"Printed p. {page}/{r}: {name}; exact field, literal Army name, dated record and occupational layout.",
            query_variant_type="army_record_and_temporal_review",outcome="source_reviewed",sources_reviewed=len(evidence),
            research_notes=identity+" "+timing,rejection_reasons=reason,next_action=action,research_agent_version=prefix+"v1"))
    for r, conflict in sorted(multiple_conflicts.items()):
        item = rows[r]
        src, pid, name, box, status, prior = db.execute("""
            SELECT s.source_record_id,p.person_id,p.display_name,s.box_number,p.research_status,p.research_attempt_number
            FROM source_records s JOIN person_source_links l USING(source_record_id)
            JOIN person_entities p USING(person_id) WHERE s.source_page=? AND s.source_row_number=?
        """,(page,r)).fetchone()
        if review_after_loc_discovery:
            prior_attempts = _loc_discovery_prior(db,pid,status,page,r,prior_loc_discovery.get(r))
            prior_status = status
        else:
            prior_status, prior_attempts = "not_started",0
        hits = item["matches"]
        ordinals = {hit["record_ordinal"] for hit in hits}
        observed = tuple((hit["army_entry_date_code"], hit["civilian_occupation_code"],
                          hit["private_card_context"]["layout"]) for hit in hits)
        agreeing = tuple(record for record, hit in zip(observed, hits, strict=True)
                         if hit["name_alignment"] == "name_agrees")
        mismatching = [hit for hit in hits if hit["name_alignment"] != "name_agrees"]
        if (
            (src,pid,name,box,status,prior) !=
            (item["source_record_id"],item["person_id"],conflict.name,conflict.box,prior_status,prior_attempts)
            or item["shared_identifier"] or len(ordinals) < 2 or len(ordinals) != len(hits)
            or sorted(observed) != sorted(conflict.records)
            or sorted(agreeing) != sorted(conflict.agreeing_records)
            or not mismatching
            or not all(hit["name_alignment"] == "name_conflict" and
                       hit.get("name_conflict_class") == "substantive_name_difference" for hit in mismatching)
        ):
            raise ValueError(f"Recheck multiple candidate records at {page}/{r}.")
        reason = f"The exact protected field retrieves {len(hits)} separate Army records. "
        if agreeing:
            reason += ("The results include both a literal name agreement and a substantively different name. "
                       "The agreeing candidate remains provisional because the field is not unique in the Army data. ")
        else:
            reason += "Each has a substantively different recorded name from the indexed person. "
        reason += "Neither a service date nor an occupational category is assigned from this comparison."
        action = f"Box {box}: {conflict.next_action}"
        for hit in sorted(hits, key=lambda h: h["record_ordinal"]):
            candidate, = db.execute("""
                SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
                AND json_extract(evidence_json,'$.source_record_id')=?
                AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
            """,(pid,src,hit["record_ordinal"])).fetchone()
            decisions.append((candidate,"plausible" if hit["name_alignment"] == "name_agrees" else "rejected",reason))
        updates.append(dict(person_id=pid,identity_status="conflicting",identity_evidence=reason,
            research_status="conflicting_sources",manual_review_required=True,archival_review_priority="high",next_action=action))
        attempts.append(dict(key=prefix+f"attempt-{r}",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=prior_attempts+1,started_at=started,completed_at=completed,
            query_text=f"Printed p. {page}/{r}: {name}; exact field collision, separate Army layouts and literal names.",
            query_variant_type="army_record_and_temporal_review",outcome="source_reviewed",sources_reviewed=3,
            research_notes=reason,rejection_reasons=reason,next_action=action,research_agent_version=prefix+"v1"))
    return dict(bundle_version=prefix+"v1",reviewer=reviewer,sources=[dict(d,access_date=access_date) for d in docs],
                affiliations=affiliations,claims=claims,person_updates=updates,research_attempts=attempts),decisions
