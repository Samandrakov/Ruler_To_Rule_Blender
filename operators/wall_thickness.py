import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from ..utils.bmesh_helpers import get_unit_factor_to_mm, ensure_object_mode, restore_mode
from ..utils.color_helpers import (
    get_or_create_color_layer,
    remove_color_layer,
    set_viewport_vertex_color,
)

LAYER_NAME = "RulerWallThickness"


class RULER_OT_check_wall_thickness(bpy.types.Operator):
    """Check wall thickness by ray-casting inward from each vertex"""
    bl_idname = "ruler.check_wall_thickness"
    bl_label = "Check Wall Thickness"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.active_object and context.active_object.type == 'MESH'

    def execute(self, context):
        obj = context.active_object
        props = context.scene.ruler_props
        factor = get_unit_factor_to_mm(context)
        threshold_bu = props.wall_threshold / factor  # mm -> blender units

        prev_mode = ensure_object_mode(context)

        depsgraph = context.evaluated_depsgraph_get()
        obj_eval = obj.evaluated_get(depsgraph)
        mesh_eval = obj_eval.to_mesh()
        mesh_eval.calc_normals()

        # Build BVH from the evaluated mesh in local space
        bvh = BVHTree.FromObject(obj_eval, depsgraph)

        # Prepare color layer on the original mesh
        color_layer = get_or_create_color_layer(obj.data, LAYER_NAME)

        thin_count = 0
        total_samples = 0

        for poly in obj.data.polygons:
            for loop_idx in poly.loop_indices:
                vert_idx = obj.data.loops[loop_idx].vertex_index

                if vert_idx >= len(mesh_eval.vertices):
                    continue

                vert = mesh_eval.vertices[vert_idx]
                normal = Vector(vert.normal)
                origin = Vector(vert.co) + normal * 0.0001
                direction = -normal

                hit_loc, hit_normal, hit_index, hit_dist = bvh.ray_cast(
                    origin, direction,
                )

                total_samples += 1

                if hit_loc is not None and hit_dist < threshold_bu:
                    color_layer.data[loop_idx].color = (1.0, 0.0, 0.0, 1.0)
                    thin_count += 1
                else:
                    color_layer.data[loop_idx].color = (0.0, 0.8, 0.0, 1.0)

        obj_eval.to_mesh_clear()
        obj.data.update()

        set_viewport_vertex_color(context)
        restore_mode(prev_mode)

        self.report(
            {'WARNING'} if thin_count > 0 else {'INFO'},
            f"Wall thickness: {thin_count}/{total_samples} samples "
            f"below {props.wall_threshold:.2f} mm",
        )
        return {'FINISHED'}


class RULER_OT_clear_wall_colors(bpy.types.Operator):
    """Remove wall thickness vertex color overlay"""
    bl_idname = "ruler.clear_wall_colors"
    bl_label = "Clear Wall Colors"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.active_object and context.active_object.type == 'MESH'

    def execute(self, context):
        remove_color_layer(context.active_object.data, LAYER_NAME)
        self.report({'INFO'}, "Wall thickness colors removed")
        return {'FINISHED'}
