The Word validation memo is saved at:

`/app/files/output/CFDME-2025-041_Validation_Memo_rev1.docx`

Key results recorded in the memo:

- **Assembly identity:** the run uses `OAS-WUI-01_revC`, matching the Ironwood-certified as-tested geometry in Red Butte report RBFMT-25-0918 §2 / IWFPE-CERT-25-0374 §1.2: 50 mm leaves, 205 mm open cavity, 305 mm overall, 3.8 mm ties at 600 mm o.c., 25 mm embedment. The later revD (610 mm parapet, 3355 mm total height) was received after the 10/09/2025 mesh build and is not in the run.
- **Governing criterion:** single-point rise of 181 °C, reached in the run at **131 min** (average criterion 139 °C at 176 min); in the certified test the single point governs at **118 min**. The §7 stub prediction `S = 131 min` stands as the simulation prediction only.
- **Experimental value:** **D = 118 min** from RBFMT-25-0918 §5.3. Bianca Rennert’s revised 129 min is inadmissible under Validation Procedure rev 2 §6 absent a Red Butte reissued report, TC-6 calibration certificate and supersession statement.
- **Validation result:** **E = +13 min**; criterion **11.8 min** (10 % of D); **u_val = ±9 min**. The error exceeds the criterion by 1.2 min and u_val by 4 min, so it is a resolved model error and not an unqualified validation. Largest prediction clearing the criterion is **129.8 min**.
- **Diagnostics:** criteria separation is **45 min** in both test and run; the governing point sits about **85 °C** above the nine-point mean in the test and about **91 °C** in the run. Rework belongs in the companion wall-model tie–concrete interface refinement (Modeling Standard rev 4 §6); none of that rework has started, and CO-002 is unrelated wildfire-matrix mesh refinement.
- **Wildfire claim:** the E119 companion establishes nothing for the WUI wildfire claim; the 10/27/2025 Red Butte window is scoped as an ASTM E119 confirmation, not a WUI test. A wildfire-relevant physical test would be required, reported as `E = S − D` with `u_val` against `|E| ≤ 10 % of D`.
- **Bianca’s 129 min if substantiated:** would support a 2-hour (120 min) rating rather than the current 1-hour (60 min), but only Red Butte can reissue the test report and Ironwood/Marla Kettering, PE (AZ PE #45106) can re-certify.
- **Stamp language:** “CFD thermal analysis only. Fire-resistance rating certified separately by others.”
- **Checklist disposition:** item 6 is closed by the memo; items 2, 3, 4, 5, 9 and 10 remain open, with item 7’s revC/transmittal cross-check supplied for recording. A ready-to-send paragraph for Bianca is included in Section 11.