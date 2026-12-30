Delivered the coordinated IFC4 model generator, generated IFC4 model, and drawing reconciliation log for Data Hall 1 (`hall_seed000_d000`):

### Deliverables
- **`output/solution.py`** — Self-contained, deterministic Python script using only standard library + `ifcopenshell==0.8.4` + `numpy` (no PNG reads; runs headless in ~2.5 s; writes to `sys.argv[1]`, defaulting to `output/model.ifc`).
- **`output/model.ifc`** — Validated IFC4 model (millimetre project units, metre placement-matrix translations, 2D profile points only, `IfcProject → IfcSite → IfcBuilding → IfcBuildingStorey → IfcSpace` spatial hierarchy, `Pset_DCM_*` property sets, byte-for-byte deterministic).
- **`output/reconciliation.json`** — Extracted numeric dimensions, clearances, and spacing notes from all seven sheets (`A-101`, `A-301`, `A-601`, `A-602`, `M-101`, `E-101`, `F-101`) with sheet/clause citations and achieved values.

### Model & Routing Summary
- **Rebuilt Hall Background (Rev 2, 2026-07-27)**:
  - **128 cabinets** (`IfcFurniture`/`USERDEFINED`/`"Rack"`): 119 `C1` (600×1200×2000) + 9 `N1` (800×1200×2000) placed by west-to-east bay accumulation per `A-101`/`A-601` across Rows A–F with cross-aisle east edge at `x = 11400`, rotated about footprint centre (`SOUTH` for A/C/E, `NORTH` for B/D/F).
  - **6 structural columns** (`IfcColumn`/`COLUMN`): 600×600×3600 (`z ∈ [0, 3600]`) at Grid A1–C2 (`x ∈ {8400, 16800, 25200}`, `y ∈ {8400, 16800}`).
  - **22 CRAH units** (`IfcUnitaryEquipment`/`AIRHANDLER`): 4 perimeter (`CRAH-01..04`, 1200×900×2000, `y ∈ [0, 900]`, facing `NORTH`) + 18 in-row (`CRAH-A01..F03`, 600×1200×2000).
  - **6 PDUs** (`IfcElectricDistributionBoard`/`DISTRIBUTIONBOARD`): `PDU-01..06` (762×813×1959), front flush with served row front, 1800 mm east of each row end (`PDU-06` east face at `22762 = 27000 − 4238`).
  - **Access floor** (`IfcSlab`/`FLOOR`): 27000×21000×35 (`z ∈ [-35, 0]`).
  - **Containment (`CAC-BC`, `CAC-DE`)**: 4 roof panels (`IfcPlate`, 8400×1400×55.5, `z ∈ [2000, 2055.5]`) + 8 end doors (`IfcDoor`, 60×1400×2055.5, `z ∈ [0, 2055.5]`).
  - **79 sprinkler heads** (`IfcFireSuppressionTerminal`/`SPRINKLER`): 63 ceiling heads (deflector `+3574.6`, with B2/C2 heads relocated to `(16440, 16500)` and `(25500, 16440)` clear of columns per `F-101`) + 16 in-aisle heads under `CAC-BC`/`CAC-DE` (deflector `+1890.0`).
- **Coordinated 3-Tier Axis-Aligned MEP Routes (all entering at `(0, 9900)`)**:
  - **Telecom Cable Tray (`CT-1`, 683×127)**: 4 `IfcCableCarrierSegment` (`CABLELADDERSEGMENT`) segments in the **under-floor plenum** (branches `z ∈ [-192.0, -65.0]`, 30.0 mm below the −35 mm panel underside ≥ 20 mm per ANSI/TIA-942-B 8.6.2; N–S trunk stacked cleanly underneath at `z ∈ [-319.0, -192.0]`), serving hot aisles `y = 4500, 9900, 15300`. Length = **61.78 m**.
  - **Chilled-Water Pipe (`CHW-1`, DN100, ASTM C585 jacket OD 168.3 mm)**: 6 `IfcPipeSegment` (`RIGIDSEGMENT`) segments in the **overhead lower tier** (`z_center = 2715.0`, `z ∈ [2630.85, 2799.15]`), serving hot aisles `y = 4500, 9900, 15300` plus south perimeter gallery `y = 1200` (`x` to `24800`, reaching `CRAH-01..04` while staying south of `PDU-01` and its 900 mm working space). Length = **86.75 m**.
  - **Power Busway (`BW-1`, 128×147)**: 5 `IfcCableSegment` (`BUSBARSEGMENT`) segments in the **overhead upper tier** (`z_center = 2953.5`, `z ∈ [2880.0, 3027.0]`), serving hot aisles `y = 4500, 9900, 15300`. Length = **60.47 m**.
  - **Diagnostics**: 48 `IfcBuildingElementProxy` (`BuswaySupport`) brackets at `z ∈ [2860.0, 2880.0]` with max spacing **1385.1 mm** (≤ 1500 mm per NFPA 70 Art. 368) and 6 `BuswayTap` row tap-off boxes. Total route length = **209.00 m** (0.0 m in clear-height band).

### Verification Results
- **IFC4 Schema (`express_rules=True`)**: 0 issues.
- **Hard Clashes (all pairs via `ifcopenshell.geom`)**: 0 clashes > 0.1 mm (and 0 clashes under an additional +25.4 mm radial pipe-inflation stress test).
- **Connectivity**: 1 connected component per service reaching `(0, 9900)` (`0.000 mm` gap); row coverage **86.7%–100.0%** across all 6 rows × 3 services; max CHW distance to any of the 22 CRAHs = **1416.3 mm** (2D) / **2160.1 mm** (3D centroid) ≤ 2500 mm.
- **Code Clearances**: Min overhead bottom = `2630.85 mm` (≥ 2600 mm); min ceiling sprinkler clearance = `547.60 mm` (≥ 460 mm & outside 450 mm NFPA 13 zone); min tray–busway separation = `2945.0 mm` (≥ 300 mm); zero CHW in any PDU 1800 mm dedicated space (min horizontal clearance `1115.9 mm`).