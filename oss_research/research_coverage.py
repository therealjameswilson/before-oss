"""Count real research attempts and logged source inspections independently."""
import sqlite3


NONPLANNED_ATTEMPT_SQL = "outcome NOT IN ('planned', 'skipped_budget')"


def research_log_counts(connection: sqlite3.Connection) -> tuple[int, int]:
    """Return (attempted people, inspected people), excluding superseded IDs."""
    row = connection.execute(
        f"""
        SELECT COUNT(DISTINCT a.person_id),
               COUNT(DISTINCT CASE WHEN a.sources_reviewed > 0 THEN a.person_id END)
        FROM research_attempts a
        JOIN person_entities p USING (person_id)
        WHERE {NONPLANNED_ATTEMPT_SQL}
          AND NOT EXISTS (
              SELECT 1 FROM entity_supersessions s
              WHERE s.superseded_person_id = p.person_id
          )
        """
    ).fetchone()
    return row[0], row[1]
