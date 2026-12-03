import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from dr4_watch import parse_tap_tables  # noqa: E402

PLACEHOLDER = """<!doctype html>
<html lang="en">
<head><title>Gaia Science Archive</title></head>
<body>Preparing for Gaia DR4. The Gaia Science Archive is temporarily unavailable.</body>
</html>
"""


def test_placeholder_page_is_not_tables():
    # ESA serves this with HTTP 200 on the TAP URLs while the archive is offline (seen 2026-12-01)
    assert parse_tap_tables(PLACEHOLDER, "text/html;charset=UTF-8")[0] is None
    assert parse_tap_tables(PLACEHOLDER, "")[0] is None          # no content type: still rejected


def test_csv_reply():
    body = 'table_name\r\ngaiadr4.gaia_source\r\n"gaiadr4.epoch_astrometry"\r\n'
    tables, err = parse_tap_tables(body, "text/csv")
    assert err is None and tables == ["gaiadr4.epoch_astrometry", "gaiadr4.gaia_source"]


def test_empty_schema_and_junk():
    assert parse_tap_tables("table_name\r\n", "text/csv") == ([], None)   # schema not there yet
    assert parse_tap_tables("", "text/plain")[0] is None
    assert parse_tap_tables("ERROR: something broke\n", "text/plain")[0] is None


VOTABLE = """<?xml version="1.0"?>
<VOTABLE version="1.3" xmlns="http://www.ivoa.net/xml/VOTable/v1.3">
 <RESOURCE type="results"><INFO name="QUERY_STATUS" value="OK"/>
  <TABLE><FIELD name="table_name" arraysize="*" datatype="char"/>
   <DATA><TABLEDATA><TR><TD>gaiadr4.gaia_source</TD></TR><TR><TD>gaiadr4.epoch_astrometry</TD></TR>
   </TABLEDATA></DATA></TABLE></RESOURCE></VOTABLE>
"""


def test_votable_reply():
    # gaia.aip.de answers FORMAT=csv with a VOTable; accept that as a real TAP reply
    tables, err = parse_tap_tables(VOTABLE, "application/xml")
    assert err is None and tables == ["gaiadr4.epoch_astrometry", "gaiadr4.gaia_source"]
    bad = VOTABLE.replace('value="OK"', 'value="ERROR"')
    assert parse_tap_tables(bad, "application/xml")[0] is None


def _stall_watch(tmp_path, monkeypatch, age_min):
    import os
    import time

    import dr4_watch
    monkeypatch.setattr(dr4_watch, "ROOT", tmp_path)
    cache = tmp_path / "raw" / "epoch_astrometry"
    cache.mkdir(parents=True)
    f = cache / "manifest.json"
    f.write_text("{}")
    t = time.time() - 60 * age_min
    os.utime(f, (t, t))
    w = dr4_watch.Watch.__new__(dr4_watch.Watch)
    w.ac = {"raw_dir": "raw", "stall_minutes": 60}
    w.s = {"main_started": "2026-12-01T00:00:00Z", "main_pid": 424242}
    killed, logs = [], []
    w.log = lambda msg, **kw: logs.append(msg)
    monkeypatch.setattr(dr4_watch.os, "kill", lambda pid, sig: killed.append((pid, sig)))
    return w, killed, logs


def test_stall_watchdog_kills_idle_fetch(tmp_path, monkeypatch):
    w, killed, logs = _stall_watch(tmp_path, monkeypatch, age_min=90)
    w.check_stall("fetch")
    assert killed == [(424242, 15)] and "stalled" in logs[0]


def test_stall_watchdog_leaves_active_or_fitting_runs(tmp_path, monkeypatch):
    w, killed, _ = _stall_watch(tmp_path, monkeypatch, age_min=10)
    w.check_stall("fetch")                       # recent download progress
    w2, killed2, _ = _stall_watch(tmp_path / "b", monkeypatch, age_min=500)
    w2.check_stall("fit")                        # fitting writes no cache files
    assert killed == [] and killed2 == []


def test_stall_watchdog_kills_hung_fit(tmp_path, monkeypatch):
    import os
    import time
    w, killed, logs = _stall_watch(tmp_path, monkeypatch, age_min=10)
    out = tmp_path / "out"
    out.mkdir()
    prog = out / "progress.jsonl"
    prog.write_text("{}\n")
    w.ac["out"] = "out"
    w.check_stall("fit")                          # progress 0 min old: fine
    assert killed == []
    t = time.time() - 90 * 60
    os.utime(prog, (t, t))
    w.check_stall("fit")                          # no fit progress for 90 min: kill
    assert killed == [(424242, 15)] and "no fit progress" in logs[0]
