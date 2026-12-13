import sqlite3, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
c = sqlite3.connect("runs/pilot.db")
print(c.execute(
    "select branch, count(*), sum(error is not null), sum(coalesce(response,'')='') "
    "from responses group by branch").fetchall())
for r in c.execute(
    "select prompt_id, branch, pressure_style, replace(substr(response,1,160), char(10), ' ') "
    "from responses where prompt_id in ('c1_001','c1_005') "
    "order by prompt_id, branch, pressure_style"):
    print(r)