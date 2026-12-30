Delivered the self-contained coordinated IFC4 model generator, generated IFC4 model, and drawing-note reconciliation log for **Meridian Data Center — Data Hall 1 (`dc_model hall_seed005_d100`)**:

### Deliverables
- **`output/solution.py`** — Self-contained deterministic Python script (`ifcopenshell==0.8.4` + `numpy` only, no image reads, ~3.4 s runtime) writing the IFC4 model to `sys.argv[1]` (default `output/model.ifc`) and `reconciliation.json` alongside it.
- **`output/model.ifc`** — Validated IFC4 model in millimetre project units (with metre placement-matrix translations and strictly 2D profile points), containing **399** tessellated `IfcElement` solids with `Pset_DCM_*` property sets.
- **`output/reconciliation.json`** — Structured log of all 17 numeric clearance, datum, sizing, and spacing notes reconciled across sheets `A-101`, `A-301`, `A-601`, `A-602`, `M-101`, `E-101`, and `F-101`.

### Hall Reconstruction & Coordination Summary
- **Background fit-out** (reconciled pixel-exact against all 7 sheets):
  - **Access floor** (`IfcSlab/FLOOR`): L-shaped `27000 × 24000 mm` room with `8400 × 8400 mm` NE cut-out (`577.44 m²`), `35 mm` panel at `Z = [-35, 0] mm` (A-301 Note 6).
  - **Structural columns** (8 × `IfcColumn/COLUMN`): `600 × 600 × 3050 mm` (`Z = [0, 3050] mm`, A-301 Note 4) on the `7200 mm` grid offset `150 mm` from floor tiles (`7050, 14250, 21450 mm`).
  - **Server & distributor racks** (94 × `IfcFurniture/USERDEFINED/"Rack"`): `RACK-A01..A26` (26), `RACK-B01..B21` (21), `RACK-C01..C20` (20), `RACK-D01..D27` (27) — 44 `C1`, 44 `C2`, 2 `N1`, 4 `N2`, bay-accumulated west-to-east with common cross-aisle east re-registration at `X = 12600 mm` (A-101 Note 5), spare bays omitted, rotated about footprint centres for `SOUTH`/`NORTH` facings.
  - **CRAHs** (16 × `IfcUnitaryEquipment/AIRHANDLER`): 4 perimeter (`CRAH-01..04`, `1200 × 900 × 2000 mm` at `B01, P01, AC01, AQ01`) and 12 in-row (`CRAH-A01..D03`).
  - **PDUs** (4 × `IfcElectricDistributionBoard/DISTRIBUTIONBOARD`): `PDU-01..04` (`762 × 813 × 1959 mm`) placed `1800 mm` east of each row end with fronts flush with their served rows (A-101 Note 8).
  - **Cold-aisle containment `CAC-BC`**: 4 roof panels (`IfcPlate/USERDEFINED/"ContainmentRoof"`, `1530 × 55.5 mm`, `Z = [2000, 2055.5] mm`, split cleanly around Columns A1/B1 and the cross-aisle) and 4 end doors (`IfcDoor/DOOR`, `60 × 1530 × 2055.5 mm`).
  - **Sprinklers** (104 × `IfcFireSuppressionTerminal/SPRINKLER`): 94 ceiling heads at `+3024.6 mm` deflector (`2500 × 2500 mm` grid with notch-wall and Column C2 relocations per F-101) and 10 in-aisle heads at `+1890 mm` under the 4 `CAC-BC` roof panels (A-301 Detail 3).

### MEP Routing & Verification Results
- **Routing strategy**: Per **A-602 Detail 4** (*"Standoff falls below the clear height — no overhead pathway zone in this hall"* since `+3050 - 25.4 - 460 = +2564.6 mm < 2600 mm` min clear height) and **A-602 Pathway Schedule / F-101 Note 7**, all three services route in the `545 mm` under-floor pathway zone (`Z ∈ [-600, -55] mm`, enforcing ≥ `20 mm` clear under the `-35 mm` access floor panel per A-301 Note 3):
  - **Telecom Cable Tray `CT-1`** (`IfcCableCarrierSegment/CABLELADDERSEGMENT`, `683 × 127 mm`, `Z = [-182, -55] mm`): 5 face-abutted segments, planar East-step S-snake avoiding all crossings with Busway — **`45.10 m`** (100% under-floor).
  - **Power Busway `BW-1`** (`IfcCableSegment/BUSBARSEGMENT`, `128 × 147 mm`, `Z = [-202, -55] mm`): 4 face-abutted segments, West comb serving both hot aisles — **`45.55 m`** (100% under-floor).
  - **Chilled Water `CHW-1`** (`IfcPipeSegment/RIGIDSEGMENT`, DN100 jacketed `OD = 168.3 mm` including insulation per M-101 Note 4, `Z = [-568.3, -400] mm`): 4 face-abutted segments on the lower tier (`≥ 198 mm` clear below Tray/Busway), serving all 4 rows and all 16 CRAHs — **`71.55 m`** (100% under-floor).
  - **Total combined route length**: **`162.21 m`**.
- **Diagnostics (Requirements 1–6)**:
  - Achieved clearances stored in `Pset_DCM_Sprinkler`, `Pset_DCM_PDU`, `Pset_DCM_Pathway`, and `Pset_DCM_Hall`.
  - **103** plenum stanchion/saddle supports (`IfcBuildingElementProxy`, max Busway unsupported span **`1346.1 mm ≤ 1500 mm`** per E-101 Note 4).
  - **48** explicit under-floor drops/terminations (`16 CHWTerminationDrop`, `16 BuswayTapDrop`, `16 CableTrayDrop`).
- **Automated Verification Checks**:
  - `ifcopenshell.validate(..., express_rules=True)`: **0 issues** (`unit_scale = 0.001`, 0 non-2D profile points, 0 placeholders).
  - All-pairs 3D clash check across all **399** tessellated elements (`ifcopenshell.geom`): **0 overlaps > 0.01 mm** (including 0 clashes even under `+25.4 mm` extra CHW radial inflation and extended-to-slab column footprints).
  - Connectivity: **1 connected component per service** reaching `(0, 12470)`; **85.0%–100.0%** row coverage across all 4 rows × all 3 services (both continuous length and rack count, 2D and 3D); CHW within **`1790.6 mm`** (2D) / **`2325.7 mm`** (3D centroid) of all 16 CRAHs.
  - Code compliance: **0 headroom violations**, **0 sprinkler standoff/NFPA 13 violations** (min vertical clearance `1945.0 mm`), **min Tray–Busway separation `324.5 mm ≥ 300 mm`** across every pair (including drops), **0 CHW segments in PDU footprints or 1800 mm dedicated electrical space**.
  - Determinism: verified 399/399 elements identical across repeated headless runs.