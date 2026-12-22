"""Type inference can silently destroy codes with leading zeros."""
import pandas as pd

path = "data/clean/products_utf8.csv"
guessed = pd.read_csv(path, sep=";")
print(guessed[["sku", "hsn_code"]].head(3))
print(guessed["hsn_code"].dtype)

safe = pd.read_csv(path, sep=";", dtype={"hsn_code": "string"})
print(safe[["sku", "hsn_code"]].head(3))
