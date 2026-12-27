bl_info = {
    "name": "Modular Building Kitbasher",
    "author": "You",
    "version": (1, 0),
    "blender": (3, 0, 0),
    "location": "View3D > N-Panel > ModBuild",
    "category": "Object",
}

import bpy

class OBJECT_OT_build_modular(bpy.types.Operator):
    bl_idname = "object.build_modular"
    bl_label = "Build Tower"
    bl_options = {'REGISTER', 'UNDO'}
    
    def execute(self,context):
        source_obj = context.scene.mod_mid_floor
        floors = context.scene.mod_floors
        
        if not source_obj:
            self.report({'WARNING'}, "Choose object for floors generation")
            return {'CANCELLED'}
        
        floor_height = source_obj.dimensions.z
        
        col_name = "Generated_Building"
        col = bpy.data.collections.get(col_name)
        if not col:
            col = bpy.data.collections.new(col_name)
            context.scene.collection.children.link(col)
            
        for i in range(floors):
            new_floor = bpy.data.objects.new(name=f"Floor_{i+1}", object_data = source_obj.data)
            
            offset_x = source_obj.dimensions.x + 2.0
            new_floor.location = (
                source_obj.location.x + offset_x, 
                source_obj.location.y, 
                source_obj.location.z + (i * floor_height)
            )
            new_floor.rotation_euler = source_obj.rotation_euler
            
            new_floor.scale = source_obj.scale
            
            col.objects.link(new_floor)
        
        return {'FINISHED'}
    
class VIEW3D_PT_modular_panel(bpy.types.Panel):
    bl_space_type = "VIEW_3D"
    bl_region_type = 'UI'
    bl_category = 'ModBuild'
    bl_label = 'Modular Generation'
    
    def draw(self, context):
        layout = self.layout
        
        layout.prop(context.scene, "mod_mid_floor")
        layout.prop(context.scene, "mod_floors")
        
        layout.separator()
        layout.operator("object.build_modular", icon='MOD_ARRAY')
        

def mesh_poll(self, obj):
    return obj.type == 'MESH'

def register():
    bpy.utils.register_class(OBJECT_OT_build_modular)
    bpy.utils.register_class(VIEW3D_PT_modular_panel)
    
    bpy.types.Scene.mod_mid_floor = bpy.props.PointerProperty(
        name="Floor Module",
        type=bpy.types.Object,
        poll=mesh_poll
    )
    bpy.types.Scene.mod_floors = bpy.props.IntProperty(name="Floors", default=5, min=1, max=100)
    
def unregister():
    bpy.utils.unregister_class(OBJECT_OT_build_modular)
    bpy.utils.unregister_class(VIEW3D_PT_modular_panel)
    del bpy.types.Scene.mod_mid_floor
    del bpy.types.Scene.mod_floors
    
if __name__ == "__main__":
    register()
            