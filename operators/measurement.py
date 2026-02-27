import bpy
import bmesh
from mathutils import Vector

from ..utils.bmesh_helpers import get_unit_factor_to_mm


class RULER_OT_measure_bbox(bpy.types.Operator):
    """Measure the bounding box of the active object in mm"""
    bl_idname = "ruler.measure_bbox"
    bl_label = "Measure Bounding Box"
    bl_options = {'REGISTER'}

    @classmethod
    def poll(cls, context):
        return context.active_object and context.active_object.type == 'MESH'

    def execute(self, context):
        obj = context.active_object
        props = context.scene.ruler_props
        factor = get_unit_factor_to_mm(context)

        depsgraph = context.evaluated_depsgraph_get()
        obj_eval = obj.evaluated_get(depsgraph)

        corners = [obj.matrix_world @ Vector(c) for c in obj_eval.bound_box]
        xs = [c.x for c in corners]
        ys = [c.y for c in corners]
        zs = [c.z for c in corners]

        props.bbox_x = (max(xs) - min(xs)) * factor
        props.bbox_y = (max(ys) - min(ys)) * factor
        props.bbox_z = (max(zs) - min(zs)) * factor

        self.report(
            {'INFO'},
            f"BBox: {props.bbox_x:.2f} x {props.bbox_y:.2f} x {props.bbox_z:.2f} mm",
        )
        return {'FINISHED'}


class RULER_OT_measure_distance(bpy.types.Operator):
    """Measure the distance between two selected vertices (Edit Mode)"""
    bl_idname = "ruler.measure_distance"
    bl_label = "Measure Distance"
    bl_options = {'REGISTER'}

    @classmethod
    def poll(cls, context):
        return (
            context.active_object
            and context.active_object.type == 'MESH'
            and context.mode == 'EDIT_MESH'
        )

    def execute(self, context):
        obj = context.active_object
        props = context.scene.ruler_props
        factor = get_unit_factor_to_mm(context)

        bm = bmesh.from_edit_mesh(obj.data)
        selected = [v for v in bm.verts if v.select]

        if len(selected) != 2:
            self.report({'WARNING'}, "Select exactly 2 vertices")
            return {'CANCELLED'}

        world = obj.matrix_world
        p1 = world @ selected[0].co
        p2 = world @ selected[1].co
        dist = (p1 - p2).length * factor

        props.vertex_distance = dist
        self.report({'INFO'}, f"Distance: {dist:.4f} mm")
        return {'FINISHED'}


class RULER_OT_measure_edge_length(bpy.types.Operator):
    """Measure the total length of selected edges (Edit Mode)"""
    bl_idname = "ruler.measure_edge_length"
    bl_label = "Measure Edge Length"
    bl_options = {'REGISTER'}

    @classmethod
    def poll(cls, context):
        return (
            context.active_object
            and context.active_object.type == 'MESH'
            and context.mode == 'EDIT_MESH'
        )

    def execute(self, context):
        obj = context.active_object
        props = context.scene.ruler_props
        factor = get_unit_factor_to_mm(context)

        bm = bmesh.from_edit_mesh(obj.data)
        edges = [e for e in bm.edges if e.select]

        if not edges:
            self.report({'WARNING'}, "Select at least one edge")
            return {'CANCELLED'}

        world = obj.matrix_world
        total = 0.0
        for e in edges:
            p1 = world @ e.verts[0].co
            p2 = world @ e.verts[1].co
            total += (p1 - p2).length

        total *= factor
        props.edge_length = total
        self.report({'INFO'}, f"Edge length: {total:.4f} mm ({len(edges)} edges)")
        return {'FINISHED'}


class RULER_OT_measure_angle(bpy.types.Operator):
    """Measure the angle between two selected edges sharing a vertex (Edit Mode)"""
    bl_idname = "ruler.measure_angle"
    bl_label = "Measure Angle"
    bl_options = {'REGISTER'}

    @classmethod
    def poll(cls, context):
        return (
            context.active_object
            and context.active_object.type == 'MESH'
            and context.mode == 'EDIT_MESH'
        )

    def execute(self, context):
        obj = context.active_object
        props = context.scene.ruler_props

        bm = bmesh.from_edit_mesh(obj.data)
        edges = [e for e in bm.edges if e.select]

        if len(edges) != 2:
            self.report({'WARNING'}, "Select exactly 2 edges")
            return {'CANCELLED'}

        # Find shared vertex
        verts_a = set(edges[0].verts)
        verts_b = set(edges[1].verts)
        shared = verts_a & verts_b

        if not shared:
            self.report({'WARNING'}, "Edges must share a vertex")
            return {'CANCELLED'}

        pivot = shared.pop()
        world = obj.matrix_world

        # Direction vectors from shared vertex
        other_a = edges[0].other_vert(pivot)
        other_b = edges[1].other_vert(pivot)

        dir_a = (world @ other_a.co) - (world @ pivot.co)
        dir_b = (world @ other_b.co) - (world @ pivot.co)

        if dir_a.length < 1e-8 or dir_b.length < 1e-8:
            self.report({'WARNING'}, "Degenerate edge (zero length)")
            return {'CANCELLED'}

        angle = dir_a.angle(dir_b)
        props.edge_angle = angle

        from math import degrees
        self.report({'INFO'}, f"Angle: {degrees(angle):.2f} deg")
        return {'FINISHED'}


class RULER_OT_measure_area_volume(bpy.types.Operator):
    """Calculate surface area and volume of the active mesh"""
    bl_idname = "ruler.measure_area_volume"
    bl_label = "Calculate Area & Volume"
    bl_options = {'REGISTER'}

    @classmethod
    def poll(cls, context):
        return context.active_object and context.active_object.type == 'MESH'

    def execute(self, context):
        obj = context.active_object
        props = context.scene.ruler_props
        factor = get_unit_factor_to_mm(context)

        depsgraph = context.evaluated_depsgraph_get()
        obj_eval = obj.evaluated_get(depsgraph)

        bm = bmesh.new()
        bm.from_mesh(obj_eval.to_mesh())
        bm.transform(obj.matrix_world)
        obj_eval.to_mesh_clear()

        bmesh.ops.triangulate(bm, faces=bm.faces[:])

        # Surface area
        area = sum(f.calc_area() for f in bm.faces)
        area_mm2 = area * (factor ** 2)

        # Volume via divergence theorem (signed volume of tetrahedra)
        volume = 0.0
        for f in bm.faces:
            v1, v2, v3 = [v.co for v in f.verts]
            volume += v1.dot(v2.cross(v3)) / 6.0
        volume_mm3 = abs(volume) * (factor ** 3)

        bm.free()

        props.surface_area = area_mm2
        props.volume = volume_mm3

        self.report(
            {'INFO'},
            f"Area: {area_mm2:.2f} mm^2 | Volume: {volume_mm3:.2f} mm^3",
        )
        return {'FINISHED'}
