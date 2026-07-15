"""Unit tests for the service layer.

The persistence layer is mocked, so these tests run anywhere with just
pytest installed — no database required. They exercise validation and the
orchestration rules that are the heart of the service layer.
"""

from unittest.mock import MagicMock, patch

import pytest

from studentmatchmaker.domain import Request, Student, Subject, Tutor
from studentmatchmaker.errors import (
    DuplicateError,
    NotFoundError,
    ValidationError,
)
from studentmatchmaker.service_layer.app_services import AppServices

_CONFIG = {
    "meta": {"version": "v1", "app_name": "Test", "log_prefix": "test"},
    "database": {
        "pool": {"name": "t", "size": 1, "reset_session": True, "use_pure": True},
        "connection": {"config": {"database": "t", "user": "t", "password": "",
                                  "host": "localhost", "port": 3306}},
    },
}


@pytest.fixture
def svc():
    """An AppServices instance with a mocked DB and silenced logging."""
    with patch("studentmatchmaker.service_layer.app_services.MySQLPersistenceWrapper"), \
         patch("studentmatchmaker.application_base.LoggingService"), \
         patch("studentmatchmaker.application_base.Settings"):
        service = AppServices(_CONFIG)
    service.DB = MagicMock()
    service._logger = MagicMock()
    return service


# --------------------------------------------------------------------- #
#  Validation                                                           #
# --------------------------------------------------------------------- #

def test_add_tutor_requires_first_name(svc):
    with pytest.raises(ValidationError):
        svc.add_tutor("", "Doe", "j@x.com")
    svc.DB.create_tutor.assert_not_called()


def test_add_tutor_rejects_bad_email(svc):
    with pytest.raises(ValidationError):
        svc.add_tutor("Jane", "Doe", "not-an-email")


def test_add_tutor_rejects_negative_rate(svc):
    with pytest.raises(ValidationError):
        svc.add_tutor("Jane", "Doe", "jane@x.com", hourly_rate=-1)


def test_add_tutor_happy_path(svc):
    svc.DB.create_tutor.return_value = 42
    tutor = svc.add_tutor("Jane", "Doe", "jane@x.com", hourly_rate=30)
    assert tutor.tutor_id == 42
    assert tutor.full_name == "Jane Doe"
    svc.DB.create_tutor.assert_called_once()


def test_add_subject_defaults(svc):
    svc.DB.create_subject.return_value = 7
    subject = svc.add_subject("Calculus")
    assert subject.subject_id == 7
    assert subject.category == "General"
    assert subject.level == "All Levels"


@pytest.mark.parametrize("value", ["expert", "EXPERT", " Expert "])
def test_proficiency_is_normalized(svc, value):
    svc.DB.get_tutor.return_value = Tutor(tutor_id=1, active=True)
    svc.DB.get_subject.return_value = Subject(subject_id=2, name="Calc")
    svc.assign_subject(1, 2, value)
    args = svc.DB.assign_subject.call_args.args
    assert args == (1, 2, "Expert")


def test_invalid_proficiency_rejected(svc):
    svc.DB.get_tutor.return_value = Tutor(tutor_id=1, active=True)
    svc.DB.get_subject.return_value = Subject(subject_id=2)
    with pytest.raises(ValidationError):
        svc.assign_subject(1, 2, "Wizard")


# --------------------------------------------------------------------- #
#  Not found / duplicate                                                #
# --------------------------------------------------------------------- #

def test_get_tutor_missing_raises_not_found(svc):
    svc.DB.get_tutor.return_value = None
    with pytest.raises(NotFoundError):
        svc.get_tutor(999)


def test_assign_duplicate_becomes_validation_error(svc):
    svc.DB.get_tutor.return_value = Tutor(tutor_id=1, first_name="A", last_name="B", active=True)
    svc.DB.get_subject.return_value = Subject(subject_id=2, name="Calc")
    svc.DB.assign_subject.side_effect = DuplicateError("dup")
    with pytest.raises(ValidationError):
        svc.assign_subject(1, 2, "Expert")


def test_find_tutors_unknown_subject_raises_not_found(svc):
    svc.DB.get_subject_by_name.return_value = None
    with pytest.raises(NotFoundError):
        svc.find_tutors_for_subject("Nonexistent")


# --------------------------------------------------------------------- #
#  match_request orchestration                                          #
# --------------------------------------------------------------------- #

def _open_request():
    return Request(request_id=1, subject_id=5, status="open",
                   subject_name="Calculus", student_name="Sam")


def test_match_request_success(svc):
    svc.DB.get_request.return_value = _open_request()
    svc.DB.get_tutor.return_value = Tutor(tutor_id=2, first_name="T", last_name="U", active=True)
    svc.DB.get_subjects_for_tutor.return_value = [Subject(subject_id=5)]
    svc.match_request(1, 2)
    svc.DB.match_request.assert_called_once_with(1, 2)


def test_match_request_tutor_does_not_teach_subject(svc):
    svc.DB.get_request.return_value = _open_request()
    svc.DB.get_tutor.return_value = Tutor(tutor_id=2, first_name="T", last_name="U", active=True)
    svc.DB.get_subjects_for_tutor.return_value = [Subject(subject_id=99)]  # not 5
    with pytest.raises(ValidationError):
        svc.match_request(1, 2)
    svc.DB.match_request.assert_not_called()


def test_match_request_rejects_inactive_tutor(svc):
    svc.DB.get_request.return_value = _open_request()
    svc.DB.get_tutor.return_value = Tutor(tutor_id=2, first_name="T", last_name="U", active=False)
    with pytest.raises(ValidationError):
        svc.match_request(1, 2)
    svc.DB.match_request.assert_not_called()


def test_match_request_rejects_closed_request(svc):
    closed = _open_request()
    closed.status = "closed"
    svc.DB.get_request.return_value = closed
    svc.DB.get_tutor.return_value = Tutor(tutor_id=2, active=True)
    with pytest.raises(ValidationError):
        svc.match_request(1, 2)
    svc.DB.match_request.assert_not_called()


# --------------------------------------------------------------------- #
#  Requests: create validates references                               #
# --------------------------------------------------------------------- #

def test_create_request_validates_student_and_subject(svc):
    svc.DB.get_student.return_value = None  # missing student
    with pytest.raises(NotFoundError):
        svc.create_request(1, 2)
    svc.DB.create_request.assert_not_called()


def test_list_requests_rejects_bad_status(svc):
    with pytest.raises(ValidationError):
        svc.list_requests("bogus")
