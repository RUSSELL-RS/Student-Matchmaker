"""Subject domain model."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Subject:
    """Represents a subject offered for tutoring."""

    subject_id: Optional[int] = None
    name: str = ""
    category: str = "General"
    level: str = "All Levels"
    created_at: Optional[str] = None
    # Populated only when the subject is fetched in the context of a tutor.
    proficiency: Optional[str] = None

    @classmethod
    def from_row(cls, row: dict) -> "Subject":
        """Build a Subject from a database row (dict cursor)."""
        return cls(
            subject_id=row.get("subject_id"),
            name=row.get("name", ""),
            category=row.get("category", "General"),
            level=row.get("level", "All Levels"),
            created_at=str(row["created_at"]) if row.get("created_at") else None,
            proficiency=row.get("proficiency"),
        )

    def __str__(self) -> str:
        """Return a readable one-line summary."""
        return f"[{self.subject_id}] {self.name} ({self.category} · {self.level})"
