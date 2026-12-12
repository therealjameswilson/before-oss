"""Verify a reviewed box without exporting or displaying protected fields."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
import sqlite3

from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date_for_review
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.compare_reviewed_army_fields import plan

Position = tuple[int, int]
# None must be explicitly pinned for a matched card with an invalid date punch.
ArmyFact = tuple[str, str | None, str, str]
LiteralFact = tuple[str | None, str, str]


@dataclass(frozen=True)
class PrintedRow:
    name: str
    prior_identity: str
    rank: str = ""
    notes: str = ""


def _verify_existing_links(
    rows: list[tuple],
    linked_row_groups: frozenset[frozenset[Position]],
) -> bool:
    """Validate already-linked repeated rows; never infer or change a linkage."""
    by_person = defaultdict(list)
    for row in rows:
        by_person[row[8]].append(row)
    repeated = [group for group in by_person.values() if len(group) > 1]
    actual = frozenset(frozenset(tuple(row[:2]) for row in group) for group in repeated)
    if actual != linked_row_groups:
        return False
    # A documented repeated filing needs an affirmative bridge, not a blank
    # field, a matching display name, or a field with a different value.
    return all(group[0][13] and all(row[13] == group[0][13] for row in group) for group in repeated)


def _verify_comparison_plan(scoped, matched, missed, padded, shared):
    return set(scoped) == matched | missed and all(
        v["shared_identifier"] == (k in shared) and v["comparison_basis"] == (
            "seven_digit_zero_padded_lead" if k in padded else "exact_eight_digit"
        ) for k, v in scoped.items()
    )


def _verify_literal_observations(bounded, expected: dict[Position, tuple[LiteralFact, ...]]) -> bool:
    """Check observed dates and categories, not an identity or matching identifier."""
    for pos, facts in expected.items():
        result = bounded.get(pos)
        if result is None or result.saturated:
            return False
        observed = Counter((historical_entry_date_for_review(card.entry_code),
                            card.occupation_code, card.card_layout) for card in result.leads)
        if observed != Counter(facts):
            return False
    return True


def verify_cohort(
    db: sqlite3.Connection,
    archive: Path,
    *,
    box: int,
    location: str,
    printed: dict[Position, PrintedRow],
    pinned: dict[Position, ArmyFact],
    literal: dict[Position, int],
    additional_cards: dict[Position, tuple[ArmyFact, ...]] | None = None,
    padded_misses: frozenset[Position] = frozenset(),
    padded_matches: frozenset[Position] = frozenset(),
    exact_misses: frozenset[Position] = frozenset(),
    shared_misses: frozenset[Position] = frozenset(),
    shared_matches: frozenset[Position] = frozenset(),
    saturated: frozenset[Position] = frozenset(),
    spelling_checks: dict[Position, tuple[str, ...]] | None = None,
    linked_row_groups: frozenset[frozenset[Position]] = frozenset(),
    background_checks: dict[Position, tuple[str, str]] | None = None,
    literal_observations: dict[Position, tuple[LiteralFact, ...]] | None = None,
    agreeing_background_rows: frozenset[Position] = frozenset(),
) -> None:
    """Audit every printed row, including explicitly pinned existing repeat filings."""
    additional_cards = additional_cards or {}
    if not set(additional_cards) <= pinned.keys() or not padded_matches <= pinned.keys():
        raise ValueError("Additional or padded cards must refer to pinned rows.")
    if background_checks and not set(background_checks) <= pinned.keys():
        raise ValueError("Background checks must refer to pinned rows.")
    if not agreeing_background_rows <= additional_cards.keys():
        raise ValueError("Background agreement requires multiple pinned cards for the same row.")
    if literal_observations and any(literal.get(pos) != len(facts) for pos, facts in literal_observations.items()):
        raise ValueError("Pinned literal observations must account for every lead at that position.")
    if set(pinned) & (padded_misses | exact_misses) or padded_misses & exact_misses:
        raise ValueError("A protected-field comparison cannot be both a match and a miss.")
    if not (shared_misses <= padded_misses | exact_misses and shared_matches <= pinned.keys()):
        raise ValueError("Shared comparisons must be explicitly pinned as a match or a miss.")
    rows = db.execute("""
        SELECT s.source_page,s.source_row_number,s.display_name,coalesce(s.rank_raw,''),coalesce(s.notes_raw,''),
               s.archive_location,p.identity_status,s.source_record_id,p.person_id,s.last_name,s.first_name,
               s.middle_name_or_initial,s.suffix,coalesce(s.serial_number_normalized,'')
        FROM source_records s JOIN person_source_links USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.box_number=? ORDER BY 1,2
    """, (box,)).fetchall()
    if not _verify_existing_links(rows, linked_row_groups) or [tuple(x[:7]) for x in rows] != [
        (*pos,v.name,v.rank,v.notes,location,v.prior_identity) for pos,v in sorted(printed.items())
    ]:
        raise ValueError(f"Box {box} index rows or prior linkage changed.")
    pos = {tuple(x[7:9]):tuple(x[:2]) for x in rows}
    plans, scoped = {}, {}
    for page in sorted({x[0] for x in rows}):
        prepared, info = plan(db, page, page, True)
        scoped.update({pos[k]:v for k,v in info.items() if k in pos})
        for k, vals in prepared.items():
            for v in vals:
                if (v.source_record_id, v.person_id) in pos:
                    plans.setdefault(k, []).append(v)
    if not _verify_comparison_plan(
        scoped, set(pinned), padded_misses | exact_misses, padded_misses | padded_matches,
        shared_misses | shared_matches,
    ):
        raise ValueError(f"Box {box} protected-field comparison plan changed.")
    cards = _verified_scan(archive, plans, ARMY_BULK_SHA256)[0]
    expected = Counter((r, *v) for r, v in pinned.items())
    expected.update((r, *v) for r, vals in additional_cards.items() for v in vals)
    if Counter((pos[c.source_record_id,c.person_id],c.alignment,historical_entry_date_for_review(c.entry_date_code),
                c.occupation_code,c.card_layout) for c in cards) != expected:
        raise ValueError(f"Box {box} pinned Army comparisons changed.")
    background_sets = defaultdict(set)
    for c in cards:
        row = pos[c.source_record_id,c.person_id]
        if spelling_checks and row in spelling_checks and tuple(_tokens(c.army_name)) != spelling_checks[row]:
            raise ValueError(f"Box {box} pinned Army spelling changed at page {row[0]}, row {row[1]}.")
        if background_checks and row in background_checks:
            if (c.nativity_code, c.birth_year_code) != background_checks[row]:
                raise ValueError(f"Box {box} pinned Army background changed at page {row[0]}, row {row[1]}.")
        if row in agreeing_background_rows:
            background_sets[row].add((c.nativity_code, c.birth_year_code))
    for row in agreeing_background_rows:
        codes = background_sets[row]
        if len(codes) != 1 or not all(next(iter(codes))):
            raise ValueError(f"Box {box} date-of-birth and nativity codes disagree at page {row[0]}, row {row[1]}.")
    probes = []
    for x in rows:
        tokens = tuple(_tokens(" ".join(filter(None, x[9:13]))))
        if len(tokens) >= 2:
            probes.append((tuple(x[:2]), NameProbe(tokens, x[13], True)))
    bounded = {}
    for off in range(0, len(probes), 24):
        bounded.update(scan_name_leads_bounded(archive, dict(probes[off:off+24])))
    if ({r for r,v in bounded.items() if v.saturated} != saturated or
            {r:len(v.leads) for r,v in bounded.items() if v.leads} != literal):
        raise ValueError(f"Box {box} bounded literal comparison results changed.")
    if not _verify_literal_observations(bounded, literal_observations or {}):
        raise ValueError(f"Box {box} pinned literal observation dates or categories changed.")
