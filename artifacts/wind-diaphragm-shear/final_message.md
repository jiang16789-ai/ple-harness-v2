The package is complete at `/filesystem/final_batch4__structural_task5_wind_diaphragm_shear__blind/output/submission.zip`.

## What was done

**Governing documents** (from transmittal T-204): Criteria **Rev 2**, WT‑2026‑07 + Cp data, TS‑2026‑02, NDDC‑AHJ‑014, ALTA‑2025‑77, the 2026 IFC federated model, SR‑2026‑118, A‑101/A‑301/S‑201 Rev C, PC‑S02 Rev 2, CDS‑B36, KRS‑CH, KRS‑CN, OBD, Spec 01 33 00. The archive (Criteria Rev 0, A‑101 Rev A, PC‑S02 Rev 1, Hall B study of Building A1) was not designed to.

**Key results**
- Wind: V = 115 mph, RC III, Exp C, Kd 0.85, Kzt 1.19 (TS‑2026‑02), Ke = 0.867 (BM‑2, 3941.02 ft), Kz(28) = 0.9679, **q_h = 28.74 psf**; q_p = 29.37 / 30.31 psf at 31 / 36 ft parapets. All reported loads **ASD (0.6W)**.
- As-built take-off: 63 panels, 11 openings (incl. the field-cut **S14** opening; its 1.5 ft leg neglected under 5.4), screen wall **N108–N111 to 36.00 ft**, 73 piers, deck 39 600 sf over 12 zones.
- Analysis: DIAPH‑MT four-node membrane mesh, **verified against VE‑1** (240/273 elements/nodes; 185.5 vs 185.2 plf; 2.573 vs 2.57 kips; 0.1668 vs 0.1669 in; 10.02/9.98 vs 10.00/10.00 kips). Convergence L2→L3 on W reaction in W01 = **0.03 %** (limit 5 %); reported at **L2** (1584 elements, 1682 nodes).
- Design: **D22‑36/4‑2** over all zones (G′ 17.8, 20.47 kip/in in Z22 after the 1.15 span adjustment; ASD capacity 417 = 980/2.35); max unit shear 109 plf at L2 (180 plf at L3). Chords/collectors **PL3x3/8** on all 12 lines (max 9.6 kips vs 20.3 allowable). 136 E1 embeds, 9 T1 tie-downs. Max deflection 0.136 in (< 0.55), max pier drift 0.10 in (< 0.84).
- **Installed cost $182,180** vs the $310,000 cap; one deck type (≤ 4 allowed).

**Deliverables in the zip**: `lateral_schedule.xlsx` (9 sheets, 12/12/73/72/216/144/24/3/26 rows), `diaphragm_plan.dxf` (7 required layers, TRANSVERSE + LONGITUDINAL labelled, ASD statement), `constraint_register.xlsx` (Register, 141 rows, ≤8 numbers each, no superseded/other-building citations), `calculations.pdf` (14 pages, 8½×11 portrait, all seven criteria sections), `design_basis.md` (two required tables + 15 resolved document conflicts in prose).