The witness-test scope, scheduling, and System Operations Center (SOC) release package for the municipal commissioning batch (record as of **07/14/2025**, ahead of the **08/15/2025** Alleron Municipal League response) has been completed, filed in the document store, and reconciled in case tracking.

### Deliverables & System State Updated

1. **Word Document (Document Store):**
   - **Nextcloud:** `/DER_Program/Commissioning/Municipal/Municipal_Witness_Test_Package.docx` (Doc No. `DER-COMM-MWT-2025-0714`, Rev 1.0, 11 pages, 68,060 bytes; accessibility check passed with 0 errors / 0 warnings; visually verified across all pages).
   - **Local Mirror:** `/filesystem/Commissioning/Municipal/Municipal_Witness_Test_Package.docx`.

2. **OpenProject Case Tracking (Project #3 — `DER Program Backlog Review`):**
   - **Scheduling Items Logged & Linked to Case #45** (Task, Priority: High, Status: New, Assignee: Evan Solberg, Version: League Response, Due: 08/15/2025):
     - **WP #47** (Rel #8 → WP #45): *Schedule on-site witness test — Darnwick Elementary School Array (640 kW)*
     - **WP #48** (Rel #9 → WP #45): *Schedule on-site witness test — Holcott Public Library Array (510 kW)*
     - **WP #49** (Rel #10 → WP #45): *Schedule on-site witness test — Lockmere Middle School Array (720 kW, PXA-2024-0793)*
   - **Batch Case Closed:** **WP #45** (*Process the municipal witness-test waiver batch*) updated with the full batch determination (Comment Activity #63 and updated Description), reconciled 1:1 with the three arrays named in the package and linked WPs #47–#49, and set to **`Closed`** (`done_ratio: 100`).

---

### Summary of Batch Determinations (As of 07/14/2025)

| Municipal Array | Capacity | Scope (07/14/25) | Actually Installed Inverter | `CEL-2025-Q2` Call & Basis | Eligibility / Action | Telemetry (`TCS-02 §5`) | SOC Release Posture (07/14/25) |
|---|---|---|---|---|---|---|---|
| **Cravenwood High School** (`PXA-2024-0779`, `ALN-137`) | 860 kW | **In Scope** | Solmery Power `SM-215K-3P` | **CARRIED** — Inverters Row 6 (UL 1741-SB, eff. 11/18/2024) | Waiver Eligible (SE disposition pending; no test WP) | **Pending** (Sec. 5.1–5.4; no RTU) | **Hold — Cannot release** (blocked by `TCS-02 §5` RTU + pending SE waiver) |
| **Marden Falls WRF** | 980 kW | **In Scope** | Solmery Power `SM-245K-3P` (4×245 kW) | **CARRIED** — Inverters Row 7 (UL 1741-SB, eff. 01/27/2025) | Waiver Eligible (SE disposition pending; no test WP) | **Pass** (RTU + SCADA verified w/ SOC) | **07/14: Hold (unsigned); Release-Ready Immediately Upon SE Waiver Sign** + `§4.3`/SOC check |
| **Darnwick Elementary** | 640 kW | **In Scope** | Arvexa `PV-750` | **NOT CARRIED** — Absent from `CEL-2025-Q2` and superseded `CEL-2024-Q4` | **Witness Test Required** (**WP #47**) | **Pending** (Sec. 5.1–5.4; no RTU) | **Hold — Dual block** (witness test + `TCS-02 §5` RTU) |
| **Holcott Public Library** | 510 kW | **In Scope** | Selvix `SV-720` | **NOT CARRIED** — Delisted when `CEL-2025-Q2` superseded `CEL-2024-Q4` Row 29 on 04/30/2025 | **Witness Test Required** (**WP #48**) | **Pending** (Sec. E-1/E-2/E-4; no RTU) | **Hold — Dual block** (witness test + `TCS-02 §5` RTU) |
| **Lockmere Middle School** (`PXA-2024-0793`, `ALN-152`) | 720 kW | **In Scope** | Selvix `SV-720` *(substituted post-checklist per Wiki Comment #15; checklist still lists 4× Torvane TE-180K)* | **NOT CARRIED** — Delisted after `CEL-2024-Q4` Row 29 (`TE-180K` Row 14 is not installed) | **Witness Test Required — Priority 1** (**WP #49**) | **Pass (Stale)** — `RTU-LKM-171-04` live; re-verify for `SV-720` | **Hold — Witness test required** (plus amended checklist, `DIS-01 §7` ISA change-order, DPE settings & RTU re-check) |
| **Tresbay Comm. Center** (`PXA-2025-0061`, `ALN-176`) | 560 kW | **Out of Scope** (Withdrawn 07/09/25 per WP #45) | Vexlar Energy `VX-140C` *(informational only)* | N/A — Out of Scope *(carried on Row 18)* | **Excluded** (no test WP; verify `QM Policy §2/§2.2` written withdrawal if closing `PXA-2025-0061`) | Pending (RTU awaiting delivery) | **Excluded — Do not request** |

### Key Package Takeaways
- **Waiver Authority Preserved (`ENG-PRC-014 Rev 3 §4.1`):** No waiver dispositions are executed in this package; formal written disposition for Cravenwood High and Marden Falls WRF remains solely with Standards Engineering (Evan Solberg).
- **Witness-Test Protocol (`ENG-PRC-014 Rev 3 §4.2–§4.3`, `IEEE 1547.1`, `DIS-01 Rev 4 §5/§6`, `DPS-07 Rev 2 §6.2`):** For WP #47, WP #48, and WP #49, the customer or customer's commissioning agent supplies the test plan, calibrated instrumentation, and qualified operating personnel; an Alleniom Utilities witness engineer observes, records instrument IDs/measured values/pass-fail dispositions per test point, and signs the witness-test record. Witness testing cannot be deferred post-PTO and conditional PTO is prohibited.
- **SOC Release List on 07/14/2025:** **0 arrays** can be requested for immediate release on the unsigned 07/14/2025 record (`ENG-PRC-014 §4.3`). **1 array — Marden Falls WRF (980 kW)** — is release-ready for SOC PTO immediately upon Standards Engineering signing its written waiver disposition (plus `§4.3` CoC/CEL Row 7/ISA file confirmation and SOC Shift Supervisor on-shift live-telemetry verification per `TCS-02 §5`). **Lockmere Middle (720 kW)** is Priority 1 for witness-test scheduling because its utility RTU (`RTU-LKM-171-04`) is already installed. Additionally, Cravenwood High, Darnwick Elementary, and Holcott Public Library are flagged for an **`OG-17 Rev 1 §3` addendum** onto `Completed_Sites_Awaiting_Equipment.xlsx` (`DER-EQP-COMPL`) so their RTU allocations are captured ahead of the 08/15/2025 League response.