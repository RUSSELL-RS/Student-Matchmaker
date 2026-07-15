-- ============================================================
--  Student-Matchmaker : seed data
--  Explicit IDs keep the cross-reference rows deterministic.
--  Includes deliberate edge cases for the reports:
--    * "Statistics" has no tutors (coverage gap)
--    * one inactive tutor
--    * open / matched / closed requests
-- ============================================================

USE student_matchmaker;

-- ---- subjects ----
INSERT INTO subject (subject_id, name, category, level) VALUES
    (1, 'Calculus',           'Mathematics', 'Advanced'),
    (2, 'Algebra',            'Mathematics', 'Beginner'),
    (3, 'Physics',            'Science',     'Advanced'),
    (4, 'Chemistry',          'Science',     'Intermediate'),
    (5, 'Biology',            'Science',     'Intermediate'),
    (6, 'English Literature', 'Humanities',  'All Levels'),
    (7, 'Spanish',            'Languages',   'Beginner'),
    (8, 'Computer Science',   'Technology',  'Intermediate'),
    (9, 'Statistics',         'Mathematics', 'Intermediate');

-- ---- tutors ----
INSERT INTO tutor (tutor_id, first_name, last_name, email, phone, bio, hourly_rate, active) VALUES
    (1, 'Maya',   'Rodriguez', 'maya.rodriguez@example.com',  '555-0101', 'Math and physics, 8 years experience.',        45.00, 1),
    (2, 'Daniel', 'Osei',      'daniel.osei@example.com',     '555-0102', 'Calculus and intro programming.',              38.00, 1),
    (3, 'Priya',  'Nair',      'priya.nair@example.com',      '555-0103', 'Algebra specialist, patient with beginners.',  30.00, 1),
    (4, 'Liam',   'Chen',      'liam.chen@example.com',       '555-0104', 'Physics and chemistry lab prep.',              42.00, 1),
    (5, 'Sofia',  'Garcia',    'sofia.garcia@example.com',    '555-0105', 'Native Spanish speaker, also lit essays.',     35.00, 1),
    (6, 'Noah',   'Williams',  'noah.williams@example.com',   '555-0106', 'Biology and chemistry tutoring.',              28.00, 1),
    (7, 'Amara',  'Okafor',    'amara.okafor@example.com',    '555-0107', 'Computer science and advanced calculus.',      50.00, 1),
    (8, 'Ethan',  'Brooks',    'ethan.brooks@example.com',    '555-0108', 'Literature and Spanish; currently on leave.',  33.00, 0);

-- ---- students ----
INSERT INTO student (student_id, first_name, last_name, email, phone, grade_level) VALUES
    (1, 'Jordan', 'Lee',       'jordan.lee@example.com',       '555-0201', 'Grade 12'),
    (2, 'Emma',   'Clarke',    'emma.clarke@example.com',      '555-0202', 'Grade 10'),
    (3, 'Tyler',  'Nguyen',    'tyler.nguyen@example.com',     '555-0203', 'College Freshman'),
    (4, 'Aisha',  'Khan',      'aisha.khan@example.com',       '555-0204', 'Grade 11'),
    (5, 'Marcus', 'Reed',      'marcus.reed@example.com',      '555-0205', 'Grade 9'),
    (6, 'Lucia',  'Fernandez', 'lucia.fernandez@example.com',  '555-0206', 'College Sophomore');

-- ---- tutor_subject_xref (who teaches what) ----
INSERT INTO tutor_subject_xref (tutor_id, subject_id, proficiency) VALUES
    (1, 1, 'Expert'),        -- Maya: Calculus
    (1, 2, 'Advanced'),      -- Maya: Algebra
    (1, 3, 'Advanced'),      -- Maya: Physics
    (2, 1, 'Advanced'),      -- Daniel: Calculus
    (2, 8, 'Expert'),        -- Daniel: Computer Science
    (3, 1, 'Intermediate'),  -- Priya: Calculus
    (3, 2, 'Expert'),        -- Priya: Algebra
    (3, 4, 'Advanced'),      -- Priya: Chemistry
    (4, 3, 'Expert'),        -- Liam: Physics
    (4, 4, 'Expert'),        -- Liam: Chemistry
    (5, 7, 'Expert'),        -- Sofia: Spanish
    (5, 6, 'Advanced'),      -- Sofia: English Literature
    (6, 5, 'Advanced'),      -- Noah: Biology
    (6, 4, 'Intermediate'),  -- Noah: Chemistry
    (7, 8, 'Expert'),        -- Amara: Computer Science
    (7, 1, 'Advanced'),      -- Amara: Calculus
    (8, 6, 'Intermediate'),  -- Ethan: English Literature
    (8, 7, 'Intermediate');  -- Ethan: Spanish

-- ---- student_request (open / matched / closed) ----
INSERT INTO student_request (request_id, student_id, subject_id, status, matched_tutor_id, notes) VALUES
    (1, 1, 1, 'matched', 1,    'Needs help before AP exam.'),          -- Jordan -> Calculus -> Maya
    (2, 2, 7, 'open',    NULL, 'Beginner, conversational focus.'),      -- Emma -> Spanish
    (3, 3, 8, 'open',    NULL, 'Intro to Python for CS101.'),           -- Tyler -> Computer Science
    (4, 4, 4, 'matched', 4,    'Lab report support.'),                  -- Aisha -> Chemistry -> Liam
    (5, 5, 5, 'open',    NULL, 'Cell biology unit.'),                   -- Marcus -> Biology
    (6, 6, 3, 'closed',  4,    'Semester finished, resolved.'),         -- Lucia -> Physics -> Liam
    (7, 1, 9, 'open',    NULL, 'Stats elective, no tutor available.');  -- Jordan -> Statistics (coverage gap)
