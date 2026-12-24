Deliverable written to `/filesystem/final_batch4__electrical_task17_ec_0205_d100__blind/output/submission.zip` containing `takeoff.csv`, `locations.csv`, `bom.csv`, `register.csv`, and `basis.md`.

Summary of what was produced:
- `takeoff.csv`: 14 device type rows with quantities assembled from the E-001 legend, E-201–E-204 device plans, E-211 fire-alarm plan, enlarged plans E-231–E-233, keyed notes, and ADD-02.
- `locations.csv`: 79 aggregated sheet/type/grid-bay/condition rows; per-type totals reconcile exactly with `takeoff.csv`.
- `bom.csv`: 44 attribution rows plus 27 purchase rows (one per catalogue item), with unit prices selected from the required-quantity band and purchase quantities rounded up to whole cartons after 5% owner spare stock.
- `register.csv`: 23 requirement rows covering E-01 through E-22.
- `basis.md`: counting conventions, sheet sources, governing issue (ADD-02 postdates all sheet revisions), unresolved-symbol notes, condition basis, assemblies per condition, spare-stock/carton method, and basket total.

Key results:
- Device quantities: R1 49, R2 8, R3 7, R4 6, R5 20, R6 4, R7 6, J1 26, P1 7, F1 12, F2 4, F3 3, F4 6, D1 27.
- Priced work (basket total, sum of attribution rows): **$10,891.63**.
- Purchase-row extended total: **$12,321.96**.
- All internal checks passed: takeoff/location totals agree, purchase quantities meet 5% spare and whole-carton constraints, extended prices equal quantity × unit price, and the stated basket total matches the attribution rows.