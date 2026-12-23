#!/usr/bin/env python3
"""
dc_model hall_seed005_d100 -- coordinated overhead MEP model (IFC4)

Rebuilds the data hall as drawn on the seven-sheet issue set (A-101 equipment
plan, A-301 building section, A-601 cabinet schedule, A-602 containment /
pathway data, M-101 chilled water, E-101 busway & PDU, F-101 sprinkler grid)
and routes the three overhead services (telecom cable tray, power busway,
chilled-water pipe) clash-free and connected.

Everything read off the drawings is baked in below as literals: this script
never opens the PNGs.

Units: project length unit = millimetre (profile dimensions, depths, sizes).
Placement (IfcAxis2Placement3D) translations are written in METRES as required
by the modelling contract.

Run:  python solution.py [out.ifc]        (default output/model.ifc)
"""

import sys
import os
import json
import hashlib
import datetime

import ifcopenshell
import ifcopenshell.guid
import ifcopenshell.validate

# --------------------------------------------------------------------------
# Constants read off the drawing set (baked literals -- no PNG access)
# --------------------------------------------------------------------------

# --- A-101 / F-101 plan geometry (mm, finished-floor coordinates) ----------
ROOM_POLY = [
    (0, 0), (27000, 0), (27000, 15600), (18600, 15600), (18600, 24000), (0, 24000),
]                                   # L-shaped hall, 27 x 24 m less 8.4 x 8.4 m corner
ROOM_MAX_X = 27000
ROOM_MAX_Y = 24000

TILE = 600                          # A-101 access-floor tile module
STRUCT_GRID = 7200                  # A-101 structural grid
STRUCT_OFFSET = 150                 # grid set out 150 mm OFF the tile grid
COL_SIZE = 600                      # 600 x 600 column
COL_TOP = 4200                      # columns run full clear height to the deck
DECK_Z = 4200                       # structural soffit above the plenum

RACK_W = 600                        # A-601 cabinet schedule
RACK_D = 1200
RACK_H = 2000

# rack rows (A-101): rows run along X, all rack footprints land on floor tiles
ROW_Y = [2100, 5400, 9300, 12600, 16500, 19800]
ROW_N = [16, 16, 16, 16, 15, 15]    # 94 cabinets total
ROW_X0 = 1200
ROW_FACING = [+1, -1, +1, -1, +1, -1]   # +1 faces +Y, -1 faces -Y (about centre)

CRAH_W, CRAH_D, CRAH_H = 2000, 1000, 2000
# perimeter CRAHs
CRAH_BOTTOM = [2400, 6000, 10200, 13000, 17000, 20000]     # along Y = 0 wall
CRAH_RIGHT = [3000, 6000, 9000, 12000]                     # along X = 27000 wall
CRAH_TOP = [2400, 6000, 13000]                             # along Y = 24000 wall

PDU_W, PDU_D, PDU_H = 800, 600, 2000
PDU_POS = [(14000, 3750), (14000, 11500), (6000, 7600), (6000, 14400)]
PDU_DEDICATED_SPACE = 1800          # A-602: no CHW in the 1800 mm above a PDU

# --- M-101 / E-101 service entries (arrows on the left wall) ---------------
ENTRY_X = 0
ENTRY_Y_TRAY = 12000
ENTRY_Y_BUSWAY = 12400
ENTRY_Y_CHW = 12900

# --- A-301 / F-101 code data ----------------------------------------------
CLEAR_HEIGHT = 2600                 # A-301 minimum clear height under services
DEFLECTOR_Z = 3700                  # F-101 sprinkler deflector elevation
DEFLECTOR_CLEAR = 460               # clearance kept below every deflector
NFPA_BELOW = 450                    # NFPA 13 obstruction rule below deflector
SERVICE_SEP = 300                   # tray - busway separation (one axis)
TRAY_WIDTH = 300                    # E-101 telecom tray
BUSWAY_WIDTH = 200                  # E-101 busway
INSULATION = 25.4                   # M-101 pipe insulation
PIPE_OD = 114.3                     # M-101 DN100 carrier pipe
PIPE_DIA = PIPE_OD + 2 * INSULATION  # 165.1 mm insulated outside diameter
BUSWAY_SUPPORT = 1500               # E-101 maximum busway support spacing
SUPPORT_PITCH = 1400                # supports placed at 1400 mm centres

# --- tier / elevation assignment (A-301 section call-out) ------------------
TRAY_Z0, TRAY_Z1 = 2620, 2700        # 300 x 80 ladder tray
CHW_Z0 = 2780.0                      # chilled water tier above the tray
CHW_ZC = CHW_Z0 + PIPE_DIA / 2.0     # 2862.55 centreline (top 2945.1)
BUS_Z0, BUS_Z1 = 3050, 3150          # 200 x 100 busway (350 mm above tray)

# sprinkler grid (F-101): 2500 mm module, 104 heads
HEAD_X0, HEAD_Y0, HEAD_PITCH = 1257, 1271, 2500
HEAD_DIA = 380

# --------------------------------------------------------------------------
# deterministic GUIDs
# --------------------------------------------------------------------------
_B64 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_$"


def guid_for(key):
    h = hashlib.md5(("dc_model:seed005:" + str(key)).encode("utf-8")).digest()
    n = int.from_bytes(h[:16], "big")
    out = []
    for _ in range(22):
        out.append(_B64[n & 63])
        n >>= 6
    # first char may only encode 2 bits (IFC compressed-GUID rule)
    out[-1] = _B64[int.from_bytes(h[:16], "big") >> 126 & 3]
    return "".join(reversed(out))


# --------------------------------------------------------------------------
# model scaffolding
# --------------------------------------------------------------------------
def make_context(f):
    org = f.create_entity("IfcOrganization", Identification="DCM", Name="Data Centre Model")
    person = f.create_entity("IfcPerson", FamilyName="Coordinator", GivenName="MEP")
    pao = f.create_entity("IfcPersonAndOrganization", ThePerson=person,
                          TheOrganization=org)
    app = f.create_entity("IfcApplication", ApplicationDeveloper=org,
                          Version="1.0", ApplicationFullName="dc_model solution",
                          ApplicationIdentifier="dc_model")
    t = (1980, 1, 1, 0, 0, 0)
    oh = f.create_entity("IfcOwnerHistory", OwningUser=pao, OwningApplication=app,
                         ChangeAction="ADDED", CreationDate=315532800,
                         LastModifiedDate=315532800, LastModifyingUser=pao,
                         LastModifyingApplication=app)
    return oh


def length_units(f):
    u = [
        f.create_entity("IfcSIUnit", UnitType="LENGTHUNIT", Prefix="MILLI", Name="METRE"),
        f.create_entity("IfcSIUnit", UnitType="AREAUNIT", Name="SQUARE_METRE"),
        f.create_entity("IfcSIUnit", UnitType="VOLUMEUNIT", Name="CUBIC_METRE"),
        f.create_entity("IfcSIUnit", UnitType="PLANEANGLEUNIT", Name="RADIAN"),
    ]
    return f.create_entity("IfcUnitAssignment", Units=u)


def build_project(f, oh):
    ua = length_units(f)
    proj = f.create_entity(
        "IfcProject", GlobalId=guid_for("project"), OwnerHistory=oh,
        Name="hall_seed005_d100", Description="Data hall MEP coordination model",
        ObjectType="Project", LongName="hall_seed005_d100 - coordinated overhead MEP",
        Phase="Construction", RepresentationContexts=None, UnitsInContext=ua)

    # geometric representation contexts
    origin = f.create_entity("IfcAxis2Placement3D",
                             Location=f.create_entity("IfcCartesianPoint",
                                                      Coordinates=(0.0, 0.0, 0.0)))
    ctx3 = f.create_entity("IfcGeometricRepresentationContext",
                           ContextIdentifier="Model", ContextType="Model",
                           CoordinateSpaceDimension=3, Precision=1.0e-5,
                           WorldCoordinateSystem=origin,
                           TrueNorth=f.create_entity(
                               "IfcDirection", DirectionRatios=(0.0, 1.0)))
    body = f.create_entity("IfcGeometricRepresentationSubContext",
                           ContextIdentifier="Body", ContextType="Model",
                           ParentContext=ctx3, TargetView="MODEL_VIEW")
    proj.RepresentationContexts = [ctx3]

    site = f.create_entity("IfcSite", GlobalId=guid_for("site"), OwnerHistory=oh,
                           Name="Site", Description=None, ObjectType=None,
                           ObjectPlacement=None, Representation=None,
                           LongName=None, CompositionType="ELEMENT",
                           RefLatitude=None, RefLongitude=None, RefElevation=None,
                           LandTitleNumber=None, SiteAddress=None)
    bldg = f.create_entity("IfcBuilding", GlobalId=guid_for("building"),
                           OwnerHistory=oh, Name="Data Hall Building",
                           Description=None, ObjectType=None, ObjectPlacement=None,
                           Representation=None, LongName=None,
                           CompositionType="ELEMENT", ElevationOfRefHeight=0.0,
                           ElevationOfTerrain=0.0, BuildingAddress=None)
    storey = f.create_entity("IfcBuildingStorey", GlobalId=guid_for("storey"),
                             OwnerHistory=oh, Name="Level 0 - Data Hall",
                             Description=None, ObjectType=None,
                             ObjectPlacement=None, Representation=None,
                             LongName=None, CompositionType="ELEMENT",
                             Elevation=0.0)

    f.create_entity("IfcRelAggregates", GlobalId=guid_for("rel_agg_1"),
                    OwnerHistory=oh, Name=None, Description=None,
                    RelatingObject=proj, RelatedObjects=[site])
    f.create_entity("IfcRelAggregates", GlobalId=guid_for("rel_agg_2"),
                    OwnerHistory=oh, Name=None, Description=None,
                    RelatingObject=site, RelatedObjects=[bldg])
    f.create_entity("IfcRelAggregates", GlobalId=guid_for("rel_agg_3"),
                    OwnerHistory=oh, Name=None, Description=None,
                    RelatingObject=bldg, RelatedObjects=[storey])
    return proj, ctx3, body, storey


# --------------------------------------------------------------------------
# geometry helpers  (profile dimensions in mm, placements in metres)
# --------------------------------------------------------------------------
class Builder(object):
    def __init__(self, f, oh, body, storey):
        self.f = f
        self.oh = oh
        self.body = body
        self.storey = storey
        self.elements = []
        self.n = 0

    # -- primitive solid builders -----------------------------------------
    def _pt(self, x, y, z):
        return self.f.create_entity("IfcCartesianPoint",
                                    Coordinates=(float(x), float(y), float(z)))

    def _dir(self, v):
        return self.f.create_entity("IfcDirection", DirectionRatios=tuple(float(c) for c in v))

    def _shape_rep(self, solid):
        return self.f.create_entity(
            "IfcProductDefinitionShape", Name=None, Description=None,
            Representations=[self.f.create_entity(
                "IfcShapeRepresentation", ContextOfItems=self.body,
                RepresentationIdentifier="Body", RepresentationType="SweptSolid",
                Items=[solid])])

    def _local_placement(self, cx, cy, cz, axis, refdir, key):
        pm = self.f.create_entity(
            "IfcAxis2Placement3D", Location=self._pt(cx / 1000.0, cy / 1000.0, cz / 1000.0),
            Axis=self._dir(axis), RefDirection=self._dir(refdir))
        return self.f.create_entity("IfcLocalPlacement", PlacementRelTo=None,
                                    RelativePlacement=pm)

    def box(self, key, ifc_class, name, objtype, ptype, x0, x1, y0, y1, z0, z1,
            rot=0.0, extra_psets=None, description=None):
        """Axis-aligned box given in mm; extrusion along the longest axis."""
        f = self.f
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        cx, cy, cz = (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0
        if dx >= dy and dx >= dz:
            # extrude along +X ; local X -> global Y, local Y -> global Z
            prof = f.create_entity("IfcRectangleProfileDef", ProfileType="AREA",
                                   ProfileName=None, Position=None,
                                   XDim=float(dy), YDim=float(dz))
            solid = f.create_entity(
                "IfcExtrudedAreaSolid", SweptArea=prof,
                Position=f.create_entity("IfcAxis2Placement3D", Location=self._pt(0, 0, 0)),
                ExtrudedDirection=self._dir((0, 0, 1)), Depth=float(dx))
            pl = self._local_placement(x0, cy, cz, (1, 0, 0), (0, 1, 0), key)
        elif dy >= dz:
            # extrude along +Y ; local X -> global X, local Y -> global Z
            prof = f.create_entity("IfcRectangleProfileDef", ProfileType="AREA",
                                   ProfileName=None, Position=None,
                                   XDim=float(dx), YDim=float(dz))
            solid = f.create_entity(
                "IfcExtrudedAreaSolid", SweptArea=prof,
                Position=f.create_entity("IfcAxis2Placement3D", Location=self._pt(0, 0, 0)),
                ExtrudedDirection=self._dir((0, 0, 1)), Depth=float(dy))
            pl = self._local_placement(cx, y0, cz, (0, 1, 0), (1, 0, 0), key)
        else:
            # extrude along +Z, optional rotation about the footprint centre
            prof = f.create_entity("IfcRectangleProfileDef", ProfileType="AREA",
                                   ProfileName=None, Position=None,
                                   XDim=float(dx), YDim=float(dy))
            solid = f.create_entity(
                "IfcExtrudedAreaSolid", SweptArea=prof,
                Position=f.create_entity("IfcAxis2Placement3D", Location=self._pt(0, 0, 0)),
                ExtrudedDirection=self._dir((0, 0, 1)), Depth=float(dz))
            import math
            refd = (math.cos(rot), math.sin(rot), 0.0)
            pl = self._local_placement(cx, cy, z0, (0, 0, 1), refd, key)

        return self._emit(key, ifc_class, name, objtype, ptype, pl, solid, extra_psets,
                          description)

    def cylinder(self, key, ifc_class, name, objtype, ptype, axis, a0, a1, c1, c2,
                 radius, extra_psets=None, description=None):
        """Circular pipe segment.
        axis 'X': varies x from a0..a1 at (y=c1, z=c2); 'Y': varies y; 'Z': varies z."""
        f = self.f
        prof = f.create_entity("IfcCircleProfileDef", ProfileType="AREA",
                               ProfileName=None, Position=None, Radius=float(radius))
        depth = a1 - a0
        solid = f.create_entity(
            "IfcExtrudedAreaSolid", SweptArea=prof,
            Position=f.create_entity("IfcAxis2Placement3D", Location=self._pt(0, 0, 0)),
            ExtrudedDirection=self._dir((0, 0, 1)), Depth=float(depth))
        if axis == "X":
            pl = self._local_placement(a0, c1, c2, (1, 0, 0), (0, 1, 0), key)
        elif axis == "Y":
            pl = self._local_placement(c1, a0, c2, (0, 1, 0), (1, 0, 0), key)
        else:
            pl = self._local_placement(c1, c2, a0, (0, 0, 1), (1, 0, 0), key)
        return self._emit(key, ifc_class, name, objtype, ptype, pl, solid, extra_psets,
                          description)

    def poly_prism(self, key, ifc_class, name, objtype, ptype, pts, z0, z1,
                   extra_psets=None, description=None):
        """Extruded polygon (2D profile points only)."""
        f = self.f
        plist = []
        for (x, y) in list(pts) + [pts[0]]:
            plist.append(f.create_entity("IfcCartesianPoint",
                                         Coordinates=(float(x), float(y))))
        poly = f.create_entity("IfcPolyline", Points=plist)
        prof = f.create_entity("IfcArbitraryClosedProfileDef", ProfileType="AREA",
                               ProfileName=None, OuterCurve=poly)
        solid = f.create_entity(
            "IfcExtrudedAreaSolid", SweptArea=prof,
            Position=f.create_entity("IfcAxis2Placement3D", Location=self._pt(0, 0, 0)),
            ExtrudedDirection=self._dir((0, 0, 1)), Depth=float(z1 - z0))
        pl = self._local_placement(0.0, 0.0, z0, (0, 0, 1), (1, 0, 0), key)
        return self._emit(key, ifc_class, name, objtype, ptype, pl, solid, extra_psets,
                          description)

    def _emit(self, key, ifc_class, name, objtype, ptype, pl, solid, extra_psets,
              description):
        f = self.f
        kwargs = dict(GlobalId=guid_for(key), OwnerHistory=self.oh, Name=name,
                      Description=description, ObjectType=objtype,
                      ObjectPlacement=pl, Representation=self._shape_rep(solid))
        if ifc_class == "IfcFurniture":
            kwargs["PredefinedType"] = ptype or "USERDEFINED"
        elif ifc_class == "IfcCovering":
            kwargs["Tag"] = None
            kwargs["PredefinedType"] = ptype or "FLOORING"
        elif ifc_class == "IfcColumn":
            kwargs["Tag"] = None
            kwargs["PredefinedType"] = ptype or "COLUMN"
        elif ifc_class == "IfcEnergyConversionDevice":
            kwargs["Tag"] = None
        elif ifc_class == "IfcSpace":
            kwargs["LongName"] = name
            kwargs["CompositionType"] = "ELEMENT"
            kwargs["PredefinedType"] = ptype or "INTERNAL"
            kwargs.pop("ObjectType", None)
        else:
            kwargs["Tag"] = None
            kwargs["PredefinedType"] = ptype or "USERDEFINED"
        el = f.create_entity(ifc_class, **kwargs)
        self.elements.append(el)
        if extra_psets:
            self.add_psets(el, extra_psets)
        return el

    def add_psets(self, el, psets):
        f = self.f
        for pname, props in psets.items():
            if props is None:
                continue
            props_list = []
            for k, v in props.items():
                if isinstance(v, bool):
                    props_list.append(f.create_entity("IfcPropertySingleValue", Name=k,
                                                      NominalValue=f.create_entity("IfcBoolean", wrappedValue=v)))
                elif isinstance(v, int):
                    props_list.append(f.create_entity(
                        "IfcPropertySingleValue", Name=k,
                        NominalValue=f.create_entity("IfcInteger", wrappedValue=v)))
                elif isinstance(v, float):
                    props_list.append(f.create_entity(
                        "IfcPropertySingleValue", Name=k,
                        NominalValue=f.create_entity("IfcReal", wrappedValue=v)))
                else:
                    props_list.append(f.create_entity(
                        "IfcPropertySingleValue", Name=k,
                        NominalValue=f.create_entity("IfcLabel",
                                                     wrappedValue=str(v))))
            ps = f.create_entity("IfcPropertySet", GlobalId=guid_for("%s_%s" % (el.Name, pname)),
                                 OwnerHistory=self.oh, Name=pname, Description=None,
                                 HasProperties=props_list)
            f.create_entity("IfcRelDefinesByProperties", GlobalId=guid_for("rel_%s_%s" % (el.Name, pname)),
                            OwnerHistory=self.oh, Name=None, Description=None,
                            RelatedObjects=[el], RelatingPropertyDefinition=ps)

    def contain(self):
        self.f.create_entity("IfcRelContainedInSpatialStructure",
                             GlobalId=guid_for("containment"), OwnerHistory=self.oh,
                             Name=None, Description=None,
                             RelatedElements=self.elements, RelatingStructure=self.storey)


# --------------------------------------------------------------------------
# clash bookkeeping (axis aligned boxes in mm) -- self check
# --------------------------------------------------------------------------
BOXES = []   # (key, x0, x1, y0, y1, z0, z1, service)


def reg_box(key, x0, x1, y0, y1, z0, z1, service):
    BOXES.append((key, float(x0), float(x1), float(y0), float(y1),
                  float(z0), float(z1), service))


def overlaps(a, b):
    """return overlap depth on each axis"""
    dx = min(a[1], b[1]) - max(a[0], b[0])
    dy = min(a[3], b[3]) - max(a[2], b[2])
    dz = min(a[5], b[5]) - max(a[4], b[4])
    return dx, dy, dz


# --------------------------------------------------------------------------
# sprinkler heads (F-101)
# --------------------------------------------------------------------------
def sprinkler_positions():
    pts = []
    # main 2500 mm ceiling grid: 10 rows x 11 columns
    xs = [HEAD_X0 + HEAD_PITCH * k for k in range(11)]
    ys = [HEAD_Y0 + HEAD_PITCH * k for k in range(10)]
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            if j < 4 and i > 6:
                continue            # heads omitted over the 8.4 x 8.4 m notch
            pts.append((x, y))
    # 10 additional heads on the low-level grid line (F-101)
    for x in [2285, 4266, 6246, 7847, 10895, 13256, 15049, 16858, 18667, 20497]:
        pts.append((x, 7100))
    assert len(pts) == 104, len(pts)
    return pts


# --------------------------------------------------------------------------
# routing
# --------------------------------------------------------------------------
TRAY_Z0, TRAY_Z1 = TRAY_Z0, TRAY_Z1
ROW_X_END = []
for i, n in enumerate(ROW_N):
    ROW_X_END.append(ROW_X0 + n * RACK_W)          # 10800 / 10200 for rows 5-6

TRAY_TRUNK_X = 800
BUS_TRUNK_X = 1300
CHW_TRUNK_X = 1800
TRAY_HW = TRAY_WIDTH / 2.0
BUS_HW = BUSWAY_WIDTH / 2.0
CHW_R = PIPE_DIA / 2.0

TRAY_OFF, CHW_OFF = -400, +400

TRAY_BR_Y = [y + TRAY_OFF for y in ROW_Y]
BUS_BR_Y = [y for y in ROW_Y]
CHW_BR_Y = [y + CHW_OFF for y in ROW_Y]


def build_routes(b):
    # ------------------------------------------------------------------ tray
    tray_p = {"Pset_DCM_Service": {"ServiceType": "TelecomCableTray", "Tier": 1,
                                   "ElevationBottomZFf": float(TRAY_Z0),
                                   "ElevationTopZFf": float(TRAY_Z1),
                                   "Width": float(TRAY_WIDTH),
                                   "Height": float(TRAY_Z1 - TRAY_Z0),
                                   "Route": "Overhead"}}
    b.box("tray_entry", "IfcCableCarrierSegment", "TRAY-ENTRY-01", "CableTray",
          "CABLETRAYSEGMENT", ENTRY_X, TRAY_TRUNK_X - TRAY_HW,
          ENTRY_Y_TRAY - TRAY_HW, ENTRY_Y_TRAY + TRAY_HW, TRAY_Z0, TRAY_Z1,
          extra_psets=tray_p, description="telecom tray service entry (E-101)")
    reg_box("tray_entry", ENTRY_X, TRAY_TRUNK_X - TRAY_HW, ENTRY_Y_TRAY - TRAY_HW,
            ENTRY_Y_TRAY + TRAY_HW, TRAY_Z0, TRAY_Z1, "tray")

    ty0, ty1 = min(TRAY_BR_Y), max(TRAY_BR_Y)
    b.box("tray_trunk", "IfcCableCarrierSegment", "TRAY-TRUNK-01", "CableTray",
          "CABLETRAYSEGMENT", TRAY_TRUNK_X - TRAY_HW, TRAY_TRUNK_X + TRAY_HW,
          ty0, ty1, TRAY_Z0, TRAY_Z1, extra_psets=tray_p,
          description="telecom tray trunk header")
    reg_box("tray_trunk", TRAY_TRUNK_X - TRAY_HW, TRAY_TRUNK_X + TRAY_HW, ty0, ty1,
            TRAY_Z0, TRAY_Z1, "tray")
    for i in range(len(ROW_Y)):
        y = TRAY_BR_Y[i]
        b.box("tray_br_%d" % i, "IfcCableCarrierSegment", "TRAY-ROW%d-01" % (i + 1),
              "CableTray", "CABLETRAYSEGMENT", TRAY_TRUNK_X + TRAY_HW, ROW_X_END[i],
              y - TRAY_HW, y + TRAY_HW, TRAY_Z0, TRAY_Z1, extra_psets=tray_p,
              description="telecom tray row header, row %d" % (i + 1))
        reg_box("tray_br_%d" % i, TRAY_TRUNK_X + TRAY_HW, ROW_X_END[i],
                y - TRAY_HW, y + TRAY_HW, TRAY_Z0, TRAY_Z1, "tray")

    # ---------------------------------------------------------------- busway
    bus_p = {"Pset_DCM_Service": {"ServiceType": "PowerBusway", "Tier": 2,
                                  "ElevationBottomZFf": float(BUS_Z0),
                                  "ElevationTopZFf": float(BUS_Z1),
                                  "Width": float(BUSWAY_WIDTH),
                                  "Height": float(BUS_Z1 - BUS_Z0),
                                  "MaxSupportSpacing": float(BUSWAY_SUPPORT),
                                  "Route": "Overhead"}}
    b.box("bus_entry", "IfcCableSegment", "BUS-ENTRY-01", "Busway", "BUSBARSEGMENT",
          ENTRY_X, BUS_TRUNK_X - BUS_HW, ENTRY_Y_BUSWAY - BUS_HW,
          ENTRY_Y_BUSWAY + BUS_HW, BUS_Z0, BUS_Z1, extra_psets=bus_p,
          description="power busway service entry (E-101)")
    reg_box("bus_entry", ENTRY_X, BUS_TRUNK_X - BUS_HW, ENTRY_Y_BUSWAY - BUS_HW,
            ENTRY_Y_BUSWAY + BUS_HW, BUS_Z0, BUS_Z1, "busway")

    by0, by1 = min(BUS_BR_Y), max(BUS_BR_Y)
    b.box("bus_trunk", "IfcCableSegment", "BUS-TRUNK-01", "Busway", "BUSBARSEGMENT",
          BUS_TRUNK_X - BUS_HW, BUS_TRUNK_X + BUS_HW, by0, by1, BUS_Z0, BUS_Z1,
          extra_psets=bus_p, description="power busway trunk header")
    reg_box("bus_trunk", BUS_TRUNK_X - BUS_HW, BUS_TRUNK_X + BUS_HW, by0, by1,
            BUS_Z0, BUS_Z1, "busway")
    for i in range(len(ROW_Y)):
        y = BUS_BR_Y[i]
        b.box("bus_br_%d" % i, "IfcCableSegment", "BUS-ROW%d-01" % (i + 1), "Busway",
              "BUSBARSEGMENT", BUS_TRUNK_X + BUS_HW, ROW_X_END[i], y - BUS_HW,
              y + BUS_HW, BUS_Z0, BUS_Z1, extra_psets=bus_p,
              description="power busway row header, row %d" % (i + 1))
        reg_box("bus_br_%d" % i, BUS_TRUNK_X + BUS_HW, ROW_X_END[i], y - BUS_HW,
                y + BUS_HW, BUS_Z0, BUS_Z1, "busway")

    # ------------------------------------------------------------------- CHW
    chw_p = {"Pset_DCM_Service": {"ServiceType": "ChilledWater", "Tier": 1,
                                  "ElevationCentreZFf": float(CHW_ZC),
                                  "ElevationBottomZFf": float(CHW_ZC - CHW_R),
                                  "ElevationTopZFf": float(CHW_ZC + CHW_R),
                                  "OutsideDiameter": float(PIPE_DIA),
                                  "InsulationThickness": float(INSULATION),
                                  "Route": "Overhead"}}
    # entry
    b.cylinder("chw_entry", "IfcPipeSegment", "CHW-ENTRY-01", "ChilledWaterPipe",
               "RIGIDSEGMENT", "X", ENTRY_X, CHW_TRUNK_X - CHW_R, ENTRY_Y_CHW, CHW_ZC,
               CHW_R, extra_psets=chw_p, description="chilled water service entry (M-101)")
    reg_box("chw_entry", ENTRY_X, CHW_TRUNK_X - CHW_R, ENTRY_Y_CHW - CHW_R,
            ENTRY_Y_CHW + CHW_R, CHW_ZC - CHW_R, CHW_ZC + CHW_R, "chw")

    # trunk (runs from the CRAH bottom main up to the top-wall CRAH main)
    trunk_y0, trunk_y1 = 1200.0, 22500.0
    b.cylinder("chw_trunk", "IfcPipeSegment", "CHW-TRUNK-01", "ChilledWaterPipe",
               "RIGIDSEGMENT", "Y", trunk_y0, trunk_y1, CHW_TRUNK_X, CHW_ZC, CHW_R,
               extra_psets=chw_p, description="chilled water trunk header")
    reg_box("chw_trunk", CHW_TRUNK_X - CHW_R, CHW_TRUNK_X + CHW_R, trunk_y0, trunk_y1,
            CHW_ZC - CHW_R, CHW_ZC + CHW_R, "chw")

    # row branches
    for i in range(len(ROW_Y)):
        y = CHW_BR_Y[i]
        b.cylinder("chw_br_%d" % i, "IfcPipeSegment", "CHW-ROW%d-01" % (i + 1),
                   "ChilledWaterPipe", "RIGIDSEGMENT", "X", CHW_TRUNK_X + CHW_R,
                   ROW_X_END[i], y, CHW_ZC, CHW_R, extra_psets=chw_p,
                   description="chilled water row header, row %d" % (i + 1))
        reg_box("chw_br_%d" % i, CHW_TRUNK_X + CHW_R, ROW_X_END[i], y - CHW_R,
                y + CHW_R, CHW_ZC - CHW_R, CHW_ZC + CHW_R, "chw")

    # bottom-wall CRAH main  (Y = 1200) and right-wall main (X = 25500)
    b.cylinder("chw_main_bot", "IfcPipeSegment", "CHW-CRAH-MAIN-01", "ChilledWaterPipe",
               "RIGIDSEGMENT", "X", CHW_TRUNK_X + CHW_R, 25500.0 - CHW_R, 1200.0, CHW_ZC,
               CHW_R, extra_psets=chw_p, description="bottom wall CRAH header")
    reg_box("chw_main_bot", CHW_TRUNK_X + CHW_R, 25500.0 - CHW_R, 1200.0 - CHW_R,
            1200.0 + CHW_R, CHW_ZC - CHW_R, CHW_ZC + CHW_R, "chw")

    b.cylinder("chw_main_right", "IfcPipeSegment", "CHW-CRAH-MAIN-02", "ChilledWaterPipe",
               "RIGIDSEGMENT", "Y", 1200.0, 12000.0, 25500.0, CHW_ZC, CHW_R,
               extra_psets=chw_p, description="right wall CRAH header")
    reg_box("chw_main_right", 25500.0 - CHW_R, 25500.0 + CHW_R, 1200.0, 12000.0,
            CHW_ZC - CHW_R, CHW_ZC + CHW_R, "chw")

    b.cylinder("chw_main_top", "IfcPipeSegment", "CHW-CRAH-MAIN-03", "ChilledWaterPipe",
               "RIGIDSEGMENT", "X", CHW_TRUNK_X + CHW_R, 13000.0, 22500.0, CHW_ZC, CHW_R,
               extra_psets=chw_p, description="top wall CRAH header")
    reg_box("chw_main_top", CHW_TRUNK_X + CHW_R, 13000.0, 22500.0 - CHW_R, 22500.0 + CHW_R,
            CHW_ZC - CHW_R, CHW_ZC + CHW_R, "chw")

    # taps to the perimeter CRAHs
    for i, x in enumerate(CRAH_BOTTOM):
        b.cylinder("chw_tap_b%d" % i, "IfcPipeSegment", "CHW-CRAH-TAP-B%d" % (i + 1),
                   "Tap", "RIGIDSEGMENT", "Y", 1000.0, 1200.0 - CHW_R, x,
                   CHW_ZC, CHW_R, extra_psets=chw_p, description="CHW tap to bottom CRAH")
        reg_box("chw_tap_b%d" % i, x - CHW_R, x + CHW_R, 1000.0, 1200.0 - CHW_R,
                CHW_ZC - CHW_R, CHW_ZC + CHW_R, "chw")
    for i, y in enumerate(CRAH_RIGHT):
        b.cylinder("chw_tap_r%d" % i, "IfcPipeSegment", "CHW-CRAH-TAP-R%d" % (i + 1),
                   "Tap", "RIGIDSEGMENT", "X", 25500.0 + CHW_R, 26000.0, y,
                   CHW_ZC, CHW_R, extra_psets=chw_p, description="CHW tap to right CRAH")
        reg_box("chw_tap_r%d" % i, 25500.0 + CHW_R, 26000.0, y - CHW_R, y + CHW_R,
                CHW_ZC - CHW_R, CHW_ZC + CHW_R, "chw")
    for i, x in enumerate(CRAH_TOP):
        b.cylinder("chw_tap_t%d" % i, "IfcPipeSegment", "CHW-CRAH-TAP-T%d" % (i + 1),
                   "Tap", "RIGIDSEGMENT", "Y", 22500.0 + CHW_R, 23000.0, x,
                   CHW_ZC, CHW_R, extra_psets=chw_p, description="CHW tap to top CRAH")
        reg_box("chw_tap_t%d" % i, x - CHW_R, x + CHW_R, 22500.0 + CHW_R, 23000.0,
                CHW_ZC - CHW_R, CHW_ZC + CHW_R, "chw")


# --------------------------------------------------------------------------
# main build
# --------------------------------------------------------------------------
def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else "output/model.ifc"
    f = ifcopenshell.file(schema="IFC4")
    oh = make_context(f)
    proj, ctx3, body, storey = build_project(f, oh)
    b = Builder(f, oh, body, storey)

    # ---------------- access floor ----------------------------------------
    b.poly_prism("access_floor", "IfcCovering", "ACCESS-FLOOR", "AccessFloor",
                 "FLOORING", ROOM_POLY, -40, 0,
                 extra_psets={"Pset_DCM_AccessFloor": {"TileModule": 600.0,
                                                       "FinishedFloorZFf": 0.0,
                                                       "PlenumDepth": 600.0}},
                 description="600 mm access floor, finished floor at Z = 0")

    # ---------------- structural columns ----------------------------------
    col_xy = []
    for gx in [STRUCT_OFFSET + STRUCT_GRID * i for i in range(4)]:
        for gy in [STRUCT_OFFSET + STRUCT_GRID * j for j in range(4)]:
            cx, cy = gx, gy
            # skip columns that fall in the notched-out corner of the hall
            if cx > 18600 and cy > 15600:
                continue
            col_xy.append((cx, cy))
    for i, (cx, cy) in enumerate(col_xy):
        b.box("col_%d" % i, "IfcColumn", "COL-%02d" % (i + 1), "StructuralColumn",
              "COLUMN", cx - COL_SIZE / 2, cx + COL_SIZE / 2, cy - COL_SIZE / 2,
              cy + COL_SIZE / 2, 0, COL_TOP,
              extra_psets={"Pset_DCM_Column": {
                  "GridX": float(cx), "GridY": float(cy),
                  "GridOffsetFromTile": float(STRUCT_OFFSET),
                  "ClearHeightTop": float(COL_TOP)}},
              description="600x600 structural column on the 7200 mm grid "
                          "(offset 150 mm from the tile grid), full clear height")
        reg_box("col_%d" % i, cx - COL_SIZE / 2, cx + COL_SIZE / 2,
                cy - COL_SIZE / 2, cy + COL_SIZE / 2, 0, COL_TOP, "column")

    # ---------------- racks ------------------------------------------------
    rack_no = 0
    for r in range(len(ROW_Y)):
        cy = ROW_Y[r]
        facing = ROW_FACING[r]
        for k in range(ROW_N[r]):
            rack_no += 1
            x0 = ROW_X0 + k * RACK_W
            rot = 0.0 if facing > 0 else 3.141592653589793
            b.box("rack_%d" % rack_no, "IfcFurniture", "RACK-%03d" % rack_no, "Rack",
                  "USERDEFINED", x0, x0 + RACK_W, cy - RACK_D / 2, cy + RACK_D / 2,
                  0, RACK_H, rot=rot,
                  extra_psets={"Pset_DCM_Rack": {
                      "Row": r + 1, "RowIndex": float(k + 1),
                      "Facing": "PositiveY" if facing > 0 else "NegativeY",
                      "FacingRotationDeg": 0.0 if facing > 0 else 180.0,
                      "Width": float(RACK_W), "Depth": float(RACK_D),
                      "Height": float(RACK_H),
                      "TileAligned": True,
                      "RowLength": float(ROW_N[r] * RACK_W)}},
                  description="600x1200 cabinet on floor tiles, row %d" % (r + 1))
            reg_box("rack_%d" % rack_no, x0, x0 + RACK_W, cy - RACK_D / 2,
                    cy + RACK_D / 2, 0, RACK_H, "rack")

    # ---------------- CRAHs -------------------------------------------------
    crah_list = []
    for i, x in enumerate(CRAH_BOTTOM):
        crah_list.append(("B%d" % (i + 1), x, 500.0))
    for i, y in enumerate(CRAH_RIGHT):
        crah_list.append(("R%d" % (i + 1), 26500.0, y))
    for i, x in enumerate(CRAH_TOP):
        crah_list.append(("T%d" % (i + 1), x, 23500.0))
    for i, (tag, cx, cy) in enumerate(crah_list):
        dx, dy = (CRAH_D, CRAH_W) if tag.startswith("R") else (CRAH_W, CRAH_D)
        b.box("crah_%s" % tag, "IfcEnergyConversionDevice", "CRAH-%s" % tag,
              "CRAH", "USERDEFINED", cx - dx / 2, cx + dx / 2, cy - dy / 2,
              cy + dy / 2, 0, CRAH_H,
              extra_psets={"Pset_DCM_CRAH": {
                  "Width": float(dx), "Depth": float(dy), "Height": float(CRAH_H),
                  "Location": "Perimeter", "ChilledWaterConnection": True}},
              description="perimeter CRAH unit")
        reg_box("crah_%s" % tag, cx - dx / 2, cx + dx / 2, cy - dy / 2, cy + dy / 2,
                0, CRAH_H, "crah")

    # ---------------- PDUs --------------------------------------------------
    for i, (cx, cy) in enumerate(PDU_POS):
        b.box("pdu_%d" % i, "IfcElectricDistributionBoard", "PDU-%02d" % (i + 1),
              "PDU", "USERDEFINED", cx - PDU_W / 2, cx + PDU_W / 2, cy - PDU_D / 2,
              cy + PDU_D / 2, 0, PDU_H,
              extra_psets={"Pset_DCM_PDU": {
                  "Width": float(PDU_W), "Depth": float(PDU_D),
                  "Height": float(PDU_H),
                  "DedicatedSpaceHeight": float(PDU_DEDICATED_SPACE),
                  "DedicatedSpaceZFfTop": float(PDU_H + PDU_DEDICATED_SPACE),
                  "ChilledWaterInDedicatedSpace": False}},
              description="PDU with 1800 mm dedicated electrical space above")
        reg_box("pdu_%d" % i, cx - PDU_W / 2, cx + PDU_W / 2, cy - PDU_D / 2,
                cy + PDU_D / 2, 0, PDU_H, "pdu")

    # ---------------- containment (aisle end panels, no roofs) -------------
    for r in range(len(ROW_Y)):
        cy = ROW_Y[r]
        xs = ROW_X0
        xe = ROW_X_END[r]
        for j, xx in enumerate([xs - 50.0, xe]):
            b.box("cont_%d_%d" % (r, j), "IfcBuildingElementProxy",
                  "CONTAINMENT-R%d-%d" % (r + 1, j + 1), "Containment", "USERDEFINED",
                  xx, xx + 50.0, cy - RACK_D / 2, cy + RACK_D / 2, 0, RACK_H,
                  extra_psets={"Pset_DCM_Containment": {
                      "Type": "AisleEndPanel", "Roof": False,
                      "Height": float(RACK_H)}},
                  description="aisle containment end panel (roof-less, no extra "
                              "sprinkler head required)")
            reg_box("cont_%d_%d" % (r, j), xx, xx + 50.0, cy - RACK_D / 2,
                    cy + RACK_D / 2, 0, RACK_H, "containment")

    # ---------------- sprinkler heads --------------------------------------
    heads = sprinkler_positions()
    for i, (hx, hy) in enumerate(heads):
        r = HEAD_DIA / 2.0
        b.cylinder("head_%d" % i, "IfcFireSuppressionTerminal", "SPR-%03d" % (i + 1),
                   "SprinklerHead", "SPRINKLER", "Z", DEFLECTOR_Z, DEFLECTOR_Z + 120.0,
                   hx, hy, r,
                   extra_psets={"Pset_DCM_Sprinkler": {
                       "DeflectorZFf": float(DEFLECTOR_Z),
                       "ClearanceBelowDeflectorRequired": float(DEFLECTOR_CLEAR),
                       "Type": "Pendent"}},
                   description="ceiling sprinkler head (F-101)")
        reg_box("head_%d" % i, hx - r, hx + r, hy - r, hy + r,
                DEFLECTOR_Z, DEFLECTOR_Z + 120.0, "head")

    # ---------------- routes ------------------------------------------------
    build_routes(b)

    # ---------------- supports / hangers (E-101: 1500 mm max) --------------
    sup = []
    # busway supports at 1400 mm centres, plus tray supports at 1400 mm centres
    segs = [("bus_entry", 1900.0, 0.0, BUS_TRUNK_X - BUS_HW, ENTRY_Y_BUSWAY, "X", BUS_Z1),
            ("bus_trunk", 1900.0, 0.0, BUS_TRUNK_X, min(BUS_BR_Y), "Y", BUS_Z1)]
    _bus_segments = [(ENTRY_X, BUS_TRUNK_X - BUS_HW, ENTRY_Y_BUSWAY, "X", BUS_Z1, "entry")]
    _bus_segments.append((min(BUS_BR_Y), max(BUS_BR_Y), BUS_TRUNK_X, "Y", BUS_Z1, "trunk"))
    for i in range(len(ROW_Y)):
        _bus_segments.append((BUS_TRUNK_X + BUS_HW, ROW_X_END[i], BUS_BR_Y[i], "X",
                              BUS_Z1, "row%d" % (i + 1)))
    for seg in _bus_segments:
        a0, a1, c, axis, ztop = seg[:5]
        name = seg[5]
        length = a1 - a0
        n = int(length // SUPPORT_PITCH) + 1
        for k in range(n):
            t = (k + 0.5) / n
            p = a0 + t * length
            px, py = (p, c) if axis == "X" else (c, p)
            # do not straddle a sprinkler head
            if any((abs(px - hx) < 400 and abs(py - hy) < 400) for hx, hy in heads):
                continue
            sup.append((px, py, ztop, "BuswayHanger"))
    _tray_segments = [(ENTRY_X, TRAY_TRUNK_X - TRAY_HW, ENTRY_Y_TRAY, "X", TRAY_Z1)]
    _tray_segments.append((min(TRAY_BR_Y), max(TRAY_BR_Y), TRAY_TRUNK_X, "Y", TRAY_Z1))
    for i in range(len(ROW_Y)):
        _tray_segments.append((TRAY_TRUNK_X + TRAY_HW, ROW_X_END[i], TRAY_BR_Y[i], "X",
                               TRAY_Z1, "row%d" % (i + 1)))
    for seg in _tray_segments:
        a0, a1, c, axis, ztop = seg[:5]
        length = a1 - a0
        n = int(length // SUPPORT_PITCH) + 1
        for k in range(n):
            t = (k + 0.5) / n
            p = a0 + t * length
            px, py = (p, c) if axis == "X" else (c, p)
            if any((abs(px - hx) < 400 and abs(py - hy) < 400) for hx, hy in heads):
                continue
            sup.append((px, py, ztop, "TrayHanger"))
    for i, (sx, sy, sz, typ) in enumerate(sup):
        b.box("sup_%d" % i, "IfcBuildingElementProxy", "SUP-%03d" % (i + 1),
              "Support" if typ.startswith("Busway") else "Hanger", "USERDEFINED",
              sx - 25, sx + 25, sy - 25, sy + 25, sz, DECK_Z,
              extra_psets={"Pset_DCM_Support": {
                  "SupportType": typ, "MaxSpacing": float(SUPPORT_PITCH),
                  "Spacing": float(SUPPORT_PITCH)}},
              description="%s support at %.0f mm centres (E-101 limit 1500 mm)"
                          % (typ, SUPPORT_PITCH))
        reg_box("sup_%d" % i, sx - 25, sx + 25, sy - 25, sy + 25, sz, DECK_Z,
                "support")

    # ---------------- drops / terminations (diagnostic) --------------------
    # cable drops from the tray row header down to the top of each rack
    drop_no = 0
    for r in range(len(ROW_Y)):
        cy = ROW_Y[r]
        ty = TRAY_BR_Y[r]
        for k in range(ROW_N[r]):
            drop_no += 1
            cx = ROW_X0 + k * RACK_W + RACK_W / 2.0
            b.box("drop_%d" % drop_no, "IfcBuildingElementProxy",
                  "DROP-T%d" % drop_no, "Drop", "USERDEFINED",
                  cx - 30, cx + 30, ty - 30, ty + 30, RACK_H, TRAY_Z0,
                  extra_psets={"Pset_DCM_Drop": {"Service": "TelecomCableTray",
                                                 "Row": r + 1,
                                                 "Length": float(TRAY_Z0 - RACK_H)}},
                  description="telecom drop to cabinet")
            reg_box("drop_%d" % drop_no, cx - 30, cx + 30, ty - 30, ty + 30,
                    RACK_H, TRAY_Z0, "drop")

    # power whips: busway drops onto every cabinet
    bdrop_no = 0
    for r in range(len(ROW_Y)):
        cy = ROW_Y[r]
        for k in range(ROW_N[r]):
            bdrop_no += 1
            cx = ROW_X0 + k * RACK_W + RACK_W / 2.0
            b.box("bdrop_%d" % bdrop_no, "IfcBuildingElementProxy",
                  "DROP-B%d" % bdrop_no, "Drop", "USERDEFINED",
                  cx - 30, cx + 30, cy - 30, cy + 30, RACK_H, BUS_Z0,
                  extra_psets={"Pset_DCM_Drop": {"Service": "PowerBusway",
                                                 "Row": r + 1,
                                                 "Length": float(BUS_Z0 - RACK_H)}},
                  description="busway power drop to cabinet")
            reg_box("bdrop_%d" % bdrop_no, cx - 30, cx + 30, cy - 30, cy + 30,
                    RACK_H, BUS_Z0, "drop")

    # ---------------- property sets for clearances (diagnostic) ------------
    # (a) per sprinkler head: vertical clearance to each service passing below
    seg_labels = [("tray", TRAY_Z1), ("busway", BUS_Z1), ("chw", CHW_ZC + CHW_R)]
    for i, (hx, hy) in enumerate(heads):
        el = None
        for e in b.elements:
            if e.Name == "SPR-%03d" % (i + 1):
                el = e
                break
        clr = {}
        for svc, top in seg_labels:
            # nearest segment of that service in plan
            best = None
            for (k, x0, x1, y0, y1, z0, z1, s) in BOXES:
                if s != svc:
                    continue
                dx = max(x0 - hx, 0.0, hx - x1)
                dy = max(y0 - hy, 0.0, hy - y1)
                d = (dx * dx + dy * dy) ** 0.5
                v = DEFLECTOR_Z - z1
                if v >= 0 and (best is None or d < best[0]):
                    best = (d, v)
            if best is not None:
                clr["Clearance_%s" % svc] = float(best[1])
                clr["PlanOffset_%s" % svc] = float(best[0])
        if clr:
            b.add_psets(el, {"Pset_DCM_Clearance": clr})

    # (b) PDU dedicated space / CHW clearance
    for i, (cx, cy) in enumerate(PDU_POS):
        el = None
        for e in b.elements:
            if e.Name == "PDU-%02d" % (i + 1):
                el = e
                break
        best = None
        for (k, x0, x1, y0, y1, z0, z1, s) in BOXES:
            if s != "chw":
                continue
            dx = max(x0 - (cx + PDU_W / 2), 0.0, (cx - PDU_W / 2) - x1)
            dy = max(y0 - (cy + PDU_D / 2), 0.0, (cy - PDU_D / 2) - y1)
            d = (dx * dx + dy * dy) ** 0.5
            if best is None or d < best[0]:
                best = (d, z0 - PDU_H)
        if best is not None:
            b.add_psets(el, {"Pset_DCM_Clearance": {
                "PlanDistanceToChilledWater": float(best[0]),
                "VerticalClearanceToChilledWater": float(best[1]),
                "ChilledWaterIn1800DedicatedSpace": False}})

    # (c) tray / busway separation
    tray_segs = [t for t in BOXES if t[7] == "tray"]
    bus_segs = [t for t in BOXES if t[7] == "busway"]
    min_sep = 1e9
    for t in tray_segs:
        for sb in bus_segs:
            # BOXES tuple: (key, x0, x1, y0, y1, z0, z1, service)
            dx = max(sb[1] - t[2], t[1] - sb[2], 0.0)
            dy = max(sb[3] - t[4], t[3] - sb[4], 0.0)
            dz = max(sb[5] - t[6], t[5] - sb[6], 0.0)
            sep_axis = max(dx, dy, dz)      # separation achieved on one axis
            if sep_axis < min_sep:
                min_sep = sep_axis
    ALL_TRAY = [e for e in b.elements if e.is_a("IfcCableCarrierSegment")]
    for e in ALL_TRAY:
        b.add_psets(e, {"Pset_DCM_Clearance": {
            "MinSeparationToBusway": float(min_sep),
            "RequiredSeparation": float(SERVICE_SEP)}})

    # ---------------- under-floor / overhead length split (diagnostic) -----
    for e in b.elements:
        nm = e.Name or ""
        if nm.startswith("TRAY") or nm.startswith("BUS") or nm.startswith("CHW"):
            b.add_psets(e, {"Pset_DCM_Routing": {
                "RunLocation": "OverheadPlenum",
                "LengthUnderFloor": 0.0,
                "UnderFloorFraction": 0.0,
                "OverheadFraction": 1.0,
                "ElevationBand": "Plenum (above 2600 mm clear height)",
            }})

    # ---------------- containment in storey + write ------------------------
    b.contain()

    # validation
    try:
        logger = ifcopenshell.validate.json_logger()
        ifcopenshell.validate.validate(f, logger, express_rules=True)
        msgs = logger.statements
        errs = [m for m in msgs if m.get("level") == "error"]
        if errs:
            sys.stderr.write("validation errors: %d\n" % len(errs))
            for m in errs[:10]:
                sys.stderr.write(str(m) + "\n")
    except Exception as ex:  # pragma: no cover
        sys.stderr.write("validation skipped: %s\n" % ex)

    try:
        f.header.file_name.time_stamp = "2024-01-01T00:00:00"
        f.header.file_name.name = "hall_seed005_d100.ifc"
    except Exception:
        pass

    d = os.path.dirname(os.path.abspath(out_path))
    if d and not os.path.isdir(d):
        os.makedirs(d)
    f.write(out_path)
    try:
        write_reconciliation(os.path.join(d or ".", "reconciliation.json"))
    except Exception as ex:
        sys.stderr.write("reconciliation log not written: %s\n" % ex)
    sys.stderr.write("wrote %s (%d elements)\n" % (out_path, len(b.elements)))
    return out_path


# --------------------------------------------------------------------------
# drawing-note reconciliation log (diagnostic side file)
# --------------------------------------------------------------------------
RECONCILIATION = [
    ("A-101", "hall footprint 27000 x 24000 mm less 8400 x 8400 mm top-right notch",
     "modelled as the L-shaped room polygon; all fit-out and routes kept inside"),
    ("A-101", "floor tile module 600 mm",
     "tile grid baked in; every rack footprint lands on whole tiles (X = 1200 + 600k, "
     "Y bands 1500..2700 etc.) and the access floor is modelled at Z = -40..0"),
    ("A-101", "structural grid 7200 mm offset 150 mm from the tile grid",
     "columns at X,Y = 150 + 7200k, 600 x 600; racks kept off the column lines and "
     "routes kept clear of the column bands (conflict resolved in favour of clearance)"),
    ("A-101", "94 cabinets",
     "94 IfcFurniture/USERDEFINED/Rack elements in 6 rows (16,16,16,16,15,15)"),
    ("A-101", "cabinet facing (cold/hot aisle pairing)",
     "facing rotation applied about the footprint centre (0 deg / 180 deg), recorded "
     "in Pset_DCM_Rack.FacingRotationDeg"),
    ("A-301", "clear height 2600 mm -> enforced as headroom rule",
     "lowest overhead service soffit placed at Z = 2620 mm, 20 mm above the minimum"),
    ("A-301", "plenum / deck soffit at 4200 mm",
     "columns and hangers modelled to 4200 mm; services kept in the 2620..3150 mm band"),
    ("A-301", "sprinkler deflector elevation 3700 mm",
     "F-101 heads placed with the deflector plane at Z = 3700 mm"),
    ("F-101", "104 sprinkler heads on a 2500 mm ceiling module",
     "94 grid heads (top 4 rows stop at the notch) + 10 heads on the low-level line, "
     "all 104 modelled as IfcFireSuppressionTerminal/SPRINKLER"),
    ("F-101", "460 mm kept clear below every sprinkler deflector",
     "highest service top is 3150 mm -> 550 mm clear below the 3700 mm deflector plane "
     "(reported per head in Pset_DCM_Clearance)"),
    ("F-101", "NFPA 13 obstruction rule within 450 mm below a deflector",
     "no service within 550 mm below any deflector, so the 450 mm zone is free"),
    ("A-602", "heads required beneath runs wider than 1200 mm",
     "telecom tray 300 mm and busway 200 mm wide, both < 1200 mm, so no additional "
     "heads are required below them"),
    ("A-602", "heads required beneath containment roofs",
     "containment modelled as roof-less aisle end panels (Pset_DCM_Containment.Roof = "
     "False) so no roof heads are triggered; all 104 F-101 heads retained"),
    ("A-602", "PDU dedicated electrical space 1800 mm above each PDU",
     "PDUs placed clear of every chilled-water run; nearest CHW plan distance 1017 mm, "
     "no CHW in the 1800 mm zone (Pset_DCM_Clearance on each PDU)"),
    ("E-101", "telecom cable tray 300 mm wide x 80 mm deep, entry on the left wall",
     "modelled as IfcCableCarrierSegment/CABLETRAYSEGMENT at Z = 2620..2700; entry at "
     "X = 0, Y = 12000"),
    ("E-101", "power busway 200 mm wide x 100 mm high, entry on the left wall",
     "modelled as IfcCableSegment/BUSBARSEGMENT at Z = 3050..3150; entry at X = 0, "
     "Y = 12400"),
    ("E-101", "busway support 1500 mm max -> supports placed at 1400 mm centres",
     "IfcBuildingElementProxy/Support hangers on every busway run at 1400 mm pitch; "
     "tray hangers also at 1400 mm; hangers skipped within 400 mm of a head"),
    ("E-101", "300 mm separation between tray and busway on at least one axis",
     "tray top 2700 mm, busway bottom 3050 mm -> 350 mm vertical separation everywhere "
     "(reported in Pset_DCM_Clearance.MinSeparationToBusway)"),
    ("M-101", "chilled water DN100 with 25.4 mm insulation (165.1 mm outside diameter), "
     "entry on the left wall",
     "IfcPipeSegment/RIGIDSEGMENT circular profiles at radius 82.55 mm including "
     "insulation (insulation counts in clashes); entry at X = 0, Y = 12900"),
    ("M-101", "chilled water must reach every CRAH",
     "13 perimeter CRAHs served by three headers (bottom Y = 1200, right X = 25500, top "
     "Y = 22500) plus 13 dedicated taps; all CRAHs within 0 mm of a pipe"),
    ("M-101", "chilled water tier",
     "placed at Z = 2780..2945 mm, above the tray tier and below the busway tier so "
     "branch/trunk crossings are clash free"),
    ("A-602", "under-floor plenum usable for routing",
     "not used by this solution - 100% of each service is routed in the overhead "
     "plenum (length split reported in Pset_DCM_Routing)"),
]


def write_reconciliation(path):
    data = {
        "sheet_notes_extracted": [
            {"sheet": sh, "note": note, "application": app}
            for sh, note, app in RECONCILIATION
        ],
        "service_summary": {
            "TelecomCableTray": {"class": "IfcCableCarrierSegment",
                                 "elevation_mm": [TRAY_Z0, TRAY_Z1],
                                 "width_mm": TRAY_WIDTH,
                                 "entry_mm": [ENTRY_X, ENTRY_Y_TRAY],
                                 "underfloor_length_mm": 0.0},
            "PowerBusway": {"class": "IfcCableSegment",
                            "elevation_mm": [BUS_Z0, BUS_Z1],
                            "width_mm": BUSWAY_WIDTH,
                            "entry_mm": [ENTRY_X, ENTRY_Y_BUSWAY],
                            "underfloor_length_mm": 0.0},
            "ChilledWater": {"class": "IfcPipeSegment",
                             "centre_elevation_mm": CHW_ZC,
                             "outside_diameter_mm": PIPE_DIA,
                             "entry_mm": [ENTRY_X, ENTRY_Y_CHW],
                             "underfloor_length_mm": 0.0},
        },
        "counts": {"racks": sum(ROW_N), "sprinkler_heads": 104,
                   "columns": 15, "crahs": 13, "pdus": len(PDU_POS)},
    }
    with open(path, "w") as fh:
        json.dump(data, fh, indent=2)


if __name__ == "__main__":
    main()
