"""Run the queries in queries/manual_2026-12-03/ as a logged-in Gaia Archive user.

Run it yourself in a terminal: it asks for your Gaia Archive user name and password
(astroquery `Gaia.login()`, password not echoed). Anonymous TAP has answered HTTP 429 since
2 Dec; a logged-in session has its own job quota. Each result is written to
data/raw/dr4_manual/<query name>.csv; queries whose CSV already exists are skipped, and a
failing query is reported and the rest still run.

    .venv/bin/python scripts/run_manual_queries.py            # all, in priority order
    .venv/bin/python scripts/run_manual_queries.py 01 07      # only these
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QDIR = ROOT / "queries/manual_2026-12-03"
OUT = ROOT / "data/raw/dr4_manual"
ORDER = ["01", "02", "03", "05", "06", "07", "08", "04"]


def adql(path: Path) -> str:
    """Drop `--` comments: not every ADQL parser accepts them."""
    lines = (re.sub(r"--.*$", "", ln).rstrip() for ln in path.read_text().splitlines())
    return "\n".join(ln for ln in lines if ln.strip())


def main():
    from astroquery.gaia import Gaia

    want = sys.argv[1:] or ORDER
    files = {p.name[:2]: p for p in QDIR.glob("*.sql")}
    OUT.mkdir(parents=True, exist_ok=True)
    Gaia.login()
    try:
        for key in want:
            q = files[key]
            out = OUT / (q.stem + ".csv")
            if out.exists():
                print(f"{q.stem}: already have {out.name}, skipping")
                continue
            print(f"{q.stem}: submitting ...", flush=True)
            try:
                job = Gaia.launch_job_async(adql(q), name=q.stem)
                tab = job.get_results()
                tab.write(out, format="csv")
                print(f"{q.stem}: {len(tab)} rows -> {out.relative_to(ROOT)}")
            except Exception as err:                  # report and carry on
                print(f"{q.stem}: FAILED: {err}")
    finally:
        Gaia.logout()


if __name__ == "__main__":
    main()
