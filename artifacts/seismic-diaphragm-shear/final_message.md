The package is complete and validated. Final summary:

## Deliverable: `output/submission.zip` (5 files, no enclosing folder)

**1. `design_record.json`** — machine-readable design, all template keys populated.
- SFRS: `intermediate_precast`, LRFD, diaphragm to **ASCE/SEI 7-22 §12.10.1 & 12.10.2**.
- Seismic basis: SDS 0.44, SD1 0.24 (USGS ASCE7-22 RC III Site D file), Site Class D, **RC III, Ie 1.25, SDC D, R 4, Cd 4, Ω₀ collector 2.0** (footnote b reduction), Ta 0.263 s, Cs 0.1375, **W 2020.8 kip, V 277.9 kip**.
- 12 deck zones (P5/P4/P3/P2 mix), chords/collectors all C1, JC1 × 1 per joint, BA1/BA2 base tie-downs, WA1 @ 8 ft, bracing 12 kip @ 20 ft, 9 conflicts resolved, 81 erected panels (matches PCS-014), as-built piers per ERL-2026-08/RFI-041.
- Reported: wpx 1333.5/1516.3 kip, Fpx 183.4/208.5 kip, w_px 1019/869 plf, ka 2.0, all 12 cases of wall forces and unit shears, anchor 755 plf, **installed cost 332,240 USD** vs 395,000 cap.

**2. `diaphragm_plan.dxf`** — two roof plans (E-W and N-S loading, separate origins) on layers GRID, DIAPHRAGM_SHEAR (w_px + zone unit shears), WALL_FORCE (F_x per wall line per direction), CHORD, COLLECTOR, DECK_ZONE (zone boundaries + pattern), TITLE (title + revision block, explicit LRFD statement).

**3. `seismic_calculations.xlsx`** — the six required sheets with exact template headers: WEIGHTS, BASE_SHEAR, DIAPHRAGM_FORCES, WALL_FORCES (all 12 cases + Ax), PARAPET_ANCHORAGE, CHORD_FORCES.

**4. `constraint_register.xlsx`** — 66 rows: requirement / document / clause / value / items bound / hard-soft, drawn only from governing documents (no superseded Parcel-4B geotech, ASCE 7-16 file, A-101 REV1, Building A or wind memo).

**5. `design_basis.md`** — clause-by-clause narrative: system selection and cost reasoning, all conflicts resolved, analysis (DAP-2 Stage A verified against Appendix A VP-1: k_seg 1279.40 vs 1279.4, joint shears 0.2630/0.2527, base moment 88.91), zone table with utilizations, anchorage/parapet lever action, governing check per wall line, cost table, and 12 rejected alternatives.

**Key analysis results:** diaphragm unit shear envelope 341–887 plf (max util. 0.84), wall line forces S 132 / N 158 / W 135 / E 151 kip, joint shear max 4.43 kip (JC1 φVn 18 kip), tie-down max 41.7 kip, anchor 6.04 vs 7.05 kip, amplified diaphragm deflection 2.74 in ≤ 4.0 in, drift 0.09 in ≤ 5.04 in.