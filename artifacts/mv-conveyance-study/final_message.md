The study package is complete and on disk. Final summary:

## Deliverable
`/filesystem/final_batch4__electrical_task12_conveyance_study__blind/output/submission.zip` (104.9 kB) containing, at the zip root:
- **`conveyance_study.xlsx`** — all 11 template sheets, in template order with the template headers: Items (7), Segments (41), Structures (18), Pulls (19), Alternatives (34 = 6 items × 5 types + C05 × 4), Takeoff (1,209 priced lines), LaborRates (9), EquipmentRates (10), Markups (9), Register (41), Findings (10). `Alternatives.direct_cost_usd → cost_per_lf_usd` and `LaborRates.loaded_rate_usd` are live formulas (SUMIFS into Takeoff, references to Markups); Items totals are SUMIFS on the recommended Alternative rows.
- **`conveyance_study_report.md`** (66 kB) — per item: recommendation, alternative table (permitted flag, deciding clause, length, labor MH/$ , equipment, material, subcontract, direct, total project cost, $/LF), segment/structure/pull design tables, take-off of the recommended design, roll-up, pulling tables; plus rate tables and the findings/register.

## Key results
| Item | Recommendation | Cable | Sets | Route ft | Total project cost | $/LF |
|---|---|---|---|---|---|---|
| C01 | CEDB | 500 kcmil | 2 | 914 | $306,542 | $335.24 |
| C02 | CEDB | 500 kcmil | 2 | 1,146 | $355,904 | $310.48 |
| C03 | CEDB | 500 kcmil | 1 | 482 | $109,529 | $227.24 |
| C04 | CEDB | 250 kcmil | 1 | 1,310 | $281,579 | $214.90 |
| C05 | RMC | 250 kcmil | 2 | 400 | $217,455 | $543.64 |
| C06 | OH (1/0 ACSR) | 250 kcmil | 1 | 1,970 | $104,775 | $53.19 |
| C07 | CEDB | 250 kcmil | 1 | 672 | $196,437 | $292.32 |

Total of the seven recommended designs: **$1,572,221**.

Rules that decided admissibility: UEDB/DBC excluded (IEDS 4.2); HDD-as-a-run excluded (IEDS 4.3 / UFC 3-550-01 3-11.4.1); OH excluded inside the industrial/crane area (IEDS 4.1) but permitted for C06; EMT excluded by UFGS 26 20 00 3.1.6.7 (>600 V — RMC/IMC only); TRAY-LD excluded by UFC 3-520-01 Table 3-1 (MV inside must be in raceway or a fully enclosed tray) and both tray types by the 14 in/16 in ceiling space of COR-1D/MR-2 (IEDS 5.1, A-501).

Estimating basis: WD CA20260022 **Mod 5** (29 CFR 1.6(c)(2)(ii)(A)), EP 1110-1-8 Region VII rates fuel-adjusted to the invoice prices, quote + waste + PPI (494.096/482.612) + 9.5 % tax, JOOH 9.5 %, HOOH 4.5 %, profit 7.9494 % (weighted guidelines), bond 1.2565 % effective, escalation 1.019388 (UFS Table 4-2 day-interpolated), contingency 5 %, SIOH 5.7 %, ACF = 1 (UFS 3-701-01 4-1.1).

Ten findings reported with corrections (F1 pickup 560 vs 640 A, W-12 depth 72 vs 56 in, OSHA soil Type B vs Type C at B-7/B-10, ACF applied to a bottom-up take-off, WD Mod 2 vs Mod 5 consolidation, 600 vs 1,000 lb/ft SWBP, tree T-208 omitted from C-101, survey date conflict, boring coordinate offsets, bore length vs depth clauses). All recommended routes were checked for continuity, tree-protection zones, no-open-cut roads (jack-and-bore added at every Mission Drive crossing), manhole clearances (50 ft from paving, 200 ft from the fueling point) and pull-length closure.