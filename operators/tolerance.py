import bpy
import bmesh

from ..utils.bmesh_helpers import get_unit_factor_to_mm


PRESET_MAP = {
    'TIGHT': 0.1,
    'NORMAL': 0.2,
    'LOOSE': 0.5,
}


class RULER_OT_apply_tolerance(bpy.types.Operator):
    """Apply tolerance offset to selected vertices along their normals (Edit Mode)"""
    bl_idname = "ruler.apply_tolerance"
    bl_label = "Apply Tolerance Offset"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return (
            context.active_object
            and context.active_object.type == 'MESH'
            and context.mode == 'EDIT_MESH'
        )

    def execute(self, context):
        props = context.scene.ruler_props
        factor = get_unit_factor_to_mm(context)

        # Resolve offset in mm
        if props.tolerance_preset == 'CUSTOM':
            offset_mm = props.tolerance_custom
        else:
            offset_mm = PRESET_MAP[props.tolerance_preset]

        # Convert mm -> Blender units
        offset_bu = offset_mm / factor

        if props.tolerance_direction == 'INWARD':
            offset_bu = -abs(offset_bu)
        else:
            offset_bu = abs(offset_bu)

        obj = context.active_object
        bm = bmesh.from_edit_mesh(obj.data)
        bm.normal_update()

        selected = [v for v in bm.verts if v.select]
        if not selected:
            self.report({'WARNING'}, "No vertices selected")
            return {'CANCELLED'}

        for v in selected:
            v.co += v.normal * offset_bu

        bmesh.update_edit_mesh(obj.data)

        direction_label = "inward" if offset_bu < 0 else "outward"
        self.report(
            {'INFO'},
            f"Applied {abs(offset_mm):.3f} mm {direction_label} to {len(selected)} vertices",
        )
        return {'FINISHED'}
