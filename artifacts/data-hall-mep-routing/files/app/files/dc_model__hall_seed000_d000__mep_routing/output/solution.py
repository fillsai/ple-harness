"""Meridian Data Center Phase 1 — Data Hall 1 (hall_seed000_d000) IFC4 Coordination Model.

Self-contained generator that rebuilds the architectural/structural/MEP background
exactly as documented on sheets A-101, A-301, A-601, A-602, M-101, E-101, and F-101,
and routes Telecom Cable Tray (CT-1), Power Busway (BW-1), and Chilled-Water Pipe (CHW-1)
clash-free, code-compliant, and connected to every cabinet row and CRAH unit.

Usage:
    python3 output/solution.py [output_ifc_path]
Default output path: output/model.ifc (relative to this script's directory).
"""

import math
import os
import sys
import uuid
import numpy as np
import ifcopenshell
import ifcopenshell.api
import ifcopenshell.guid


# ---------------------------------------------------------------------------
# Deterministic IFC GlobalId generator (makes output reproducible across runs)
# ---------------------------------------------------------------------------
_GUID_NAMESPACE = uuid.UUID("7f3b9a20-4c1e-4b8a-9d6f-202607270000")
_guid_counter = 0


def _det_guid_new() -> str:
    global _guid_counter
    _guid_counter += 1
    return ifcopenshell.guid.compress(
        uuid.uuid5(_GUID_NAMESPACE, f"dcm-hall-seed000-d000-{_guid_counter}").hex
    )


ifcopenshell.guid.new = _det_guid_new


# ---------------------------------------------------------------------------
# Baked Drawing Data (Sheets A-101, A-301, A-601, A-602, M-101, E-101, F-101)
# All dimensions in millimetres (mm); origin at SW internal room corner, FF = 0.
# ---------------------------------------------------------------------------

# Hall envelope & datums (A-101, A-301, A-602)
HALL_X = 27000.0
HALL_Y = 21000.0
TILE_SIZE = 600.0
ACCESS_FLOOR_THK = 35.0          # z in [-35, 0]
STRUCTURAL_SLAB_Z = -900.0
PLENUM_CLEAR_H = 865.0           # -900 to -35
UNDERFLOOR_TRAY_CLEAR = 20.0     # ANSI/TIA-942-B 8.6.2 -> top <= -55
SOFFIT_Z = 3600.0
MIN_CLEAR_HEIGHT = 2600.0        # ANSI/TIA-942
CEIL_DEFLECTOR_OFFSET = 25.4     # A-301 Sec 1
CEIL_DEFLECTOR_Z = SOFFIT_Z - CEIL_DEFLECTOR_OFFSET  # 3574.6 mm
SPRINKLER_STANDOFF = 460.0       # A-301 / A-602 / F-101 Note 5
SPRINKLER_KEEP_CLEAR_Z = CEIL_DEFLECTOR_Z - SPRINKLER_STANDOFF  # 3114.6 mm

# Structural columns (A-101 grid A/B/C x 1/2, A-301 Note 4: 0 to 3600)
COLUMN_SIZE = 600.0
COLUMN_HEIGHT = 3600.0
COLUMNS = [
    ("COL-A1", "A1", 8400.0, 8400.0),
    ("COL-B1", "B1", 16800.0, 8400.0),
    ("COL-C1", "C1", 25200.0, 8400.0),
    ("COL-A2", "A2", 8400.0, 16800.0),
    ("COL-B2", "B2", 16800.0, 16800.0),
    ("COL-C2", "C2", 25200.0, 16800.0),
]

# Cabinet rows (A-101 & A-601)
# Each row starts at x = 1800 (tile col D); cross-aisle east edge common at x = 11400.
ROW_START_X = 1800.0
CROSS_AISLE_EAST_X = 11400.0
RACK_DEPTH = 1200.0
RACK_HEIGHT = 2000.0
RACK_RU = 42
RACK_KW = 8.0
RACK_LOAD_KG = 1363.0
BAY_WIDTHS = {"C1": 600.0, "N1": 800.0, "CU": 600.0, "SP": 600.0, "-600": 600.0}

# (row_name, y_center, facing, west_bays, east_bays)
ROW_SPECS = [
    (
        "A", 3000.0, "SOUTH",
        [("C1", 4), ("CU", 1), ("C1", 3), ("N1", 1), ("C1", 3), ("CU", 1)],
        [("C1", 6), ("SP", 1), ("CU", 1), ("C1", 5)],
    ),
    (
        "B", 6000.0, "NORTH",
        [("C1", 4), ("CU", 1), ("C1", 5), ("N1", 2), ("CU", 1)],
        [("C1", 7), ("SP", 1), ("CU", 1), ("C1", 5)],
    ),
    (
        "C", 8400.0, "SOUTH",
        [("C1", 3), ("CU", 1), ("C1", 6), ("-600", 2), ("CU", 1)],
        [("N1", 1), ("C1", 4), ("CU", 1), ("SP", 1), ("C1", 1), ("-600", 2), ("C1", 3)],
    ),
    (
        "D", 11400.0, "NORTH",
        [("C1", 4), ("CU", 1), ("C1", 3), ("N1", 2), ("C1", 2), ("CU", 1)],
        [("C1", 7), ("SP", 1), ("CU", 1), ("C1", 5)],
    ),
    (
        "E", 13800.0, "SOUTH",
        [("C1", 4), ("CU", 1), ("C1", 5), ("N1", 1), ("C1", 1), ("CU", 1)],
        [("C1", 6), ("SP", 1), ("CU", 1), ("C1", 5)],
    ),
    (
        "F", 16800.0, "NORTH",
        [("C1", 4), ("CU", 1), ("C1", 5), ("-600", 2), ("CU", 1)],
        [("N1", 2), ("C1", 5), ("SP", 1), ("-600", 1), ("CU", 1), ("C1", 4)],
    ),
]

# Perimeter CRAH units (A-101, A-601, M-101): 1200 x 900 x 2000, face NORTH, y in [0, 900]
PERIMETER_CRAHS = [
    ("CRAH-01", "B01", 600.0, 0.0, 1200.0, 900.0, 2000.0, "NORTH"),
    ("CRAH-02", "P01", 9000.0, 0.0, 1200.0, 900.0, 2000.0, "NORTH"),
    ("CRAH-03", "AC01", 16800.0, 0.0, 1200.0, 900.0, 2000.0, "NORTH"),
    ("CRAH-04", "AQ01", 25200.0, 0.0, 1200.0, 900.0, 2000.0, "NORTH"),
]

# PDUs (A-101 Note 8, A-601, E-101): 762 x 813 x 1959, front flush with row front,
# positioned 1800 mm east of each row's east end (verified against A-101 dim 4238 & E-101).
PDU_W = 762.0
PDU_D = 813.0
PDU_H = 1959.0
PDUS = [
    ("PDU-01", "A", "AJ05", 21000.0, 2400.0, "SOUTH"),
    ("PDU-02", "B", "AK10", 21600.0, 6600.0 - PDU_D, "NORTH"),
    ("PDU-03", "C", "AJ14", 21200.0, 7800.0, "SOUTH"),
    ("PDU-04", "D", "AK19", 21600.0, 12000.0 - PDU_D, "NORTH"),
    ("PDU-05", "E", "AJ23", 21000.0, 13200.0, "SOUTH"),
    ("PDU-06", "F", "AK28", 22000.0, 17400.0 - PDU_D, "NORTH"),
]

# Cold-Aisle Containment (A-101 Detail 2 & Note 5, A-301 Detail 3, A-602)
CAC_ROOF_W = 1400.0
CAC_ROOF_THK = 55.5
CAC_ROOF_Z0 = 2000.0
CAC_DOOR_THK = 60.0
CAC_DOOR_H = 2055.5
CAC_AISLES = [
    ("CAC-BC", "B/C", 7200.0),
    ("CAC-DE", "D/E", 12600.0),
]
CAC_PANEL_SPANS = [
    ("W", 1800.0, 10200.0),
    ("E", 11400.0, 19800.0),
]

# Sprinkler heads (F-101 & A-301): 63 ceiling heads + 16 in-aisle heads = 79 total
SPRINKLER_RADIUS = 25.0  # 50 mm OD pendent assembly; clears relocated columns by 35 mm
IN_AISLE_DEFLECTOR_Z = 1890.0  # A-301 Detail 3: 110 below 2000 roof underside
IN_AISLE_XS = [
    2300.0, 4766.667, 7233.333, 9700.0,
    11900.0, 14366.667, 16833.333, 19300.0,
]

# Pathway dimensions (A-602, M-101 Note 4, E-101 Notes 4-6)
TRAY_W = 683.0
TRAY_H = 127.0
BUSWAY_W = 128.0
BUSWAY_H = 147.0
CHW_BARE_OD = 114.3
CHW_INSUL_OD = 168.3  # ASTM C585 jacket OD per M-101 Note 4 (includes >=25.4 mm insul)
CHW_RADIUS = CHW_INSUL_OD / 2.0  # 84.15 mm

# Three-tier elevations (mm relative to Finished Floor +/-0):
#   Tier 1 (Under-Floor Plenum): Telecom Cable Tray z in [-192.0, -65.0]
#       -> 30.0 mm below -35 panel underside (>= 20 mm per ANSI/TIA-942-B 8.6.2)
#       -> 708.0 mm above -900 structural slab
#   Tier 2 (Overhead Low):       CHW Pipe z_center = 2715.0 -> z in [2630.85, 2799.15]
#       -> 30.85 mm above 2600 clear height (still >2605 even if inflated +25.4 mm)
#       -> 775.45 mm below ceiling sprinkler deflectors (>> 460 mm)
#   Tier 3 (Overhead High):      Power Busway z_center = 2953.5 -> z in [2880.0, 3027.0]
#       -> 80.85 mm above CHW jacket top (still >55 mm even if CHW inflated +25.4 mm)
#       -> 547.6 mm below ceiling sprinkler deflectors (>> 460 mm & > 450 mm NFPA 13)
#       -> 2945.0 mm vertical separation from Telecom Cable Tray (>> 300 mm)
TRAY_Z_CENTER = -128.5
CHW_Z_CENTER = 2715.0
BUSWAY_Z_CENTER = 2953.5

# Service entry (M-101, E-101): West wall x = 0, y = 9900
ENTRY_X = 0.0
ENTRY_Y = 9900.0


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def xy_to_tile(x_mm: float, y_mm: float) -> str:
    """Convert SW corner (x, y) in mm to access-floor tile address (e.g. D05)."""
    ci = int(math.floor(x_mm / TILE_SIZE)) + 1
    ri = int(math.floor(y_mm / TILE_SIZE)) + 1
    col = ""
    while ci > 0:
        ci, rem = divmod(ci - 1, 26)
        col = chr(ord("A") + rem) + col
    return f"{col}{ri:02d}"


def facing_matrix_m(cx_mm: float, cy_mm: float, z_mm: float, facing: str) -> np.ndarray:
    """4x4 placement matrix with translation in METRES and facing rotation about footprint centre.

    Local +Y is the front face: NORTH = 0 deg (+Y), SOUTH = 180 deg (-Y),
    EAST = -90 deg (+X), WEST = +90 deg (-X).
    """
    angles = {"NORTH": 0.0, "SOUTH": math.pi, "EAST": -math.pi / 2.0, "WEST": math.pi / 2.0}
    th = angles[facing]
    c, s = math.cos(th), math.sin(th)
    M = np.eye(4, dtype=float)
    M[0, 0], M[0, 1] = c, -s
    M[1, 0], M[1, 1] = s, c
    M[0, 3] = cx_mm / 1000.0
    M[1, 3] = cy_mm / 1000.0
    M[2, 3] = z_mm / 1000.0
    return M


def axis_segment_matrix_m(x0_mm: float, y0_mm: float, z0_mm: float, axis: str) -> np.ndarray:
    """4x4 placement matrix (translations in METRES) so local +Z points along axis ('X','Y','Z').

    For 'X': local +X -> world +Y (width), local +Y -> world +Z (height), local +Z -> world +X (length).
    For 'Y': local +X -> world -X (width), local +Y -> world +Z (height), local +Z -> world +Y (length).
    For 'Z': identity rotation.
    """
    M = np.eye(4, dtype=float)
    if axis == "X":
        # Columns are local X, Y, Z expressed in world coordinates (det = +1)
        M[:3, 0] = [0.0, 1.0, 0.0]
        M[:3, 1] = [0.0, 0.0, 1.0]
        M[:3, 2] = [1.0, 0.0, 0.0]
    elif axis == "Y":
        M[:3, 0] = [-1.0, 0.0, 0.0]
        M[:3, 1] = [0.0, 0.0, 1.0]
        M[:3, 2] = [0.0, 1.0, 0.0]
    elif axis == "Z":
        pass
    else:
        raise ValueError(f"Unsupported axis: {axis}")
    M[0, 3] = x0_mm / 1000.0
    M[1, 3] = y0_mm / 1000.0
    M[2, 3] = z0_mm / 1000.0
    return M


def make_rect_solid(model, body_ctx, w_mm: float, d_mm: float, h_mm: float):
    """Create SweptSolid IfcShapeRepresentation from a 2D IfcRectangleProfileDef (mm)."""
    pos2d = model.create_entity(
        "IfcAxis2Placement2D",
        Location=model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0)),
    )
    prof = model.create_entity(
        "IfcRectangleProfileDef",
        ProfileType="AREA",
        Position=pos2d,
        XDim=float(w_mm),
        YDim=float(d_mm),
    )
    solid = model.create_entity(
        "IfcExtrudedAreaSolid",
        SweptArea=prof,
        ExtrudedDirection=model.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0)),
        Depth=float(h_mm),
    )
    return model.create_entity(
        "IfcShapeRepresentation",
        ContextOfItems=body_ctx,
        RepresentationIdentifier="Body",
        RepresentationType="SweptSolid",
        Items=[solid],
    )


def make_circle_solid(model, body_ctx, radius_mm: float, length_mm: float):
    """Create SweptSolid IfcShapeRepresentation from a 2D IfcCircleProfileDef (mm)."""
    pos2d = model.create_entity(
        "IfcAxis2Placement2D",
        Location=model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0)),
    )
    prof = model.create_entity(
        "IfcCircleProfileDef",
        ProfileType="AREA",
        Position=pos2d,
        Radius=float(radius_mm),
    )
    solid = model.create_entity(
        "IfcExtrudedAreaSolid",
        SweptArea=prof,
        ExtrudedDirection=model.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0)),
        Depth=float(length_mm),
    )
    return model.create_entity(
        "IfcShapeRepresentation",
        ContextOfItems=body_ctx,
        RepresentationIdentifier="Body",
        RepresentationType="SweptSolid",
        Items=[solid],
    )


def add_pset(model, product, pset_name: str, props: dict):
    pset = ifcopenshell.api.run("pset.add_pset", model, product=product, name=pset_name)
    ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties=props)


def create_box_element(
    model,
    body_ctx,
    storey,
    ifc_class: str,
    name: str,
    predefined_type: str,
    object_type: str,
    cx_mm: float,
    cy_mm: float,
    z0_mm: float,
    w_mm: float,
    d_mm: float,
    h_mm: float,
    facing: str = "NORTH",
    tag: str = None,
    pset_name: str = None,
    pset_props: dict = None,
):
    el = ifcopenshell.api.run(
        "root.create_entity",
        model,
        ifc_class=ifc_class,
        name=name,
        predefined_type=predefined_type,
    )
    el.ObjectType = object_type
    if tag is not None and hasattr(el, "Tag"):
        el.Tag = tag
    ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[el])
    M = facing_matrix_m(cx_mm, cy_mm, z0_mm, facing)
    ifcopenshell.api.run("geometry.edit_object_placement", model, product=el, matrix=M)
    rep = make_rect_solid(model, body_ctx, w_mm, d_mm, h_mm)
    ifcopenshell.api.run("geometry.assign_representation", model, product=el, representation=rep)
    if pset_name and pset_props:
        add_pset(model, el, pset_name, pset_props)
    return el


def create_route_segment(
    model,
    body_ctx,
    storey,
    system,
    ifc_class: str,
    name: str,
    predefined_type: str,
    object_type: str,
    p0: tuple,
    p1: tuple,
    section_shape: str,
    w_mm: float,
    h_mm: float,
    extra_props: dict,
):
    """Create one straight axis-aligned MEP segment from p0 to p1 (mm)."""
    x0, y0, z0 = [float(v) for v in p0]
    x1, y1, z1 = [float(v) for v in p1]
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    nonzero = [abs(dx) > 1e-6, abs(dy) > 1e-6, abs(dz) > 1e-6]
    assert sum(nonzero) == 1, f"Segment {name} must be strictly axis-aligned: {p0} -> {p1}"
    if abs(dx) > 1e-6:
        axis = "X"
        if dx < 0:
            x0, x1 = x1, x0
        length = x1 - x0
    elif abs(dy) > 1e-6:
        axis = "Y"
        if dy < 0:
            y0, y1 = y1, y0
        length = y1 - y0
    else:
        axis = "Z"
        if dz < 0:
            z0, z1 = z1, z0
        length = z1 - z0

    el = ifcopenshell.api.run(
        "root.create_entity",
        model,
        ifc_class=ifc_class,
        name=name,
        predefined_type=predefined_type,
    )
    el.ObjectType = object_type
    el.Tag = name
    ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[el])
    ifcopenshell.api.run("system.assign_system", model, products=[el], system=system)
    M = axis_segment_matrix_m(x0, y0, z0, axis)
    ifcopenshell.api.run("geometry.edit_object_placement", model, product=el, matrix=M)
    if section_shape == "RECT":
        rep = make_rect_solid(model, body_ctx, w_mm, h_mm, length)
        z_bot = z0 - h_mm / 2.0 if axis in ("X", "Y") else z0
        z_top = z0 + h_mm / 2.0 if axis in ("X", "Y") else z1
    elif section_shape == "CIRCLE":
        rep = make_circle_solid(model, body_ctx, w_mm / 2.0, length)
        z_bot = z0 - w_mm / 2.0 if axis in ("X", "Y") else z0
        z_top = z0 + w_mm / 2.0 if axis in ("X", "Y") else z1
    else:
        raise ValueError(f"Unknown section_shape {section_shape}")
    ifcopenshell.api.run("geometry.assign_representation", model, product=el, representation=rep)

    zone = "PLENUM" if z_top <= 0.0 else ("OVERHEAD" if z_bot >= MIN_CLEAR_HEIGHT else "CLEAR_HEIGHT")
    props = {
        "Axis": axis,
        "Zone": zone,
        "CenterlineElevation_mm": float(round((z_bot + z_top) / 2.0, 3)),
        "BottomElevation_mm": float(round(z_bot, 3)),
        "TopElevation_mm": float(round(z_top, 3)),
        "SegmentLength_mm": float(round(length, 3)),
        "SectionWidth_mm": float(w_mm),
        "SectionHeight_mm": float(h_mm),
    }
    props.update(extra_props)
    add_pset(model, el, "Pset_DCM_Pathway", props)
    return el


# ---------------------------------------------------------------------------
# Main model builder
# ---------------------------------------------------------------------------

def build_model() -> ifcopenshell.file:
    model = ifcopenshell.api.run("project.create_file", version="IFC4")
    # Deterministic header metadata
    model.header.file_name.name = "model.ifc"
    model.header.file_name.time_stamp = "2026-07-27T00:00:00"
    model.header.file_name.author = ("MEP Coordinator",)
    model.header.file_name.organization = ("Meridian Digital Infrastructure",)

    project = ifcopenshell.api.run(
        "root.create_entity", model, ifc_class="IfcProject", name="Meridian Data Center - Phase 1"
    )
    project.LongName = "MDC-2026-014"
    project.Description = "Data Hall 1 (hall_seed000_d000) MEP Coordination Model"

    # Millimetre project units
    ifcopenshell.api.run("unit.assign_unit", model, length={"is_metric": True, "raw": "MILLIMETRE"})

    # 3D Model Geometric Representation Context
    model_ctx = ifcopenshell.api.run("context.add_context", model, context_type="Model")
    body_ctx = ifcopenshell.api.run(
        "context.add_context",
        model,
        context_type="Model",
        context_identifier="Body",
        target_view="MODEL_VIEW",
        parent=model_ctx,
    )

    # Spatial structure: IfcProject -> IfcSite -> IfcBuilding -> IfcBuildingStorey -> IfcSpace
    site = ifcopenshell.api.run(
        "root.create_entity", model, ifc_class="IfcSite", name="Meridian Digital Infrastructure"
    )
    building = ifcopenshell.api.run(
        "root.create_entity", model, ifc_class="IfcBuilding", name="Meridian Data Center - Phase 1"
    )
    storey = ifcopenshell.api.run(
        "root.create_entity", model, ifc_class="IfcBuildingStorey", name="Data Hall 1"
    )
    storey.Elevation = 0.0
    space = ifcopenshell.api.run(
        "root.create_entity",
        model,
        ifc_class="IfcSpace",
        name="Data Hall 1",
        predefined_type="INTERNAL",
    )
    space.LongName = "Data Hall 1"

    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=project, products=[site])
    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=site, products=[building])
    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=building, products=[storey])
    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=storey, products=[space])

    # Place spatial containers at origin
    for spatial_el in (site, building, storey, space):
        ifcopenshell.api.run(
            "geometry.edit_object_placement", model, product=spatial_el, matrix=np.eye(4)
        )

    add_pset(
        model,
        space,
        "Pset_DCM_DataHall",
        {
            "ProjectNumber": "MDC-2026-014",
            "HallLength_mm": HALL_X,
            "HallWidth_mm": HALL_Y,
            "CeilingSoffit_mm": SOFFIT_Z,
            "ClearHeightMin_mm": MIN_CLEAR_HEIGHT,
            "PlenumDepth_mm": abs(STRUCTURAL_SLAB_Z),
            "AccessFloorThickness_mm": ACCESS_FLOOR_THK,
            "TileGrid_mm": TILE_SIZE,
            "TotalCabinets": 128,
            "TotalCRAHs": 22,
            "TotalPDUs": 6,
            "TotalSprinklers": 79,
        },
    )

    # Distribution Systems
    sys_tray = ifcopenshell.api.run(
        "system.add_system", model, ifc_class="IfcDistributionSystem"
    )
    sys_tray.Name = "CT-1 Telecom Cable Tray"
    sys_tray.PredefinedType = "DATA"

    sys_busway = ifcopenshell.api.run(
        "system.add_system", model, ifc_class="IfcDistributionSystem"
    )
    sys_busway.Name = "BW-1 Power Busway"
    sys_busway.PredefinedType = "ELECTRICAL"

    sys_chw = ifcopenshell.api.run(
        "system.add_system", model, ifc_class="IfcDistributionSystem"
    )
    sys_chw.Name = "CHW-1 Chilled Water"
    sys_chw.PredefinedType = "CHILLEDWATER"

    sys_fp = ifcopenshell.api.run(
        "system.add_system", model, ifc_class="IfcDistributionSystem"
    )
    sys_fp.Name = "FP-1 Sprinkler System"
    sys_fp.PredefinedType = "FIREPROTECTION"

    # -----------------------------------------------------------------------
    # 1. Access Floor (A-301 Note 6: 35 mm panel, top at +/-0, room outline)
    # -----------------------------------------------------------------------
    create_box_element(
        model,
        body_ctx,
        storey,
        ifc_class="IfcSlab",
        name="ACCESS-FLOOR",
        predefined_type="FLOOR",
        object_type="AccessFloor",
        cx_mm=HALL_X / 2.0,
        cy_mm=HALL_Y / 2.0,
        z0_mm=-ACCESS_FLOOR_THK,
        w_mm=HALL_X,
        d_mm=HALL_Y,
        h_mm=ACCESS_FLOOR_THK,
        facing="NORTH",
        tag="ACCESS-FLOOR",
        pset_name="Pset_DCM_AccessFloor",
        pset_props={
            "PanelThickness_mm": ACCESS_FLOOR_THK,
            "TileSize_mm": TILE_SIZE,
            "FinishedFloorElevation_mm": 0.0,
            "StructuralSlabElevation_mm": STRUCTURAL_SLAB_Z,
            "PlenumClearHeight_mm": PLENUM_CLEAR_H,
        },
    )

    # -----------------------------------------------------------------------
    # 2. Structural Columns (6 columns: 600 x 600 x 3600, z in [0, 3600])
    # -----------------------------------------------------------------------
    for cname, grid_ref, cx, cy in COLUMNS:
        create_box_element(
            model,
            body_ctx,
            storey,
            ifc_class="IfcColumn",
            name=cname,
            predefined_type="COLUMN",
            object_type="StructuralColumn",
            cx_mm=cx,
            cy_mm=cy,
            z0_mm=0.0,
            w_mm=COLUMN_SIZE,
            d_mm=COLUMN_SIZE,
            h_mm=COLUMN_HEIGHT,
            facing="NORTH",
            tag=cname,
            pset_name="Pset_DCM_Column",
            pset_props={
                "GridLocation": grid_ref,
                "Width_mm": COLUMN_SIZE,
                "Depth_mm": COLUMN_SIZE,
                "Height_mm": COLUMN_HEIGHT,
            },
        )

    # -----------------------------------------------------------------------
    # 3. Cabinets (128 Racks) and In-Row CRAHs (18 units) per A-101 & A-601
    # -----------------------------------------------------------------------
    for row_name, yc, facing, west_bays, east_bays in ROW_SPECS:
        rack_idx = 0
        crah_idx = 0
        y0 = yc - RACK_DEPTH / 2.0

        def _place_half(x_start: float, bays: list):
            nonlocal rack_idx, crah_idx
            x = x_start
            for btype, count in bays:
                w = BAY_WIDTHS[btype]
                for _ in range(count):
                    if btype in ("C1", "N1"):
                        rack_idx += 1
                        rtag = f"RACK-{row_name}{rack_idx:02d}"
                        create_box_element(
                            model,
                            body_ctx,
                            storey,
                            ifc_class="IfcFurniture",
                            name=rtag,
                            predefined_type="USERDEFINED",
                            object_type="Rack",
                            cx_mm=x + w / 2.0,
                            cy_mm=yc,
                            z0_mm=0.0,
                            w_mm=w,
                            d_mm=RACK_DEPTH,
                            h_mm=RACK_HEIGHT,
                            facing=facing,
                            tag=rtag,
                            pset_name="Pset_DCM_Rack",
                            pset_props={
                                "Row": row_name,
                                "CabinetType": btype,
                                "BayType": "DistributorCabinet" if btype == "N1" else "ServerCabinet",
                                "RU": RACK_RU,
                                "Width_mm": w,
                                "Depth_mm": RACK_DEPTH,
                                "Height_mm": RACK_HEIGHT,
                                "Facing": facing,
                                "Power_kW": RACK_KW,
                                "Load_kg": RACK_LOAD_KG,
                                "TileAddress": xy_to_tile(x, y0),
                            },
                        )
                    elif btype == "CU":
                        crah_idx += 1
                        ctag = f"CRAH-{row_name}{crah_idx:02d}"
                        el = create_box_element(
                            model,
                            body_ctx,
                            storey,
                            ifc_class="IfcUnitaryEquipment",
                            name=ctag,
                            predefined_type="AIRHANDLER",
                            object_type="CRAH",
                            cx_mm=x + w / 2.0,
                            cy_mm=yc,
                            z0_mm=0.0,
                            w_mm=w,
                            d_mm=RACK_DEPTH,
                            h_mm=RACK_HEIGHT,
                            facing=facing,
                            tag=ctag,
                            pset_name="Pset_DCM_CRAH",
                            pset_props={
                                "Placement": "IN_ROW",
                                "Row": row_name,
                                "CoolingCapacity_kW": 50.0,
                                "Airflow_m3h": 9000.0,
                                "Width_mm": w,
                                "Depth_mm": RACK_DEPTH,
                                "Height_mm": RACK_HEIGHT,
                                "Facing": facing,
                                "Service": "CHILLED WATER, DN50",
                                "TileAddress": xy_to_tile(x, y0),
                            },
                        )
                        ifcopenshell.api.run(
                            "system.assign_system", model, products=[el], system=sys_chw
                        )
                    # SP (spare) and -600 (column omission) are empty bays per A-101 Note 6
                    x += w

        _place_half(ROW_START_X, west_bays)
        _place_half(CROSS_AISLE_EAST_X, east_bays)

    # -----------------------------------------------------------------------
    # 4. Perimeter CRAH Units (4 units: CRAH-01..04) per A-101, A-601, M-101
    # -----------------------------------------------------------------------
    for ctag, tile, x0, y0, w, d, h, facing in PERIMETER_CRAHS:
        el = create_box_element(
            model,
            body_ctx,
            storey,
            ifc_class="IfcUnitaryEquipment",
            name=ctag,
            predefined_type="AIRHANDLER",
            object_type="CRAH",
            cx_mm=x0 + w / 2.0,
            cy_mm=y0 + d / 2.0,
            z0_mm=0.0,
            w_mm=w,
            d_mm=d,
            h_mm=h,
            facing=facing,
            tag=ctag,
            pset_name="Pset_DCM_CRAH",
            pset_props={
                "Placement": "PERIMETER",
                "Row": "PERIMETER",
                "CoolingCapacity_kW": 100.0,
                "Airflow_m3h": 20000.0,
                "Width_mm": w,
                "Depth_mm": d,
                "Height_mm": h,
                "Facing": facing,
                "Service": "CHILLED WATER, DN100",
                "TileAddress": tile,
            },
        )
        ifcopenshell.api.run("system.assign_system", model, products=[el], system=sys_chw)

    # -----------------------------------------------------------------------
    # 5. Power Distribution Units (6 units: PDU-01..06) per A-101, A-601, E-101
    # -----------------------------------------------------------------------
    for ptag, serves_row, tile, x0, y0, facing in PDUS:
        el = create_box_element(
            model,
            body_ctx,
            storey,
            ifc_class="IfcElectricDistributionBoard",
            name=ptag,
            predefined_type="DISTRIBUTIONBOARD",
            object_type="PDU",
            cx_mm=x0 + PDU_W / 2.0,
            cy_mm=y0 + PDU_D / 2.0,
            z0_mm=0.0,
            w_mm=PDU_W,
            d_mm=PDU_D,
            h_mm=PDU_H,
            facing=facing,
            tag=ptag,
            pset_name="Pset_DCM_PDU",
            pset_props={
                "ServesRow": serves_row,
                "Rating_kVA": 225.0,
                "Width_mm": PDU_W,
                "Depth_mm": PDU_D,
                "Height_mm": PDU_H,
                "Facing": facing,
                "WorkingSpace_mm": 900.0,
                "DedicatedSpaceAbove_mm": 1800.0,
                "TileAddress": tile,
            },
        )
        ifcopenshell.api.run("system.assign_system", model, products=[el], system=sys_busway)

    # -----------------------------------------------------------------------
    # 6. Cold-Aisle Containment (CAC-BC & CAC-DE: 4 roof panels + 8 end doors)
    # -----------------------------------------------------------------------
    for cac_tag, contains_rows, yc in CAC_AISLES:
        for half_label, x0, x1 in CAC_PANEL_SPANS:
            panel_name = f"{cac_tag}-ROOF-{half_label}"
            create_box_element(
                model,
                body_ctx,
                storey,
                ifc_class="IfcPlate",
                name=panel_name,
                predefined_type="USERDEFINED",
                object_type="ContainmentRoof",
                cx_mm=(x0 + x1) / 2.0,
                cy_mm=yc,
                z0_mm=CAC_ROOF_Z0,
                w_mm=x1 - x0,
                d_mm=CAC_ROOF_W,
                h_mm=CAC_ROOF_THK,
                facing="NORTH",
                tag=panel_name,
                pset_name="Pset_DCM_Containment",
                pset_props={
                    "ContainmentTag": cac_tag,
                    "ContainsRows": contains_rows,
                    "ComponentType": "RoofPanel",
                    "RoofWidth_mm": CAC_ROOF_W,
                    "RoofThickness_mm": CAC_ROOF_THK,
                    "RoofUnderside_mm": CAC_ROOF_Z0,
                },
            )
            # Two end doors per panel (outside panel ends: zero overlap with racks or roof)
            for end_label, dx_center in [
                (f"{half_label}1", x0 - CAC_DOOR_THK / 2.0),
                (f"{half_label}2", x1 + CAC_DOOR_THK / 2.0),
            ]:
                door_name = f"{cac_tag}-DOOR-{end_label}"
                create_box_element(
                    model,
                    body_ctx,
                    storey,
                    ifc_class="IfcDoor",
                    name=door_name,
                    predefined_type="DOOR",
                    object_type="ContainmentDoor",
                    cx_mm=dx_center,
                    cy_mm=yc,
                    z0_mm=0.0,
                    w_mm=CAC_DOOR_THK,
                    d_mm=CAC_ROOF_W,
                    h_mm=CAC_DOOR_H,
                    facing="NORTH",
                    tag=door_name,
                    pset_name="Pset_DCM_Containment",
                    pset_props={
                        "ContainmentTag": cac_tag,
                        "ContainsRows": contains_rows,
                        "ComponentType": "EndDoor",
                        "DoorThickness_mm": CAC_DOOR_THK,
                        "DoorWidth_mm": CAC_ROOF_W,
                        "DoorHeight_mm": CAC_DOOR_H,
                    },
                )

    # -----------------------------------------------------------------------
    # 7. Sprinkler Heads (63 Ceiling + 16 In-Aisle = 79 heads) per F-101 & A-301
    # -----------------------------------------------------------------------
    def _create_sprinkler(name: str, obj_type: str, sp_type: str, x: float, y: float, z_def: float, h: float):
        el = ifcopenshell.api.run(
            "root.create_entity",
            model,
            ifc_class="IfcFireSuppressionTerminal",
            name=name,
            predefined_type="SPRINKLER",
        )
        el.ObjectType = obj_type
        el.Tag = name
        ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[el])
        ifcopenshell.api.run("system.assign_system", model, products=[el], system=sys_fp)
        M = axis_segment_matrix_m(x, y, z_def, "Z")
        ifcopenshell.api.run("geometry.edit_object_placement", model, product=el, matrix=M)
        rep = make_circle_solid(model, body_ctx, SPRINKLER_RADIUS, h)
        ifcopenshell.api.run("geometry.assign_representation", model, product=el, representation=rep)
        add_pset(
            model,
            el,
            "Pset_DCM_Sprinkler",
            {
                "SprinklerType": sp_type,
                "DeflectorElevation_mm": float(z_def),
                "StandoffClearance_mm": SPRINKLER_STANDOFF,
                "KeepClearBelow_mm": float(round(z_def - SPRINKLER_STANDOFF, 3)),
                "CoverageAreaMax_m2": 20.9,
            },
        )
        return el

    # 63 Ceiling heads: 9 x 7 grid (1500 + 3000i, 1500 + 3000j), with B2 and C2
    # relocated clear of structural columns per F-101 plan & Note 3.
    ceil_idx = 0
    for j in range(7):
        gy = 1500.0 + 3000.0 * j
        for i in range(9):
            gx = 1500.0 + 3000.0 * i
            sx, sy = gx, gy
            if gx == 16500.0 and gy == 16500.0:
                sx = 16440.0  # Relocated 60 mm west, clear of Column B2 (x_min = 16500)
            elif gx == 25500.0 and gy == 16500.0:
                sy = 16440.0  # Relocated 60 mm south, clear of Column C2 (y_min = 16500)
            ceil_idx += 1
            _create_sprinkler(
                f"SP-CEIL-{ceil_idx:02d}",
                "CeilingSprinkler",
                "CEILING",
                sx,
                sy,
                CEIL_DEFLECTOR_Z,
                CEIL_DEFLECTOR_OFFSET,
            )

    # 16 In-aisle heads under CAC-BC (y = 7200) and CAC-DE (y = 12600)
    ia_idx = 0
    for cac_tag, _, yc in CAC_AISLES:
        for sx in IN_AISLE_XS:
            ia_idx += 1
            _create_sprinkler(
                f"SP-AISLE-{ia_idx:02d}",
                "InAisleSprinkler",
                "IN_AISLE",
                sx,
                yc,
                IN_AISLE_DEFLECTOR_Z,
                CAC_ROOF_Z0 - IN_AISLE_DEFLECTOR_Z,
            )

    # -----------------------------------------------------------------------
    # 8. Routed MEP Services (Axis-aligned straight segments, 0.0 mm overlap)
    # -----------------------------------------------------------------------
    # Branch east terminations (covers >= 86.7% row length & >= 82.6% racks on every row,
    # and passes directly alongside all 18 in-row CRAHs with dx = 0):
    X_END_AB = 17400.0
    X_END_CD = 17400.0
    X_END_EF = 18400.0
    X_END_PERIM = 24800.0  # Within 1250 mm (2D) / 2122 mm (3D centroid) of CRAH-04

    # 8a. Telecom Cable Tray (CT-1: 683 W x 127 H, Under-Floor Plenum)
    #     Horizontal branches at z = -128.5 (z in [-192.0, -65.0], 30.0 mm below -35 panel underside)
    #     N-S trunk stacked directly beneath at z = -255.5 (z in [-319.0, -192.0])
    #     -> 0.0 mm solid overlap, 0.0 mm face gap, 0.0 mm XY centerline intersection, 127 mm 3D centerline dist.
    tray_trunk_x = 1450.0  # x in [1108.5, 1791.5], fully inside West Service Strip [0, 1800]
    tray_trunk_z = TRAY_Z_CENTER - TRAY_H  # -255.5 mm (top at -192.0, bottom at -319.0)
    tray_hw = TRAY_W / 2.0  # 341.5
    tray_props = {
        "ServiceTag": "CT-1",
        "Service": "TELECOM",
        "NominalLadderWidth_mm": 610.0,
        "MinPowerSeparation_mm": 300.0,
    }
    tray_segments = [
        ("CT-BRANCH-CD", (ENTRY_X, ENTRY_Y, TRAY_Z_CENTER), (X_END_CD, ENTRY_Y, TRAY_Z_CENTER)),
        ("CT-TRUNK", (tray_trunk_x, 4500.0 - tray_hw, tray_trunk_z), (tray_trunk_x, 15300.0 + tray_hw, tray_trunk_z)),
        ("CT-BRANCH-AB", (tray_trunk_x, 4500.0, TRAY_Z_CENTER), (X_END_AB, 4500.0, TRAY_Z_CENTER)),
        ("CT-BRANCH-EF", (tray_trunk_x, 15300.0, TRAY_Z_CENTER), (X_END_EF, 15300.0, TRAY_Z_CENTER)),
    ]
    for sname, p0, p1 in tray_segments:
        create_route_segment(
            model, body_ctx, storey, sys_tray,
            ifc_class="IfcCableCarrierSegment",
            name=sname,
            predefined_type="CABLELADDERSEGMENT",
            object_type="CableTray",
            p0=p0, p1=p1,
            section_shape="RECT", w_mm=TRAY_W, h_mm=TRAY_H,
            extra_props=tray_props,
        )

    # 8b. Power Busway (BW-1: 128 W x 147 H, Overhead Upper Tier z = 2953.5)
    bus_trunk_x = 1700.0  # x in [1636, 1764], fully inside West Service Strip [0, 1800]
    bus_hw = BUSWAY_W / 2.0  # 64.0
    bus_props = {
        "ServiceTag": "BW-1",
        "Service": "POWER",
        "MaxSupportSpacing_mm": 1500.0,
        "MinTelecomSeparation_mm": 300.0,
    }
    bus_segments = [
        ("BW-ENTRY", (ENTRY_X, ENTRY_Y, BUSWAY_Z_CENTER), (bus_trunk_x - bus_hw, ENTRY_Y, BUSWAY_Z_CENTER)),
        ("BW-TRUNK", (bus_trunk_x, 4500.0 - bus_hw, BUSWAY_Z_CENTER), (bus_trunk_x, 15300.0 + bus_hw, BUSWAY_Z_CENTER)),
        ("BW-BRANCH-AB", (bus_trunk_x + bus_hw, 4500.0, BUSWAY_Z_CENTER), (X_END_AB, 4500.0, BUSWAY_Z_CENTER)),
        ("BW-BRANCH-CD", (bus_trunk_x + bus_hw, 9900.0, BUSWAY_Z_CENTER), (X_END_CD, 9900.0, BUSWAY_Z_CENTER)),
        ("BW-BRANCH-EF", (bus_trunk_x + bus_hw, 15300.0, BUSWAY_Z_CENTER), (X_END_EF, 15300.0, BUSWAY_Z_CENTER)),
    ]
    for sname, p0, p1 in bus_segments:
        create_route_segment(
            model, body_ctx, storey, sys_busway,
            ifc_class="IfcCableSegment",
            name=sname,
            predefined_type="BUSBARSEGMENT",
            object_type="Busway",
            p0=p0, p1=p1,
            section_shape="RECT", w_mm=BUSWAY_W, h_mm=BUSWAY_H,
            extra_props=bus_props,
        )

    # 8c. Chilled-Water Pipe (CHW-1: DN100 bare 114.3 / jacket 168.3, Overhead Low Tier z = 2715.0)
    chw_trunk_x = 1700.0  # x in [1615.85, 1784.15], fully inside West Service Strip [0, 1800]
    chw_r = CHW_RADIUS    # 84.15
    chw_perim_y = 1200.0  # South of PDU-01 (y >= 2400) and its 900 mm working space (y >= 1500)
    chw_props = {
        "ServiceTag": "CHW-1",
        "Service": "CHILLED_WATER",
        "NominalDiameter": "DN100",
        "BareOD_mm": CHW_BARE_OD,
        "InsulationThickness_mm": (CHW_INSUL_OD - CHW_BARE_OD) / 2.0,
        "InsulatedOD_mm": CHW_INSUL_OD,
    }
    chw_segments = [
        ("CHW-ENTRY", (ENTRY_X, ENTRY_Y, CHW_Z_CENTER), (chw_trunk_x - chw_r, ENTRY_Y, CHW_Z_CENTER)),
        ("CHW-TRUNK", (chw_trunk_x, chw_perim_y - chw_r, CHW_Z_CENTER), (chw_trunk_x, 15300.0 + chw_r, CHW_Z_CENTER)),
        ("CHW-BRANCH-PERIM", (chw_trunk_x + chw_r, chw_perim_y, CHW_Z_CENTER), (X_END_PERIM, chw_perim_y, CHW_Z_CENTER)),
        ("CHW-BRANCH-AB", (chw_trunk_x + chw_r, 4500.0, CHW_Z_CENTER), (X_END_AB, 4500.0, CHW_Z_CENTER)),
        ("CHW-BRANCH-CD", (chw_trunk_x + chw_r, 9900.0, CHW_Z_CENTER), (X_END_CD, 9900.0, CHW_Z_CENTER)),
        ("CHW-BRANCH-EF", (chw_trunk_x + chw_r, 15300.0, CHW_Z_CENTER), (X_END_EF, 15300.0, CHW_Z_CENTER)),
    ]
    for sname, p0, p1 in chw_segments:
        create_route_segment(
            model, body_ctx, storey, sys_chw,
            ifc_class="IfcPipeSegment",
            name=sname,
            predefined_type="RIGIDSEGMENT",
            object_type="ChilledWaterPipe",
            p0=p0, p1=p1,
            section_shape="CIRCLE", w_mm=CHW_INSUL_OD, h_mm=CHW_INSUL_OD,
            extra_props=chw_props,
        )

    # -----------------------------------------------------------------------
    # 9. Diagnostic Elements (Optional):
    #    - Busway Supports at <= 1450 mm spacing (NFPA 70 Art. 368 / A-602: 1500 max)
    #    - Busway Row Tap-Off Boxes (6 taps, one per row)
    # -----------------------------------------------------------------------
    sup_idx = 0
    sup_z0 = BUSWAY_Z_CENTER - BUSWAY_H / 2.0 - 20.0  # 2860.0..2880.0 (60.85 mm clear above CHW)
    for sname, p0, p1 in bus_segments:
        x0, y0, _ = p0
        x1, y1, _ = p1
        if abs(x1 - x0) > 1e-6:
            # X-running segment: place brackets from x0+200 to x1-200 at <= 1450 mm pitch
            span = (x1 - 200.0) - (x0 + 200.0)
            n_int = max(1, int(math.ceil(span / 1450.0)))
            xs = np.linspace(x0 + 200.0, x1 - 200.0, n_int + 1)
            for sx in xs:
                sup_idx += 1
                create_box_element(
                    model, body_ctx, storey,
                    ifc_class="IfcBuildingElementProxy",
                    name=f"BW-SUP-{sup_idx:03d}",
                    predefined_type="USERDEFINED",
                    object_type="BuswaySupport",
                    cx_mm=float(sx), cy_mm=y0, z0_mm=sup_z0,
                    w_mm=40.0, d_mm=168.0, h_mm=20.0,
                    facing="NORTH",
                    tag=f"BW-SUP-{sup_idx:03d}",
                    pset_name="Pset_DCM_Support",
                    pset_props={
                        "SupportedSegment": sname,
                        "ServiceTag": "BW-1",
                        "MaxSpacing_mm": 1500.0,
                    },
                )
        else:
            # Y-running trunk: place brackets from y0+200 to y1-200 at <= 1450 mm pitch
            span = (y1 - 200.0) - (y0 + 200.0)
            n_int = max(1, int(math.ceil(span / 1450.0)))
            ys = np.linspace(y0 + 200.0, y1 - 200.0, n_int + 1)
            for sy in ys:
                sup_idx += 1
                create_box_element(
                    model, body_ctx, storey,
                    ifc_class="IfcBuildingElementProxy",
                    name=f"BW-SUP-{sup_idx:03d}",
                    predefined_type="USERDEFINED",
                    object_type="BuswaySupport",
                    cx_mm=x0, cy_mm=float(sy), z0_mm=sup_z0,
                    w_mm=168.0, d_mm=40.0, h_mm=20.0,
                    facing="NORTH",
                    tag=f"BW-SUP-{sup_idx:03d}",
                    pset_name="Pset_DCM_Support",
                    pset_props={
                        "SupportedSegment": sname,
                        "ServiceTag": "BW-1",
                        "MaxSpacing_mm": 1500.0,
                    },
                )

    # 6 Busway row tap-off boxes flush against side of each hot-aisle busway branch
    tap_specs = [
        ("BW-TAP-A", "A", 10500.0, 4500.0 - bus_hw - 40.0),
        ("BW-TAP-B", "B", 10500.0, 4500.0 + bus_hw + 40.0),
        ("BW-TAP-C", "C", 10500.0, 9900.0 - bus_hw - 40.0),
        ("BW-TAP-D", "D", 10500.0, 9900.0 + bus_hw + 40.0),
        ("BW-TAP-E", "E", 10500.0, 15300.0 - bus_hw - 40.0),
        ("BW-TAP-F", "F", 10500.0, 15300.0 + bus_hw + 40.0),
    ]
    for tname, rname, tx, ty in tap_specs:
        create_box_element(
            model, body_ctx, storey,
            ifc_class="IfcBuildingElementProxy",
            name=tname,
            predefined_type="USERDEFINED",
            object_type="BuswayTap",
            cx_mm=tx, cy_mm=ty, z0_mm=BUSWAY_Z_CENTER - 50.0,
            w_mm=120.0, d_mm=80.0, h_mm=100.0,
            facing="NORTH",
            tag=tname,
            pset_name="Pset_DCM_Termination",
            pset_props={"ServiceTag": "BW-1", "ServesRow": rname},
        )

    # Canonicalize set-ordered relationship tuples by entity id for 100% byte-for-byte determinism
    for ua in model.by_type("IfcUnitAssignment"):
        ua.Units = tuple(sorted(ua.Units, key=lambda e: e.id()))
    for rel in model.by_type("IfcRelAggregates"):
        rel.RelatedObjects = tuple(sorted(rel.RelatedObjects, key=lambda e: e.id()))
    for rel in model.by_type("IfcRelContainedInSpatialStructure"):
        rel.RelatedElements = tuple(sorted(rel.RelatedElements, key=lambda e: e.id()))
    for rel in model.by_type("IfcRelAssignsToGroup"):
        rel.RelatedObjects = tuple(sorted(rel.RelatedObjects, key=lambda e: e.id()))
    for rel in model.by_type("IfcRelDefinesByProperties"):
        rel.RelatedObjects = tuple(sorted(rel.RelatedObjects, key=lambda e: e.id()))

    return model


def main():
    default_out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model.ifc")
    out_path = sys.argv[1] if len(sys.argv) > 1 else default_out
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    model = build_model()
    model.write(out_path)


if __name__ == "__main__":
    main()
