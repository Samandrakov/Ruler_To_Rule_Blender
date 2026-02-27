import bpy
import bmesh

from ..utils.bmesh_helpers import bmesh_from_object_evaluated


class RULER_OT_check_integrity(bpy.types.Operator):
    """Analyze the active mesh for common 3D-printing issues"""
    bl_idname = "ruler.check_integrity"
    bl_label = "Check Mesh Integrity"
    bl_options = {'REGISTER'}

    @classmethod
    def poll(cls, context):
        return context.active_object and context.active_object.type == 'MESH'

    def execute(self, context):
        obj = context.active_object
        props = context.scene.ruler_props

        bm = bmesh_from_object_evaluated(context, obj)
        bm.transform(obj.matrix_world)

        # Non-manifold edges
        if props.integrity_non_manifold:
            props.count_non_manifold = sum(
                1 for e in bm.edges if not e.is_manifold
            )
        else:
            props.count_non_manifold = -1

        # Flipped normals — compare with auto-recalculated copy
        if props.integrity_flipped:
            bm_copy = bm.copy()
            bmesh.ops.recalc_face_normals(bm_copy, faces=bm_copy.faces[:])
            flipped = 0
            for f_orig, f_fixed in zip(bm.faces, bm_copy.faces):
                if f_orig.normal.dot(f_fixed.normal) < 0:
                    flipped += 1
            props.count_flipped = flipped
            bm_copy.free()
        else:
            props.count_flipped = -1

        # Zero-area faces
        if props.integrity_zero_area:
            props.count_zero_area = sum(
                1 for f in bm.faces if f.calc_area() < 1e-8
            )
        else:
            props.count_zero_area = -1

        # Loose vertices (not connected to any edges)
        if props.integrity_loose_verts:
            props.count_loose_verts = sum(
                1 for v in bm.verts if not v.link_edges
            )
        else:
            props.count_loose_verts = -1

        bm.free()

        total = sum(
            max(0, c)
            for c in (
                props.count_non_manifold,
                props.count_flipped,
                props.count_zero_area,
                props.count_loose_verts,
            )
        )
        self.report(
            {'WARNING'} if total > 0 else {'INFO'},
            f"Mesh integrity: {total} issue(s) found",
        )
        return {'FINISHED'}


class RULER_OT_select_problematic(bpy.types.Operator):
    """Select problematic geometry elements in Edit Mode"""
    bl_idname = "ruler.select_problematic"
    bl_label = "Select Problematic"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return (
            context.active_object
            and context.active_object.type == 'MESH'
        )

    def execute(self, context):
        obj = context.active_object
        props = context.scene.ruler_props

        # Switch to Edit Mode if needed
        if context.mode != 'EDIT_MESH':
            bpy.ops.object.mode_set(mode='EDIT')

        bm = bmesh.from_edit_mesh(obj.data)

        # Deselect all
        for v in bm.verts:
            v.select = False
        for e in bm.edges:
            e.select = False
        for f in bm.faces:
            f.select = False

        count = 0

        # Non-manifold edges
        if props.integrity_non_manifold:
            for e in bm.edges:
                if not e.is_manifold:
                    e.select = True
                    count += 1

        # Zero-area faces
        if props.integrity_zero_area:
            for f in bm.faces:
                if f.calc_area() < 1e-8:
                    f.select = True
                    count += 1

        # Loose vertices
        if props.integrity_loose_verts:
            for v in bm.verts:
                if not v.link_edges:
                    v.select = True
                    count += 1

        bm.select_flush_mode()
        bmesh.update_edit_mesh(obj.data)

        self.report({'INFO'}, f"Selected {count} problematic elements")
        return {'FINISHED'}


class RULER_OT_auto_fix(bpy.types.Operator):
    """Attempt to automatically fix mesh integrity issues"""
    bl_idname = "ruler.auto_fix"
    bl_label = "Auto-Fix Mesh"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.active_object and context.active_object.type == 'MESH'

    def execute(self, context):
        obj = context.active_object

        # Work in Edit Mode
        if context.mode != 'EDIT_MESH':
            bpy.ops.object.mode_set(mode='EDIT')

        bm = bmesh.from_edit_mesh(obj.data)

        # 1. Remove doubles (merge by distance)
        result = bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.0001)
        merged = len(result.get('verts', []))

        # 2. Delete loose vertices
        loose = [v for v in bm.verts if not v.link_edges]
        if loose:
            bmesh.ops.delete(bm, geom=loose, context='VERTS')
        deleted_loose = len(loose)

        # 3. Dissolve degenerate edges/faces
        bmesh.ops.dissolve_degenerate(bm, dist=0.0001, edges=bm.edges[:])

        # 4. Recalculate normals
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])

        bmesh.update_edit_mesh(obj.data)

        self.report(
            {'INFO'},
            f"Auto-fix: merged {merged} verts, removed {deleted_loose} loose, "
            "dissolved degenerate, recalculated normals",
        )
        return {'FINISHED'}
