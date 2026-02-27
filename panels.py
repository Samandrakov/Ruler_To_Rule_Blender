import bpy
from math import degrees


# ─────────────────────────────────────────────────────────────────────
#  Parent panel (tab header)
# ─────────────────────────────────────────────────────────────────────

class RULER_PT_main(bpy.types.Panel):
    bl_label = "Ruler to Rule Them"
    bl_idname = "RULER_PT_main"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ruler"

    def draw(self, context):
        self.layout.label(text="3D Print Precision Tools", icon='MODIFIER')


# ─────────────────────────────────────────────────────────────────────
#  1. Measurement / Ruler
# ─────────────────────────────────────────────────────────────────────

class RULER_PT_measurement(bpy.types.Panel):
    bl_label = "Measurement / Ruler"
    bl_idname = "RULER_PT_measurement"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ruler"
    bl_parent_id = "RULER_PT_main"
    bl_options = {'DEFAULT_CLOSED'}

    @classmethod
    def poll(cls, context):
        return context.active_object and context.active_object.type == 'MESH'

    def draw(self, context):
        layout = self.layout
        props = context.scene.ruler_props

        # Bounding Box
        box = layout.box()
        box.label(text="Bounding Box (mm):", icon='SHADING_BBOX')
        row = box.row(align=True)
        row.prop(props, "bbox_x", text="X")
        row.prop(props, "bbox_y", text="Y")
        row.prop(props, "bbox_z", text="Z")
        box.operator("ruler.measure_bbox", icon='VIEW_ORTHO')

        # Vertex Distance
        box = layout.box()
        box.label(text="Vertex Distance:", icon='DRIVER_DISTANCE')
        box.prop(props, "vertex_distance", text="mm")
        box.operator("ruler.measure_distance", icon='EMPTY_AXIS')

        # Edge & Angle
        box = layout.box()
        box.label(text="Edge / Angle:", icon='MOD_EDGESPLIT')
        row = box.row(align=True)
        row.prop(props, "edge_length", text="Length (mm)")
        row = box.row(align=True)
        row.prop(props, "edge_angle", text="Angle")
        row = box.row(align=True)
        row.operator("ruler.measure_edge_length", text="Edge Length")
        row.operator("ruler.measure_angle", text="Angle")

        # Area & Volume
        box = layout.box()
        box.label(text="Area & Volume:", icon='MESH_CUBE')
        col = box.column(align=True)
        col.prop(props, "surface_area", text="Area (mm\u00b2)")
        col.prop(props, "volume", text="Volume (mm\u00b3)")
        box.operator("ruler.measure_area_volume", icon='FILE_REFRESH')


# ─────────────────────────────────────────────────────────────────────
#  2. Wall Thickness Checker
# ─────────────────────────────────────────────────────────────────────

class RULER_PT_wall_thickness(bpy.types.Panel):
    bl_label = "Wall Thickness"
    bl_idname = "RULER_PT_wall_thickness"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ruler"
    bl_parent_id = "RULER_PT_main"
    bl_options = {'DEFAULT_CLOSED'}

    @classmethod
    def poll(cls, context):
        return context.active_object and context.active_object.type == 'MESH'

    def draw(self, context):
        layout = self.layout
        props = context.scene.ruler_props

        layout.prop(props, "wall_threshold")
        row = layout.row(align=True)
        row.operator("ruler.check_wall_thickness", icon='META_CUBE')
        row.operator("ruler.clear_wall_colors", text="", icon='X')

        layout.label(text="Tip: set Viewport Shading > Color to Vertex", icon='INFO')


# ─────────────────────────────────────────────────────────────────────
#  3. Tolerance / Fitting
# ─────────────────────────────────────────────────────────────────────

class RULER_PT_tolerance(bpy.types.Panel):
    bl_label = "Tolerance / Fitting"
    bl_idname = "RULER_PT_tolerance"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ruler"
    bl_parent_id = "RULER_PT_main"
    bl_options = {'DEFAULT_CLOSED'}

    @classmethod
    def poll(cls, context):
        return context.active_object and context.active_object.type == 'MESH'

    def draw(self, context):
        layout = self.layout
        props = context.scene.ruler_props

        layout.prop(props, "tolerance_preset")
        if props.tolerance_preset == 'CUSTOM':
            layout.prop(props, "tolerance_custom")
        layout.prop(props, "tolerance_direction", expand=True)
        layout.operator("ruler.apply_tolerance", icon='MOD_SHRINKWRAP')

        if context.mode != 'EDIT_MESH':
            layout.label(text="Switch to Edit Mode to use", icon='ERROR')


# ─────────────────────────────────────────────────────────────────────
#  4. Mesh Integrity Checker
# ─────────────────────────────────────────────────────────────────────

class RULER_PT_mesh_integrity(bpy.types.Panel):
    bl_label = "Mesh Integrity"
    bl_idname = "RULER_PT_mesh_integrity"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ruler"
    bl_parent_id = "RULER_PT_main"
    bl_options = {'DEFAULT_CLOSED'}

    @classmethod
    def poll(cls, context):
        return context.active_object and context.active_object.type == 'MESH'

    def draw(self, context):
        layout = self.layout
        props = context.scene.ruler_props

        # Check toggles
        col = layout.column(align=True)
        col.prop(props, "integrity_non_manifold")
        col.prop(props, "integrity_flipped")
        col.prop(props, "integrity_zero_area")
        col.prop(props, "integrity_loose_verts")

        layout.operator("ruler.check_integrity", icon='VIEWZOOM')

        # Results
        if props.count_non_manifold >= 0:
            box = layout.box()
            box.label(text="Results:", icon='OUTLINER_DATA_MESH')

            def _result_row(box, label, count):
                row = box.row()
                icon = 'CHECKMARK' if count == 0 else 'ERROR'
                row.label(text=f"{label}: {count}", icon=icon)

            if props.count_non_manifold >= 0:
                _result_row(box, "Non-Manifold Edges", props.count_non_manifold)
            if props.count_flipped >= 0:
                _result_row(box, "Flipped Normals", props.count_flipped)
            if props.count_zero_area >= 0:
                _result_row(box, "Zero-Area Faces", props.count_zero_area)
            if props.count_loose_verts >= 0:
                _result_row(box, "Loose Vertices", props.count_loose_verts)

        # Action buttons
        row = layout.row(align=True)
        row.operator("ruler.select_problematic", icon='RESTRICT_SELECT_OFF')
        row.operator("ruler.auto_fix", icon='BRUSH_DATA')


# ─────────────────────────────────────────────────────────────────────
#  5. Overhang Analyzer
# ─────────────────────────────────────────────────────────────────────

class RULER_PT_overhang(bpy.types.Panel):
    bl_label = "Overhang Analyzer"
    bl_idname = "RULER_PT_overhang"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ruler"
    bl_parent_id = "RULER_PT_main"
    bl_options = {'DEFAULT_CLOSED'}

    @classmethod
    def poll(cls, context):
        return context.active_object and context.active_object.type == 'MESH'

    def draw(self, context):
        layout = self.layout
        props = context.scene.ruler_props

        layout.prop(props, "overhang_angle")
        row = layout.row(align=True)
        row.prop(props, "overhang_color_ok", text="OK")
        row.prop(props, "overhang_color_warn", text="Warn")

        row = layout.row(align=True)
        row.operator("ruler.analyze_overhang", icon='NORMALS_FACE')
        row.operator("ruler.clear_overhang_colors", text="", icon='X')

        layout.label(text="Tip: set Viewport Shading > Color to Vertex", icon='INFO')


# ─────────────────────────────────────────────────────────────────────
#  6. Scale & Units
# ─────────────────────────────────────────────────────────────────────

class RULER_PT_scale_units(bpy.types.Panel):
    bl_label = "Scale & Units"
    bl_idname = "RULER_PT_scale_units"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ruler"
    bl_parent_id = "RULER_PT_main"
    bl_options = {'DEFAULT_CLOSED'}

    def draw(self, context):
        layout = self.layout
        scene = context.scene
        obj = context.active_object

        # Current settings
        box = layout.box()
        box.label(text="Scene Units:", icon='SCENE_DATA')
        box.label(text=f"System: {scene.unit_settings.system}")
        box.label(text=f"Scale: {scene.unit_settings.scale_length}")
        box.label(text=f"Length: {scene.unit_settings.length_unit}")

        if obj:
            s = obj.scale
            box = layout.box()
            box.label(text="Object Scale:", icon='OBJECT_DATA')
            row = box.row()
            row.label(text=f"X: {s.x:.3f}")
            row.label(text=f"Y: {s.y:.3f}")
            row.label(text=f"Z: {s.z:.3f}")
            if abs(s.x - 1) > 1e-4 or abs(s.y - 1) > 1e-4 or abs(s.z - 1) > 1e-4:
                box.label(text="Scale is not (1, 1, 1)!", icon='ERROR')

        row = layout.row(align=True)
        row.operator("ruler.set_units_mm", icon='DRIVER_DISTANCE')
        row.operator("ruler.check_scale", icon='VIEWZOOM')

        if obj and context.mode == 'OBJECT':
            layout.operator("ruler.apply_scale", icon='OBJECT_DATA')


# ─────────────────────────────────────────────────────────────────────
#  7. STL Export Helper
# ─────────────────────────────────────────────────────────────────────

class RULER_PT_stl_export(bpy.types.Panel):
    bl_label = "STL Export"
    bl_idname = "RULER_PT_stl_export"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ruler"
    bl_parent_id = "RULER_PT_main"
    bl_options = {'DEFAULT_CLOSED'}

    @classmethod
    def poll(cls, context):
        return context.active_object and context.active_object.type == 'MESH'

    def draw(self, context):
        layout = self.layout
        props = context.scene.ruler_props

        col = layout.column(align=True)
        col.prop(props, "stl_apply_modifiers")
        col.prop(props, "stl_check_manifold")
        col.prop(props, "stl_triangulate")
        col.prop(props, "stl_selection_only")
        col.prop(props, "stl_ascii")

        layout.separator()
        layout.operator("ruler.export_stl", icon='EXPORT')
