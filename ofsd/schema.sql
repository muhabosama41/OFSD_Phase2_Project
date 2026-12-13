PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS admin (
    admin_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    username      VARCHAR(50)  NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name     VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS university (
    university_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name          VARCHAR(150) NOT NULL UNIQUE COLLATE NOCASE,
    city          VARCHAR(80),
    country       VARCHAR(80)  NOT NULL
);

CREATE TABLE IF NOT EXISTS department (
    department_id INTEGER PRIMARY KEY AUTOINCREMENT,
    university_id INTEGER NOT NULL REFERENCES university(university_id) ON DELETE RESTRICT,
    name          VARCHAR(120) NOT NULL COLLATE NOCASE,
    UNIQUE (university_id, name)
);

CREATE TABLE IF NOT EXISTS faculty (
    faculty_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    department_id   INTEGER NOT NULL REFERENCES department(department_id) ON DELETE RESTRICT,
    full_name       VARCHAR(100) NOT NULL,
    academic_title  VARCHAR(50)  NOT NULL,
    email           VARCHAR(100) NOT NULL UNIQUE COLLATE NOCASE,
    phone           VARCHAR(30),
    office_location VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS course (
    course_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    department_id INTEGER NOT NULL REFERENCES department(department_id) ON DELETE CASCADE,
    course_code   VARCHAR(20)  NOT NULL COLLATE NOCASE,
    course_name   VARCHAR(150) NOT NULL,
    UNIQUE (department_id, course_code)
);

CREATE TABLE IF NOT EXISTS faculty_course (
    faculty_id INTEGER NOT NULL REFERENCES faculty(faculty_id) ON DELETE CASCADE,
    course_id  INTEGER NOT NULL REFERENCES course(course_id)   ON DELETE CASCADE,
    PRIMARY KEY (faculty_id, course_id)
);

CREATE TABLE IF NOT EXISTS expertise_area (
    expertise_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name         VARCHAR(100) NOT NULL UNIQUE COLLATE NOCASE
);

CREATE TABLE IF NOT EXISTS faculty_expertise (
    faculty_id   INTEGER NOT NULL REFERENCES faculty(faculty_id) ON DELETE CASCADE,
    expertise_id INTEGER NOT NULL REFERENCES expertise_area(expertise_id) ON DELETE RESTRICT,
    PRIMARY KEY (faculty_id, expertise_id)
);

CREATE TABLE IF NOT EXISTS professional_interest (
    interest_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name        VARCHAR(100) NOT NULL UNIQUE COLLATE NOCASE
);

CREATE TABLE IF NOT EXISTS faculty_interest (
    faculty_id  INTEGER NOT NULL REFERENCES faculty(faculty_id) ON DELETE CASCADE,
    interest_id INTEGER NOT NULL REFERENCES professional_interest(interest_id) ON DELETE RESTRICT,
    PRIMARY KEY (faculty_id, interest_id)
);
