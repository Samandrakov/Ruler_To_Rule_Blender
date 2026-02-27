import bpy
import bmesh

from ..utils.bmesh_helpers import bmesh_from_object_evaluated


class RULER_OT_export_stl(bpy.types.Operator):
    """Export the active mesh to STL with pre-flight checks"""
    bl_idname = "ruler.export_stl"
    bl_label = "Export STL for Printing"
    bl_options = {'REGISTER'}

    filepath: bpy.props.StringProperty(subtype='FILE_PATH')

    def invoke(self, context, event):
        # Default filename from object name
        obj = context.active_object
        if obj:
            self.filepath = obj.name + ".stl"
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}

    @classmethod
    def poll(cls, context):
        return context.active_object and context.active_object.type == 'MESH'

    def execute(self, context):
        props = context.scene.ruler_props
        obj = context.active_object

        # Pre-flight manifold check
        if props.stl_check_manifold:
            bm = bmesh_from_object_evaluated(context, obj)
            non_manifold = sum(1 for e in bm.edges if not e.is_manifold)
            bm.free()
            if non_manifold > 0:
                self.report(
                    {'WARNING'},
                    f"Mesh has {non_manifold} non-manifold edges — "
                    "print may have issues",
                )

        # Determine which exporter is available
        filepath = self.filepath
        if not filepath.lower().endswith('.stl'):
            filepath += '.stl'

        try:
            if hasattr(bpy.ops.wm, 'stl_export'):
                # Blender 4.x new-style exporter
                bpy.ops.wm.stl_export(
                    filepath=filepath,
                    export_selected_objects=props.stl_selection_only,
                    apply_modifiers=props.stl_apply_modifiers,
                    global_scale=1.0,
                    ascii_format=props.stl_ascii,
                )
            elif hasattr(bpy.ops.export_mesh, 'stl'):
                # Blender 3.6 / early 4.x
                bpy.ops.export_mesh.stl(
                    filepath=filepath,
                    use_selection=props.stl_selection_only,
                    use_mesh_modifiers=props.stl_apply_modifiers,
                    global_scale=1.0,
                    ascii=props.stl_ascii,
                    check_existing=True,
                )
            else:
                self.report({'ERROR'}, "No STL exporter found in this Blender version")
                return {'CANCELLED'}
        except Exception as e:
            self.report({'ERROR'}, f"Export failed: {e}")
            return {'CANCELLED'}

        self.report({'INFO'}, f"Exported: {filepath}")
        return {'FINISHED'}
