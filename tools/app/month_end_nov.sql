-- The rest of November 2026 in the FreshCart app (the app team runs this, not you). Made-up data.
BEGIN;
-- Release 3.2: customers now enter their real name and phone number.
ALTER TABLE app.customers ADD COLUMN phone text;
UPDATE app.customers AS c SET name = v.name, phone = v.phone, email = v.email
FROM (VALUES
    ('C001', 'Ananya Sharma', '9000001001', 'ananya.sharma@mail.com'),
    ('C002', 'Venkatesh Rao', '9000001002', 'venkatesh.rao@mail.com'),
    ('C003', 'Rahul Verma', '9000001003', 'rahul.verma@mail.com'),
    ('C004', 'Lakshmi Narayanan', '9000001004', 'lakshmi.narayanan@mail.com'),
    ('C005', 'Harpreet Singh', '9000001005', 'harpreet.singh@mail.com'),
    ('C006', 'Neha Gupta', '9000001006', 'neha.gupta@mail.com'),
    ('C007', 'Farhan Shaikh', '9000001007', NULL),
    ('C008', 'Sneha Kulkarni', '9000001008', 'sneha.kulkarni@mail.com'),
    ('C009', 'Rahul Verma', '9000001009', 'rahul.verma2@mail.com'),
    ('C010', 'Amit Deshpande', '9000001010', 'amit.deshpande@mail.com'),
    ('C011', 'Kavita Joshi', '9000001011', 'kavita.joshi@mail.com'),
    ('C012', 'Mohammed Irfan', '9000001012', 'mohammed.irfan@mail.com'),
    ('C013', 'Sai Krishna Reddy', '9000001013', 'sai.krishna.reddy@mail.com'),
    ('C014', 'Rohan Mehta', '9000001014', 'rohan.mehta@mail.com'),
    ('C015', 'Divya Reddy', '9000001015', 'divya.reddy@mail.com'),
    ('C016', 'Karthik Iyer', '9000001016', 'karthik.iyer@mail.com'),
    ('C017', 'Pooja Patil', '9000001017', 'pooja.patil@mail.com'),
    ('C018', 'Sachin Patil', '9000001017', 'sachin.patil@mail.com'),
    ('C019', 'Simran Kaur', '9000001019', NULL),
    ('C020', 'Manish Agarwal', '9000001020', 'manish.agarwal@mail.com'),
    ('C021', 'Deepa Nair', '9000001021', 'deepa.nair@mail.com'),
    ('C022', 'Srinivas Murthy', '9000001022', 'srinivas.murthy@mail.com'),
    ('C023', 'Vikram Malhotra', '9000001023', 'vikram.malhotra@mail.com'),
    ('C024', 'Fatima Begum', '9000001024', 'fatima.begum@mail.com'),
    ('C025', 'Arjun Naidu', '9000001025', 'arjun.naidu@mail.com'),
    ('C026', 'Priyanka Saxena', '9000001026', 'priyanka.saxena@mail.com'),
    ('C027', 'Sunil Kumar', '9000001027', 'sunil.kumar@mail.com'),
    ('C028', 'Meera Pillai', '9000001028', 'meera.pillai@mail.com'),
    ('C029', 'Nikhil Joshi', '9000001029', 'nikhil.joshi@mail.com'),
    ('C030', 'Shreya Hegde', '9000001030', 'shreya.hegde@mail.com'),
    ('C031', 'Ravi Prasad', '9000001031', 'ravi.prasad@mail.com'),
    ('C032', 'Anjali Rao', '9000001032', 'anjali.rao@mail.com'),
    ('C033', 'Sunita Kumari', '9999999999', NULL),
    ('C034', 'Gaurav Bhosale', '9000001034', 'gaurav.bhosale@mail.com'),
    ('C035', 'Imran Ahmed', '9000001035', 'imran.ahmed@mail.com'),
    ('C036', 'Ritu Bansal', '9000001036', 'ritu.bansal@mail.com'),
    ('C037', 'Tanvi Kulkarni', '9000001037', 'tanvi.kulkarni@mail.com'),
    ('C038', 'Joseph D''Souza', '9000001038', 'joseph.dsouza@mail.com'),
    ('C039', 'Chethan Gowda', '9000001039', 'chethan.gowda@mail.com'),
    ('C040', 'Zoya Merchant', '9000001040', 'zoya.merchant@mail.com')
) AS v (customer_id, name, phone, email)
WHERE c.customer_id = v.customer_id;

-- 22-30 Nov: normal days, same recipe as history_nov.sql.
INSERT INTO app.orders (order_id, order_date, customer_id, store_id, status, amount, updated_at)
SELECT
    1800 + row_number() OVER (ORDER BY day, n),
    day::date,
    'C' || lpad((1 + r1 % 40)::text, 3, '0'),
    'FC-0' || (1 + n % 5),
    CASE WHEN r2 % 100 < 88 THEN 'delivered' WHEN r2 % 100 < 95 THEN 'cancelled' ELSE 'returned' END,
    CASE WHEN r2 % 100 BETWEEN 88 AND 94 THEN 0 ELSE 150 + r3 % 1250 END,
    day + interval '9 hours' + n * interval '20 minutes'
FROM (
    SELECT day, n,
           ('x' || substr(md5(day::date::text || n), 1, 7))::bit(28)::int AS r1,
           ('x' || substr(md5(day::date::text || n), 8, 7))::bit(28)::int AS r2,
           ('x' || substr(md5(day::date::text || n), 15, 7))::bit(28)::int AS r3
    FROM generate_series(timestamptz '2026-11-22 00:00+05:30', '2026-11-30 00:00+05:30', '1 day') AS day,
         generate_series(1, 36) AS n
    WHERE n <= 27 + extract(isodow FROM day)
) AS x;

-- 25 Nov: night delivery starts. These are Indian times, just after midnight.
INSERT INTO app.orders (order_id, order_date, customer_id, store_id, status, amount, updated_at) VALUES
    (2201, '2026-11-26', 'C007', 'FC-01', 'delivered', 420.00, '2026-11-26 00:25+05:30'),
    (2202, '2026-11-27', 'C016', 'FC-03', 'delivered', 365.00, '2026-11-27 01:10+05:30'),
    (2203, '2026-11-28', 'C028', 'FC-01', 'delivered', 710.00, '2026-11-28 00:40+05:30'),
    (2204, '2026-11-29', 'C003', 'FC-02', 'delivered', 255.00, '2026-11-29 02:15+05:30'),
    (2205, '2026-12-01', 'C040', 'FC-01', 'delivered', 890.00, '2026-12-01 00:20+05:30'),
    (2206, '2026-12-01', 'C030', 'FC-03', 'delivered', 475.00, '2026-12-01 01:35+05:30'),
    (2207, '2026-12-01', 'C014', 'FC-01', 'delivered', 1240.00, '2026-12-01 03:05+05:30');
COMMIT;
