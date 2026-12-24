The complete submission package has been written and verified.

## Deliverable
`/filesystem/final_batch4__structural_task6_seismic_diaphragm_shear__blind/output/submission.zip` (5 files, no enclosing folder, zip integrity checked):
- `design_record.json`
- `diaphragm_plan.dxf`
- `seismic_calculations.xlsx`
- `constraint_register.xlsx`
- `design_basis.md`

## Key design results
- **Seismic basis**: ASCE 7-22, Risk Category III (Ie = 1.25), Site Class D, SDC D, SDS = 0.44, SD1 = 0.24; Ta = 0.2434 s, Cs = 0.1375, W = 2,270.5 kips, V = 312.2 kips (future mass case 2,286.5 kips / 314.4 kips).
- **SFRS selected**: Intermediate precast shear walls, R = 4, Ω0 = 2.5 (reduced to 2.0 for collectors, UFC Table 3-1 footnote b), Cd = 4, hn = 28 ft < 40 ft limit in SDC D. Special precast was rejected as ~$265k more expensive (would exceed the cap); ordinary precast is not permitted in SDC D.
- **Analysis**: DAP-2 implemented, with Stage A verified exactly against Appendix A VP-1 (k_seg 1,279.4 kip/in; joint shears 0.2630/0.2527; base moment 88.91 kip-in/kip; axial 0.2630). Stage B 10-ft membrane mesh (392 elements, A′ = 1,740 kip/in, G′ per zone) with chord/collector bar elements and distributed wall springs; envelope of flexible, rigid (×10⁷) and semi-rigid for all 12 cases S01–S12 (including future mass, 100/30 orthogonal, and 0.5× erection stage west of X = 180 ft).
- **Diaphragm**: wpx = 1,105 plf (X) and 947 plf (Y); Fpx = 198.9/227.2 kips; zone design shears 528–963 plf vs φSn 663–1,101 plf (P3/P4/P5 zones Z1–Z12, governing Z1 at 0.87). Semi-rigid amplified deflection 2.74 in ≤ 4.0 in; drift < 0.010 hsx.
- **Walls**: max envelope wall-line forces S 104.1, N 115.2, W 123.9, E 124.9 kips; JC1 × 1 per joint (max shear 4.0 vs 18.0 kip); base tie-downs BA2 (S, W, E) and BA1 (N, 29.0/33.0 kip); wall anchorage ka = 1.5, Fp = 462 plf + 316 plf parapet = 778 plf, WA1 at 6 ft (4.67 vs 7.05 kip); subdiaphragm 20 × 40 ft (L/D = 2.0 ≤ 2.5); chords C2 (CH lines) and C1 (opening chords/drag struts); erection bracing 12 kip @ 20 ft.
- **Cost**: $381,351 installed versus the $395,000 PROC-114 capital cap (3.5% under).
- **Register**: 58 requirement rows (55 hard), citing SDC-02 Rev 2, DAP-2, PR-07, ERC-07, BDS-2026-DT, RPC-CAT-2026, PROC-114, OBD, RFI-041, CDDC-SV-2026-041, ERL-2026-08, GEO-2026-071, PCS-014, M-601 Rev 3, UFC 3-301-01, ASCE 7-22, ACI 318-19, AISI S310 and 29 CFR 1926.704(a); superseded/other-building/wind documents are not used as sources.
- **Conflicts resolved** in both `conflicts_resolved` and the design basis: 2019 Parcel 4B site class vs Site D; RC II vs RC III; detailed vs as-built D-3/D-4/pier 14.5 ft, L-2 16 ft @ 154–170, EY-1 44 ft, L-1/L-3, W-15 not erected; RTU phase 2; wind vs seismic; 12.10.1/12.10.2 vs 12.10.3/12.10.4; flexible-only vs envelope.