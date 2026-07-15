"""Student domain model."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Student:
    """Represents a student who requests help in subjects."""

    student_id: Optional[int] = None
    first_name: str = ""
    last_name: str = ""
    email: str = ""
    phone: Optional[str] = None
    grade_level: Optional[str] = None
    created_at: Optional[str] = None

    @property
    def full_name(self) -> str:
        """Return the student's full name."""
        return f"{self.first_name} {self.last_name}".strip()

    @classmethod
    def from_row(cls, row: dict) -> "Student":
        """Build a Student from a database row (dict cursor)."""
        return cls(
            student_id=row.get("student_id"),
            first_name=row.get("first_name", ""),
            last_name=row.get("last_name", ""),
            email=row.get("email", ""),
            phone=row.get("phone"),
            grade_level=row.get("grade_level"),
            created_at=str(row["created_at"]) if row.get("created_at") else None,
        )

    def __str__(self) -> str:
        """Return a readable one-line summary."""
        grade = f" · {self.grade_level}" if self.grade_level else ""
        return f"[{self.student_id}] {self.full_name}{grade}"
