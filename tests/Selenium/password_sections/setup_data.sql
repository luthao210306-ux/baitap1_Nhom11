-- Dữ liệu cho TC_CS_04..06. Chạy trên software_testing_lab_selenium.
INSERT INTO registrations (student_id, section_id, status, request_id, cancelled_at, created_at, updated_at)
VALUES (1, 9, 'cancelled', 'TEST-CS04', NOW(), NOW(), NOW());
INSERT INTO course_sections (section_code, course_id, term_id, capacity, weekday, start_time, end_time, room, status, created_at, updated_at)
VALUES ('TEST-DRAFT', 7, 1, 2, 2, '07:00', '08:00', 'TEST', 'draft', NOW(), NOW());
INSERT INTO terms (code, name, open_at, close_at, cancel_deadline, is_active, created_at, updated_at)
VALUES ('TEST-OLD', 'Học kỳ kiểm thử đã đóng', '2025-01-01', '2025-02-01', '2025-01-15', 0, NOW(), NOW());
INSERT INTO course_sections (section_code, course_id, term_id, capacity, weekday, start_time, end_time, room, status, created_at, updated_at)
VALUES ('TEST-OLDTERM', 7, LAST_INSERT_ID(), 2, 2, '07:00', '08:00', 'TEST', 'published', NOW(), NOW());
