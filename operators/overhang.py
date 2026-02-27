import bpy
from math import pi
from mathutils import Vector

from ..utils.bmesh_helpers import ensure_object_mode, restore_mode
from ..utils.color_helpers import (
    get_or_create_color_layer,
    remove_color_layer,
    set_viewport_vertex_color,
)

LAYER_NAME = "RulerOverhang"


class RULER_OT_analyze_overhang(bpy.types.Operator):
    """Color faces by overhang angle relative to the print bed (Z-up)"""
    bl_idname = "ruler.analyze_overhang"
    bl_label = "Analyze Overhangs"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.active_object and context.active_object.type == 'MESH'

    def execute(self, context):
        obj = context.active_object
        props = context.scene.ruler_props
        mesh = obj.data
        threshold = props.overhang_angle  # radians

        prev_mode = ensure_object_mode(context)

        mesh.calc_normals()
        color_layer = get_or_create_color_layer(mesh, LAYER_NAME)

        z_up = Vector((0.0, 0.0, 1.0))
        color_ok = tuple(props.overhang_color_ok)
        color_warn = tuple(props.overhang_color_warn)
        overhang_count = 0

        for poly in mesh.polygons:
            # Transform normal to world space (rotation only)
            world_normal = obj.matrix_world.to_3x3() @ poly.normal
            world_normal.normalize()

            angle_from_up = world_normal.angle(z_up)
            # Overhang = face pointing significantly downward
            # angle_from_up > (pi - threshold) means the face normal is
            # within `threshold` radians of pointing straight down
            angle_from_down = pi - angle_from_up

            if angle_from_down < threshold:
                # Gradient: more red for worse overhangs
                t = 1.0 - (angle_from_down / threshold) if threshold > 0 else 1.0
                t = max(0.0, min(1.0, t))
                color = (
                    color_ok[0] * (1 - t) + color_warn[0] * t,
                    color_ok[1] * (1 - t) + color_warn[1] * t,
                    color_ok[2] * (1 - t) + color_warn[2] * t,
                    1.0,
                )
                overhang_count += 1
            else:
                color = color_ok

            for loop_idx in poly.loop_indices:
                color_layer.data[loop_idx].color = color

        mesh.update()
        set_viewport_vertex_color(context)
        restore_mode(prev_mode)

        from math import degrees
        self.report(
            {'INFO'},
            f"Overhangs: {overhang_count} faces beyond {degrees(threshold):.0f} deg",
        )
        return {'FINISHED'}


class RULER_OT_clear_overhang_colors(bpy.types.Operator):
    """Remove the overhang vertex color overlay"""
    bl_idname = "ruler.clear_overhang_colors"
    bl_label = "Clear Overhang Colors"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.active_object and context.active_object.type == 'MESH'

    def execute(self, context):
        remove_color_layer(context.active_object.data, LAYER_NAME)
        self.report({'INFO'}, "Overhang colors removed")
        return {'FINISHED'}
