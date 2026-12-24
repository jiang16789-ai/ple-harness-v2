The submission is complete at `/filesystem/final_batch4__mechanical_task3_ct_heat_lcc__blind/output/submission.zip`.

## Deliverables (8 files)

**1. `CT_SCHEDULE_{CUP,ANNEX,LAB}.dxf`** — Three layers: `M-CTWR-SCHD` (one 3-token TEXT `<TAG> <KEY> <VALUE>` per scheduled field, 11 keys for each cell `CT-1…CT-n` plus 14 `PLANT` rows), `M-CTWR-PLAN` (exactly one closed rectangle per installed cell, in M-401 Rev C coordinates), and `G-TBLK` (title block carrying REVISION C).

**2. `CT_CALC_{CUP,ANNEX,LAB}.xlsx`** — Five sheets (`DesignPoint`, `OffDesign`, `WaterBalance`, `Energy`, `LifeCycleCost`); OffDesign has 184 scenario bins summing to 8760.0 h with every required column numeric; LCC identities close to the cent.

**3. `constraint_register.csv`** — 140 rows covering the hard and reporting requirements with real document + clause citations (no superseded/cancelled authority).

**4. `design_basis.md`** — Governing documents, conflict resolutions, method, margins and judgement calls.

## Key results

| | CUP | ANNEX | LAB |
|---|---|---|---|
| Cells | 4 × CTX-0600-S | 4 × CTX-0600-S | 3 × CTX-0900-S |
| Design flow (gpm) | 1803.6 | 1803.6 | 2028 |
| Reset floor / offset (°F) | 60 / 6 | 75 / 6 | 55 / 3.5 |
| COC (max allowable) | 4.08 (4.145) | 4.08 (4.145) | 3.82 (3.881) |
| Achieved design CWS / CWR (°F) | 85.37 / 98.00 | 85.70 / 99.36 | 85.99 / 100.57 |
| Peak coincident demand (kW) | 479.98 | 539.72 | 610.19 |
| Annual makeup, SATURATED-EXIT (kgal) | 7,024 | 10,310 | 11,886 |
| LCC (USD) / Net savings | 5,175,132 / 469,945 | 7,219,509 / 414,139 | 6,997,452 / 726,547 |
| Governing constraint | structural capacity 0.0250 | structural capacity 0.0565 | electrical capacity 0.0483 |

Governing basis points: 1.0 % annual wet bulb 75.0 °F + 5 °F (UFC 3-410-01 2-4.2.4) → 80.0 °F design; 0.4 % wet bulb 76.0 + 5 → 81.0 °F redundancy; 99.6 % dry bulb 41.0 °F → no basin heater; SATURATED-EXIT declared throughout; LAB MCC-R3 spare 660 − 18.86 = 641.14 kW after RFI-034; conflicts resolved as UFC 3-410-01 2-4.2.4 over PBS-P100 5.3.1, UFM 3-230-13 over UFC 3-230-13, and M-401 Rev C over Rev B.