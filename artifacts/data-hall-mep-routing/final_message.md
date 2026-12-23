All deliverables are complete and verified. Final state:

## Deliverables

**`output/solution.py`** (self-contained, ~730 lines, runs in ~1 s, deterministic, no PNG reads — all drawing data baked in as literals)
- Builds the IFC4 model with `ifcopenshell` 0.8.4 + numpy only; writes to `sys.argv[1]` (default `output/model.ifc`).
- Millimetre project units, 2D profile points only (`IfcArbitraryClosedProfileDef` + `IfcPolyline`, extruded), placement-matrix translations in metres, deterministic GUIDs, prescribed `IfcProject → IfcSite → IfcBuilding → IfcBuildingStorey` structure.

**`output/model.ifc`** — 340 products: 128 `IfcFurniture`/`USERDEFINED`/`"Rack"` on the 600 mm tile grid with N/S facing rotations about the footprint centre; 8 full-height `IfcColumn`; 8 CRAH (3 in-row in free rack slots + 5 perimeter units on the north/south walls); 6 row-end PDU; structural slab + access floor (FFL 600) + roof slab; 4 perimeter walls; 3 hot-aisle containment roofs; 72 sprinkler heads (54 on the 3000 × 3000 grid + 18 beneath the containment roofs); tray / busway / CHW runs; 66 hangers; 8 CHW drops. 14 `Pset_DCM_*` property-set families attached to every element.

**`output/reconciliation.json`** — diagnostic note log (sheet-by-sheet extraction + each code note and how it was applied + achieved service lengths).

## Key results (independent re-check of the written IFC)

| Check | Result |
|---|---|
| Hard clashes (> 2 mm) | **0** |
| `express_rules=True` validation | **0 issues** |
| Connectivity | Tray 1 component, Busway 1, CHW 1 — each reaching its west-wall entry |
| Row coverage | 6 rows, **100 %** of every row within 500 mm laterally for all three services |
| CRAH reach | all 8 CRAHs, worst CHW distance **610 mm** |
| Min headroom | **2610 mm** (busway underside, ≥ 2600) |
| Sprinkler clearance | min **900 mm** below a deflector (27 head/service pairs measurable) |
| Tray–busway separation | **340 mm** vertical everywhere (≥ 300) |
| CHW in PDU 1800 mm dedicated space | **0** intrusions |
| Route lengths | tray 126.2 m · busway 123.0 m · CHW 179.2 m (total 428.4 m); all in the overhead plenum, none below FFL |

Points worth flagging: text in the seven 1600 × 1100 sheets is ~7 px high with no OCR library available, so I built a pixel-level glyph/word reader; room size, tile module, the six rack-row centrelines, rack slot occupancy (128 cabinets), containment bands, CRAH/PDU indices, entry points and the section/plenum elevations were recovered and cross-checked (plan aspect 355 × 276 px = 27 000 : 21 000 mm). Where a value was not legible (exact rack height, tray/busway section, ceiling soffit, column grid) I adopted standard, code-consistent values, chose a tiered vertical scheme (busway 3210–3360, tray 3700–3800, CHW centre 4150, deflectors 4700, soffit 4750) so tray/busway separation and the 460 mm deflector clearance hold everywhere, and confirmed zero clashes against every element including columns, racks, containment and heads.