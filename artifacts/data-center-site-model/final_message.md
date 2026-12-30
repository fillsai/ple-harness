Delivered the complete IFC4 3D BIM site layout model at `submission/model.ifc` (175 lines, 11,172 bytes, valid ISO-10303-21 STEP / IFC4 with SI `METRE` units, 1 `IfcProject`, 1 `IfcSite`, 7 extruded-solid `IfcBuilding` entities with `IfcBuildingStorey` aggregations and `DCD_Layout` property sets, and the `DCD_Networks` JSON payload on the `IfcSite`).

### Building Massing & Program Compliance (`submission/model.ifc`)

| ID | Type | Phase | Footprint `[x0,x1] × [y0,y1]` (m) | Area (m²) | Aspect | Height / Z-range (m) | Storeys (m) | GFA (m²) | Min Setback (m) |
|---|---|---:|---|---:|---:|---|---|---:|---:|
| `DH_P1` | `data_hall` | 1 | `[104, 176] × [197, 260]` | 4,536 | 1.14 | 9.6 (`[0, 9.6]`) | `0.0, 4.8` (ftf 4.8) | 9,072 | 20.0 |
| `DH_P2` | `data_hall` | 2 | `[24, 96] × [197, 260]` | 4,536 | 1.14 | 9.6 (`[0, 9.6]`) | `0.0, 4.8` (ftf 4.8) | 9,072 | 20.0 |
| `SUB` | `substation` | 1 | `[236, 286] × [169, 190]` | 1,050 | 2.38 | 5.4 (`[0, 5.4]`) | `0.0` | 1,050 | 34.0 |
| `CTP` | `cooling_plant` | 1 | `[206, 242] × [232, 256]` | 864 | 1.50 | 3.4 (`[0, 3.4]`) | `0.0` | 864 | 24.0 |
| `GEN` | `generator_yard` | 1 | `[274, 300] × [238, 258]` | 520 | 1.30 | 3.4 (`[0, 3.4]`) | `0.0` | 520 | 20.0 |
| `BRM` | `berm` | 1 | `[198, 236] × [204, 220]` | 608 | 2.38 | 5.4 (`[0, 5.4]`) | `0.0` | 608 | 60.0 |
| `RET` | `stormwater_retention` | 1 | `[22, 86] × [22, 66]` | 2,816 | 1.45 | 0.0 (`[-0.3, 0.0]`) | `0.0` | 2,816 | 22.0 |

### Networks & Connectivity (`DCD_Networks` on `IfcSite`)
- **Road network (`width_m = 6.0`)**: Single south frontage entrance at `(184.0, 0.0)` (Clause 3.3, 8.4). `ROAD_P1_ENTRY` (`190.00 m`, Phase 1), `ROAD_P1_NORTH` (`125.43 m`, Phase 1), and `ROAD_P2` (`84.00 m`, Phase 2) meet at exact shared vertex `(184.0, 190.0)`, passing through the central upland corridor between `WET1` and `WET2`.
- **MV power network (`width_m = 0.0`)**: `MV_P1_UTIL` (`85.07 m`, Phase 1), `MV_P1_DH1` (`68.54 m`, Phase 1), and `MV_P2_DH2` (`144.50 m`, Phase 2) connect utility entry `(320.0, 195.0)` through common junction `(235.0, 191.5)` (`1.80 m` outside `SUB`) to `DH_P1` and `DH_P2`, with typed `utility_feed`, `power_feed`, and `vehicle_access` graph edges.

### Verification Summary (Extracted Round-Trip from `submission/model.ifc`)
- **IFC4 / Extraction / Semantic gates**: Validated via independent STEP parser (`166` entities, IFC4 schema, unique 22-char GUIDs, zero dangling refs, SI `METRE`, `Body`/`SweptSolid` `IfcExtrudedAreaSolid` footprints, storeys inside solid z-ranges with `0.0` ground storey, exact `HeightM` and `GrossFloorAreaM2` pset agreement, valid `DCD_Networks` JSON).
- **Setbacks & Coverage (2.3, 2.5)**: Min setback `20.00 m` (≥ 18 m); non-exempt coverage `11,506 m²` = `12.84%` (≤ 15.1% / `13,529.6 m²`).
- **Fire Access & Hazard Separation (3.1, 3.2, 3.3, Sched. B/C)**: Max apparatus access distance `14.00 m` (≤ 18 m); road edges ≥ `4.00 m` clear of all buildings; min `GEN` separation to occupied structures `32.00 m` (≥ 28 m).
- **Wetlands & Stormwater (4.1, 4.2, 4.4)**: Building clearances `17.00 m` (`WET1`) and `11.65 m` (`WET2`) (≥ 8 m); road-edge clearances `12.51 m` (`WET1`) and `13.00 m` (`WET2`) (≥ 8 m); MV lines also avoid both wetlands (`≥ 16.79 m`). `RET` area `2,816 m²` exceeds required `1,641 m²` (standard) and `1,712 m²` (conservative including `BRM`).
- **3D Noise & Visual Screening (5.1, 5.2, A.2, A.6)**:
  - Phase 1 cumulative noise: `R1 = 36.53 dB(A)`, `R2 = 36.68 dB(A)` (≤ `42.35 dB(A)`).
  - Full build-out cumulative noise: `R1 = 37.18 dB(A)`, `R2 = 36.89 dB(A)` (≤ `42.35 dB(A)`).
  - Phase 1 3D visual screening of `GEN` (tested across dense 11×11 grid at `z ∈ [0, 3.4]` from `1.7 m` eye height): blocked by `DH_P1`+`BRM` from `R1` (`≥ +6.76 m` vertical margin) and `SUB` from `R2` (`≥ +2.30 m` vertical margin); `CTP` likewise screened (`≥ +2.08 m`).
- **Phasing, Cross-Phase Clearance & Utility Caps (6.2–6.5, 7.1, 7.3–7.5)**:
  - Phase 1 standalone passes all requirements; Phase 1 weighted utility cost = `153.61 + 0.3 × 315.43` = **`248.24`** (≤ `314`, margin `65.76`).
  - Full build-out weighted utility cost = `298.11 + 0.3 × 399.43` = **`417.94`** (≤ `473`, margin `55.06`; below `454.7` reference cost).
  - Zero cross-phase or same-phase utility intersections with any building footprint (min clearance `1.00 m`).
- **3D Massing (A.1, A.3, A.4, A.5)**: `DH_P1` and `DH_P2` each provide `9,072 m²` GFA (≥ `7,200 m²`), max height `9.6 m` (≤ `13.8 m`), floor-to-floor `4.8 m` (`∈ [3.2, 5.5] m`).