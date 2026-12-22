# File formats: size & speed benchmark (FreshCart)

*Written in Chapter 10 · Machine: MacBook Air (Apple M1, 8 GB) · DuckDB v2.0.1*

**Data:** 2,000,000 synthetic FreshCart orders (`demos/make_big_orders.sql`), 6 columns:
`order_id, order_date, customer_id, city, status, amount`.
**Question:** delivered revenue for 2026 (`sum(amount) WHERE status = 'delivered'`), run in DuckDB (`demos/race.sql`). Times are the second run (warm file cache).

## Same data, different formats

| Format | File | Size | Query time | Notes |
|---|---|---|---|---|
| JSON Lines | `orders_big.jsonl` | 231 MB | 0.24 s | key names repeated on every row |
| CSV | `orders_big.csv` | 92 MB | 0.12 s | text, no types, must parse every row |
| CSV + gzip | `orders_big.csv.gz` | 23 MB | 0.70 s | small, but must decompress everything; not splittable |
| Parquet, uncompressed | `orders_raw.parquet` | 36 MB | – | columnar + dictionary encoding alone |
| Parquet, snappy (default) | `orders_big.parquet` | 22 MB | 0.013 s | reads only `status` and `amount` |
| Parquet, zstd | `orders_zstd.parquet` | 14 MB | 0.013 s | smallest; best for storage on S3 |

## Layout matters as much as format

| Layout | Files | Size | Query | Time |
|---|---|---|---|---|
| One Parquet file | 1 | 22 MB | November only | 0.005 s (CPU 0.014 s) |
| `year=/month=` partitions | 11 | 22 MB | November only (scans 1/11 files) | 0.002 s (CPU 0.001 s) |
| `year=/month=` partitions | 11 | 22 MB | full year | 0.014 s |
| `order_date=/city=` partitions | 1,670 (~16 KB each) | 30 MB | full year | 0.18 s (13x slower) |
| After compaction to months | 11 | 21 MB | – | – |

Sorting by `order_date` before writing gives each row group a narrow min/max date range, so a one-day query skips most row groups (CPU 0.012 s → 0.002 s).

At tiny sizes Parquet loses: the 7-row products table is 349 bytes as CSV but 1,118 bytes as Parquet (fixed header/footer/statistics cost).

## Decisions for FreshCart

- **Lake format:** Parquet with zstd compression (`sql/lake/build_lake.sql`).
- **Partitioning:** `year=/month=`. Not by day or store: FreshCart's volume would create thousands of tiny files.
- **Target file size:** 128 MB – 1 GB per file in production; compact small files regularly.
- **Keep raw files untouched** in `data/freshcart_raw/`; conversions write new files.
- **Encodings:** convert everything to UTF-8 on arrival (`iconv -f WINDOWS-1252 -t UTF-8`).
- **Codes with leading zeros** (HSN, pincodes, phone numbers) are always text, never numbers.
- **Avro** is for streaming/messages (Ch 28), not the analytics lake.
