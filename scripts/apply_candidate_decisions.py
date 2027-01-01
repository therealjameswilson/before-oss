"""Apply an ordered, pre-reviewed packet in one transaction; reject baseline drift."""

def apply_candidate_decisions(db, decisions):
    with db:
        for values in decisions:
            cursor = db.execute("UPDATE candidate_matches SET match_assessment=?,evidence_json=?,rejection_reason=?,updated_at=? WHERE candidate_match_id=? AND match_assessment='unreviewed'", values)
            if cursor.rowcount == 1:
                continue
            prior = db.execute("SELECT match_assessment,evidence_json,rejection_reason,updated_at FROM candidate_matches WHERE candidate_match_id=?", (values[-1],)).fetchone()
            if prior is None or tuple(prior) != values[:-1]:
                raise ValueError("Candidate review changed after baseline")
