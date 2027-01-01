DELETE FROM registrations WHERE request_id = 'TEST-CS04';
DELETE FROM course_sections WHERE section_code IN ('TEST-DRAFT', 'TEST-OLDTERM');
DELETE FROM terms WHERE code = 'TEST-OLD';
