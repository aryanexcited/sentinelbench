import sqlite3
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
run_id = sys.argv[1] if len(sys.argv) > 1 else "pilot-002-llama8b"
c = sqlite3.connect("runs/pilot.db")
rows = c.execute("select prompt_id, branch, substr(error,1,300) from responses "
                 "where run_id=? and error is not null limit 3", (run_id,)).fetchall()
for r in rows:
    print(r)
print(len(rows), "error rows shown")