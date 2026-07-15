"""Unit tests for the domain model classes (pure, no database)."""

from studentmatchmaker.domain import Request, Student, Subject, Tutor


def test_tutor_from_row_and_full_name():
    row = {"tutor_id": 1, "first_name": "Maya", "last_name": "Rodriguez",
           "email": "maya@x.com", "phone": "555", "bio": "hi",
           "hourly_rate": "45.00", "active": 1, "created_at": None}
    t = Tutor.from_row(row)
    assert t.full_name == "Maya Rodriguez"
    assert t.hourly_rate == 45.0
    assert t.active is True


def test_tutor_inactive_flag():
    t = Tutor.from_row({"tutor_id": 2, "first_name": "A", "last_name": "B",
                        "active": 0})
    assert t.active is False
    assert "inactive" in str(t)


def test_subject_from_row_carries_proficiency():
    s = Subject.from_row({"subject_id": 3, "name": "Calculus",
                          "category": "Math", "level": "Advanced",
                          "proficiency": "Expert"})
    assert s.name == "Calculus"
    assert s.proficiency == "Expert"


def test_student_full_name_and_str():
    s = Student.from_row({"student_id": 5, "first_name": "Jordan",
                          "last_name": "Lee", "grade_level": "Grade 12"})
    assert s.full_name == "Jordan Lee"
    assert "Grade 12" in str(s)


def test_request_str_includes_names():
    r = Request.from_row({"request_id": 9, "student_id": 1, "subject_id": 2,
                          "status": "matched", "matched_tutor_id": 3,
                          "student_name": "Sam", "subject_name": "Calc",
                          "tutor_name": "Maya"})
    text = str(r)
    assert "Sam" in text and "Calc" in text and "Maya" in text
