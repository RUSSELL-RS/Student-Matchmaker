"""Student request domain model."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Request:
    """Represents a student's request for help in a subject."""

    request_id: Optional[int] = None
    student_id: Optional[int] = None
    subject_id: Optional[int] = None
    status: str = "open"
    matched_tutor_id: Optional[int] = None
    notes: Optional[str] = None
    requested_at: Optional[str] = None
    # Display-only fields populated by joined queries.
    student_name: Optional[str] = None
    subject_name: Optional[str] = None
    tutor_name: Optional[str] = None

    @classmethod
    def from_row(cls, row: dict) -> "Request":
        """Build a Request from a database row (dict cursor)."""
        return cls(
            request_id=row.get("request_id"),
            student_id=row.get("student_id"),
            subject_id=row.get("subject_id"),
            status=row.get("status", "open"),
            matched_tutor_id=row.get("matched_tutor_id"),
            notes=row.get("notes"),
            requested_at=str(row["requested_at"]) if row.get("requested_at") else None,
            student_name=row.get("student_name"),
            subject_name=row.get("subject_name"),
            tutor_name=row.get("tutor_name"),
        )

    def __str__(self) -> str:
        """Return a readable one-line summary."""
        who = self.student_name or f"student {self.student_id}"
        what = self.subject_name or f"subject {self.subject_id}"
        tutor = f" → {self.tutor_name}" if self.tutor_name else ""
        return f"[{self.request_id}] {who} needs {what} · {self.status}{tutor}"
