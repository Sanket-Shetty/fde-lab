-- DDL: create, change and remove a table. DML: work with its rows.
CREATE TABLE practice (id integer, city text);
INSERT INTO practice VALUES (1, 'Pune'), (2, 'Mumbai');
ALTER TABLE practice ADD COLUMN opened_on date;
ALTER TABLE practice RENAME COLUMN city TO store_city;
UPDATE practice SET opened_on = '2021-02-15' WHERE id = 1;
SELECT * FROM practice ORDER BY id;
\d practice
DROP TABLE practice;
DROP TABLE practice;
DROP TABLE IF EXISTS practice;
