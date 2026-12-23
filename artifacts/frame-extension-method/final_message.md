The method package is complete and packaged. Final state:

## Deliverables (all in `/filesystem/field_eng__constructability_4d__blind/output/submission.zip`)

| file | content |
|---|---|
| `construction_sequence.csv` | 294 rows (42 zone-lifts × 7 activities, issued ids/durations/crane hours), day 0 → **day 197** |
| `stability_check.csv` | 42 rows keyed by level+zone, `temporary_bracing`, demand 5 792–9 512 lb, capacity 8 000–12 000 lb, all `pass` |
| `occupancy_report.csv` | 42 rows; occupied = first start/last finish, shored = SHOR start → STRK finish, crane totals = sum of issued hours, laydown units as issued |
| `temporary_works.json` | `designer`, `drawing_reference`, 42 zone-lifts with every required shoring/reshore/scaffold/bracing/crane field |
| `constraint_register.csv` | 129 rows (TWP-09 rev C 66, 29 CFR .451/.703/.250/.34/.1408/.450 34, catalogues/model/site 29) |
| `method_note.md` | 1 202 words (governing documents, striking & reshoring method, governing constraint per zone, margins, CC BY 4.0 attribution) |
| `attribution.txt` | LivingBIM CC BY 4.0 attribution carried with the design quantities |

## Key results
- **Governing set:** TWP-09 rev C (rev B, baseline rev A and MS-14 explicitly not in force/not this scope); the model schedules govern over the partial IFC exports.
- **Method:** early strike (7 d `M40-PUMP`, 4 d `M50-HE`) with **reshoring RS-16 at 8 ft centres** in every lift, removed at pour + 28 d.
- **Shoring:** SP-16 (SP-13 too short for the 13.83 ft required extension); 3.5 ft grid at 387.6/397.6 psf (4 748/4 871 lb) and 4.0 ft at 372.6 psf (5 962 lb), all ≤ 6 000 lb rated.
- **Scaffolds:** SF-3 (3 ft) for light/medium, SF-5 (5 ft) for the heavy-duty crane-and-bucket bands E–G so 4×MIL is carried by legs as well as planks; 2/3/5 planks per bay (19/28.5/47.5 in), platform capacity 3 000/4 500/7 500 lb, guardrail 42 in, ties at 13.0/32.5/52.0 ft (SF-3) and 19.5/45.5 ft (SF-5), bearing 766–1 772 psf.
- **Crane:** CP-W / CP-C / CP-E placed per zone, radii 38.5–82.3 ft, chart capacity 14 898–39 492 lb ≥ heaviest pick, Option 3 with 10 ft Table A approach and a 140 ft demarcated radius (≤ 145 ft).
- **Shared limits respected** (re-simulated independently, 0 errors): 9.65 of 10 crane h/day, 7 of 8 gangs, 3 557 of 3 600 sf yard soffit (incl. the 25 % reshore tail), 108 of 120 ft scaffold face, 15 of 16 laydown units, max 1 stair-core zone shored, completion day 197 against the 250-day contract date.