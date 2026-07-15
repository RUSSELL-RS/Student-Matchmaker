"""Defines the MySQLPersistenceWrapper class.

All SQL lives in named constants and every value is passed as a bound
parameter (never string-interpolated), so the layer is safe against SQL
injection. Connections come from a pool and are always returned to it.
"""

import inspect
import json

from mysql import connector
from mysql.connector.pooling import MySQLConnectionPool

from studentmatchmaker.application_base import ApplicationBase
from studentmatchmaker.domain import Request, Student, Subject, Tutor
from studentmatchmaker.errors import DuplicateError, PersistenceError


class MySQLPersistenceWrapper(ApplicationBase):
    """Data-access layer for Student-Matchmaker."""

    # ---- subject SQL ----
    _SQL_SUBJECT_INSERT = (
        "INSERT INTO subject (name, category, level) VALUES (%s, %s, %s)")
    _SQL_SUBJECT_SELECT_ALL = (
        "SELECT * FROM subject ORDER BY name")
    _SQL_SUBJECT_SELECT_BY_ID = (
        "SELECT * FROM subject WHERE subject_id = %s")
    _SQL_SUBJECT_SELECT_BY_NAME = (
        "SELECT * FROM subject WHERE name = %s")
    _SQL_SUBJECT_UPDATE = (
        "UPDATE subject SET name=%s, category=%s, level=%s WHERE subject_id=%s")
    _SQL_SUBJECT_DELETE = (
        "DELETE FROM subject WHERE subject_id = %s")

    # ---- tutor SQL ----
    _SQL_TUTOR_INSERT = (
        "INSERT INTO tutor (first_name, last_name, email, phone, bio, "
        "hourly_rate, active) VALUES (%s, %s, %s, %s, %s, %s, %s)")
    _SQL_TUTOR_SELECT_ALL = (
        "SELECT * FROM tutor ORDER BY last_name, first_name")
    _SQL_TUTOR_SELECT_ACTIVE = (
        "SELECT * FROM tutor WHERE active = 1 ORDER BY last_name, first_name")
    _SQL_TUTOR_SELECT_BY_ID = (
        "SELECT * FROM tutor WHERE tutor_id = %s")
    _SQL_TUTOR_UPDATE = (
        "UPDATE tutor SET first_name=%s, last_name=%s, email=%s, phone=%s, "
        "bio=%s, hourly_rate=%s, active=%s WHERE tutor_id=%s")
    _SQL_TUTOR_DELETE = (
        "DELETE FROM tutor WHERE tutor_id = %s")

    # ---- student SQL ----
    _SQL_STUDENT_INSERT = (
        "INSERT INTO student (first_name, last_name, email, phone, "
        "grade_level) VALUES (%s, %s, %s, %s, %s)")
    _SQL_STUDENT_SELECT_ALL = (
        "SELECT * FROM student ORDER BY last_name, first_name")
    _SQL_STUDENT_SELECT_BY_ID = (
        "SELECT * FROM student WHERE student_id = %s")
    _SQL_STUDENT_UPDATE = (
        "UPDATE student SET first_name=%s, last_name=%s, email=%s, phone=%s, "
        "grade_level=%s WHERE student_id=%s")
    _SQL_STUDENT_DELETE = (
        "DELETE FROM student WHERE student_id = %s")

    # ---- xref SQL ----
    _SQL_XREF_INSERT = (
        "INSERT INTO tutor_subject_xref (tutor_id, subject_id, proficiency) "
        "VALUES (%s, %s, %s)")
    _SQL_XREF_DELETE = (
        "DELETE FROM tutor_subject_xref WHERE tutor_id=%s AND subject_id=%s")
    _SQL_SUBJECTS_FOR_TUTOR = (
        "SELECT s.*, x.proficiency FROM subject s "
        "JOIN tutor_subject_xref x ON x.subject_id = s.subject_id "
        "WHERE x.tutor_id = %s ORDER BY s.name")

    # ---- search SQL ----
    _SQL_TUTORS_FOR_SUBJECT_NAME = (
        "SELECT t.*, x.proficiency FROM tutor t "
        "JOIN tutor_subject_xref x ON x.tutor_id = t.tutor_id "
        "JOIN subject s ON s.subject_id = x.subject_id "
        "WHERE s.name = %s AND t.active = 1 "
        "ORDER BY t.hourly_rate DESC")

    # ---- request SQL ----
    _SQL_REQUEST_INSERT = (
        "INSERT INTO student_request (student_id, subject_id, notes) "
        "VALUES (%s, %s, %s)")
    _SQL_REQUEST_SELECT_JOINED = (
        "SELECT r.*, "
        "CONCAT(st.first_name,' ',st.last_name) AS student_name, "
        "s.name AS subject_name, "
        "CONCAT(t.first_name,' ',t.last_name) AS tutor_name "
        "FROM student_request r "
        "JOIN student st ON st.student_id = r.student_id "
        "JOIN subject s ON s.subject_id = r.subject_id "
        "LEFT JOIN tutor t ON t.tutor_id = r.matched_tutor_id ")
    _SQL_REQUEST_BY_ID = _SQL_REQUEST_SELECT_JOINED + "WHERE r.request_id = %s"
    _SQL_REQUEST_ALL = _SQL_REQUEST_SELECT_JOINED + "ORDER BY r.requested_at DESC"
    _SQL_REQUEST_BY_STATUS = (
        _SQL_REQUEST_SELECT_JOINED + "WHERE r.status = %s ORDER BY r.requested_at DESC")
    _SQL_REQUEST_MATCH = (
        "UPDATE student_request SET matched_tutor_id=%s, status='matched' "
        "WHERE request_id=%s")
    _SQL_REQUEST_CLOSE = (
        "UPDATE student_request SET status='closed' WHERE request_id=%s")
    _SQL_REQUEST_DELETE = (
        "DELETE FROM student_request WHERE request_id = %s")

    # ---- report SQL ----
    _SQL_REPORT_TUTORS_PER_SUBJECT = (
        "SELECT s.name AS subject, s.category, "
        "COUNT(DISTINCT CASE WHEN t.active=1 THEN t.tutor_id END) AS tutor_count "
        "FROM subject s "
        "LEFT JOIN tutor_subject_xref x ON x.subject_id = s.subject_id "
        "LEFT JOIN tutor t ON t.tutor_id = x.tutor_id "
        "GROUP BY s.subject_id ORDER BY tutor_count DESC, s.name")
    _SQL_REPORT_SUBJECTS_PER_TUTOR = (
        "SELECT CONCAT(t.first_name,' ',t.last_name) AS tutor, "
        "t.active, COUNT(x.subject_id) AS subject_count "
        "FROM tutor t "
        "LEFT JOIN tutor_subject_xref x ON x.tutor_id = t.tutor_id "
        "GROUP BY t.tutor_id ORDER BY subject_count DESC, tutor")
    _SQL_REPORT_OPEN_REQUESTS = (
        "SELECT r.request_id, "
        "CONCAT(st.first_name,' ',st.last_name) AS student_name, "
        "s.name AS subject_name, "
        "(SELECT COUNT(*) FROM tutor_subject_xref x "
        "  JOIN tutor t ON t.tutor_id = x.tutor_id "
        "  WHERE x.subject_id = r.subject_id AND t.active = 1) AS candidate_tutors "
        "FROM student_request r "
        "JOIN student st ON st.student_id = r.student_id "
        "JOIN subject s ON s.subject_id = r.subject_id "
        "WHERE r.status = 'open' ORDER BY candidate_tutors ASC, r.requested_at")
    _SQL_REPORT_COVERAGE_GAPS = (
        "SELECT s.name AS subject, s.category FROM subject s "
        "LEFT JOIN tutor_subject_xref x ON x.subject_id = s.subject_id "
        "LEFT JOIN tutor t ON t.tutor_id = x.tutor_id AND t.active = 1 "
        "GROUP BY s.subject_id HAVING COUNT(t.tutor_id) = 0 ORDER BY s.name")

    def __init__(self, config: dict) -> None:
        """Initialize object."""
        self._config_dict = config
        self.META = config["meta"]
        self.DATABASE = config["database"]
        super().__init__(subclass_name=self.__class__.__name__,
                         logfile_prefix_name=self.META["log_prefix"])

        self.DB_CONFIG = {
            "database": self.DATABASE["connection"]["config"]["database"],
            "user": self.DATABASE["connection"]["config"]["user"],
            "password": self.DATABASE["connection"]["config"].get("password", ""),
            "host": self.DATABASE["connection"]["config"]["host"],
            "port": self.DATABASE["connection"]["config"]["port"],
        }
        self._connection_pool = None
        self._logger.log_debug(
            f'{inspect.currentframe().f_code.co_name}: initialized')

    # ================================================================= #
    #  Subject                                                          #
    # ================================================================= #

    def create_subject(self, subject: Subject) -> int:
        """Insert a subject and return its new id."""
        return self._execute(self._SQL_SUBJECT_INSERT,
                             (subject.name, subject.category, subject.level))

    def get_subject(self, subject_id: int):
        """Return a Subject by id, or None."""
        row = self._fetch_one(self._SQL_SUBJECT_SELECT_BY_ID, (subject_id,))
        return Subject.from_row(row) if row else None

    def get_subject_by_name(self, name: str):
        """Return a Subject by exact name, or None."""
        row = self._fetch_one(self._SQL_SUBJECT_SELECT_BY_NAME, (name,))
        return Subject.from_row(row) if row else None

    def get_all_subjects(self) -> list:
        """Return all subjects."""
        return [Subject.from_row(r)
                for r in self._fetch_all(self._SQL_SUBJECT_SELECT_ALL)]

    def update_subject(self, subject: Subject) -> int:
        """Update a subject; return affected row count."""
        return self._execute(
            self._SQL_SUBJECT_UPDATE,
            (subject.name, subject.category, subject.level, subject.subject_id),
            return_rowcount=True)

    def delete_subject(self, subject_id: int) -> int:
        """Delete a subject; return affected row count."""
        return self._execute(self._SQL_SUBJECT_DELETE, (subject_id,),
                             return_rowcount=True)

    # ================================================================= #
    #  Tutor                                                            #
    # ================================================================= #

    def create_tutor(self, tutor: Tutor) -> int:
        """Insert a tutor and return its new id."""
        return self._execute(
            self._SQL_TUTOR_INSERT,
            (tutor.first_name, tutor.last_name, tutor.email, tutor.phone,
             tutor.bio, tutor.hourly_rate, 1 if tutor.active else 0))

    def get_tutor(self, tutor_id: int):
        """Return a Tutor by id, or None."""
        row = self._fetch_one(self._SQL_TUTOR_SELECT_BY_ID, (tutor_id,))
        return Tutor.from_row(row) if row else None

    def get_all_tutors(self, active_only: bool = False) -> list:
        """Return all tutors (optionally only active ones)."""
        sql = self._SQL_TUTOR_SELECT_ACTIVE if active_only else self._SQL_TUTOR_SELECT_ALL
        return [Tutor.from_row(r) for r in self._fetch_all(sql)]

    def update_tutor(self, tutor: Tutor) -> int:
        """Update a tutor; return affected row count."""
        return self._execute(
            self._SQL_TUTOR_UPDATE,
            (tutor.first_name, tutor.last_name, tutor.email, tutor.phone,
             tutor.bio, tutor.hourly_rate, 1 if tutor.active else 0,
             tutor.tutor_id),
            return_rowcount=True)

    def delete_tutor(self, tutor_id: int) -> int:
        """Delete a tutor; return affected row count."""
        return self._execute(self._SQL_TUTOR_DELETE, (tutor_id,),
                             return_rowcount=True)

    # ================================================================= #
    #  Student                                                          #
    # ================================================================= #

    def create_student(self, student: Student) -> int:
        """Insert a student and return its new id."""
        return self._execute(
            self._SQL_STUDENT_INSERT,
            (student.first_name, student.last_name, student.email,
             student.phone, student.grade_level))

    def get_student(self, student_id: int):
        """Return a Student by id, or None."""
        row = self._fetch_one(self._SQL_STUDENT_SELECT_BY_ID, (student_id,))
        return Student.from_row(row) if row else None

    def get_all_students(self) -> list:
        """Return all students."""
        return [Student.from_row(r)
                for r in self._fetch_all(self._SQL_STUDENT_SELECT_ALL)]

    def update_student(self, student: Student) -> int:
        """Update a student; return affected row count."""
        return self._execute(
            self._SQL_STUDENT_UPDATE,
            (student.first_name, student.last_name, student.email,
             student.phone, student.grade_level, student.student_id),
            return_rowcount=True)

    def delete_student(self, student_id: int) -> int:
        """Delete a student; return affected row count."""
        return self._execute(self._SQL_STUDENT_DELETE, (student_id,),
                             return_rowcount=True)

    # ================================================================= #
    #  Assignments (tutor_subject_xref)                                 #
    # ================================================================= #

    def assign_subject(self, tutor_id: int, subject_id: int,
                       proficiency: str = "Intermediate") -> int:
        """Link a tutor to a subject."""
        return self._execute(self._SQL_XREF_INSERT,
                             (tutor_id, subject_id, proficiency))

    def unassign_subject(self, tutor_id: int, subject_id: int) -> int:
        """Remove the link between a tutor and a subject."""
        return self._execute(self._SQL_XREF_DELETE, (tutor_id, subject_id),
                             return_rowcount=True)

    def get_subjects_for_tutor(self, tutor_id: int) -> list:
        """Return the subjects a tutor teaches (with proficiency)."""
        return [Subject.from_row(r)
                for r in self._fetch_all(self._SQL_SUBJECTS_FOR_TUTOR, (tutor_id,))]

    # ================================================================= #
    #  Search                                                           #
    # ================================================================= #

    def find_tutors_by_subject_name(self, subject_name: str) -> list:
        """Return active tutors who teach a subject, priciest first."""
        return [Tutor.from_row(r)
                for r in self._fetch_all(self._SQL_TUTORS_FOR_SUBJECT_NAME,
                                         (subject_name,))]

    # ================================================================= #
    #  Requests                                                         #
    # ================================================================= #

    def create_request(self, student_id: int, subject_id: int,
                       notes: str = None) -> int:
        """Create an open student request."""
        return self._execute(self._SQL_REQUEST_INSERT,
                             (student_id, subject_id, notes))

    def get_request(self, request_id: int):
        """Return a Request (with joined names) by id, or None."""
        row = self._fetch_one(self._SQL_REQUEST_BY_ID, (request_id,))
        return Request.from_row(row) if row else None

    def get_all_requests(self, status: str = None) -> list:
        """Return all requests, optionally filtered by status."""
        if status:
            rows = self._fetch_all(self._SQL_REQUEST_BY_STATUS, (status,))
        else:
            rows = self._fetch_all(self._SQL_REQUEST_ALL)
        return [Request.from_row(r) for r in rows]

    def match_request(self, request_id: int, tutor_id: int) -> int:
        """Assign a tutor to a request and mark it matched."""
        return self._execute(self._SQL_REQUEST_MATCH, (tutor_id, request_id),
                             return_rowcount=True)

    def close_request(self, request_id: int) -> int:
        """Mark a request closed."""
        return self._execute(self._SQL_REQUEST_CLOSE, (request_id,),
                             return_rowcount=True)

    def delete_request(self, request_id: int) -> int:
        """Delete a request."""
        return self._execute(self._SQL_REQUEST_DELETE, (request_id,),
                             return_rowcount=True)

    # ================================================================= #
    #  Reports                                                          #
    # ================================================================= #

    def report_tutors_per_subject(self) -> list:
        """Rows: subject, category, active tutor_count."""
        return self._fetch_all(self._SQL_REPORT_TUTORS_PER_SUBJECT)

    def report_subjects_per_tutor(self) -> list:
        """Rows: tutor, active, subject_count."""
        return self._fetch_all(self._SQL_REPORT_SUBJECTS_PER_TUTOR)

    def report_open_requests(self) -> list:
        """Rows: request_id, student_name, subject_name, candidate_tutors."""
        return self._fetch_all(self._SQL_REPORT_OPEN_REQUESTS)

    def report_coverage_gaps(self) -> list:
        """Rows: subject, category for subjects with no active tutor."""
        return self._fetch_all(self._SQL_REPORT_COVERAGE_GAPS)

    # ================================================================= #
    #  Private helpers                                                  #
    # ================================================================= #

    def _fetch_all(self, sql: str, params: tuple = None) -> list:
        """Run a SELECT and return all rows as dicts."""
        cnx = self._get_connection()
        try:
            cursor = cnx.cursor(dictionary=True)
            cursor.execute(sql, params or ())
            rows = cursor.fetchall()
            cursor.close()
            return rows
        except connector.Error as err:
            self._raise_persistence_error(err)
        finally:
            cnx.close()

    def _fetch_one(self, sql: str, params: tuple = None):
        """Run a SELECT and return the first row as a dict, or None."""
        cnx = self._get_connection()
        try:
            cursor = cnx.cursor(dictionary=True)
            cursor.execute(sql, params or ())
            row = cursor.fetchone()
            cursor.close()
            return row
        except connector.Error as err:
            self._raise_persistence_error(err)
        finally:
            cnx.close()

    def _execute(self, sql: str, params: tuple = None,
                 return_rowcount: bool = False) -> int:
        """Run an INSERT/UPDATE/DELETE.

        Returns lastrowid for inserts, or affected row count when
        return_rowcount is True.
        """
        cnx = self._get_connection()
        try:
            cursor = cnx.cursor()
            cursor.execute(sql, params or ())
            cnx.commit()
            result = cursor.rowcount if return_rowcount else cursor.lastrowid
            cursor.close()
            return result
        except connector.Error as err:
            cnx.rollback()
            self._raise_persistence_error(err)
        finally:
            cnx.close()

    def _raise_persistence_error(self, err):
        """Translate a MySQL error into a typed application error."""
        self._logger.log_error(
            f'{inspect.currentframe().f_back.f_code.co_name}: {err}')
        # 1062 = duplicate entry for a unique key.
        if getattr(err, "errno", None) == 1062:
            raise DuplicateError(str(err)) from err
        raise PersistenceError(str(err)) from err

    def _get_connection(self):
        """Get a pooled connection (creating the pool on first use)."""
        return self._get_connection_pool().get_connection()

    def _get_connection_pool(self) -> MySQLConnectionPool:
        """Return the connection pool, creating it on first use."""
        if self._connection_pool is None:
            self._connection_pool = \
                self._initialize_database_connection_pool(self.DB_CONFIG)
        return self._connection_pool

    def _initialize_database_connection_pool(self, config: dict) -> MySQLConnectionPool:
        """Initialize the database connection pool."""
        try:
            self._logger.log_debug('Creating connection pool...')
            cnx_pool = MySQLConnectionPool(
                pool_name=self.DATABASE["pool"]["name"],
                pool_size=self.DATABASE["pool"]["size"],
                pool_reset_session=self.DATABASE["pool"]["reset_session"],
                use_pure=self.DATABASE["pool"]["use_pure"],
                **config)
            self._logger.log_debug(
                f'{inspect.currentframe().f_code.co_name}: connection pool created')
            return cnx_pool
        except connector.Error as err:
            self._logger.log_error(
                f'{inspect.currentframe().f_code.co_name}: pool error: {err}')
            self._logger.log_error(
                f'Check DB config:\n{json.dumps(self.DATABASE)}')
            raise PersistenceError(
                f'Could not connect to the database: {err}') from err
