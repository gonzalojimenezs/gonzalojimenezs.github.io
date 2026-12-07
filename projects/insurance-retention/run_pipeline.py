"""Build the DuckDB model from the raw CSVs, run quality checks and fail loudly if any remain.
Run from anywhere:  python run_pipeline.py"""
import duckdb, os
from pathlib import Path
os.chdir(Path(__file__).parent)
con = duckdb.connect("insurance_retention.duckdb")
for f in sorted(Path("sql").glob("0*.sql")):
    con.execute(f.read_text())
    print("ran", f.name)
dq = con.sql("SELECT * FROM dq_results").df()
print(dq.to_string(index=False))
rec = con.sql("SELECT * FROM dq_reconciliation").df()
print(rec.to_string(index=False))
assert (dq.remaining_in_model == 0).all(), "data-quality check failed"
assert abs(rec.raw_paid_dedup[0] - rec.model_paid[0] - rec.excluded_paid[0]) < 0.05, "reconciliation failed"
n = con.execute("SELECT COUNT(*) FROM fct_renewals").fetchall()[0][0]
dup = con.execute("SELECT COUNT(*) - COUNT(DISTINCT (policy_id, term_no)) FROM fct_renewals").fetchall()[0][0]
assert dup == 0, "fct_renewals is not one row per renewal"
print(f"fct_renewals: {n:,} renewal decisions")
Path("outputs").mkdir(exist_ok=True)
dq.to_csv("outputs/dq_results.csv", index=False)
rec.to_csv("outputs/dq_reconciliation.csv", index=False)
print("all checks passed")
