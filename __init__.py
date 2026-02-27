bl_info = {
    "name": "Ruler to Rule Them",
    "author": "Ruler Dev",
    "version": (1, 0, 0),
    "blender": (3, 6, 0),
    "location": "View3D > Sidebar > Ruler",
    "description": "Precision modeling toolkit for 3D printing: "
                   "measurements, wall thickness, tolerances, mesh checks, "
                   "overhang analysis, units helper, STL export",
    "category": "Mesh",
}

import bpy

from .properties import RulerProperties

from .operators import (
    RULER_OT_measure_bbox,
    RULER_OT_measure_distance,
    RULER_OT_measure_edge_length,
    RULER_OT_measure_angle,
    RULER_OT_measure_area_volume,
    RULER_OT_check_wall_thickness,
    RULER_OT_clear_wall_colors,
    RULER_OT_apply_tolerance,
    RULER_OT_check_integrity,
    RULER_OT_select_problematic,
    RULER_OT_auto_fix,
    RULER_OT_analyze_overhang,
    RULER_OT_clear_overhang_colors,
    RULER_OT_set_units_mm,
    RULER_OT_apply_scale,
    RULER_OT_check_scale,
    RULER_OT_export_stl,
)

from .panels import (
    RULER_PT_main,
    RULER_PT_measurement,
    RULER_PT_wall_thickness,
    RULER_PT_tolerance,
    RULER_PT_mesh_integrity,
    RULER_PT_overhang,
    RULER_PT_scale_units,
    RULER_PT_stl_export,
)

# Registration order matters: PropertyGroups -> Operators -> Panels
classes = (
    # Properties
    RulerProperties,
    # Operators — Measurement
    RULER_OT_measure_bbox,
    RULER_OT_measure_distance,
    RULER_OT_measure_edge_length,
    RULER_OT_measure_angle,
    RULER_OT_measure_area_volume,
    # Operators — Wall Thickness
    RULER_OT_check_wall_thickness,
    RULER_OT_clear_wall_colors,
    # Operators — Tolerance
    RULER_OT_apply_tolerance,
    # Operators — Mesh Integrity
    RULER_OT_check_integrity,
    RULER_OT_select_problematic,
    RULER_OT_auto_fix,
    # Operators — Overhang
    RULER_OT_analyze_overhang,
    RULER_OT_clear_overhang_colors,
    # Operators — Scale & Units
    RULER_OT_set_units_mm,
    RULER_OT_apply_scale,
    RULER_OT_check_scale,
    # Operators — STL Export
    RULER_OT_export_stl,
    # Panels (must come after operators and properties)
    RULER_PT_main,
    RULER_PT_measurement,
    RULER_PT_wall_thickness,
    RULER_PT_tolerance,
    RULER_PT_mesh_integrity,
    RULER_PT_overhang,
    RULER_PT_scale_units,
    RULER_PT_stl_export,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.ruler_props = bpy.props.PointerProperty(type=RulerProperties)


def unregister():
    del bpy.types.Scene.ruler_props
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
