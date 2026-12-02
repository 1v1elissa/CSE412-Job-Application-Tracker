-- CSE 412 Group 17: Job Application Tracker
-- Database schema (from the Phase 2 report)
-- Run this first on an empty database, then run seed.sql.

-- Strong entities

CREATE TABLE users (
    user_id     SERIAL,
    name        VARCHAR(100) NOT NULL,
    email       VARCHAR(254) NOT NULL UNIQUE,
    password    TEXT NOT NULL,
    grad_year   INTEGER,
    created_at  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    university  VARCHAR(254),
    PRIMARY KEY (user_id)
);

CREATE TABLE company (
    company_id    SERIAL,
    company_name  VARCHAR(254) NOT NULL UNIQUE,
    industry      VARCHAR(100),
    location      VARCHAR(254),
    website       VARCHAR(100),
    PRIMARY KEY (company_id)
);

CREATE TABLE skill (
    skill_id    SERIAL,
    skill_name  VARCHAR(100) NOT NULL UNIQUE,
    PRIMARY KEY (skill_id)
);

CREATE TABLE position (
    position_id  SERIAL,
    company_id   INTEGER NOT NULL,
    job_title    VARCHAR(254) NOT NULL,
    salary       NUMERIC(9,2),
    job_type     VARCHAR(100),
    location     VARCHAR(254),
    posting_url  VARCHAR(254),
    deadline     DATE,
    date_posted  DATE,
    work_mode    VARCHAR(32),
    PRIMARY KEY (position_id),
    FOREIGN KEY (company_id) REFERENCES company(company_id)
);

CREATE TABLE contact (
    contact_id  SERIAL,
    user_id     INTEGER NOT NULL,
    company_id  INTEGER NOT NULL,
    full_name   VARCHAR(100) NOT NULL,
    email       VARCHAR(254),
    phone       VARCHAR(32),
    PRIMARY KEY (contact_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (company_id) REFERENCES company(company_id)
);

CREATE TABLE application (
    application_id  SERIAL,
    user_id         INTEGER NOT NULL,
    position_id     INTEGER NOT NULL,
    date_applied    DATE NOT NULL,
    resume_version  VARCHAR(100),
    notes           TEXT,
    PRIMARY KEY (application_id),
    UNIQUE (user_id, position_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (position_id) REFERENCES position(position_id)
);

-- Weak entities

CREATE TABLE status_update (
    application_id  INTEGER NOT NULL,
    updated_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status_label    VARCHAR(32) NOT NULL,
    note            TEXT,
    PRIMARY KEY (application_id, updated_at),
    FOREIGN KEY (application_id) REFERENCES application(application_id)
        ON DELETE CASCADE
);

CREATE TABLE interview (
    application_id  INTEGER NOT NULL,
    round_number    INTEGER NOT NULL,
    interview_date  TIMESTAMP,
    interview_type  VARCHAR(32),
    notes           TEXT,
    PRIMARY KEY (application_id, round_number),
    FOREIGN KEY (application_id) REFERENCES application(application_id)
        ON DELETE CASCADE
);

-- Junction tables (M:N)

CREATE TABLE user_skill (
    user_id      INTEGER NOT NULL,
    skill_id     INTEGER NOT NULL,
    proficiency  VARCHAR(32),
    PRIMARY KEY (user_id, skill_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (skill_id) REFERENCES skill(skill_id)
);

CREATE TABLE position_skill (
    position_id  INTEGER NOT NULL,
    skill_id     INTEGER NOT NULL,
    importance   VARCHAR(32),
    PRIMARY KEY (position_id, skill_id),
    FOREIGN KEY (position_id) REFERENCES position(position_id),
    FOREIGN KEY (skill_id) REFERENCES skill(skill_id)
);

CREATE TABLE application_contact (
    application_id  INTEGER NOT NULL,
    contact_id      INTEGER NOT NULL,
    role            VARCHAR(100),
    PRIMARY KEY (application_id, contact_id),
    FOREIGN KEY (application_id) REFERENCES application(application_id)
        ON DELETE CASCADE,
    FOREIGN KEY (contact_id) REFERENCES contact(contact_id)
);

CREATE TABLE interview_contact (
    application_id  INTEGER NOT NULL,
    round_number    INTEGER NOT NULL,
    contact_id      INTEGER NOT NULL,
    PRIMARY KEY (application_id, round_number, contact_id),
    FOREIGN KEY (application_id, round_number)
        REFERENCES interview(application_id, round_number)
        ON DELETE CASCADE,
    FOREIGN KEY (contact_id) REFERENCES contact(contact_id)
);
