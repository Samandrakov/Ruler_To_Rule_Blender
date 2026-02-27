import bpy


def get_or_create_color_layer(mesh, name):
    """Create or get a vertex-color attribute layer.

    Compatible with Blender 3.6 (mesh.vertex_colors)
    and Blender 4.0+ (mesh.color_attributes).
    """
    if bpy.app.version >= (4, 0, 0):
        layer = mesh.color_attributes.get(name)
        if layer is None:
            layer = mesh.color_attributes.new(
                name=name,
                type='BYTE_COLOR',
                domain='CORNER',
            )
        return layer
    else:
        layer = mesh.vertex_colors.get(name)
        if layer is None:
            layer = mesh.vertex_colors.new(name=name)
        return layer


def remove_color_layer(mesh, name):
    """Remove a vertex-color attribute layer by name."""
    if bpy.app.version >= (4, 0, 0):
        layer = mesh.color_attributes.get(name)
        if layer is not None:
            mesh.color_attributes.remove(layer)
    else:
        layer = mesh.vertex_colors.get(name)
        if layer is not None:
            mesh.vertex_colors.remove(layer)


def set_viewport_vertex_color(context):
    """Switch the active viewport shading to show vertex colors."""
    for area in context.screen.areas:
        if area.type == 'VIEW_3D':
            for space in area.spaces:
                if space.type == 'VIEW_3D':
                    space.shading.type = 'SOLID'
                    space.shading.color_type = 'VERTEX'
                    return True
    return False
