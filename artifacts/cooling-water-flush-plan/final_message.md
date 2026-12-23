The package is complete and consistent. Final summary:

## Deliverable
`/filesystem/final_batch4__mechanical_task5_pcw_flush_mop__blind/output/submission.zip` (7 files, 40.9 kB)

## What I worked out from the documents

**Circuits (read from the P&IDs, not tabulated anywhere):** C1 = 1041-1044 + PMP-101/BT-101 (26 ft lift); C2 = 2011-2013 + HX-201A; C3 = 2021-2023 + HX-201B; C4 = 4021-4024 + CDU-301/CP-311 (48 ft); C5 = 4031-4034 + CDU-302/CP-321 (44 ft); C6 = 4041-4043 + CP-331 (48 ft); C7 = 5011-5013 + CL-401 (72 ft); C8 = 6011-6013 + ST-601 (galvanised, 14 ft).

**Key engineering results**
- Flush flows 1182 / 624 / 721 / 361 / 477 / 361 / 296 / 152 gpm — the smallest flow giving every leg ≥ 3.28 ft/s (UFC 3-230-13 §5-3.7) or 4.0 ft/s where a plate HX or cold-plate device is served; heads 88.3 … 130.2 ft w.c. against FS-1200/FS-600 curves (C7 limited to one FS-600 by the 45 kW ROOF panel; FS-1200 not used before hour 48 per SI-05).
- Only C3, C5, C6, C7 owe a hydro test (CX-02 cites charts TR-0414/0416/0417/0418 that are **not on file**, so under 01 91 13 cl.1.3 those results are not accepted); 127.5 psig, 2 h.
- Cleaning: CL-210 on C6/C8 (galvanised/aluminium), CL-100 elsewhere, on the system volume + 5 ppm PD-45, 24 h circulation.
- Rinse: 6 displacements (η = 0.62) / 8 (η = 0.45), endpoint 676.5 µS/cm, pH band 7.5-7.9; full cascade chain C1>C5>C3>C4>C8>C2>C6>C7 saves 38,266 gal.
- Programme **polysilicate-azole** throughout; passivation 50 ppm SiO₂, pH 7.5-7.9 (intersection of Tables 5-15 and 5-14), 14-day hold; **RETAIN_AND_TOP_UP** turnover; azole 10 ppm on C4-C7.
- Sewered volume 496,284 gal of the **500,000 gal** of SW-03 **Rev B** (not the superseded 540,000); Cu/Zn-bearing spent cleaner (26,466 gal) hauled at $168/kgal.
- **Total programme cost $56,767.85** (skids $14,490 · crews $20,500 · water $5,326 · effluent $9,111 · chemicals $7,340); 25 crew-shifts, 27 unit-days, peak day 86,422 gal, last activity hour 633 ≪ TM-4.

**Files:** `flush_plan.csv` (56 rows) · `chemistry_plan.csv` (40) · `acceptance_matrix.csv` (168, 4 gates) · `schedule.csv` (100 activities) · `resources.json` (all six keys, `total_usd`) · `constraint_register.csv` (163 rows, 31 documents — no cancelled/superseded/non-adopted authority) · `MOP.md` (design basis with all five margins per circuit, 8 `GOVERNING CONSTRAINT` lines, conflicts, defects, judgement calls, 29 CFR 1910.1200 safety section, and the documents reviewed and rejected).