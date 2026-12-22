"""Excel's "CSV UTF-8" starts the file with a hidden byte order mark (BOM)."""
import csv

with open("demos/excel_bom.csv", encoding="utf-8") as f:
    print(next(csv.DictReader(f)))

with open("demos/excel_bom.csv", encoding="utf-8-sig") as f:  # -sig strips the BOM
    print(next(csv.DictReader(f)))
