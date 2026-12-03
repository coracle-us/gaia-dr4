# Manual Gaia Archive queries (3 Dec 2026)

ESA's anonymous TAP service has answered HTTP 429 ("too many requests") since ~12:50 ET on
2 Dec. These are the queries the pipeline and the two scoping sessions are blocked on, ready to
run by hand in the Gaia Archive while logged in (logged-in users get their own job quota).

## Steps

1. Go to https://gea.esac.esa.int/archive/ and log in (top right; register first if you have no
   account).
2. Search → **Advanced (ADQL)**. Paste one `.sql` file, press **Submit Query**. Jobs run
   asynchronously; you can submit several and they queue in the job list below the editor.
3. When a job finishes, use its download icon. Choose **CSV**, and save it into
   `data/raw/dr4_manual/` under the name given on the file's first line
   (e.g. `01_hosts_dr3_to_dr4.csv`).
4. If a query fails on a column name, run `SELECT TOP 5 * FROM <table>` (or open the table in the
   tree on the left) and tell Claude the real names; don't spend time fixing it yourself.

## Order (most important first)

| File | For | Notes |
|---|---|---|
| `01_hosts_dr3_to_dr4.sql` | Main project | DR3→DR4 ids for all 787 hosts; unblocks the ~20 hosts with no epoch data (WASP-103, …). Small. |
| `02_bh_dpac_table.sql` | BH | DPAC's BH table (≤150 rows). Table name `bh_two_body_orbit` is unverified: check the table tree. |
| `03_bh_jerk_histogram.sql` | BH | Counts only. Tells us how big the long-period shortlist is. |
| `05_bh_rv_trends.sql` | BH | ~80k rows. |
| `06_bh_ellipsoidal_count.sql` | BH | One row (counts). Table name unverified. |
| `07_wd30_dr3_to_dr4.sql` | WD planets | 442 nearby white dwarfs → DR4 ids + astrometry. |
| `08_wd_dr4_only_selection.sql` | WD planets | All-sky but cheap (parallax > 33 mas). |
| `04_bh_jerk_shortlist.sql` | BH | Possibly large; run after 03 so its threshold can be adjusted. `r.*` column names unverified. |

Also for the BH session (no query): read §2 of Gaia Collaboration, Mazeh et al. 2026 (A&A DR4
topic page https://www.aanda.org/component/toc/?task=topic&id=2502) and note whether DPAC searched
`nss_acceleration_astro` (Jerk) or `nss_non_linear_spectro` (RV trends) for dark companions.
