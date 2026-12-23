## Deliverables

**1. `output/solution.py`** — self-contained IFC4 authoring script (1014 lines, ifcopenshell 0.8.4 + numpy only, no PNG reads, no network). Runs headless in ~3 s (limit 300 s), fully deterministic (fixed GUIDs + fixed header timestamp — two runs are byte-identical), writes to `sys.argv[1]` (default `output/model.ifc`), and validates clean with `express_rules=True` (0 errors).

**2. `output/model.ifc`** — the coordinated model (580 products, mm project units, 2D profiles only, placement translations in metres).

**3. `output/reconciliation.json`** — 22 drawing-note reconciliation entries (note → how applied).

## What was read off the drawings and rebuilt
- **Hall**: L-shaped 27 000 × 24 000 mm less an 8 400 × 8 400 mm top-right notch (from the F-101/M-101/E-101 tile grid), 600 mm access floor (IfcCovering).
- **Structure**: 600 × 600 columns on the 7200 mm grid set out 150 mm off the tile grid (15 columns, full clear height 4200); the grid conflict was resolved in favour of clearance — racks sit on tiles, routes avoid the column bands.
- **Fit-out**: 94 racks (`IfcFurniture`/USERDEFINED/`Rack`) in 6 tile-aligned rows (16/16/16/16/15/15) with alternating 0°/180° facings, 13 perimeter CRAHs, 4 PDUs, 12 roof-less containment panels, **104 sprinkler heads** (94 on the 2500 mm ceiling module + 10 on the low-level line, deflectors at Z = 3700).

## Routing results
| service | class | width/dia | elevations (mm) | length | entries |
|---|---|---|---|---|---|
| Telecom tray | IfcCableCarrierSegment | 300×80 | 2620–2700 | 76.3 m | left wall Y=12000 |
| Chilled water | IfcPipeSegment | 165.1 OD (DN100 + 25.4 ins.) | 2780–2945 | 124.7 m | left wall Y=12900 |
| Power busway | IfcCableSegment | 200×100 | 3050–3150 | 74.1 m | left wall Y=12400 |

**Gates:** 0 hard clashes (>2 mm, all-pairs solid check) · each service 1 connected component reaching its entry · every row served ≥80 % by all three services · all 13 CRAHs reached.
**Code:** headroom 2620 ≥ 2600 · 550 mm clear below every deflector (≥460, NFPA 450 zone free) · tray–busway separation 350 mm (≥300) · no CHW within 1800 mm above any PDU (nearest 1017 mm plan) · runs 300/200 mm wide (<1200) and no containment roofs, so no extra heads required.
**Diagnostics:** 106 supports/hangers at 1400 mm centres (E-101 1500 limit), 188 drops (94 tray + 94 busway) + 13 CHW taps, clearance Psets on 104 heads / 4 PDUs / all tray, and a full under-floor vs overhead split (100 % overhead, 0 % under floor) in `Pset_DCM_Routing`.