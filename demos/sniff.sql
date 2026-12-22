-- What did DuckDB's CSV sniffer detect?
SELECT Delimiter, Quote, Escape, NewLineDelimiter, HasHeader
FROM sniff_csv('data/clean/products_utf8.csv');
