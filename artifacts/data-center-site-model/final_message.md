Created the final IFC4 BIM deliverable at:

`/app/files/frontier__DCBim__p6_002/submission/model.ifc`

What it contains:
- **7 `IfcBuilding` solids** with extruded footprints and `DCD_Layout` property sets:
  - `DH_P1` (data hall, Phase 1): 4,500 m² footprint, 2 storeys, 7.0 m high, GFA 9,000 m²
  - `DH_P2` (data hall, Phase 2): 4,500 m² footprint, 2 storeys, 7.0 m high, GFA 9,000 m²
  - `SUB` (substation, Phase 1): 1,150 m²
  - `CTP` (cooling plant, Phase 1): 800 m²
  - `GEN` (generator yard, Phase 1): 500 m²
  - `BRM` (landscape berm/screening, Phase 1): 481.7 m², 10 m high
  - `RET` (stormwater retention basin, Phase 1): 2,553 m², at-grade / below-grade solid
- **`DCD_Networks` JSON payload on the `IfcSite`** with:
  - 4 road polylines (Phase 1 and Phase 2)
  - 3 medium-voltage polylines (Phase 1 and Phase 2)
  - A typed connectivity graph with `utility_feed` POC→SUB and `power_feed` SUB→DH_P1, SUB→DH_P2

Key verified results:
- **Total weighted objective**: `284.91 m MV + 0.3 × 429.00 m road = 413.61` (cap 473)
- **Phase 1 weighted objective**: `162.40 m MV + 0.3 × 359.00 m road = 270.10` (cap 314)
- **Aggregate footprint**: 11,450 m² (12.78% of lot, cap 15.1%)
- **Retention**: 2,553 m² vs required ~1,654–2,013 m² depending on impervious interpretation
- **Noise**: R1 ≈ 37.41 dB(A), R2 ≈ 38.38 dB(A) full build; Phase 1-only 36.68 / 38.36 dB(A), all below 42.35 dB(A)
- **Generator screening**: fully blocked from both R1 and R2 by the berm and substation
- **Setbacks, wetland buffers, H-1 separation, road access, road continuity, MV continuity/phasing, and graph connectivity** all checked and satisfied.