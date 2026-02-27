import bpy


class RULER_OT_set_units_mm(bpy.types.Operator):
    """Set scene units to millimeters (1 BU = 1 mm)"""
    bl_idname = "ruler.set_units_mm"
    bl_label = "Set Units to Millimeters"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        scene = context.scene
        scene.unit_settings.system = 'METRIC'
        scene.unit_settings.scale_length = 0.001
        scene.unit_settings.length_unit = 'MILLIMETERS'

        self.report({'INFO'}, "Units set to millimeters (1 BU = 1 mm)")
        return {'FINISHED'}


class RULER_OT_apply_scale(bpy.types.Operator):
    """Apply the active object's scale so it becomes (1, 1, 1)"""
    bl_idname = "ruler.apply_scale"
    bl_label = "Apply Object Scale"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return (
            context.active_object is not None
            and context.mode == 'OBJECT'
        )

    def execute(self, context):
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        self.report({'INFO'}, "Object scale applied")
        return {'FINISHED'}


class RULER_OT_check_scale(bpy.types.Operator):
    """Check if the scene and object are set up correctly for 3D printing"""
    bl_idname = "ruler.check_scale"
    bl_label = "Check Scale"
    bl_options = {'REGISTER'}

    @classmethod
    def poll(cls, context):
        return context.active_object is not None

    def execute(self, context):
        scene = context.scene
        obj = context.active_object
        warnings = []

        if scene.unit_settings.system != 'METRIC':
            warnings.append("Unit system is not Metric")

        sl = scene.unit_settings.scale_length
        if abs(sl - 0.001) > 1e-6 and abs(sl - 1.0) > 1e-6:
            warnings.append(f"Unusual scale_length: {sl}")

        s = obj.scale
        if abs(s.x - 1.0) > 1e-4 or abs(s.y - 1.0) > 1e-4 or abs(s.z - 1.0) > 1e-4:
            warnings.append(
                f"Object scale is ({s.x:.3f}, {s.y:.3f}, {s.z:.3f}) — apply scale!"
            )

        if warnings:
            self.report({'WARNING'}, " | ".join(warnings))
        else:
            self.report({'INFO'}, "Scale looks good for 3D printing")
        return {'FINISHED'}
