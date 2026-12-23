A complete first-pass submission is on disk at `/filesystem/final_batch4__electrical_task17_ec_0205_d100__blind/output/submission.zip`, containing `takeoff.csv`, `locations.csv`, `bom.csv`, `register.csv` and `basis.md`.

## How it was produced
- **Symbol identification:** the drawings are 6800×4400 raster sheets with no device labels, so I built the legend templates from **E-001** (17 legend symbols R1–R8, J1, P1, F1–F6, D1), then located every instance on E-201…E-204, E-211 and E-231…E-233 by exact bitmap template matching (with 90° rotations, and an FFT scan to catch symbols that touch a wall line), plus an OCR pass over all sheets (built by clustering glyph bitmaps) to read the general notes, sheet keynotes, keyed notes, revision blocks, equipment schedules and A-102 partition notes.
- **Additions:** keyed-note devices that are not drawn (KN1 visible notification appliances at column bays on north/south walls → 10 F1; KN2 WR receptacle per CRAH → 24 R5; KN3 floor box per PDU → 6 R7; E-211 KN4 notification appliance at each exit door → 2 F1), and **ADD-02** (2026-08-07, postdating the rev-2 sheet revision of 2026-07-27): 3 duplex deleted, 2 quadraplex added at grid bay A1 on E-201.

## Key results
| | |
|---|---|
| Type marks with instances | 14 (R8, F5, F6 = 0 per legend note 4) |
| Total devices | 217 |
| Counts | R1 56, R2 8, R3 7, R4 6, R5 28, R6 3, R7 8, J1 43, P1 6, F1 12, F2 4, F3 3, F4 6, D1 27 |
| Condition split | EMERGENCY 3, IG 6, CEILING 33, ACCESS-FLOOR 8, DAMP 4, DRY-STUD 143 |
| Attribution rows / purchase rows | 38 / 27 (one purchase row per catalogue item, 5 % spare rounded up to whole cartons) |
| **Basket total** | **USD 10,262.90** (required quantities at the band rate each item's own required quantity earns) |
| Register | 23 clauses (E-01…E-22 incl. E-04b) against the criteria manual, specs, addendum, OPR and price list |

Known weak points, recorded honestly in `basis.md`: the per-bay grid distribution is reported but is scored by nothing, the condition split beyond the E-002-driven conditions resolves to DRY-STUD (no device could be tied to the P2 masonry or P3 2-hour partitions on A-102), the while-in-use hood is required but carried as a basis statement only (no catalogue line), and non-legend graphics on E-101/E-231–233/E-204 are listed as unresolved with sheet and bay and carry no quantity.