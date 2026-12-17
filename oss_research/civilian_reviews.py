"""Import explicit, citation-specific civilian-employment adjudications."""

import csv
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Literal

from pydantic import Field, model_validator

from .evidence import StrictModel


class CivilianReview(StrictModel):
    affiliation_id: str = Field(min_length=1)
    claim_id: str = Field(min_length=1)
    source_id: str = Field(min_length=1)
    basis: Literal[
        "explicit_civilian_employment", "salary_or_civil_service_grade", "documented_staff_appointment"
    ]
    evidence_paraphrase: str = Field(min_length=1, max_length=420)
    review_version: str = Field(min_length=1)
    reviewed_at: str

    @model_validator(mode="after")
    def validate_review(self) -> "CivilianReview":
        if not self.evidence_paraphrase.strip() or not self.review_version.strip():
            raise ValueError("A nonblank evidence paraphrase and review version are required.")
        if datetime.fromisoformat(self.reviewed_at.replace("Z", "+00:00")).utcoffset() is None:
            raise ValueError("Review timestamps must include a timezone.")
        return self


REVIEW_FIELDS = tuple(CivilianReview.model_fields)


def import_civilian_reviews(connection: sqlite3.Connection, path: Path) -> dict[str, int]:
    if not connection.execute("PRAGMA foreign_keys").fetchone()[0]:
        raise ValueError("Civilian reviews require SQLite foreign key enforcement.")
    with path.open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        if sorted(reader.fieldnames or []) != sorted(REVIEW_FIELDS):
            raise ValueError("Civilian review CSV must contain the documented fields exactly once.")
        reviews = [CivilianReview.model_validate(row) for row in reader]
    if len(reviews) != len({row.affiliation_id for row in reviews}):
        raise ValueError("The review input has more than one row for an affiliation.")

    inserted = 0
    connection.execute("SAVEPOINT import_civilian_reviews")
    try:
        for review in reviews:
            values = tuple(getattr(review, field) for field in REVIEW_FIELDS)
            existing = connection.execute(
                f"SELECT {','.join(REVIEW_FIELDS)} FROM civilian_employment_reviews WHERE affiliation_id=?",
                (review.affiliation_id,),
            ).fetchone()
            if existing is not None:
                if tuple(existing) != values:
                    raise ValueError(f"Refusing to overwrite an existing civilian review: {review.affiliation_id}")
            else:
                connection.execute("INSERT INTO civilian_employment_reviews VALUES (?,?,?,?,?,?,?)", values)
                inserted += 1
            if not connection.execute(
                "SELECT 1 FROM documented_civilian_government_employments WHERE affiliation_id=?",
                (review.affiliation_id,),
            ).fetchone():
                raise ValueError(f"Review no longer meets the publication policy: {review.affiliation_id}")
    except BaseException:
        connection.execute("ROLLBACK TO import_civilian_reviews")
        raise
    finally:
        connection.execute("RELEASE import_civilian_reviews")
    return {"rows_read": len(reviews), "decisions_imported": inserted}
