# K1 scoop check: which Gaia DR4 astrometric candidates are already RV-tested?

Checked 2026-12-03 (day after the DR4 release). Read-only: no logins, no forms, nothing posted.
Drop list: `notes/rv_audit/k1_droplist.csv` (172 rows: 155 Gaia-ASOI ids plus 17 Gaia DR3
source_ids that were RV-tested but are not in the DR4 candidate table).

## Headline findings

1. **DPAC already fitted our archival RV sources.** The ESA auxiliary-data page says DPAC
   collected ground-based RVs for **572 known RV planetary systems** (P > 100 d,
   M > 0.1 M_J) from **HARPS public data (Trifonov+2020 = HARPS-RVBank), the California
   Legacy Survey (Rosenthal+2021), CARMENES DR1 (Ribas+2023), the SOPHIE archive**, the NASA
   Exoplanet Archive, DACE, Wittenmyer+2009 and Bonomo+2023, and fitted them with Gaia DR4
   epoch astrometry (source: cosmos.esa.int/web/gaia/dr4-auxiliary-ground-based-radial-velocity-data-and-solutions-for-non-single-star-processing).
   The results are in three archive tables: `gaiadr4.rv_constrained_single_systems`
   (546 rows, 475 sources), `gaiadr4.rv_constrained_multiple_systems` (165 rows, 89 sources) and
   `gaiadr4.rv_combined_orbital_solutions` (163 rows; the docs say 152 single-planet plus 9
   two-companion systems). Together that is 565 unique source_ids. **93 of the 8,225 Gaia-ASOI
   sources are in these tables.** All three tables are machine-readable via TAP.
   The input RVs and orbits are a ~850 KB zipped ECSV at
   `http://anonftp.cosmos.esa.int/pub/GAIA_PUBLIC_DATA/Gaia_DR4/gaia-dr4-auxiliary-ground-based-radial-velocity-data-and-solutions-for-non-single-star-processing.zip`.
   **I did not download it.** Downloads need Jon's OK.
2. The DR4 candidate table's `comments` column already marks **31 ASOI false positives**
   (SB2 26, SB2? 1, SB1 1, SPURIOUS 3) plus SIB 1 and DIB 1. Most of these are DR3 candidates
   refuted before DR4 and are documented with references in the DR3 candidate list. Five
   SB2/SB2? flags on DR4-new ASOIs give no stated evidence source.
3. **An RV-refuted candidate the table does not flag:** Gaia-ASOI-01241 (source_id
   230138989266819456, HD 275921) was shown to be an SB2 false positive with HARPS-N
   (Barbato+2026, A&A 712 A213, arXiv:2606.29001, Table 2). The DR4 table gives it no comment.
4. There are 14 confirmed "Gaia-N" objects (12 of them ASOI). Only Gaia-4, Gaia-5 and Gaia-6
   are ground-RV confirmations in the literature. Gaia-10 to 13 are AstroSpectroSB1 solutions
   (Gaia astrometry plus Gaia RVS). Gaia-14 was confirmed with Gaia RVS (Ségransan+2026). For
   Gaia-7, 8 and 9 the confirmation method is unverified because the catalogue paper could not
   be reached. Gaia-3 is the spurious DR3 HIP 66074 orbit.
5. No new paper since 2026-12-02 RV-tests individual DR4 ASOI candidates. The only arXiv
   papers that do RV-test Gaia astrometric candidates are about DR3 candidates (Barbato+2026;
   Esparza-Borges+2026 arXiv:2611.40213; Venner+2026 arXiv:2603.19402). The NASA Exoplanet
   Archive has no DR4-based entries yet.

## Sources checked

| # | Source | Access | Result |
|---|---|---|---|
| 1 | arXiv 2612.02820 (Sahlmann+), abs page + API | OK | Same paper as local aa63254-26.pdf; read from the PDF |
| 2a | /Users/mcbee/Downloads/aa62746-26.pdf (Binnenfeld+, = arXiv 2612.03385) | OK (pdftotext) | Transits only; Gaia RVS tests of TROIs, no ASOI |
| 2b | /Users/mcbee/Downloads/aa63449-26.pdf (Gaia Collab., Ségransan+) | OK | Table 7 known/additional companions, PDS 70 e HARPS test, Gaia-14 RVS fit |
| 2c | /Users/mcbee/Downloads/aa63254-26.pdf (Sahlmann+) | OK | Pipeline paper; 36 known-planet matches unlisted; HIP 66074 |
| 3a | cosmos.esa.int/web/gaia/dr4-papers | OK | Lists the papers below |
| 3b | cosmos.esa.int/web/gaia/dr4-exoplanets, /web/gaia/exoplanets | OK | Catalogue description, showcases |
| 3c | ESA auxiliary RV page (above) | OK (page); zip not downloaded | 572 RV systems, sources listed |
| 3d | DR3 candidate list CSV v2026-07-11 (linked from /web/gaia/exoplanets) | OK (read, 17 KB) | False_Positive + Update_References per DR3 ASOI |
| 3e | Gaia DR4 datamodel docs, sec. 25.11.5 and 25.11.17-19 | OK | Column meanings |
| 3f | Gaia TAP: `gaiadr4.gaia_exoplanet_candidates` (all 9,595 rows), the three rv_* tables, tap_schema | OK | Drives the drop list |
| 3g | "Gaia DR4: The Exoplanet Candidate Catalogue" (Gaia Collab., Sozzetti+) | **Not reached**: only link is an ESA SharePoint folder that redirects to a Microsoft login (skipped); A&A topic page blocks non-JS clients; not on arXiv by 2026-12-03 | Key paper, still unread |
| 3h | cosmos.esa.int/web/gaia/dr4-known-issues | OK | No exoplanet-candidate items |
| 4a | arXiv API (several Gaia DR4 + RV/HARPS/HIRES/CARMENES/SOPHIE queries, by submittedDate) | OK | See section 4 |
| 4b | arxiv.org/list/astro-ph.EP/new (2026-12-03) | OK | No ASOI RV papers |
| 4c | ADS / alphaXiv | Not used (ADS API needs a token; alphaXiv not tried) | - |
| 5 | NASA Exoplanet Archive TAP (`ps`) | OK | 17 Gaia-facility planets; 25 rows updated or released after 2026-11-30, none from DR4 |
| - | SIMBAD TAP (to confirm HD 12800's Gaia id) | CDS returned "page unavailable" (404) | ID inferred, see drop list note |

## Meaning of the table columns (`gaiadr4.gaia_exoplanet_candidates`)

Source: Gaia DR4 documentation, sec. 25.11.5
(gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_performance_verification/ssec_dm_gaia_exoplanet_candidates.html)
and the ESA page /web/gaia/exoplanets. The full description is said to be in the Sozzetti+
catalogue paper, which I could not reach.

- `gaia_candidate_id`: Gaia-ASOI (astrometry, 8,225 rows), Gaia-TROI (transit, 1,309),
  Gaia-RVOI (Gaia RVS, 61). The numbering continues the DR3 list: ASOI-00001 to 00073,
  TROI-00001 to 00214 and RVOI-00001 to 00010 are the DR3 candidates. IDs are unique, but one
  source can carry two IDs (14 sources have both an ASOI and an RVOI or TROI ID).
- `gaia_confirmed_id`: the Gaia-N name of a confirmed Gaia discovery. There are 14 rows: Gaia-1
  and Gaia-2 (TROI) and Gaia-3 to Gaia-14 (ASOI). Naming is run by NExScI.
- `known_system`: common name when the source is a known planetary system (108 ASOI rows).
- `origin`: the selection route(s), separated by `;`.
  - **ExoProba**: `exoplanet_candidate_hrd_proba > 0.1` (HR-diagram-based exoplanet
    probability, Sozzetti+).
  - **LowmassProba**: exoplanet probability < 0.1 and `lowmass_candidate_hrd_proba > 0.5` and
    `m2_lower < 0.02865 Msun` (30 M_J).
  - **M2Upper**: both probabilities fail, but `m2_upper < 0.02865 Msun`.
  - **PDark**: selected by Ségransan+'s dark-companion probability. The docs' threshold is
    garbled ("p_dark > 0 . f"); in Ségransan+ §3.6 the Gaia-ASOI selection is Pdark > 0.5 and
    Cbright < 0.1.
  - **KnownOrbit**: an `nss_two_body_orbit`/`nss_multiple_orbits` solution matches a known
    exoplanet (16 ASOI).
  - **Gaia DR3** / **Gaia DR4**: the candidate came from the DR3 list or from DR4 (in practice
    "Gaia DR4" appears only on TROI/RVOI rows; DR3-inherited ASOI rows say "Gaia DR3").
  - ASOI counts: ExoProba 4,729; LowmassProba 2,298; ExoProba;PDark 798; PDark 161; M2Upper 96;
    LowmassProba;PDark 52; Gaia DR3 39; ExoProba;Gaia DR3 31; KnownOrbit 16; others 5.
- `solution_type`: the NSS solution type(s) behind the candidate. "DR3 ..." means a DR3
  solution. **AstroSpectroSB1** means a joint fit of Gaia astrometry and Gaia RVS RVs.
- `comments`: "type of false positive (SB2, EB, DIB, etc.) when the candidate has been
  discarded by internal or external validation", or a cross-ID to another Gaia-xOI.
  - **SB2** (26 ASOI) / **SB2?** (1): double-lined spectroscopic binary. For DR3 ASOIs this
    comes from the DR3 list, which cites Stefánsson+2025 (AJ 169 107) and for ASOI-026 and
    ASOI-054 also Marcussen & Albrecht 2023. Five DR4-new ASOIs (01803, 01969, 04099, 04321
    "SB2?", 06818) carry SB2 with no stated source.
  - **SPURIOUS** (3 ASOI: 00001, 00003, 00008): invalid DR3 solutions caused by a DR3 software
    conversion error (DR3 known issues; Sahlmann+2026 §5.4). None shows a DR4 signal.
  - **SB1** (ASOI-00005): known single-lined spectroscopic binary (DR3 list refs: Sahlmann &
    Gómez 2025; Latham+2002).
  - **SIB** (ASOI-00006): speckle-imaging binary (Holl+2023; Horch+2020).
  - **DIB** (ASOI-00007): directly imaged binary (Bonavita+2022; Marcussen & Albrecht 2023).
  - **REJECTED** (87) / **REVIEW** (12, plus one "REVIEW;Gaia-RVOI-00055"): **TROI rows only**.
    These are transit candidates excluded or left open by Binnenfeld+ vetting, using Gaia RVS
    RVs, the literature, ExoFOP and TESS (aa62746-26.pdf §4.2, §5, App. B, Table B.1). They
    do not apply to ASOI.
  - Cross-IDs: e.g. Gaia-ASOI-07743 has comment Gaia-RVOI-00050, and Gaia-ASOI-05479 (TOI-677)
    has Gaia-TROI-00466.

The DR3 candidate list (v2026-07-11, "no longer maintained") gives the same information in
explicit columns (`False_Positive`, `Known_exoplanet`, `Status_update_date`,
`Update_References`, `Comments`). It is the machine-readable reference for the DR3-era flags.

## Per-paper findings

### Sahlmann+2026, DR4 exoplanet pipeline (arXiv:2612.02820; A&A doi:10.1051/0004-6361/202663254; local aa63254-26.pdf)
- This is not an RV paper. It defers all RV work to Pinamonti+ (the "constrained exoplanet
  pipeline": several hundred known systems with literature RVs as constraints) and to Gaia
  Collab., Sozzetti+ (2026c) (§1; §5.1.5).
- §5.1.5: matching to the NASA Exoplanet Archive (queried 19 Sep 2025) by period gives 36
  known systems. **The list is not given.**
- §5.1.3: 12,405 sources have both an OrbitalAlternative and a Gaia SB1 solution (period
  agreement, Fig. A.4). This is a Gaia-RVS cross-check of mostly binaries, with no per-source
  outcome.
- §5.4: the DR3 false positives (three exoplanet candidates and one binary) have no DR4
  signal. **HIP 66074 (Gaia-3)**: the RV planet of Sozzetti+2023 is not seen in DR4 astrometry,
  and the DR3 orbit was "validated" by a chance RV agreement (Sahlmann 2025 tech note).
- Defines candidate exoplanet systems as f_m < 1e-6 Msun: 1,293 OrbitalAlternative solutions
  (§5.2).

### Gaia Collab., Ségransan+2026, brown-dwarf desert and architectures (A&A doi:10.1051/0004-6361/202663449; local aa63449-26.pdf)
- Defines its own Gaia-ASOI (< 30 M_J, 1,016) and Gaia-BDASOI (30-100 M_J, 2,092) selections
  (Pdark > 0.5, Cbright < 0.1). These are delivered in `gaiadr4.nss_orbital_alternative_validation_criteria_k1_a0`,
  which is machine-readable and has the columns `gaia_candidate_id`, `gold_sample`, `p_dark`,
  `c_bright`, `m2_dark` and others. The ASOIs feed the candidate catalogue (§3.6).
- The gold sample has 566 companions below 13 M_J ("553 new + 13 known"), called "as good as
  confirmed" on CMD and metallicity grounds. **They were not RV-tested.**
- **Table 7** (§6.1): 16 gold-sample companions match the NASA Exoplanet Archive (RV-known).
  - 13 below 13 M_J: HD 113538, HD 114386, HD 108341, BD+63 1405, HD 73267, HD 143361,
    HD 142022 A, 14 Her, HD 147018, TOI-2537 (c), HD 171238, Kepler-94 (c), Gaia-4.
  - 3 above 23 M_J: HIP 105707, TYC 4998-437-1, HD 127506. Of these, only HIP 105707
    (ASOI-00898) is in the candidate table.
  - "Additional" new companions to transiting-planet hosts, astrometry only: TOI-1260,
    K2-284, TOI-1533, TIC 390586021.
  - In the drop list, the known ones are rv_confirmed and the additional ones published_other.
- §6.3 **PDS 70 e** (ASOI-05459): 48 archival HARPS spectra; CCF line-profile test at the
  predicted phases rejects an equal-flux twin. No RV orbit was fitted.
- §6.4 **Gaia-14** (HD 224810, ASOI-07922): joint Gaia astrometry + Gaia RVS fit, a ~20 M_J
  circumbinary companion, plus a literature FEROS spectrum (Jenkins+2011) showing no SB2.
- §6.5 Gaia DR4 5067447679929532032: a joint astrometry + RVS fit shows a stellar triple, not
  a circumbinary brown dwarf. It is not in the candidate table.
- §5.4: joint astrometry + RVS fits of 60 three-body systems (SB1SB1); none are ASOI. The
  posteriors are on DACE (doi:10.82180/dace-2t83mb60).
- §6.2 Kepler-1541: a white-dwarf companion, not a planet (TROI-00350 / RVOI-00058).

### Binnenfeld+2026, transiting candidates (arXiv:2612.03385; A&A doi:10.1051/0004-6361/202662746; local aa62746-26.pdf)
- Uses only Gaia RVS epoch RVs (§2.5, §4.2). There are no ground RVs and no ASOI.
- Evidence against planets: TOI-425, TOI-577, TOI-673, TOI-5746 and TOI-7093 (prior
  spectroscopic or false-positive classifications), and TOI-2757, TOI-2836, TOI-3793,
  TOI-4244, TOI-5768 and TOI-6115 (Gaia RVS circular fits, Table 1).
- Independently recovers TOI-4492 b in Gaia RVS (consistent with Lillo-Box+2026). WASP-18 b
  and KELT-24 b amplitudes agree with the literature.
- The 86 exclusions are listed in App. B, Table B.1. They map to the REJECTED comments.
- The paper does not mention any machine-readable list beyond the archive table.

### Gaia Collab., Sozzetti+, "The Exoplanet Candidate Catalogue" (not reached)
Known only from the ESA pages, the docs and citations. It describes the table, about 100 known
systems, the RvConstrained and RvCombined solutions (the three rv_* tables above, which
compare literature RV orbits with Gaia), and showcases with RVs: HD 82943 (2:1 resonance) and
BEBOP-4 (circumbinary). Neither is an ASOI, but both are in rv_combined_orbital_solutions.
Other showcases: Proxima (RvConstrained, not ASOI), HR 8799 (ASOI-07947, no RV), CPD-43 3058
(ASOI-07547, Sequoia, no RV mentioned), GJ 65 A and LP 368-128 (not matched by name in the
table). **This paper is the main gap. Read it before finalising the audit.** It probably states
how Gaia-7 to Gaia-9 were confirmed and where the DR4-new SB2 flags came from.

### Other DR4 papers that compare exoplanet signals with RVs
- **Gaia Collab., Kervella+2026, "High-accuracy dynamics of the nearest stars"**
  (arXiv:2612.03619): 19 single stars within 10 pc show photocentric orbits. Periods and masses
  are compared with literature RV planets: eps Eri b, GJ 832 b, GJ 876 b, TZ Ari b, GJ 3512 c,
  and Proxima c (tentative). There is no joint RV fit (§5). Of these, only GJ 876
  (ASOI-00073) is in the ASOI table.
- **Bashi+2026**, line-integral analysis of RVS spectra for astrometric binaries
  (arXiv:2612.02782): gives K1 for more than 500k astrometric orbits and mentions a
  substellar/twin search, but no per-candidate exoplanet outcomes in the abstract.
  **Possible scoop source: check later** (table `rvs_two_body_orbit`).
- **"Exoplanet orbit processing with radial velocity constraints"** (Pinamonti, Sozzetti+):
  listed as "Expected 2027". It exists as Gaia DR4 documentation only.
- Not RV-relevant: Blomme+ (epoch RVS) and Lobel+ (RVS statistics) are data papers.

## Section 4: new literature since 2026-12-02 (arXiv API, astro-ph.EP listing)
No paper tests individual DR4 Gaia-ASOI candidates against RVs. Relevant recent papers:
- arXiv:2611.40213, Esparza-Borges+ (CARMENES): six DR3 substellar candidates. Five confirmed;
  HD 212620 (DR3 2280560705703031552) is an SB2; HD 99251 is ambiguous (a ~0.3 Msun companion,
  or an extra inner companion). **None of the six source_ids is in the DR4 candidate table.**
- arXiv:2606.29001 = A&A 712 A213, Barbato+ (GAPS, HARPS-N): 14 DR3 NSS candidates, 6 SB2 and
  8 confirmed.
  - In the DR4 table: HD 275921 (refuted, ASOI-01241 with no flag), HIP 105707 (ASOI-00898)
    and PM J13580+3141 = Gaia-4 (ASOI-00047).
  - The other 11 are not in the DR4 candidate table.
- arXiv:2603.19402, Venner+ (TRES): no RV detection of the retracted DR3 candidate around
  HD 12800. This is most likely ASOI-00003, already flagged SPURIOUS. The identification is
  inferred from G = 6.45 at RA 32.29°, Dec +71.55°; SIMBAD was down.
- arXiv:2611.41873, Yahalomi+: joint RV + DR4 pre-release astrometry of Gaia-4 (a single
  eccentric planet is favoured).
- arXiv:2611.40217, CLS-Gaia I: forecast only. It plans joint CLS RVs + DR4 for about 80 known
  CLS planets. **This is the same niche as our HIRES comparison; expect CLS-Gaia II soon.**
- arXiv:2611.35085, harv (Price-Whelan+): a tool demonstrated on Gaia-4b only.
- arXiv:2612.02752 (JWST + Gaia, M-dwarf hosts): uses DR3 RUWE, not DR4 candidates.

## Section 5: NASA Exoplanet Archive (TAP, 2026-12-03)
- `disc_facility like '%GAIA%'` (default rows), 17 planets:
  - Astrometry: Gaia-4 b (1457486023639239296 = ASOI-00047), Gaia-5 b (2074815898041643520
    = ASOI-00015), HD 128717 b = Gaia-6 b (1610837178107032192 = ASOI-00009), HIP 66074 b
    (1712614124767394816 = ASOI-00001), HIP 105707 b (1853704144046204032 = ASOI-00898),
    TYC 4998-437-1 b (6330529666839726592; not in the table).
  - Transit: Gaia-1 b, Gaia-2 b (TROI-00001/2).
  - Microlensing: Gaia22dkvL b, Gaia23braL b.
  - Imaging (Michel & Mugrauer 2024): 7 companions.
- Rows with releasedate or rowupdate after 2026-11-30: 25. None is a DR4 or astrometric
  discovery. They are routine updates, e.g. HD 112987 b (Lee+2026, RV) and HIP 88962 b
  (Boss+2026, RV). None matches an ASOI source_id. The archive's maximum releasedate is
  2026-12-03, so it is live, but **Gaia-7 to Gaia-14 are not yet in it**.

## Drop list (`k1_droplist.csv`)
172 rows. 155 are `gaia_asoi`, of which 153 are flagged in the table itself (comments,
confirmed IDs, known_system, KnownOrbit, or present in the DPAC rv_* tables) and 2 come from
the literature only (ASOI-01241, ASOI-00898). The other 17 are `source_id` rows for
RV-tested DR3 candidates that are absent from the DR4 table; cross-match them by position in
case their DR4 source_id changed.

| status | n | what it means here |
|---|---|---|
| rv_confirmed | 26 | Companion confirmed by ground RVs: Gaia-4/5/6, Ségransan Table 7 known companions, Barbato/CARMENES confirmations |
| rv_refuted | 36 | SB2/SB1 from the DR3 list or DR4 comments, HD 275921 (Barbato), HD 12800 (Venner), HD 212620 and the 5 Barbato SB2s (not in table) |
| rv_tested_other | 85 | Known RV planet hosts fitted by DPAC with archival RVs (rv_* tables, KnownOrbit), Gaia-RVS-based confirmations (Gaia-10 to 14, AstroSpectroSB1 cross-IDs), PDS 70 e (HARPS CCF), HD 99251 |
| published_other | 25 | Spurious DR3 (Gaia-3, ASOI-00008), SIB/DIB, Gaia-7/8/9 (method unknown), Ségransan "additional" transit-host companions, known non-RV systems (HR 8799, TOIs, eps Ind A, ...) |

Caveats:
- **rv_tested_other for the 85 DPAC-fitted hosts means "DPAC already ran RV+Gaia on this star
  with the same archives we use".** It does not mean the ASOI signal equals the RV planet.
  Check the period agreement in `rv_constrained_*` (`p_rv` vs `period`) before treating it as
  a confirmation.
- The ~553 new gold-sample planets (Ségransan+) are not in the drop list because nobody has
  RV-tested them. They are a published claim, though: select them with
  `gold_sample` in `gaiadr4.nss_orbital_alternative_validation_criteria_k1_a0`.

## Still to do
1. Read Gaia Collab., Sozzetti+ (Exoplanet Candidate Catalogue) once it is on arXiv or A&A. It
   should explain Gaia-7/8/9, the DR4-new SB2 flags and any RV follow-up list.
2. With Jon's OK, download the ESA auxiliary RV zip (~850 KB) to see exactly which
   HARPS/CLS/CARMENES/SOPHIE epochs DPAC used.
3. Check Bashi+ LIA results (`rvs_two_body_orbit`) for ASOI twins.
4. Watch for CLS-Gaia II (HIRES + DR4).
