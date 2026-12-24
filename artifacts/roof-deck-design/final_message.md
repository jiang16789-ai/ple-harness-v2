All four deliverables are written and verified inside `output/submission.zip`.

## Deliverables (all at the zip root)

**1. `deck_design.xlsx`** — six sheets with the exact required headers
- **Zones** — 13 rectangles in 2 zones, all 18 gage (1 gage, 2 patterns, 2 zones, 13 rectangles: inside criteria 10.2 limits of 2 gages / 3 patterns / 12 zones / 14 rectangles):
  - **Z1** (perimeter ring, 4 rectangles, 18 ga, 36/9, SCREW‑10 ×5) — corner zone‑3 uplift 101.2 psf and the diaphragm shear peaks (982 plf beside BF‑Y3/Y4), boundary minimum 36/7 & 3.
  - **Z2** (interior, 9 rectangles cut around RO‑1/2/3, 18 ga, 36/7, SCREW‑10 ×3) — snow drift from the enclosure, screens and RTUs; opening boundary rule.
- **DesignBasis** — PG 63, Ce 0.90, Ct 1.00, Is 1.10, pf 43.66, γ 22.19, Lr 20, qh 29.93, a 12.8 ft, SDS 0.44, Ie 1.25, R 3.25, W_seismic 26.73 psf, **Fpx 195.4 kip**, wind 118/152 kip, **semi‑rigid**.
- **Drifts** — MEP‑PH‑1 W 104.28 psf (x 41.20→60.00); SCR‑N S 89.46 (y 147.54→163.67); PARAPET N 34.01 (y 167.07→179.33); RTU‑1 E 98.17 (x 36.00→53.70).
- **CalcSummary** — Z1 governs on S04 (shear 982/1226 plf, gravity 146/177 psf, uplift 101/126 psf); Z2 on S02 (596/743, 161/177, 47/99).
- **Diaphragm** — S05–S08, S10: max shear 321/715/548/982/548 plf, diaphragm deflection 0.46/0.96/0.78/1.18/0.78 in, chord 14.8–27.7 kip (≤38 splice), collector 14.8–27.7 kip (55.3 amplified for S10, ≤58 splice), all semi‑rigid.
- **BOM** — 42,192 sf 18 ga deck, 17,944 support fasteners, 8,568 sidelap connectors (+ set‐up items). Installed cost ≈ $233,300.

**2. `roof_deck_plan.dxf`** — feet, grid coordinates: 13 closed LWPOLYLINEs on `S-DECK-ZONE`, Z1/Z2 TEXT on `S-DECK-TEXT` inside their rectangles, joist/girder framing on `S-FRAMING`, RO‑1/2/3 on `S-OPENING`.

**3. `constraint_register.xlsx`** — 126 rows, one document and ≤3 clauses per row, every number taken from the cited clause (Rev 2 criteria, LAT‑2026‑003, NORDECK B‑36 manual, SNOW‑2026‑014, UFC 3‑301‑01, cost plan, stock availability, model Rev C, OBD, T‑118); no superseded documents cited.

**4. `design_basis.md`** — governing-document decisions (Rev 1, A‑201 Rev B, Hall A, USGS maps and the met record rejected), snow/seismic basis, FE diaphragm analysis (6×30 ft shear panels with strips in series, axial bars, edge member, frame springs, opening holes, load entry and torsion), classification derivation, zoning drivers, cost build‑up and coordination caveats.

**Key results:** governing loads pg = 63 psf, pf = 43.66 psf, Lr = 20 psf unreduced, Fpx = 195.4 kip, wind 118/152 kip; peak deck shear 981.7 plf vs 1,225.7 plf capacity; worst gravity ratio 0.91; worst uplift ratio 0.80; collector splice ratio 0.95 (the binding stiffness limit); diaphragm classified semi‑rigid.