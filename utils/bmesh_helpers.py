import bmesh
import bpy


def bmesh_from_object_evaluated(context, obj):
    """Create a bmesh from an evaluated (modifier-applied) object."""
    depsgraph = context.evaluated_depsgraph_get()
    obj_eval = obj.evaluated_get(depsgraph)
    bm = bmesh.new()
    bm.from_mesh(obj_eval.to_mesh())
    obj_eval.to_mesh_clear()
    return bm


def ensure_object_mode(context):
    """Switch to Object Mode, return previous mode string."""
    prev = context.mode
    if prev != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    return prev


def restore_mode(prev_mode):
    """Restore a previously saved interaction mode."""
    mode_map = {
        'EDIT_MESH': 'EDIT',
        'SCULPT': 'SCULPT',
        'OBJECT': 'OBJECT',
        'EDIT': 'EDIT',
    }
    target = mode_map.get(prev_mode, 'OBJECT')
    bpy.ops.object.mode_set(mode=target)


def get_unit_factor_to_mm(context):
    """Return the multiplier to convert from Blender internal units to millimeters.

    Blender stores coordinates in metres when scene.unit_settings.scale_length == 1.
    If the user set scale_length to 0.001 (the "1 BU = 1 mm" workflow),
    then 1 BU is already 1 mm and the factor is 1.0.
    """
    scale = context.scene.unit_settings.scale_length
    return scale * 1000.0
