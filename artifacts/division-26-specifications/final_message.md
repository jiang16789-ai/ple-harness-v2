The deliverable is complete and validated on disk at `/filesystem/final_batch4__electrical_task8_electrical_specs__blind/output/submission.zip`.

## Contents

**`specs/` — six project sections, each converted from its UFGS master (notes-to-specifier and non-Army tailoring removed, brackets/blanks resolved, project requirements inserted, section format verified):**

| Section | Title | Key project content |
|---|---|---|
| 26 05 73 | POWER SYSTEM STUDIES | Scope = transformer secondary through MSB, HM1, H1A, H2A, ATS-E, HE1, ATS-L, LP1A, LP2A, LC1, LE1 (normal + generator source, UP-4410 Rev 2); 5-yr PE, sealed, SKM PowerTools, native model files; submittals G/AE |
| 26 20 00 | INTERIOR DISTRIBUTION SYSTEM | Panelboard ratings HM1/H2A 14 kA, H1A/HE1 18 kA, LP1A/LP2A/LC1/LE1 10 kA; copper throughout, XHHW-2/THHN, raceway types, 40 % fill + EGC rule, 3 %/3 %/5 % and 2 % emergency VD; 10 CFR 431.196(a)(3) efficiency, K-13 T-C1; cascaded SPD at MSB and LC1; 10 Ω grounding + ground ring; feeder schedule from FDB-01; deleted busway, cable tray, MCC, load centres, 400 Hz, etc. |
| 26 24 13 | SWITCHBOARDS | MSB 480Y/277 V, 2000 A bus, 1600 A main, **18 kA** minimum rating; energy-reducing maintenance switch with local status indicator; advanced meter Form 9S/class 0.2/Modbus TCP/15-min/test switch; 15 % spare; seismic (26 05 48); 4-h training; Type 1 enclosure |
| 26 32 15 | ENGINE-GENERATOR SET STATIONARY 15-2500 KW, WITH AUXILIARIES | 150 kW / 187.5 kVA, 480Y/277 V, Xd″ = 0.12; **15 % dip / 3 s / 5 % frequency, ISO 8528 G2**; NFPA 110 Class 96 Type 10 Level 1; 96-h UL 142 sub-base tank; 72 dBA at 23 ft, sound-attenuated aluminium enclosure; ULSD No. 2, EPA 40 CFR 60 Subpart IIII; 4-h 100 % load bank; 5-yr warranty; 8-h training; remote annunciator Room 101; step-load schedule |
| 26 36 23 | AUTOMATIC TRANSFER SWITCHES AND BY-PASS/ISOLATION SWITCH | 4-pole open transition with in-phase monitor; ATS-L (Article 700) bypass-isolation, ATS-E (702) 30 s after ATS-L; ATS-L 14 kA, ATS-E 18 kA; 5-yr warranty; 4-h training |
| 26 51 00 | INTERIOR LIGHTING | 3500 K, CRI 80, efficacy limits, 0-10 V dimming to 10 %; stand-alone room controls (no network/UMCS); DOR provides photometrics (no contractor photometric plan); 10-yr LED warranty; 4-h training; 90-min emergency, UL 924 egress relays; 0.285 W/ft² limit; no samples |

**`design_basis.xlsx` — 7 sheets:**
- **Sections** (6), **Feeders** (17: routed model lengths, sets, size, corrected raceway, VD %, fill %, ampacity), **ShortCircuit** (11 buses, e.g. MSB 17.21 kA → **18 kA**), **Photometric** (36 spaces; model quantities kept except 102→24 L1, 116→5 L5, 140→16 L1, 198/280→6 L5; whole-building LPD 0.268 W/ft²), **StepLoad** (2 steps: 229 kVA/12.78 %/1.62 s and 137.8 kVA/7.69 %/1.22 s; 115.2 kW ≤ 150 kW), **Register** (85 requirements with document/clause/value/applies_to), **Findings** (18 defects with corrections).
- All sheets were independently re-computed from the declared design and match the reported values, with every hard limit (ampacity, VD, 40 % fill, ratings, illuminance/uniformity, LPD, dip/recovery) satisfied.

**Principal findings corrected:** LE1 model raceway too small (1.25 in → 1.5 in EMT, 1 set #1 Cu); under-lit Open Office A and Communications Room; over-lit Training Room 140 and Unit Storage 198/280 driving LPD to 0.294 > 0.285; superseded “H2A-REVB” model run; E-601 35 % feeder selections (LE1 4-#6 undersized, others over-provisioned); E-701 wrong “fed from” entries; SCB-01 Table 2 using superseded Rev 1 utility data; OPR Rev A 5-ohm grounding; HE1 motor-FLA note vs M-601; IES-26 vs OPR/guide conflicts resolved to the more stringent requirement.