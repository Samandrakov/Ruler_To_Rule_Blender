import bpy
from bpy.props import (
    FloatProperty,
    IntProperty,
    BoolProperty,
    EnumProperty,
    FloatVectorProperty,
)


class RulerProperties(bpy.types.PropertyGroup):
    """All addon properties, registered as scene.ruler_props."""

    # ── Measurement / Ruler ──────────────────────────────────────
    bbox_x: FloatProperty(name="X", default=0.0, precision=3)
    bbox_y: FloatProperty(name="Y", default=0.0, precision=3)
    bbox_z: FloatProperty(name="Z", default=0.0, precision=3)
    vertex_distance: FloatProperty(name="Distance", default=0.0, precision=4)
    edge_length: FloatProperty(name="Edge Length", default=0.0, precision=4)
    edge_angle: FloatProperty(
        name="Angle", default=0.0, precision=2, subtype='ANGLE',
    )
    surface_area: FloatProperty(name="Surface Area", default=0.0, precision=3)
    volume: FloatProperty(name="Volume", default=0.0, precision=3)

    # ── Wall Thickness ───────────────────────────────────────────
    wall_threshold: FloatProperty(
        name="Min Thickness (mm)",
        default=1.0, min=0.01, max=100.0, precision=2,
        description="Minimum wall thickness threshold in mm",
    )

    # ── Tolerance / Fitting ──────────────────────────────────────
    tolerance_preset: EnumProperty(
        name="Preset",
        items=[
            ('TIGHT', "Tight Fit (0.1 mm)", "0.1 mm clearance"),
            ('NORMAL', "Normal Fit (0.2 mm)", "0.2 mm clearance"),
            ('LOOSE', "Loose Fit (0.5 mm)", "0.5 mm clearance"),
            ('CUSTOM', "Custom", "User-defined clearance"),
        ],
        default='NORMAL',
    )
    tolerance_custom: FloatProperty(
        name="Custom Offset (mm)",
        default=0.2, min=-10.0, max=10.0, precision=3,
        description="Custom clearance offset in mm",
    )
    tolerance_direction: EnumProperty(
        name="Direction",
        items=[
            ('OUTWARD', "Outward (Expand)", "Fatten faces outward"),
            ('INWARD', "Inward (Shrink)", "Shrink faces inward"),
        ],
        default='INWARD',
    )

    # ── Mesh Integrity ───────────────────────────────────────────
    integrity_non_manifold: BoolProperty(name="Non-Manifold Edges", default=True)
    integrity_flipped: BoolProperty(name="Flipped Normals", default=True)
    integrity_zero_area: BoolProperty(name="Zero-Area Faces", default=True)
    integrity_loose_verts: BoolProperty(name="Loose Vertices", default=True)

    count_non_manifold: IntProperty(name="Non-Manifold", default=-1)
    count_flipped: IntProperty(name="Flipped", default=-1)
    count_zero_area: IntProperty(name="Zero-Area", default=-1)
    count_loose_verts: IntProperty(name="Loose", default=-1)

    # ── Overhang Analyzer ────────────────────────────────────────
    overhang_angle: FloatProperty(
        name="Overhang Threshold",
        default=0.7854,  # 45 degrees
        min=0.0, max=1.5708,  # 0 – 90 degrees
        precision=1,
        subtype='ANGLE',
        description="Faces steeper than this angle are considered overhangs",
    )
    overhang_color_ok: FloatVectorProperty(
        name="OK Color", subtype='COLOR',
        default=(0.0, 0.8, 0.0, 1.0), size=4, min=0.0, max=1.0,
    )
    overhang_color_warn: FloatVectorProperty(
        name="Overhang Color", subtype='COLOR',
        default=(1.0, 0.0, 0.0, 1.0), size=4, min=0.0, max=1.0,
    )

    # ── STL Export ───────────────────────────────────────────────
    stl_apply_modifiers: BoolProperty(name="Apply Modifiers", default=True)
    stl_check_manifold: BoolProperty(name="Check Manifold", default=True)
    stl_triangulate: BoolProperty(name="Triangulate", default=True)
    stl_selection_only: BoolProperty(name="Selection Only", default=False)
    stl_ascii: BoolProperty(name="ASCII Format", default=False)
