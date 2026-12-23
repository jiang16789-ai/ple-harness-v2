All five deliverables are complete, mutually consistent, and packaged. Final verification passes on the delivered files.

## What was built

**Engineering basis extracted from the data room** (not given in the brief): codes of record NFPA 70‑2023 / IBC‑2024 adopted by UFC 1‑200‑01 with most‑restrictive precedence (EDS‑26 Rev 4 §1.1); outdoor design dry bulb 42 °C and earth ambient 27.45 °C derived from the NOAA station record (§5.4/§5.3.2); roof 46 °C; soil resistivity **0.60 K·m/W** (thermal backfill, native 0.95 rejected per GEO‑4210‑T §2.2); encasement 0.55; solar 1030 W/m²; load factor 1.0; 8 ft termination allowance; lengths measured from the E‑611/612/613/615/616 route polylines plus E‑618 rises plus 16 ft, rounded up.

**Design (all 32 circuits)**: ampacities calculated under engineering supervision (Cascadia heat balance in raceway/free air, simplified Neher‑McGrath for the three duct‑bank circuits), corrected for ambient (M‑501‑C per space), CCC, solar gain, tray sharing and mutual heating, then limited by the termination temperature (lower of the 60/75 °C UFC rule and the listed lug). Voltage drop counted cumulatively from the **T‑1 secondary lugs with no reset at K‑13** (3 % feeders / 3 % branch / 5 % total; NFPA 70 Art 695 5 %/15 % at the fire pump); 18 branch circuits inherit upstream budget. SE‑1 sized on the **2000 A main bus**, six/five‑set trade‑off evaluated, EGCs to Table 250.122 with the 250.122(B) circular‑mil increase. Five standardised large sizes (4/0, 300, 350, 500, 600 kcmil); tray CT‑R1 carries 18 CCC with 12.206 in of cable (limit 16.2 in); DB‑1’s ten available ducts take SE‑1 on D1–D4+D8 and F‑10 on D9/D10, DB‑2’s three take F‑05 on E1–E3, producing a **25.98 K** mutual‑heating rise.

## Files (all at the top level of `output/submission.zip`)

| File | Content |
|---|---|
| `wire_schedule.csv` | 32 rows, the 27 specified columns, auditable ampacity/VD/EGC columns |
| `E-621_wire_schedule.dxf` | Title block naming P‑4210 / E‑621, 32 schedule lines in CSV column order, abbreviation list |
| `calc_book.xlsx` | `front_sheet` (38 parameters incl. all required ones), `duct_assignment` (10 set rows), `cost_ledger` (48 lines + Total, material and labour split) |
| `design_basis.md` | Required JSON block + narrative on codes, environment, VD budget, service entrance, duct bank, materials/standardisation, cost |
| `constraint_register.xlsx` | 124 single‑requirement rows, exact header, HARD/SOFT tagged, superseded documents explicitly marked as not governing |

**Key results:** installed cost **USD 158,835.77** (material 106,439.01 + labour 52,396.76; conductor 102,858.97 after the 6 % campus break on 38,092 ft of conductor, terminations 9,216.70, raceway 46,760.10). Worst voltage drop at any load 4.999 %; feeder chains ≤ 2.87 %; every ampacity, fill, jam, tray, terminal and standardisation limit satisfied with margin.