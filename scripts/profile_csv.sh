#!/usr/bin/env bash
# profile_csv.sh - quick profile of a folder of CSV files
# Usage: ./scripts/profile_csv.sh <folder> <column_number>
set -euo pipefail

folder="$1"
col="${2:-6}"

if [ ! -d "$folder" ]; then
  echo "Folder not found: $folder" >&2
  exit 1
fi

echo "== Files =="
wc -l "$folder"/*.csv

echo "== Header =="
head -n 1 "$(ls "$folder"/*.csv | head -n 1)"

rows=$(tail -n +2 -q "$folder"/*.csv | wc -l | tr -d ' ')
uniq_rows=$(tail -n +2 -q "$folder"/*.csv | sort -u | wc -l | tr -d ' ')
echo "== Rows: $rows  (duplicates: $((rows - uniq_rows))) =="

echo "== Values in column $col =="
tail -n +2 -q "$folder"/*.csv | cut -d, -f"$col" | sort | uniq -c | sort -rn
