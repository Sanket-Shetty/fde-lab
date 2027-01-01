-- Postgres runs this once, when its data folder is still empty.
CREATE DATABASE freshcart_dev;  -- the app's database
CREATE DATABASE freshcart_wh;   -- the warehouse
CREATE DATABASE airflow;        -- Airflow's own notes: runs, tasks, states

-- The API's user from chapter 19, now with a password.
\getenv pw FC_API_PASSWORD
CREATE ROLE fc_api LOGIN PASSWORD :'pw';
