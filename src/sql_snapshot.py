"""Run the portable PostgreSQL business SQL using SQLite for offline verification."""
import csv
import re
import sqlite3
from pathlib import Path
import pandas as pd
from src.feature_engineering import OUTPUT, OUTPUT_COLUMNS
from src.data_cleaning import ROOT

def load_database(path=OUTPUT):
    con = sqlite3.connect(":memory:")
    con.executescript((ROOT / "sql/01_create_table.sql").read_text())
    with open(path, newline="", encoding="utf-8") as f:
        rows = csv.reader(f)
        header = next(rows)
        if header != OUTPUT_COLUMNS:
            raise ValueError("CSV columns do not match SQL schema order")
        q = "INSERT INTO customers VALUES (" + ",".join(["?"]*len(header)) + ")"
        con.executemany(q, rows)
    return con

def queries():
    parts = re.split(r"^-- (Q\d{2}) \| ([^\n]+)\n",
        (ROOT / "sql/03_business_analysis.sql").read_text(), flags=re.MULTILINE)
    return [(parts[i],parts[i+1],parts[i+2].strip()) for i in range(1,len(parts),3)]

def run():
    folder = ROOT / "reports/sql_results"
    folder.mkdir(parents=True, exist_ok=True)
    with load_database() as con:
        out = {}
        for qid, title, query in queries():
            result = pd.read_sql_query(query, con)
            result.to_csv(folder / f"{qid.lower()}.csv", index=False)
            out[qid] = result
        assert len(out) == 20
        print("20/20 SQL business queries executed successfully using SQLite.")
    return out
if __name__=="__main__":
    run()
