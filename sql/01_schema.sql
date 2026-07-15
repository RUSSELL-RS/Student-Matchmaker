-- ============================================================
--  Student-Matchmaker : schema (DDL)
--  Fully idempotent clean rebuild: drops the entire database and
--  recreates it from scratch, so running this script always yields a
--  pristine schema regardless of prior state.
-- ============================================================

DROP DATABASE IF EXISTS student_matchmaker;

CREATE DATABASE student_matchmaker
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE student_matchmaker;

-- ------------------------------------------------------------
--  subject : topics offered
-- ------------------------------------------------------------
CREATE TABLE subject (
    subject_id  INT UNSIGNED NOT NULL AUTO_INCREMENT,
    name        VARCHAR(100) NOT NULL,
    category    VARCHAR(60)  NOT NULL DEFAULT 'General',
    level       VARCHAR(30)  NOT NULL DEFAULT 'All Levels',
    created_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (subject_id),
    UNIQUE KEY uq_subject_name (name)
) ENGINE=InnoDB;

-- ------------------------------------------------------------
--  tutor : people who teach subjects
-- ------------------------------------------------------------
CREATE TABLE tutor (
    tutor_id     INT UNSIGNED NOT NULL AUTO_INCREMENT,
    first_name   VARCHAR(60)  NOT NULL,
    last_name    VARCHAR(60)  NOT NULL,
    email        VARCHAR(120) NOT NULL,
    phone        VARCHAR(30)  DEFAULT NULL,
    bio          TEXT         DEFAULT NULL,
    hourly_rate  DECIMAL(6,2) NOT NULL DEFAULT 0.00,
    active       TINYINT(1)   NOT NULL DEFAULT 1,
    created_at   TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (tutor_id),
    UNIQUE KEY uq_tutor_email (email)
) ENGINE=InnoDB;

-- ------------------------------------------------------------
--  student : people requesting help
-- ------------------------------------------------------------
CREATE TABLE student (
    student_id   INT UNSIGNED NOT NULL AUTO_INCREMENT,
    first_name   VARCHAR(60)  NOT NULL,
    last_name    VARCHAR(60)  NOT NULL,
    email        VARCHAR(120) NOT NULL,
    phone        VARCHAR(30)  DEFAULT NULL,
    grade_level  VARCHAR(30)  DEFAULT NULL,
    created_at   TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (student_id),
    UNIQUE KEY uq_student_email (email)
) ENGINE=InnoDB;

-- ------------------------------------------------------------
--  tutor_subject_xref : many-to-many (which tutors teach which subjects)
-- ------------------------------------------------------------
CREATE TABLE tutor_subject_xref (
    tutor_id     INT UNSIGNED NOT NULL,
    subject_id   INT UNSIGNED NOT NULL,
    proficiency  VARCHAR(20)  NOT NULL DEFAULT 'Intermediate',
    created_at   TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (tutor_id, subject_id),
    CONSTRAINT fk_xref_tutor FOREIGN KEY (tutor_id)
        REFERENCES tutor (tutor_id)   ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_xref_subject FOREIGN KEY (subject_id)
        REFERENCES subject (subject_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- ------------------------------------------------------------
--  student_request : a student's request for help in a subject
-- ------------------------------------------------------------
CREATE TABLE student_request (
    request_id        INT UNSIGNED NOT NULL AUTO_INCREMENT,
    student_id        INT UNSIGNED NOT NULL,
    subject_id        INT UNSIGNED NOT NULL,
    status            ENUM('open','matched','closed') NOT NULL DEFAULT 'open',
    matched_tutor_id  INT UNSIGNED DEFAULT NULL,
    notes             VARCHAR(255) DEFAULT NULL,
    requested_at      TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (request_id),
    CONSTRAINT fk_req_student FOREIGN KEY (student_id)
        REFERENCES student (student_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_req_subject FOREIGN KEY (subject_id)
        REFERENCES subject (subject_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_req_tutor FOREIGN KEY (matched_tutor_id)
        REFERENCES tutor (tutor_id) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE INDEX idx_req_status  ON student_request (status);
CREATE INDEX idx_req_subject ON student_request (subject_id);
