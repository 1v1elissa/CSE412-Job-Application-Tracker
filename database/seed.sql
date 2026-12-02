-- CSE 412 Group 17: Job Application Tracker
-- Sample data (from the Phase 2 report). Run after schema.sql.
-- Note: the sample passwords are placeholders, not real password hashes.

INSERT INTO users (user_id, name, email, password, grad_year, created_at, university) VALUES
(1, 'Syna Malhan', 'smalhan@asu.edu', '$2b$12$eImiTXuWVxfM37uY4JANjO', 2027, '2026-01-15 09:00:00', 'Arizona State University'),
(2, 'Melissa Diaz Paniagua', 'mdiazpaniagua@asu.edu', '$2b$12$eImiTXuWVxfM37uY4JANjO', 2026, '2026-01-20 10:30:00', 'Arizona State University'),
(3, 'Gabriela Martinez', 'gmartinez@asu.edu', '$2b$12$eImiTXuWVxfM37uY4JANjO', 2026, '2026-02-01 14:15:00', 'Arizona State University'),
(4, 'Samiha Uddin', 'suddin@asu.edu', '$2b$12$eImiTXuWVxfM37uY4JANjO', 2027, '2026-02-10 11:00:00', 'Arizona State University'),
(5, 'Alex Chen', 'achen@asu.edu', '$2b$12$eImiTXuWVxfM37uY4JANjO', 2025, '2026-02-15 16:45:00', 'Arizona State University');

INSERT INTO company (company_id, company_name, industry, location, website) VALUES
(1, 'Google', 'Technology', 'Mountain View, CA', 'https://careers.google.com'),
(2, 'Amazon', 'E-Commerce / Cloud', 'Seattle, WA', 'https://amazon.jobs'),
(3, 'Microsoft', 'Software', 'Redmond, WA', 'https://careers.microsoft.com'),
(4, 'Meta', 'Social Media / AI', 'Menlo Park, CA', 'https://metacareers.com'),
(5, 'Intel Corporation', 'Semiconductors', 'Chandler, AZ', 'https://jobs.intel.com');

INSERT INTO skill (skill_id, skill_name) VALUES
(1, 'Python'),
(2, 'PostgreSQL'),
(3, 'React.js'),
(4, 'Java'),
(5, 'Data Structures & Algorithms'),
(6, 'System Design'),
(7, 'C++');

INSERT INTO position (position_id, company_id, job_title, salary, job_type, location, posting_url, deadline, date_posted, work_mode) VALUES
(1, 1, 'Software Engineering Intern', 95000.00, 'Internship', 'Mountain View, CA', 'https://careers.google.com/jobs/1', '2026-11-30', '2026-09-01', 'Hybrid'),
(2, 2, 'SDE I', 130000.00, 'Full-time', 'Seattle, WA', 'https://amazon.jobs/2', '2026-12-15', '2026-09-10', 'On-site'),
(3, 3, 'Database Developer Intern', 90000.00, 'Internship', 'Redmond, WA', 'https://careers.microsoft.com/3', '2026-11-15', '2026-09-15', 'Remote'),
(4, 4, 'Backend Software Engineer', 145000.00, 'Full-time', 'Menlo Park, CA', 'https://metacareers.com/4', '2026-12-30', '2026-10-01', 'Hybrid'),
(5, 5, 'Data Engineer Intern', 85000.00, 'Internship', 'Chandler, AZ', 'https://jobs.intel.com/5', '2026-11-20', '2026-10-05', 'On-site'),
(6, 1, 'Cloud Systems Intern', 98000.00, 'Internship', 'Sunnyvale, CA', 'https://careers.google.com/jobs/6', '2026-12-01', '2026-10-10', 'Remote'),
(7, 2, 'QA Automation Engineer', 115000.00, 'Full-time', 'Tempe, AZ', 'https://amazon.jobs/7', '2026-11-25', '2026-10-12', 'Hybrid');

INSERT INTO contact (contact_id, user_id, company_id, full_name, email, phone) VALUES
(1, 1, 1, 'Sarah Jenkins', 'sjenkins@google.com', '650-555-0199'),
(2, 2, 2, 'David Miller', 'dmiller@amazon.com', '206-555-0144'),
(3, 3, 3, 'Elena Rostova', 'erostova@microsoft.com', '425-555-0177'),
(4, 1, 4, 'Marcus Vance', 'mvance@meta.com', '650-555-0188'),
(5, 4, 5, 'Robert Taylor', 'rtaylor@intel.com', '480-555-0122'),
(6, 1, 2, 'Jennifer Wu', 'jwu@amazon.com', '206-555-0899');

INSERT INTO application (application_id, user_id, position_id, date_applied, resume_version, notes) VALUES
(1, 1, 1, '2026-09-15', 'SWE_Resume_v2.pdf', 'Referred by Sarah Jenkins'),
(2, 2, 2, '2026-09-18', 'Backend_Resume_v1.pdf', 'Applied via LinkedIn'),
(3, 3, 3, '2026-09-20', 'DB_Resume_v3.pdf', 'Followed up via email'),
(4, 1, 4, '2026-10-02', 'SWE_Resume_v2.pdf', 'Completed online assessment'),
(5, 4, 5, '2026-10-10', 'Data_Resume_v1.pdf', 'Portal submission'),
(6, 1, 6, '2026-10-12', 'Cloud_Resume_v1.pdf', 'Direct application'),
(7, 5, 7, '2026-10-14', 'QA_Resume_v1.pdf', 'Withdrawn candidate test case');

INSERT INTO status_update (application_id, updated_at, status_label, note) VALUES
(1, '2026-09-15 10:00:00', 'Applied', 'Submitted online portal application'),
(1, '2026-10-01 14:00:00', 'Interviewing', 'Passed OA, invited for technical phone screen'),
(2, '2026-09-18 11:30:00', 'Applied', 'Submitted resume and cover letter'),
(3, '2026-09-20 15:00:00', 'Under Review', 'Recruiter confirmed receipt of materials'),
(3, '2026-10-05 09:00:00', 'Interviewing', 'Round 1 technical screen completed'),
(4, '2026-10-02 09:15:00', 'Applied', 'Applied through employee referral'),
(5, '2026-10-10 16:00:00', 'Applied', 'Initial submission'),
(6, '2026-10-12 11:00:00', 'Applied', 'Submitted application'),
(7, '2026-10-14 13:00:00', 'Applied', 'Submitted application (test record)');

INSERT INTO interview (application_id, round_number, interview_date, interview_type, notes) VALUES
(1, 1, '2026-10-10 13:00:00', 'Technical Screen', 'Focus on LeetCode Medium algorithms and Python'),
(1, 2, '2026-10-25 10:00:00', 'Virtual Onsite', 'System design and behavioral questions'),
(2, 1, '2026-10-05 14:30:00', 'Behavioral Screen', 'STAR method questions on leadership principles'),
(3, 1, '2026-10-08 11:00:00', 'Technical Screen', 'PostgreSQL indexing and SQL query optimization'),
(3, 2, '2026-11-15 10:00:00', 'Technical Round 2', 'Initial schedule prior to reschedule request'),
(7, 1, '2026-10-20 15:00:00', 'HR Screening', 'Screening interview before withdrawal');

INSERT INTO user_skill (user_id, skill_id, proficiency) VALUES
(1, 1, 'Advanced'),
(1, 2, 'Intermediate'),
(1, 3, 'Intermediate'),
(2, 1, 'Expert'),
(2, 4, 'Advanced'),
(3, 2, 'Advanced'),
(3, 6, 'Intermediate'),
(4, 1, 'Intermediate'),
(4, 5, 'Advanced'),
(5, 7, 'Intermediate');

INSERT INTO position_skill (position_id, skill_id, importance) VALUES
(1, 1, 'Required'),
(1, 5, 'Required'),
(2, 4, 'Required'),
(2, 6, 'Preferred'),
(3, 2, 'Required'),
(3, 1, 'Preferred'),
(4, 1, 'Required'),
(4, 6, 'Required'),
(5, 1, 'Required'),
(5, 2, 'Preferred');

INSERT INTO application_contact (application_id, contact_id, role) VALUES
(1, 1, 'Recruiter'),
(2, 2, 'Hiring Manager'),
(3, 3, 'Technical Recruiter'),
(4, 4, 'Referral Contact'),
(6, 6, 'Referral Contact'),
(7, 2, 'HR Coordinator');

INSERT INTO interview_contact (application_id, round_number, contact_id) VALUES
(1, 1, 1),
(2, 1, 2),
(3, 1, 3),
(3, 2, 3),
(7, 1, 2);

-- Move each SERIAL counter past the IDs inserted above,
-- so new rows added by the app get the next free ID.
SELECT setval(pg_get_serial_sequence('users', 'user_id'), COALESCE(MAX(user_id), 1)) FROM users;
SELECT setval(pg_get_serial_sequence('company', 'company_id'), COALESCE(MAX(company_id), 1)) FROM company;
SELECT setval(pg_get_serial_sequence('skill', 'skill_id'), COALESCE(MAX(skill_id), 1)) FROM skill;
SELECT setval(pg_get_serial_sequence('position', 'position_id'), COALESCE(MAX(position_id), 1)) FROM position;
SELECT setval(pg_get_serial_sequence('contact', 'contact_id'), COALESCE(MAX(contact_id), 1)) FROM contact;
SELECT setval(pg_get_serial_sequence('application', 'application_id'), COALESCE(MAX(application_id), 1)) FROM application;
