"""Implements the AppServices class.

The service layer sits between the presentation layer and the persistence
layer. It validates user-supplied data, orchestrates multi-step operations
(assigning subjects, matching requests), and returns domain objects. It
raises typed errors (ValidationError, NotFoundError, DuplicateError) that
the presentation layer catches and renders cleanly.
"""

import inspect
import re

from studentmatchmaker.application_base import ApplicationBase
from studentmatchmaker.domain import Student, Subject, Tutor
from studentmatchmaker.errors import (
    DuplicateError,
    NotFoundError,
    ValidationError,
)
from studentmatchmaker.persistence_layer.mysql_persistence_wrapper import (
    MySQLPersistenceWrapper,
)

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

PROFICIENCIES = ("Beginner", "Intermediate", "Advanced", "Expert")
STATUSES = ("open", "matched", "closed")


class AppServices(ApplicationBase):
    """Business-logic layer for Student-Matchmaker."""

    def __init__(self, config: dict) -> None:
        """Initialize object."""
        self._config_dict = config
        self.META = config["meta"]
        super().__init__(subclass_name=self.__class__.__name__,
                         logfile_prefix_name=self.META["log_prefix"])
        self.DB = MySQLPersistenceWrapper(config)
        self._logger.log_debug(
            f'{inspect.currentframe().f_code.co_name}: initialized')

    # ================================================================= #
    #  Subjects                                                         #
    # ================================================================= #

    def add_subject(self, name: str, category: str = "General",
                    level: str = "All Levels") -> Subject:
        """Validate and create a subject."""
        name = self._require_text(name, "Subject name")
        category = category.strip() or "General"
        level = level.strip() or "All Levels"
        subject = Subject(name=name, category=category, level=level)
        subject.subject_id = self.DB.create_subject(subject)
        self._logger.log_info(f"Created subject {subject.subject_id}: {name}")
        return subject

    def get_subject(self, subject_id: int) -> Subject:
        """Return a subject or raise NotFoundError."""
        subject = self.DB.get_subject(self._as_id(subject_id, "Subject id"))
        if subject is None:
            raise NotFoundError(f"No subject with id {subject_id}.")
        return subject

    def list_subjects(self) -> list:
        """Return all subjects."""
        return self.DB.get_all_subjects()

    def edit_subject(self, subject_id: int, name: str, category: str,
                     level: str) -> Subject:
        """Validate and update a subject."""
        subject = self.get_subject(subject_id)
        subject.name = self._require_text(name, "Subject name")
        subject.category = category.strip() or "General"
        subject.level = level.strip() or "All Levels"
        self.DB.update_subject(subject)
        return subject

    def remove_subject(self, subject_id: int) -> None:
        """Delete a subject (cascades to assignments and requests)."""
        self.get_subject(subject_id)
        self.DB.delete_subject(subject_id)

    # ================================================================= #
    #  Tutors                                                           #
    # ================================================================= #

    def add_tutor(self, first_name: str, last_name: str, email: str,
                  phone: str = None, bio: str = None,
                  hourly_rate=0.0, active: bool = True) -> Tutor:
        """Validate and create a tutor."""
        tutor = Tutor(
            first_name=self._require_text(first_name, "First name"),
            last_name=self._require_text(last_name, "Last name"),
            email=self._require_email(email),
            phone=(phone or None),
            bio=(bio or None),
            hourly_rate=self._require_rate(hourly_rate),
            active=bool(active),
        )
        tutor.tutor_id = self.DB.create_tutor(tutor)
        self._logger.log_info(f"Created tutor {tutor.tutor_id}: {tutor.full_name}")
        return tutor

    def get_tutor(self, tutor_id: int) -> Tutor:
        """Return a tutor or raise NotFoundError."""
        tutor = self.DB.get_tutor(self._as_id(tutor_id, "Tutor id"))
        if tutor is None:
            raise NotFoundError(f"No tutor with id {tutor_id}.")
        return tutor

    def list_tutors(self, active_only: bool = False) -> list:
        """Return all tutors (optionally only active)."""
        return self.DB.get_all_tutors(active_only=active_only)

    def edit_tutor(self, tutor_id: int, first_name: str, last_name: str,
                   email: str, phone: str, bio: str, hourly_rate,
                   active: bool) -> Tutor:
        """Validate and update a tutor."""
        tutor = self.get_tutor(tutor_id)
        tutor.first_name = self._require_text(first_name, "First name")
        tutor.last_name = self._require_text(last_name, "Last name")
        tutor.email = self._require_email(email)
        tutor.phone = phone or None
        tutor.bio = bio or None
        tutor.hourly_rate = self._require_rate(hourly_rate)
        tutor.active = bool(active)
        self.DB.update_tutor(tutor)
        return tutor

    def remove_tutor(self, tutor_id: int) -> None:
        """Delete a tutor (cascades to assignments; requests keep history)."""
        self.get_tutor(tutor_id)
        self.DB.delete_tutor(tutor_id)

    # ================================================================= #
    #  Students                                                         #
    # ================================================================= #

    def add_student(self, first_name: str, last_name: str, email: str,
                    phone: str = None, grade_level: str = None) -> Student:
        """Validate and create a student."""
        student = Student(
            first_name=self._require_text(first_name, "First name"),
            last_name=self._require_text(last_name, "Last name"),
            email=self._require_email(email),
            phone=(phone or None),
            grade_level=(grade_level or None),
        )
        student.student_id = self.DB.create_student(student)
        self._logger.log_info(
            f"Created student {student.student_id}: {student.full_name}")
        return student

    def get_student(self, student_id: int) -> Student:
        """Return a student or raise NotFoundError."""
        student = self.DB.get_student(self._as_id(student_id, "Student id"))
        if student is None:
            raise NotFoundError(f"No student with id {student_id}.")
        return student

    def list_students(self) -> list:
        """Return all students."""
        return self.DB.get_all_students()

    def edit_student(self, student_id: int, first_name: str, last_name: str,
                     email: str, phone: str, grade_level: str) -> Student:
        """Validate and update a student."""
        student = self.get_student(student_id)
        student.first_name = self._require_text(first_name, "First name")
        student.last_name = self._require_text(last_name, "Last name")
        student.email = self._require_email(email)
        student.phone = phone or None
        student.grade_level = grade_level or None
        self.DB.update_student(student)
        return student

    def remove_student(self, student_id: int) -> None:
        """Delete a student (cascades to their requests)."""
        self.get_student(student_id)
        self.DB.delete_student(student_id)

    # ================================================================= #
    #  Assignments (tutor <-> subject)                                  #
    # ================================================================= #

    def assign_subject(self, tutor_id: int, subject_id: int,
                       proficiency: str = "Intermediate"):
        """Link a tutor to a subject after validating both exist."""
        tutor = self.get_tutor(tutor_id)
        subject = self.get_subject(subject_id)
        proficiency = self._require_proficiency(proficiency)
        try:
            self.DB.assign_subject(tutor.tutor_id, subject.subject_id, proficiency)
        except DuplicateError:
            raise ValidationError(
                f"{tutor.full_name} is already assigned to {subject.name}.")
        self._logger.log_info(
            f"Assigned tutor {tutor_id} to subject {subject_id} ({proficiency})")
        return tutor, subject

    def unassign_subject(self, tutor_id: int, subject_id: int) -> None:
        """Remove a tutor-subject link."""
        rows = self.DB.unassign_subject(
            self._as_id(tutor_id, "Tutor id"),
            self._as_id(subject_id, "Subject id"))
        if rows == 0:
            raise NotFoundError("That tutor is not assigned to that subject.")

    def subjects_for_tutor(self, tutor_id: int) -> list:
        """Return the subjects a tutor teaches."""
        self.get_tutor(tutor_id)
        return self.DB.get_subjects_for_tutor(tutor_id)

    # ================================================================= #
    #  Matchmaking search                                               #
    # ================================================================= #

    def find_tutors_for_subject(self, subject_name: str):
        """Return (subject, [tutors]) for a subject name; NotFound if unknown."""
        subject_name = self._require_text(subject_name, "Subject name")
        subject = self.DB.get_subject_by_name(subject_name)
        if subject is None:
            raise NotFoundError(f"No subject named '{subject_name}'.")
        tutors = self.DB.find_tutors_by_subject_name(subject.name)
        return subject, tutors

    # ================================================================= #
    #  Requests                                                         #
    # ================================================================= #

    def create_request(self, student_id: int, subject_id: int,
                       notes: str = None):
        """Create an open request after validating student and subject."""
        student = self.get_student(student_id)
        subject = self.get_subject(subject_id)
        request_id = self.DB.create_request(
            student.student_id, subject.subject_id, (notes or None))
        self._logger.log_info(
            f"Created request {request_id}: student {student_id} / subject {subject_id}")
        return self.DB.get_request(request_id)

    def get_request(self, request_id: int):
        """Return a request or raise NotFoundError."""
        request = self.DB.get_request(self._as_id(request_id, "Request id"))
        if request is None:
            raise NotFoundError(f"No request with id {request_id}.")
        return request

    def list_requests(self, status: str = None) -> list:
        """Return requests, optionally filtered by a valid status."""
        if status is not None:
            status = self._require_status(status)
        return self.DB.get_all_requests(status)

    def match_request(self, request_id: int, tutor_id: int):
        """Match a request to a tutor.

        Orchestration: the request must not be closed, the tutor must be
        active, and the tutor must actually teach the requested subject.
        """
        request = self.get_request(request_id)
        tutor = self.get_tutor(tutor_id)

        if request.status == "closed":
            raise ValidationError("That request is closed and cannot be matched.")
        if not tutor.active:
            raise ValidationError(f"{tutor.full_name} is inactive.")

        taught_ids = {s.subject_id
                      for s in self.DB.get_subjects_for_tutor(tutor.tutor_id)}
        if request.subject_id not in taught_ids:
            raise ValidationError(
                f"{tutor.full_name} does not teach {request.subject_name}.")

        self.DB.match_request(request.request_id, tutor.tutor_id)
        self._logger.log_info(f"Matched request {request_id} to tutor {tutor_id}")
        return self.DB.get_request(request.request_id)

    def close_request(self, request_id: int):
        """Mark a request closed."""
        request = self.get_request(request_id)
        self.DB.close_request(request.request_id)
        return self.DB.get_request(request.request_id)

    def remove_request(self, request_id: int) -> None:
        """Delete a request."""
        self.get_request(request_id)
        self.DB.delete_request(request_id)

    # ================================================================= #
    #  Reports (pass-through; persistence returns plain rows)           #
    # ================================================================= #

    def report_tutors_per_subject(self) -> list:
        """Report: active tutor count per subject."""
        return self.DB.report_tutors_per_subject()

    def report_subjects_per_tutor(self) -> list:
        """Report: subject count per tutor."""
        return self.DB.report_subjects_per_tutor()

    def report_open_requests(self) -> list:
        """Report: open requests with candidate-tutor counts."""
        return self.DB.report_open_requests()

    def report_coverage_gaps(self) -> list:
        """Report: subjects with no active tutor."""
        return self.DB.report_coverage_gaps()

    # ================================================================= #
    #  Validation helpers                                               #
    # ================================================================= #

    @staticmethod
    def _require_text(value: str, label: str) -> str:
        """Ensure a string field is present and non-empty."""
        if value is None or not str(value).strip():
            raise ValidationError(f"{label} is required.")
        return str(value).strip()

    @staticmethod
    def _require_email(value: str) -> str:
        """Ensure an email is present and well-formed."""
        if value is None or not str(value).strip():
            raise ValidationError("Email is required.")
        value = str(value).strip()
        if not _EMAIL_RE.match(value):
            raise ValidationError(f"'{value}' is not a valid email address.")
        return value

    @staticmethod
    def _require_rate(value) -> float:
        """Ensure hourly rate is a non-negative number."""
        try:
            rate = float(value)
        except (TypeError, ValueError):
            raise ValidationError("Hourly rate must be a number.")
        if rate < 0:
            raise ValidationError("Hourly rate cannot be negative.")
        return round(rate, 2)

    @staticmethod
    def _require_proficiency(value: str) -> str:
        """Ensure proficiency is one of the allowed values."""
        value = (value or "").strip().title()
        if value not in PROFICIENCIES:
            raise ValidationError(
                f"Proficiency must be one of: {', '.join(PROFICIENCIES)}.")
        return value

    @staticmethod
    def _require_status(value: str) -> str:
        """Ensure status is one of the allowed values."""
        value = (value or "").strip().lower()
        if value not in STATUSES:
            raise ValidationError(
                f"Status must be one of: {', '.join(STATUSES)}.")
        return value

    @staticmethod
    def _as_id(value, label: str) -> int:
        """Coerce a value to a positive integer id."""
        try:
            ival = int(value)
        except (TypeError, ValueError):
            raise ValidationError(f"{label} must be a whole number.")
        if ival <= 0:
            raise ValidationError(f"{label} must be positive.")
        return ival
