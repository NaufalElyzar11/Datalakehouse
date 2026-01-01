CREATE TABLE academic_calendar (
    date DATE PRIMARY KEY,
    is_school_day BOOLEAN,
    school_start TIME,
    school_end TIME
);

INSERT INTO academic_calendar VALUES
('2024-04-10', TRUE, '07:00', '13:00'),
('2024-04-11', TRUE, '07:00', '13:00'),
('2024-04-12', FALSE, NULL, NULL);
