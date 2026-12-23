The deliverable is finished and validated at `/filesystem/dc_structural__foundation_strategy__blind/output/submission.zip` (42 kB, exactly six files at the archive root).

## What was decided

**Criteria that govern** (and what was set aside): UFC 3-220-01 Change 3 (Table 2-3 FS, 2-4.7.1 settlement/widths/three methods, 2-4.7.7 thick-footing steel, 2-4.8.4 frost, 2-4.6.3 sliding, 2-4.5.1/2-4.5.2/2-4.6.4 presumptive ban), EM 1110-1-1905 (Eq 4-1/4-2, Eq 1-6 water table, Tables 4-3…4-6), FHWA GEC 13 §4.2/Eq 5-11…5-14, UFGS 03 30 00 durability tables, EM 1110-2-2000 Table 2-2, RFI-019 layered elastic settlement, load-combination memo, Kettleridge KGS-26-0917, AHJ LC-BD-26-0774. Set aside with reasons: UFC 3-220-01N and 3-220-10N (cancelled), BOD Rev 1, Geotech Addendum 1, NCEI 1951-1980 AFI tables, Broadview Commons report, FHWA GEC 6 (bridges), the 3,000/4,000 psf presumptive values, EM's "1–2 in" settlement guidance.

**Key resolutes:** 100-yr AFI = 556 °F-days (1981-2010 product, not the superseded 416) → frost depth **42 in**; FS = 3.5 / 3.0 / 2.5 by occupancy row; bearing = least of Meyerhof/Hansen/Vesic at the bearing stratum; sulfate → S1, S2, S0, S1, S0, S2 → f'c 4000/4500/4000/4000/5000/5000 psi with w/cm 0.50/0.45/0.50/0.50/0.40/0.45; ns = 10, Ra 0.33–0.40, 30 in piers at 8–9 ft, kg per pad.

## Results

| Pad | Bearing elev. | Decision | Why |
|---|---|---|---|
| CR-P1 | 45 in (Stratum I) | IMPROVED_SPREAD | spread-only $268,106 vs improved $128,812 |
| CR-P2 | 51 in (I) | IMPROVED_SPREAD | $283,065 vs $137,101 |
| CR-P3 | 87 in (II) | SPREAD | $45,211 vs $88,694 |
| CR-P4 | 45 in (I) | IMPROVED_SPREAD | $93,774 vs $75,134 |
| CR-P5 | 69 in (II) | SPREAD | $21,113 vs $102,284 |
| CR-P6 | 54 in (I) | IMPROVED_SPREAD | $308,958 vs $132,167 |

**Campus:** 4 pads improved, **2 rigs** ($80,000; 2 pads per rig), 4 modulus tests ($38,000), total **$539,539**. Every foundation passes: q ≤ q_allow (least of three methods), settlement ≤ 0.95 in (limit 1 in), angular distortion ≤ 0.72 of 1/500, sliding FS 2.67–3.22, uplift FS 2.81–3.31, eccentricity inside the middle third, top-of-pier stress ≤ 15,911 psf, all dimensions on the 3-in grid and ≥ the 24 in / 20 in minimum widths.

**Deliverables:** `foundation_geometry.json` (36 foundations, all BIM-standard fields, W1 stability fields, no nulls), `ground_improvement_plan.json`, `foundation_schedule.xlsx` (36 rows, agrees with the JSON), `foundation_feasibility_matrix.md` (per-pad demands, bearing/settlement/stability, governing constraint, both alternative costs), `constraint_register.xlsx` (95 rows, real documents/clauses, superseded/cancelled items flagged "SET ASIDE"), `design_basis.md` (opens with the required fenced JSON block plus the full narrative).