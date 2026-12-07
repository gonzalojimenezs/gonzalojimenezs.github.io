"""Build the DuckDB model from the raw CSVs, run quality checks and fail loudly if any remain.
Run from the project folder:  python run_pipeline.py"""
import duckdb, os
from pathlib import Path
os.chdir(Path(__file__).parent)
con = duckdb.connect("customer_intelligence.duckdb")
for f in sorted(Path("sql").glob("0*.sql")):
    sql = f.read_text()
    if "$asof" in sql:  # point-in-time feature template
        sql = sql.replace("$table", "mart_customers").replace("$asof", "DATE '2025-12-31'")
    con.execute(sql)
    print("ran", f.name)
dq = con.sql("SELECT * FROM dq_results").df()
print(dq.to_string(index=False))
rec = con.sql("SELECT * FROM dq_reconciliation").df()
print(rec.to_string(index=False))
assert (dq.remaining_in_model == 0).all(), "data-quality check failed"
assert abs(rec.staging_gross_value[0] - rec.fact_gross_value[0]) < 0.05, "reconciliation failed"
Path("outputs").mkdir(exist_ok=True)
dq.to_csv("outputs/dq_results.csv", index=False)
rec.to_csv("outputs/dq_reconciliation.csv", index=False)
print("all checks passed")
