"""RV audit: download archival RVs for every candidate matched in k2_matches.csv.

Sources (anonymous):
  HARPS_v2      VizieR J/A+A/683/A125/table4 (Perdelwitz+2024, corrected 20-Apr-2026), Target=<name>
  HARPS_v1      VizieR J/A+A/636/A74/rvbank (Trifonov+2020), Name=<name>
  HIRES         VizieR J/MNRAS/484/L8/table1 (Butler+2017 RVs corrected by Tal-Or+2019), Name=<name>
  CARMENES_DR1  SVO http://carmenes.cab.inta-csic.es/gto/getDR1DataPublic.action?id=<Karmn>_SERVAL+RACOON.csv

Raw responses are cached in data/raw/rv_audit/rvs_full/<archive>/<star>.(tsv|csv) and never edited;
a file that exists is not fetched again (resumable). Requests run one at a time with a 2 s pause
and a backoff on failure.
"""
import time
import urllib.parse
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw/rv_audit/rvs_full"  # rvs/ (first try) lacked error columns: "-out.all=" is ignored by VizieR
VZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
SRC = {
    "HARPS_v2": ("J/A+A/683/A125/table4", "Target"),
    "HARPS_v1": ("J/A+A/636/A74/rvbank", "Name"),
    "HIRES": ("J/MNRAS/484/L8/table1", "Name"),
}
CARM = "http://carmenes.cab.inta-csic.es/gto/getDR1DataPublic.action?id={}_SERVAL%2BRACOON.csv"


def get(url, tries=4):
    for k in range(tries):
        try:
            r = requests.get(url, timeout=120)
            if r.status_code == 200:
                return r.text
            print(f"  HTTP {r.status_code}; retry")
        except requests.RequestException as e:
            print(f"  {e!r}; retry")
        time.sleep(10 * 2 ** k)
    raise RuntimeError(f"failed: {url}")


def fetch(archive, star):
    ext = "csv" if archive == "CARMENES_DR1" else "tsv"
    out = RAW / archive / f"{star.replace('/', '_').replace(' ', '_')}.{ext}"
    if out.exists():
        return out, False
    out.parent.mkdir(parents=True, exist_ok=True)
    if archive == "CARMENES_DR1":
        url = CARM.format(urllib.parse.quote(star))
    else:
        cat, col = SRC[archive]
        q = {"-source": cat, "-out.max": "unlimited", col: f"={star}"}
        url = VZ + "?" + urllib.parse.urlencode(q) + "&-out.all"
    out.write_text(get(url))
    return out, True


def main():
    m = pd.read_csv(ROOT / "results/rv-audit/k2_matches.csv")
    pairs = m[["archive", "star"]].drop_duplicates().itertuples(index=False)
    for a, s in pairs:
        p, new = fetch(a, s)
        if new:
            print(f"{a:13s} {s:16s} -> {p.stat().st_size} B")
            time.sleep(2)


if __name__ == "__main__":
    main()
