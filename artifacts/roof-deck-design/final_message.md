The submission is complete at `/filesystem/final_batch4__structural_task7_roof_deck_design__blind/output/submission.zip`, containing the four required files at its root.

## What was designed

**Governing documents** (per transmittal T-118): EOR-DC-RD-01 **Rev 2** (Rev 1 withdrawn — no tributary reduction on deck live load, snow in seismic weight, cl. 9.3/10.4), IFC model **Rev C** as geometry of record (SCR-N at y≈164, openings RO-1/2/3, MEP-PH-1 120×60×12 ft, 12 RTUs), A-201 Rev C, UFC 3-301-01 Table E-1 (Lo = 20 psf), SNOW-2026-014 (pg = 63 psf on an RC II basis, Is applied once), NORDECK B-36 2026 manual, LAT-2026-003 Rev 1. 16 gage excluded (14-week lead vs 9-week allowance).

**Key numbers**: pf = 43.66 psf, γ = 22.19 pcf, hb = 1.968 ft; drifts — MEP-PH-1 W 104.3 psf (band 41.2–60 ft), SCR-N S 89.5 psf (147.5–163.7 ft), PARAPET N 34.0 psf (167.1–179.3 ft), RTU-1 E 98.2 psf (36–53.7 ft); W_seismic = 18 + 0.2×43.66 = 26.73 psf → Fpx = Cs·W = 0.1692×1154.8 = **195.4 kip**; qh = 29.93 psf, a = 12.8 ft.

**Deck design**: 2 zones / 5 rectangles / 1 gage / 2 patterns — Z1 (18-ft perimeter ring, 18 ga, 36/9, SCREW-10, 4/span, G′ = 37.8) driven by corner uplift zone 3 (101.2 vs 126.1 psf) and the boundary rule; Z2 (218×144 interior, 18 ga, 36/7, SCREW-10, 4/span, G′ = 33.8) because the 18-ga drift patches are too scattered for 14 rectangles. 18 ga everywhere satisfies gravity (max 160.9 vs 177 psf) and deflection.

**Diaphragm**: 287-node in-plane FEM (6×30 ft shear panels at the zone G′, axial joist/girder/edge bars, braced frames as half-stiffness springs, openings as holes); max shear 886 plf (S08) vs 1040/905 capacity, deflection 2.64 in, chord 30.5 kip (< 38), collector 30.3 kip (×2 = 60.6 vs 58 kip splice — the limit the stiffened deck runs into), classification **semi-rigid** (2.64 in < 2×avg drift 2.89 in).

**Cost**: $232,195 installed at CP-RD-2026 rates (42,192 sf net of openings, 17,944 fasteners, 9,376 sidelaps, indirects $10,700).

The constraint register has 84 single-document rows (all ≤8 numerals each, every value traceable to its cited clause).