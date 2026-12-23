The submission is complete and verified on disk. Final summary:

## Deliverable: `/filesystem/final_batch4__electrical_task8_electrical_specs__blind/output/submission.zip`

### `specs/` — six Division 26 project sections (DOCX), each edited from its UFGS August‑2026 master with notes to the specifier removed, every bracketed choice/blank resolved, Army‑only tailoring kept, out‑of‑scope systems deleted, headings renumbered, and project values inserted
| file | paras | contents |
|---|---|---|
| `26 05 73.docx` | 97 | Study scope = utility transformer secondary through all 11 buses (MSB, HM1, H1A, H2A, ATS‑E, HE1, ATS‑L, LP1A, LP2A, LC1, LE1), normal + generator source, UP‑4410 Rev 2 data, SKM PowerTools, PE with 5 yr who seals, submittals G/AE |
| `26 20 00.docx` | 818 | Busway, cable tray, RLC, 400 Hz, MC/AC, LFNC, surface nonmetallic, MCC, hazardous locations deleted; copper only, XHHW‑2/THHN, raceway rules, 40 % fill, 3 %/2 % VD, 10 ohm grounding, panelboard SC ratings 14/18 kA (480 V) and 10 kA (208 V), cascaded SPD at LC1, 10 CFR 431.196(a)(3) + K‑13 T‑C1 |
| `26 24 13.docx` | 456 | MSB 480Y/277 V, 2000 A bus, 1600 A main, **18 kA** rating (not 65 kA), energy‑reducing maintenance switching, Form 9S class 0.2 Modbus TCP meter, service SPD, 5‑yr warranty/4 h training |
| `26 32 15.docx` | 1119 | GEN‑1 150 kW/187.5 kVA, ISO 8528 G2, 15 % dip / 2 % in 3 s / 5 % freq, 96 h UL 142 tank, 72 dBA @ 23 ft, 40 CFR 60 IIII, 4 h load bank at 100 %, 5‑yr warranty, 8 h training, parallel operation deleted |
| `26 36 23.docx` | 277 | ATS‑L (Art. 700, 100 A, bypass‑isolation, 14 kA) and ATS‑E (Art. 702, 260 A, 18 kA), 4‑pole open transition with in‑phase monitor, remote annunciator Room 101 |
| `26 51 00.docx` | 437 | DOR‑prepared photometrics (Contractor not required, SOW 3.2), 3500 K/CRI 80, 0‑10 V, stand‑alone controls, egress on LE1 via ATS‑L with UL 924 relays, IES‑26 11.6 criteria, 0.285 W/ft² limit (design 0.284), no samples, 10‑yr warranty |

### `design_basis.xlsx` — 7 sheets
- **Sections** (6), **Feeders** (17 runs, from the IFC model: lengths/raceways, plus sets, size, vd %, fill %, ampacity, EGC), **ShortCircuit** (11 buses, fault 2.78–16.04 kA → ratings 10/14/18 kA), **Photometric** (36 spaces, quantities re‑optimised by PCB‑01 – LPD 0.294 → **0.284**, all spaces meet IES‑26 11.6 targets), **StepLoad** (2 steps: 177.8 kVA/10.22 % and 189 kVA/10.25 %, recovery 1.42 s, 144 kVA = 115.2 kW ≤ 150 kW), **Register** (69 governing requirements with value/clause/section), **Findings** (13 defects and corrections, incl. the model raceway error at LE1 → 1.5 in EMT, one‑line feeder re‑sizing, LE1 "fed from", superseded UP‑4410/SCB‑01 Table 2, over/under‑lit rooms, HE1 motor FLA mismatch, 96 h vs 72 h fuel).