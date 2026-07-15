"""Tutor domain model."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Tutor:
    """Represents a tutor who teaches one or more subjects."""

    tutor_id: Optional[int] = None
    first_name: str = ""
    last_name: str = ""
    email: str = ""
    phone: Optional[str] = None
    bio: Optional[str] = None
    hourly_rate: float = 0.0
    active: bool = True
    created_at: Optional[str] = None
    # Populated only when the tutor is fetched in the context of a subject.
    proficiency: Optional[str] = None

    @property
    def full_name(self) -> str:
        """Return the tutor's full name."""
        return f"{self.first_name} {self.last_name}".strip()

    @classmethod
    def from_row(cls, row: dict) -> "Tutor":
        """Build a Tutor from a database row (dict cursor)."""
        rate = row.get("hourly_rate")
        return cls(
            tutor_id=row.get("tutor_id"),
            first_name=row.get("first_name", ""),
            last_name=row.get("last_name", ""),
            email=row.get("email", ""),
            phone=row.get("phone"),
            bio=row.get("bio"),
            hourly_rate=float(rate) if rate is not None else 0.0,
            active=bool(row.get("active", 1)),
            created_at=str(row["created_at"]) if row.get("created_at") else None,
            proficiency=row.get("proficiency"),
        )

    def __str__(self) -> str:
        """Return a readable one-line summary."""
        status = "" if self.active else " (inactive)"
        return f"[{self.tutor_id}] {self.full_name} · ${self.hourly_rate:.2f}/hr{status}"
