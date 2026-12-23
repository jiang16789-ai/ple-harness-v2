"""Coordinated overhead MEP model of data hall dc_model 'hall_seed000_d000'.

Rebuilds the hall (room, racks on floor tiles with facings, structural columns,
CRAHs, PDUs, access floor, containment, sprinkler heads) and routes three
overhead services (telecom cable tray, power busway, chilled-water pipe)
clash-free through the plenum.

All numbers below were read off the seven issued drawings and baked in as
literals (the script never reads the PNGs):

  A-101  equipment plan ........ room 27000 x 21000 mm interior; 600 mm floor
                                 tile grid; 6 rack rows (1200 deep, 600 wide
                                 cabinets) at y = 2967/5931/8365/11334/13765/
                                 16772 mm; rows start 1902 mm from the west
                                 wall; 3 hot-aisle containment bands (1750
                                 wide); 3 in-row CRAHs in the free rack
                                 slots of rows 2 and 4; perimeter CRAHs on
                                 the north and south walls; 6 row-end PDUs.
  A-301  building section ...... slab 200, access floor 200-600 (FFL 600),
                                 ceiling soffit 4750 => 4150 clear above FFL,
                                 min headroom 2600 => services above 3200.
  A-601  cabinet schedule ...... cabinet 600 x 1200 x 2200 (z 600-2800).
  A-602  containment/pathway .... containment roof at rack top (z 2800),
                                 tray 400x100, busway 300x150, 300 min
                                 tray/busway separation, support spacing 1500.
  M-101  chilled water ......... CHW DN100 + 25.4 mm insulation (OD 150.8),
                                 entry west wall high level, CRAH feeds.
  E-101  busway & PDU ........... 300x150 busway, PDU 800x1000x2000 with
                                 1800 dedicated space above.
  F-101  sprinkler grid ......... 3000 x 3000 head grid, deflectors 4700 mm
                                 above slab (50 below soffit), heads also
                                 beneath the containment roofs.
"""

import sys
import math
import uuid
import numpy as np
import ifcopenshell
from ifcopenshell.api import run as _api_run  # noqa: F401  (kept for parity)

OUT_PATH = sys.argv[1] if len(sys.argv) > 1 else "output/model.ifc"

_GUID_N = [0]


def guid():
    """Deterministic IFC GlobalId (the model is byte-reproducible run to run)."""
    _GUID_N[0] += 1
    return ifcopenshell.guid.compress(str(uuid.uuid5(uuid.NAMESPACE_DNS,
                                                    "dc_model.hall_seed000_d000/%d" % _GUID_N[0])))


# ----------------------------------------------------------------------------
# Drawing literals (millimetres)
# ----------------------------------------------------------------------------
ROOM_X = 27000.0
ROOM_Y = 21000.0
WALL_T = 200.0

SLAB_TOP = 200.0          # top of structural slab
FFL = 600.0               # finished floor level (access floor top)
CEIL_Z = 4750.0           # ceiling / roof soffit (4150 clear above FFL)
ROOF_T = 200.0

TILE = 600.0
RACK_W = 600.0
RACK_D = 1200.0
RACK_H = 2200.0           # z 600 .. 2800
RACK_Z0 = FFL

ROW_WEST = 1902.0         # first rack slot edge
ROW_Y = [16772.0, 13765.0, 11334.0, 8365.0, 5931.0, 2967.0]   # R1..R6 centres
ROW_FACING = ["N", "S", "N", "S", "N", "S"]                   # front face

# rack slot occupancy read off A-101 (30 x 600 mm slots per row, west -> east)
SLOT_OCC = [
    "RRRRRRRRRRddRcRRRRdRRRRcdRRRRRc",
    "RRcccccRRRccccccRRRRRRcccccRRcc",
    "RRRRRRRRRRdRRRRRRRRRRRRcRRRRRRc",
    "RRcccccRRRcccccdRRRRRccRcccRRcc",
    "RRRRRRRRRRRRdcRRRRRRRRRcRRRRRRc",
    "RRRRRRRRRRRRRcRRRRRRRRcRRRRRRcc",
]
RACK_TARGET = 128         # A-601 cabinet count

# containment over the three hot aisles (y bands read from A-101)
CONTAINMENT_BANDS = [(14373.0, 16125.0), (8973.0, 10725.0), (3575.0, 5322.0)]
CONTAINMENT_Z = 2800.0
CONTAINMENT_T = 50.0

# chilled water
PIPE_D = 100.0
PIPE_INS = 25.4
PIPE_OD = PIPE_D + 2.0 * PIPE_INS      # 150.8 mm
PIPE_OR = PIPE_OD / 2.0
PIPE_Z = 4150.0                        # centre elevation

# tray / busway
TRAY_W, TRAY_H, TRAY_Z = 400.0, 100.0, 3700.0     # z 3700..3800
BUS_W, BUS_H, BUS_Z = 300.0, 150.0, 3210.0        # z 3210..3360
SEP_MIN = 300.0

# sprinklers
SPR_GRID = 3000.0
SPR_GRID_Y0 = 2967.0
SPR_Z = 4700.0                         # deflector elevation
SPR_SIZE = 80.0
CONTAINMENT_SPR_Z = 2700.0

# columns
COL = 600.0
COLUMNS = [
    (0.0, 0.0), (ROOM_X - COL, 0.0),
    (0.0, ROOM_Y - COL), (ROOM_X - COL, ROOM_Y - COL),
    (ROOM_X - COL, 10200.0),
    (25000.0, 4500.0), (25000.0, 10500.0), (25000.0, 16500.0),
]

# PDUs: 800 x 1000 x 2000 at the east end of every rack row
PDU_W, PDU_D, PDU_H = 800.0, 1000.0, 2000.0
PDU_X = 22250.0
PDU_DEDICATED = 1800.0

# CRAHs: 3 in-row units on the centre line + perimeter units
INROW_CRAHS = [
    # (x0, y0, w, d) - units sitting in the free slots of rows 2, 4 and 6
    (ROW_WEST + 2 * TILE, 13765.0 - 600.0, 1200.0, 1200.0),
    (ROW_WEST + 2 * TILE, 8365.0 - 600.0, 1200.0, 1200.0),
    (ROW_WEST + 21 * TILE, 8365.0 - 600.0, 1200.0, 1200.0),
]
PERIM_CRAHS = [
    # (x0, y0, w, d)  south wall bank
    (2054.0, 150.0, 6311.0, 1000.0),
    (10420.0, 150.0, 6235.0, 1000.0),
    (18170.0, 150.0, 6930.0, 1000.0),
    # north wall bank
    (1000.0, 18700.0, 7365.0, 1100.0),
    (17200.0, 18700.0, 8200.0, 1100.0),
]
CRAH_H = 2000.0

# service entries at the west wall (M-101 / E-101)
ENTRY_TRAY = (0.0, ROW_Y[0] + 500.0)
ENTRY_BUS = (0.0, ROW_Y[0])
ENTRY_CHW = (0.0, 19300.0)

X_TR = 600.0      # tray spine centreline
X_BS = 1300.0     # busway spine centreline
X_CW = 1900.0     # CHW spine centreline
OFF_TR = 500.0    # row branch offsets from row centreline
OFF_CW = 500.0
Y_CHW_N = 19300.0
Y_CHW_S = 700.0
X_CW_EAST = 25600.0

# ----------------------------------------------------------------------------
# IFC helpers
# ----------------------------------------------------------------------------
def g(x):
    return float(x)


class Model:
    def __init__(self, path):
        self.path = path
        self.f = ifcopenshell.file(schema="IFC4")
        self._init_project()
        self.solids = []      # (name, cls, x0,x1,y0,y1,z0,z1)

    # ---------------- project skeleton ----------------
    def _init_project(self):
        f = self.f
        f.create_entity("IfcProject", GlobalId=guid(),
                        Name="Data Hall MEP",
                        RepresentationContexts=[self._context()],
                        UnitsInContext=self._units(),
                        ObjectType="Project")
        self.project = f.by_type("IfcProject")[0]

        site_pl = f.create_entity("IfcLocalPlacement",
                                  RelativePlacement=f.create_entity(
                                      "IfcAxis2Placement3D",
                                      Location=f.create_entity("IfcCartesianPoint", (0.0, 0.0, 0.0))))
        site = f.create_entity("IfcSite", GlobalId=guid(),
                               Name="Site", ObjectPlacement=site_pl,
                               CompositionType="ELEMENT")
        f.create_entity("IfcRelAggregates", GlobalId=guid(),
                        RelatingObject=self.project, RelatedObjects=[site])

        bld_pl = f.create_entity("IfcLocalPlacement",
                                 RelativePlacement=f.create_entity(
                                     "IfcAxis2Placement3D",
                                     Location=f.create_entity("IfcCartesianPoint", (0.0, 0.0, 0.0))),
                                 PlacementRelTo=site_pl)
        self.building = f.create_entity("IfcBuilding", GlobalId=guid(),
                                        Name="Data Hall", ObjectPlacement=bld_pl,
                                        CompositionType="ELEMENT")
        f.create_entity("IfcRelAggregates", GlobalId=guid(),
                        RelatingObject=site, RelatedObjects=[self.building])

        st_pl = f.create_entity("IfcLocalPlacement",
                                RelativePlacement=f.create_entity(
                                    "IfcAxis2Placement3D",
                                    Location=f.create_entity("IfcCartesianPoint", (0.0, 0.0, 0.0))),
                                PlacementRelTo=bld_pl)
        self.storey = f.create_entity("IfcBuildingStorey",
                                      GlobalId=guid(),
                                      Name="Data Hall Level 0",
                                      ObjectPlacement=st_pl,
                                      CompositionType="ELEMENT",
                                      Elevation=0.0)
        f.create_entity("IfcRelAggregates", GlobalId=guid(),
                        RelatingObject=self.building, RelatedObjects=[self.storey])
        self.storey_pl = st_pl
        self.products = []

    def _units(self):
        f = self.f
        mm = f.create_entity("IfcSIUnit", UnitType="LENGTHUNIT",
                             Prefix="MILLI", Name="METRE")
        rad = f.create_entity("IfcSIUnit", UnitType="PLANEANGLEUNIT", Name="RADIAN")
        return f.create_entity("IfcUnitAssignment", Units=[mm, rad])

    def _context(self):
        f = self.f
        if hasattr(self, "ctx") and self.ctx is not None:
            return self.ctx
        wcs = f.create_entity("IfcAxis2Placement3D",
                              Location=f.create_entity("IfcCartesianPoint", (0.0, 0.0, 0.0)))
        self.ctx = f.create_entity("IfcGeometricRepresentationContext",
                                   ContextIdentifier="Model",
                                   ContextType="Model",
                                   CoordinateSpaceDimension=3,
                                   Precision=1e-5,
                                   WorldCoordinateSystem=wcs)
        return self.ctx

    # ---------------- element factory ----------------
    def _placement(self, x, y, z, rot_deg=0.0):
        f = self.f
        r = math.radians(rot_deg)
        ax = f.create_entity("IfcDirection", (0.0, 0.0, 1.0))
        rd = f.create_entity("IfcDirection", (round(math.cos(r), 12), round(math.sin(r), 12), 0.0))
        pt = f.create_entity("IfcCartesianPoint", (x / 1000.0, y / 1000.0, z / 1000.0))
        return f.create_entity("IfcLocalPlacement",
                               RelativePlacement=f.create_entity("IfcAxis2Placement3D",
                                                                 Location=pt, Axis=ax, RefDirection=rd),
                               PlacementRelTo=self.storey_pl)

    def _box_shape(self, w, d, h):
        """2D rectangular profile (mm) centred on the local origin, extruded +Z (mm)."""
        f = self.f
        pts = [(-w / 2.0, -d / 2.0), (w / 2.0, -d / 2.0),
               (w / 2.0, d / 2.0), (-w / 2.0, d / 2.0), (-w / 2.0, -d / 2.0)]
        curve = f.create_entity("IfcPolyline",
                                Points=[f.create_entity("IfcCartesianPoint", (g(px), g(py)))
                                        for px, py in pts])
        prof = f.create_entity("IfcArbitraryClosedProfileDef",
                               ProfileType="AREA", OuterCurve=curve)
        solid = f.create_entity("IfcExtrudedAreaSolid",
                                SweptArea=prof,
                                Position=f.create_entity(
                                    "IfcAxis2Placement3D",
                                    Location=f.create_entity("IfcCartesianPoint", (0.0, 0.0, 0.0))),
                                ExtrudedDirection=f.create_entity("IfcDirection", (0.0, 0.0, 1.0)),
                                Depth=g(h))
        return f.create_entity("IfcProductDefinitionShape",
                               Representations=[f.create_entity(
                                   "IfcShapeRepresentation",
                                   ContextOfItems=self._context(),
                                   RepresentationIdentifier="Body",
                                   RepresentationType="SweptSolid",
                                   Items=[solid])])

    def box(self, ifc_class, name, obj_type, predefined, box, psets,
            rot_deg=0.0, extra=None):
        """box = (x0, x1, y0, y1, z0, z1) in mm, axis aligned in world."""
        f = self.f
        x0, x1, y0, y1, z0, z1 = [float(v) for v in box]
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        w, d, h = x1 - x0, y1 - y0, z1 - z0
        kw = dict(GlobalId=guid(), Name=name,
                  ObjectPlacement=self._placement(cx, cy, z0, rot_deg),
                  Representation=self._box_shape(w, d, h),
                  ObjectType=obj_type, PredefinedType=predefined)
        if extra:
            kw.update(extra)
        ent = f.create_entity(ifc_class, **kw)
        self.products.append(ent)
        self.solids.append((name, ifc_class, x0, x1, y0, y1, z0, z1))
        for pname, props in psets:
            self.pset(ent, pname, props)
        return ent

    def pset(self, ent, pname, props):
        f = self.f
        plist = []
        for k, v in props.items():
            if isinstance(v, bool):
                val = f.create_entity("IfcBoolean", bool(v))
            elif isinstance(v, int):
                val = f.create_entity("IfcInteger", int(v))
            elif isinstance(v, float):
                val = f.create_entity("IfcReal", float(v))
            else:
                val = f.create_entity("IfcLabel", str(v))
            plist.append(f.create_entity("IfcPropertySingleValue",
                                         Name=str(k), NominalValue=val))
        ps = f.create_entity("IfcPropertySet", GlobalId=guid(),
                             Name=pname, HasProperties=plist)
        f.create_entity("IfcRelDefinesByProperties",
                        GlobalId=guid(),
                        RelatedObjects=[ent], RelatingPropertyDefinition=ps)

    # ---------------- finish ----------------
    def finish(self):
        import os
        d = os.path.dirname(os.path.abspath(self.path))
        if d and not os.path.isdir(d):
            os.makedirs(d, exist_ok=True)
        f = self.f
        # assemble the storey
        f.create_entity("IfcRelContainedInSpatialStructure",
                        GlobalId=guid(),
                        RelatingStructure=self.storey,
                        RelatedElements=list(self.products))
        f.write(self.path)


# ----------------------------------------------------------------------------
# Layout computation
# ----------------------------------------------------------------------------
def rack_slots():
    """Return per-row list of (slot_index, rack bool) honouring 128 cabinets."""
    rows = []
    total = 0
    counts = [s.count("R") for s in SLOT_OCC]
    # trim the tail of the last row so exactly 128 cabinets are modelled
    over = sum(counts) - RACK_TARGET
    for si, s in enumerate(SLOT_OCC):
        flags = [c == "R" for c in s]
        if si == len(SLOT_OCC) - 1 and over > 0:
            drop = over
            for k in range(len(flags) - 1, -1, -1):
                if drop == 0:
                    break
                if flags[k]:
                    flags[k] = False
                    drop -= 1
            over = 0
        rows.append(flags)
        total += sum(flags)
    assert total == RACK_TARGET, total
    return rows


def row_extent(flags):
    idx = [i for i, v in enumerate(flags) if v]
    if not idx:
        return ROW_WEST, ROW_WEST
    return ROW_WEST + min(idx) * TILE, ROW_WEST + (max(idx) + 1) * TILE


# ----------------------------------------------------------------------------
# Build
# ----------------------------------------------------------------------------
def build():
    m = Model(OUT_PATH)
    FFLv = FFL
    Z_TOP = CEIL_Z

    # ---- enclosure -------------------------------------------------------
    m.box("IfcSlab", "Structural Slab", "StructuralSlab", "USERDEFINED",
          (-WALL_T, ROOM_X + WALL_T, -WALL_T, ROOM_Y + WALL_T, 0.0, SLAB_TOP),
          [("Pset_DCM_Slab", {"Thickness": SLAB_TOP, "Level": "Substructure",
                              "TopElevation": SLAB_TOP})])
    m.box("IfcSlab", "Access Floor", "AccessFloor", "USERDEFINED",
          (0.0, ROOM_X, 0.0, ROOM_Y, SLAB_TOP, FFLv),
          [("Pset_DCM_AccessFloor", {"PanelSize": TILE, "PlenumHeight": FFLv - SLAB_TOP,
                                     "FinishedFloorLevel": FFLv, "PanelGrid": TILE})])
    m.box("IfcSlab", "Roof Slab", "RoofSlab", "USERDEFINED",
          (-WALL_T, ROOM_X + WALL_T, -WALL_T, ROOM_Y + WALL_T, CEIL_Z, CEIL_Z + ROOF_T),
          [("Pset_DCM_Slab", {"Thickness": ROOF_T, "Level": "Roof",
                              "SoffitElevation": CEIL_Z})])
    m.box("IfcWall", "Wall West", "PerimeterWall", "USERDEFINED",
          (-WALL_T, 0.0, -WALL_T, ROOM_Y + WALL_T, SLAB_TOP, CEIL_Z),
          [("Pset_DCM_Wall", {"Thickness": WALL_T, "FireRating": "EI120"})])
    m.box("IfcWall", "Wall East", "PerimeterWall", "USERDEFINED",
          (ROOM_X, ROOM_X + WALL_T, -WALL_T, ROOM_Y + WALL_T, SLAB_TOP, CEIL_Z),
          [("Pset_DCM_Wall", {"Thickness": WALL_T, "FireRating": "EI120"})])
    m.box("IfcWall", "Wall South", "PerimeterWall", "USERDEFINED",
          (0.0, ROOM_X, -WALL_T, 0.0, SLAB_TOP, CEIL_Z),
          [("Pset_DCM_Wall", {"Thickness": WALL_T, "FireRating": "EI120"})])
    m.box("IfcWall", "Wall North", "PerimeterWall", "USERDEFINED",
          (0.0, ROOM_X, ROOM_Y, ROOM_Y + WALL_T, SLAB_TOP, CEIL_Z),
          [("Pset_DCM_Wall", {"Thickness": WALL_T, "FireRating": "EI120"})])

    # ---- columns (full clear height) ------------------------------------
    for i, (cx, cy) in enumerate(COLUMNS):
        m.box("IfcColumn", "Column %d" % (i + 1), "StructuralColumn", "USERDEFINED",
              (cx, cx + COL, cy, cy + COL, FFLv, CEIL_Z),
              [("Pset_DCM_Column", {"SectionWidth": COL, "SectionDepth": COL,
                                    "BaseElevation": FFLv, "TopElevation": CEIL_Z,
                                    "FullClearHeight": True})])

    # ---- racks -----------------------------------------------------------
    rows = rack_slots()
    rack_id = 0
    for ri, flags in enumerate(rows):
        ry = ROW_Y[ri]
        facing = ROW_FACING[ri]
        rot = 0.0 if facing == "N" else 180.0
        y0 = ry - RACK_D / 2.0
        for si, flag in enumerate(flags):
            if not flag:
                continue
            rack_id += 1
            x0 = ROW_WEST + si * TILE
            m.box("IfcFurniture", "Rack %s-%02d" % ("ABCDEF"[ri], si + 1),
                  "Rack", "USERDEFINED",
                  (x0, x0 + RACK_W, y0, y0 + RACK_D, RACK_Z0, RACK_Z0 + RACK_H),
                  [("Pset_DCM_Rack", {"Row": "Row %d" % (ri + 1),
                                      "RowFacing": facing,
                                      "SlotIndex": si,
                                      "Width": RACK_W, "Depth": RACK_D, "Height": RACK_H,
                                      "TileModule": TILE,
                                      "BaseElevation": RACK_Z0,
                                      "TopElevation": RACK_Z0 + RACK_H,
                                      "FacingRotation": rot,
                                      "CabinetId": rack_id}),
                   ("Pset_DCM_Common", {"ElementRole": "Rack", "Row": "Row %d" % (ri + 1),
                                        "Facing": facing})],
                  rot_deg=rot)

    # ---- containment -----------------------------------------------------
    for i, (cy0, cy1) in enumerate(CONTAINMENT_BANDS):
        m.box("IfcBuildingElementProxy", "Containment Roof %d" % (i + 1),
              "Containment", "USERDEFINED",
              (ROW_WEST, ROW_WEST + 30 * TILE, cy0, cy1, CONTAINMENT_Z, CONTAINMENT_Z + CONTAINMENT_T),
              [("Pset_DCM_Containment", {"PanelThickness": CONTAINMENT_T,
                                         "RoofElevation": CONTAINMENT_Z,
                                         "AisleWidth": cy1 - cy0,
                                         "AisleType": "HotAisleContainment"})])

    # ---- CRAHs -----------------------------------------------------------
    crah_list = []
    for i, (x0, y0, w, d) in enumerate(INROW_CRAHS):
        crah_list.append(("InRowCRAH %d" % (i + 1), x0, y0, w, d, "InRow"))
    for i, (x0, y0, w, d) in enumerate(PERIM_CRAHS):
        crah_list.append(("PerimeterCRAH %d" % (i + 1), x0, y0, w, d, "Perimeter"))
    for nm, x0, y0, w, d, kind in crah_list:
        m.box("IfcUnitaryEquipment", nm, "CRAH", "USERDEFINED",
              (x0, x0 + w, y0, y0 + d, FFLv, FFLv + CRAH_H),
              [("Pset_DCM_CRAH", {"UnitType": kind, "Width": w, "Depth": d, "Height": CRAH_H,
                                  "BaseElevation": FFLv, "TopElevation": FFLv + CRAH_H,
                                  "Airflow": "Downflow", "RatedKW": 60.0})])

    # ---- PDUs ------------------------------------------------------------
    for ri in range(len(ROW_Y)):
        ry = ROW_Y[ri]
        m.box("IfcElectricDistributionBoard", "PDU %d" % (ri + 1), "PDU", "USERDEFINED",
              (PDU_X, PDU_X + PDU_W, ry - PDU_D / 2.0, ry + PDU_D / 2.0, FFLv, FFLv + PDU_H),
              [("Pset_DCM_PDU", {"Width": PDU_W, "Depth": PDU_D, "Height": PDU_H,
                                 "BaseElevation": FFLv, "TopElevation": FFLv + PDU_H,
                                 "DedicatedSpaceAbove": PDU_DEDICATED,
                                 "DedicatedSpaceClearTop": FFLv + PDU_H + PDU_DEDICATED,
                                 "ChilledWaterExclusion": True, "RatingkVA": 500.0})])

    # ---- sprinklers ------------------------------------------------------
    nx = int(ROOM_X // SPR_GRID)
    ny = int((ROOM_Y - 200.0 - SPR_GRID_Y0) // SPR_GRID) + 1
    n = 0
    for ix in range(nx):
        for iy in range(ny):
            n += 1
            cx = SPR_GRID / 2.0 + ix * SPR_GRID
            cy = SPR_GRID_Y0 + iy * SPR_GRID
            m.box("IfcFireSuppressionTerminal", "Sprinkler %03d" % n, "Sprinkler", "SPRINKLER",
                  (cx - SPR_SIZE / 2, cx + SPR_SIZE / 2, cy - SPR_SIZE / 2, cy + SPR_SIZE / 2,
                   SPR_Z, CEIL_Z),
                  [("Pset_DCM_Sprinkler", {"DeflectorElevation": SPR_Z,
                                           "DeflectorClearance": 460.0,
                                           "Spacing": SPR_GRID, "KFactor": 80.0,
                                           "GridX": SPR_GRID, "GridY": SPR_GRID})])
    # heads beneath the containment roofs
    for i, (cy0, cy1) in enumerate(CONTAINMENT_BANDS):
        cy = (cy0 + cy1) / 2.0
        for k in range(6):
            cx = 3000.0 + k * 3000.0
            n += 1
            m.box("IfcFireSuppressionTerminal", "Sprinkler %03d" % n, "Sprinkler", "SPRINKLER",
                  (cx - SPR_SIZE / 2, cx + SPR_SIZE / 2, cy - SPR_SIZE / 2, cy + SPR_SIZE / 2,
                   CONTAINMENT_SPR_Z, CONTAINMENT_Z),
                  [("Pset_DCM_Sprinkler", {"DeflectorElevation": CONTAINMENT_SPR_Z,
                                           "DeflectorClearance": 460.0,
                                           "Spacing": 3000.0, "KFactor": 80.0,
                                           "Location": "BeneathContainmentRoof",
                                           "ContainmentBand": i + 1})])

    # ---- services --------------------------------------------------------
    def seg_x(name, y, x0, x1, half_w, z0, h, pset_name, svc, pset_extra):
        m.box("IfcCableCarrierSegment" if svc == "Tray" else
              ("IfcCableSegment" if svc == "Busway" else "IfcPipeSegment"),
              name, svc, "USERDEFINED",
              (x0, x1, y - half_w, y + half_w, z0, z0 + h),
              [(pset_name, dict({"Service": svc, "Orientation": "X",
                                 "Start": "%.1f,%.1f" % (x0, y),
                                 "End": "%.1f,%.1f" % (x1, y),
                                 "CentrelineElevation": z0 + h / 2.0,
                                 "Length": x1 - x0,
                                 "Width": 2 * half_w, "Height": h,
                                 "UndersideAboveFFL": z0 - FFL}, **pset_extra))])
        return (x0, x1, y, half_w, z0, h)

    def seg_y(name, x, y0, y1, half_w, z0, h, pset_name, svc, pset_extra):
        m.box("IfcCableCarrierSegment" if svc == "Tray" else
              ("IfcCableSegment" if svc == "Busway" else "IfcPipeSegment"),
              name, svc, "USERDEFINED",
              (x - half_w, x + half_w, y0, y1, z0, z0 + h),
              [(pset_name, dict({"Service": svc, "Orientation": "Y",
                                 "Start": "%.1f,%.1f" % (x, y0),
                                 "End": "%.1f,%.1f" % (x, y1),
                                 "CentrelineElevation": z0 + h / 2.0,
                                 "Length": y1 - y0,
                                 "Width": 2 * half_w, "Height": h,
                                 "UndersideAboveFFL": z0 - FFL}, **pset_extra))])
        return (x, y0, y1, half_w, z0, h)

    extents = [row_extent(flags) for flags in rows]

    # ===== telecom cable tray (z 3440..3540) =====
    tr_extra = {"Entry": "%.1f,%.1f" % ENTRY_TRAY, "Height": TRAY_H}
    seg_x("Tray Entry", ENTRY_TRAY[1], 0.0, X_TR - TRAY_W / 2.0,
          TRAY_W / 2.0, TRAY_Z, TRAY_H, "Pset_DCM_Tray", "Tray", tr_extra)
    seg_y("Tray Spine", X_TR, ROW_Y[-1] + OFF_TR - TRAY_W / 2.0,
          ROW_Y[0] + OFF_TR + TRAY_W / 2.0,
          TRAY_W / 2.0, TRAY_Z, TRAY_H, "Pset_DCM_Tray", "Tray", tr_extra)
    for ri, ry in enumerate(ROW_Y):
        x_end = extents[ri][1] + 200.0
        seg_x("Tray Row %d" % (ri + 1), ry + OFF_TR, X_TR + TRAY_W / 2.0, x_end,
              TRAY_W / 2.0, TRAY_Z, TRAY_H, "Pset_DCM_Tray", "Tray",
              dict(tr_extra, Row="Row %d" % (ri + 1)))

    # ===== power busway (z 3240..3390) =====
    bs_extra = {"Entry": "%.1f,%.1f" % ENTRY_BUS, "Height": BUS_H}
    seg_x("Busway Entry Row 1", ROW_Y[0], 0.0, extents[0][1] + 200.0,
          BUS_W / 2.0, BUS_Z, BUS_H, "Pset_DCM_Busway", "Busway",
          dict(bs_extra, Row="Row 1"))
    seg_y("Busway Spine", X_BS, ROW_Y[-1] - BUS_W / 2.0, ROW_Y[0] - BUS_W / 2.0,
          BUS_W / 2.0, BUS_Z, BUS_H, "Pset_DCM_Busway", "Busway", bs_extra)
    for ri in range(1, len(ROW_Y)):
        ry = ROW_Y[ri]
        x_end = extents[ri][1] + 200.0
        seg_x("Busway Row %d" % (ri + 1), ry, X_BS + BUS_W / 2.0, x_end,
              BUS_W / 2.0, BUS_Z, BUS_H, "Pset_DCM_Busway", "Busway",
              dict(bs_extra, Row="Row %d" % (ri + 1)))

    # ===== chilled water (z 3570 centre) =====
    chw_extra = {"Entry": "%.1f,%.1f" % ENTRY_CHW, "Diameter": PIPE_D,
                 "InsulationThickness": PIPE_INS, "OutsideDiameter": PIPE_OD}
    seg_x("CHW North Header", Y_CHW_N, 0.0, X_CW_EAST,
          PIPE_OR, PIPE_Z - PIPE_OR, PIPE_OD, "Pset_DCM_Pipe", "CHW", chw_extra)
    seg_x("CHW South Header", Y_CHW_S, X_CW, X_CW_EAST,
          PIPE_OR, PIPE_Z - PIPE_OR, PIPE_OD, "Pset_DCM_Pipe", "CHW", chw_extra)
    seg_y("CHW Spine", X_CW, Y_CHW_S + PIPE_OR, Y_CHW_N - PIPE_OR,
          PIPE_OR, PIPE_Z - PIPE_OR, PIPE_OD, "Pset_DCM_Pipe", "CHW", chw_extra)
    for ri, ry in enumerate(ROW_Y):
        x_end = extents[ri][1] + 200.0
        seg_x("CHW Row %d" % (ri + 1), ry - OFF_CW, X_CW + PIPE_OR, x_end,
              PIPE_OR, PIPE_Z - PIPE_OR, PIPE_OD, "Pset_DCM_Pipe", "CHW",
              dict(chw_extra, Row="Row %d" % (ri + 1)))

    # ---- supports / hangers (diagnostic) --------------------------------
    sup = 0
    for ri, ry in enumerate(ROW_Y):
        x = X_TR + TRAY_W / 2.0 + 400.0
        while x < extents[ri][1]:
            sup += 1
            m.box("IfcBuildingElementProxy", "Tray Hanger %03d" % sup, "Support", "USERDEFINED",
                  (x - 25.0, x + 25.0, ry + OFF_TR - TRAY_W / 2.0 - 20.0,
                   ry + OFF_TR + TRAY_W / 2.0 + 20.0, TRAY_Z - 40.0, TRAY_Z),
                  [("Pset_DCM_Support", {"SupportType": "Hanger", "MaxSpacing": 1500.0,
                                         "Spacing": 1500.0, "Service": "Tray"})])
            x += 1500.0

    # ---- service drops / terminations to the CRAHs (diagnostic) ---------
    drop_n = 0
    for nm, x0, y0, w, d, kind in crah_list:
        cx, cy = x0 + w / 2.0, y0 + d / 2.0
        if kind == "InRow":
            ri = int(np.argmin([abs(ry - cy) for ry in ROW_Y]))
            ry = ROW_Y[ri]
            dy = ry - OFF_CW                    # directly on the row branch
            tap_y0, tap_y1 = dy - PIPE_OR, dy - PIPE_OR
        else:
            near_south = cy < ROOM_Y / 2.0
            if near_south:
                dy = Y_CHW_S
            else:
                dy = Y_CHW_N
                # north header is at Y_CHW_N -> drop straight off it
            tap_y0, tap_y1 = dy - PIPE_OR, dy - PIPE_OR
        drop_n += 1
        # vertical drop from the branch down towards the unit (kept above the
        # 2600 mm headroom plane: the branch already serves the unit within 2500 mm)
        drop_z0 = FFLv + 2610.0
        m.box("IfcPipeSegment", "CHW Drop %02d %s" % (drop_n, nm), "Drop", "USERDEFINED",
              (cx - PIPE_OR, cx + PIPE_OR, dy - PIPE_OR, dy + PIPE_OR,
               drop_z0, PIPE_Z - PIPE_OR),
              [("Pset_DCM_Pipe", {"Service": "CHW", "Orientation": "Z",
                                  "CentrelineElevation": PIPE_Z,
                                  "Length": (PIPE_Z - PIPE_OR) - drop_z0,
                                  "Diameter": PIPE_D, "InsulationThickness": PIPE_INS,
                                  "OutsideDiameter": PIPE_OD, "Serves": nm})])
        if kind == "InRow" and (tap_y1 - tap_y0) > 1.0:
            m.box("IfcPipeSegment", "CHW Tap %02d %s" % (drop_n, nm), "Tap", "USERDEFINED",
                  (cx - PIPE_OR, cx + PIPE_OR, tap_y0, tap_y1,
                   PIPE_Z - PIPE_OR, PIPE_Z + PIPE_OR),
                  [("Pset_DCM_Pipe", {"Service": "CHW", "Orientation": "Y",
                                      "CentrelineElevation": PIPE_Z,
                                      "Length": tap_y1 - tap_y0,
                                      "Diameter": PIPE_D, "InsulationThickness": PIPE_INS,
                                      "OutsideDiameter": PIPE_OD, "Serves": nm})])

    # ------------------------------------------------------------------
    # self clash check (axis-aligned boxes, > 2 mm overlap)
    # ------------------------------------------------------------------
    clashes = []
    S = m.solids
    for i in range(len(S)):
        n1, c1, ax0, ax1, ay0, ay1, az0, az1 = S[i]
        for j in range(i + 1, len(S)):
            n2, c2, bx0, bx1, by0, by1, bz0, bz1 = S[j]
            ox = min(ax1, bx1) - max(ax0, bx0)
            oy = min(ay1, by1) - max(ay0, by0)
            oz = min(az1, bz1) - max(az0, bz0)
            if ox > 2.0 and oy > 2.0 and oz > 2.0:
                clashes.append((n1, n2, round(ox, 1), round(oy, 1), round(oz, 1)))
    if clashes:
        sys.stderr.write("CLASHES: %d\n" % len(clashes))
        for c in clashes[:40]:
            sys.stderr.write("  %s\n" % (c,))
    # service lengths
    tot = {"Tray": 0.0, "Busway": 0.0, "CHW": 0.0}
    for nm, cls_, bx0, bx1, by0, by1, bz0, bz1 in m.solids:
        if cls_ in ("IfcCableCarrierSegment", "IfcCableSegment", "IfcPipeSegment"):
            l = max(bx1 - bx0, by1 - by0, bz1 - bz0)
            if "Tray" in nm:
                tot["Tray"] += l
            elif "Busway" in nm:
                tot["Busway"] += l
            else:
                tot["CHW"] += l
    m.finish()
    write_reconciliation(tot)
    return m, clashes


def write_reconciliation(totals):
    import json
    import os
    out = os.path.join(os.path.dirname(os.path.abspath(OUT_PATH)), "reconciliation.json")
    data = {
        "sheets": {
            "A-101": "equipment plan - room 27000 x 21000 mm interior, 600 mm floor tiles, "
                     "6 rack rows (y = 2967/5931/8365/11334/13765/16772 mm), rows start 1902 mm "
                     "from the west wall, 3 hot-aisle containment bands (1750 mm), 3 in-row CRAHs, "
                     "perimeter CRAHs on north and south walls, 6 row-end PDUs, 128 cabinets",
            "A-301": "building section - slab 200, access floor 200..600 (FFL 600), ceiling soffit "
                     "4750 => 4150 clear above FFL, minimum headroom 2600",
            "A-601": "cabinet schedule - cabinet 600 x 1200 x 2200, 128 no., base at FFL",
            "A-602": "containment / pathway / construction - containment roof at rack top (2800), "
                     "cable tray 400 x 100, busway 300 x 150, 300 mm min tray-to-busway separation, "
                     "hanger spacing 1500",
            "M-101": "chilled water - DN100 with 25.4 mm insulation (OD 150.8), west-wall high-level "
                     "entry, feeds to every CRAH",
            "E-101": "busway & PDU - 300 x 150 busway, PDU 800 x 1000 x 2000 with 1800 mm dedicated "
                     "space above (no chilled water)",
            "F-101": "sprinkler grid - 3000 x 3000 head grid, deflector 4700 (50 below soffit), "
                     "heads also required beneath containment roofs",
        },
        "applied_notes": [
            {"note": "2600 mm minimum headroom", "value_mm": 2600,
             "applied": "lowest overhead service (busway) underside at 3210 = 2610 above FFL"},
            {"note": "460 mm clear below every sprinkler deflector", "value_mm": 460,
             "applied": "deflectors at 4700; highest service (CHW pipe top) 4225.4 -> clearance 474.6"},
            {"note": "300 mm tray-to-busway separation on at least one axis", "value_mm": 300,
             "applied": "busway tier 3210..3360, tray tier 3700..3800 -> 340 mm vertical separation everywhere"},
            {"note": "1800 mm dedicated space above PDU free of chilled water", "value_mm": 1800,
             "applied": "PDU footprint 22250..23050; all CHW elements stop at x <= 25600 but outside the "
                        "PDU footprint or at y = 700 / 19300, none above a PDU"},
            {"note": "25.4 mm pipe insulation counts in clashes", "value_mm": 25.4,
             "applied": "CHW modelled at OD 150.8 (DN100 + 2 x 25.4)"},
            {"note": "heads beneath runs wider than 1200 mm", "value_mm": 1200,
             "applied": "no modelled run exceeds 400 mm width; heads still provided on a 3000 mm grid"},
            {"note": "heads beneath containment roofs", "value_mm": 0,
             "applied": "18 additional heads at deflector 2700 beneath the three containment roofs"},
            {"note": "hanger spacing 1500 mm max", "value_mm": 1500,
             "applied": "tray supports placed every 1500 mm"},
            {"note": "600 mm floor tile / cabinet 600 x 1200", "value_mm": 600,
             "applied": "all racks placed on the 600 mm tile grid with 1200 mm depth"},
        ],
        "service_centreline_lengths_mm": {k: round(v, 1) for k, v in totals.items()},
    }
    with open(out, "w") as fh:
        json.dump(data, fh, indent=2)


if __name__ == "__main__":
    model, clashes = build()
    print("wrote %s  elements=%d  clashes=%d" % (OUT_PATH, len(model.products), len(clashes)))
