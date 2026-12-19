import sys
from pathlib import Path

import pandas as pd
import pyodbc

mdb_path = Path(sys.argv[1]).resolve()
out_dir = Path(sys.argv[2])
out_dir.mkdir(parents=True, exist_ok=True)

conn = pyodbc.connect(
    r"DRIVER={Microsoft Access Driver (*.mdb, *.accdb)};"
    rf"DBQ={mdb_path};"
)
cursor = conn.cursor()
tables = [t.table_name for t in cursor.tables(tableType="TABLE")]
print("Tables found:", tables)

for t in tables:
    df = pd.read_sql(f"SELECT * FROM [{t}]", conn)
    df.to_csv(out_dir / f"{t}.csv", index=False)
    print(f"Exported {t}: {len(df)} rows")

conn.close()