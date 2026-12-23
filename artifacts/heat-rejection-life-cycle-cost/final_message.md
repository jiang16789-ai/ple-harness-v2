Deliverable written to `/filesystem/final_batch4__mechanical_task3_ct_heat_lcc__blind/output/submission.zip` (8 files, at the archive root).

**What's in it**

1. **`CT_SCHEDULE_{CUP,ANNEX,LAB}.dxf`** — schedule sheet on `M-CTWR-SCHD` (`CT-n KEY VALUE` rows + `PLANT` rows, all 11 cell keys and 14 plant keys), one closed LWPOLYLINE per installed cell on `M-CTWR-PLAN` in M-401 Rev C coordinates (inside the Rev C equipment zone, inside one S-401 framing zone, 6 ft VD-01 clearance held), and a `G-TBLK` title block carrying a revision.
2. **`CT_CALC_{P}.xlsx`** — the five sheets (`DesignPoint`, `OffDesign` 180 bins / 8760 h with all 17 columns numeric, `WaterBalance`, `Energy`, `LifeCycleCost`), key/value numeric, evaporation method `loss-factor` consistent with `EVAPMETHOD LOSS-FACTOR`.
3. **`constraint_register.csv`** — 105 rows, columns `id, document, clause, requirement, value, items_bound`, citing only adopted/current documents (UFC 3-410-01 2-4.2.4, PBS-P100 5.3.2.3 / 5.3.3.11 / Table 5.2 / 5.1.3, UFM 3-230-13, 10 CFR 431 & 436, EC-01, VD-01…05, WT-01, PW-LTR-014/019, UT-01, M-401 Rev C, S-401, E-501/E-601, M-601/M-603, RFI-031/034, 2025 NIST supplement); no row cites a superseded, cancelled or non-adopted document as authority.
4. **`design_basis.md`** — governing documents, the three conflict lines in the prescribed form, weather basis (POR 2022–24 Phoenix Sky Harbor, FM-15/16: 1 % WB 75.0 °F + 5 °F = 80.0 °F design; 0.4 % WB 76.0 °F + 5 °F = 81.0 °F redundancy; 99.6 % DB 41.0 °F ⇒ no basin heater), method, evaporation formulation and why, and the three `GOVERNING CONSTRAINT` lines.

**Key results**

| plant | cells | gpm | CWS/approach achieved | COC | annual makeup | peak kW | LCC USD | net savings USD | governing |
|---|---|---|---|---|---|---|---|---|---|
| CUP | 4 × CTX-0600-S | 1800 | 85.36 / 5.36 °F | 4.14 | 8,353 kgal | 479.7 (spare 528) | 5,172,738 | 1,083,896 | structural capacity (0.0250) |
| ANNEX | 4 × CTX-0600-S | 1800 | 85.69 / 5.69 °F | 4.14 | 13,092 kgal | 541.1 (spare 590) | 7,467,173 | 714,231 | water allocation (−0.0391) |
| LAB | 3 × CTX-0900-S | 2025 | 85.99 / 5.99 °F | 3.87 | 14,523 kgal | 624.7 (spare 641.1) | 7,040,161 | 1,229,051 | electrical capacity (0.0257) |

All cells are DE-2 (0.002 %) drift eliminators in SS-304 casing, premium-efficiency TEFC 6-pole motors, VFD driven, with equalising lines, automatic blowdown and no basin heater; scheduled CWSDESIGN is deliberately conservative (88/89/89 °F) so tower capability is not binding. The one constraint the selected ANNEX design cannot close is the amended firm water allocation (PW-LTR-019, 12,600 kgal/yr): every ANNEX alternative under the MCC-R2 590 kW spare exceeds it, and every alternative that meets it exceeds the spare — this is recorded explicitly in the design basis as that plant's governing constraint.