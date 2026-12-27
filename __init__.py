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
        ground_obj = context.scene.mod_ground_floor
        mid_obj = context.scene.mod_mid_floor
        roof_obj = context.scene.mod_roof_floor
        floors = context.scene.mod_floors
        
        if not mid_obj:
            self.report({'WARNING'}, "Choose at least middle floor object for floors generation")
            return {'CANCELLED'}
        
        col_name = "Generated_Building"
        col = bpy.data.collections.get(col_name)
        if not col:
            col = bpy.data.collections.new(col_name)
            context.scene.collection.children.link(col)
            
        start_x = mid_obj.location.x + mid.obj.dimensions.x + 2.0
        start_y = mid_obj.location.y
        current_z = mid_obj.location.z
        
        #Empty parent to move all building
        parent_empty = bpy.data.objects.new("Building_Root", None)
        parent_empty.location = (start_x, start_y, current_z)
        col.objects.link(parent_empty)
        
        def spawn_module(source, name, z_offset):
            new_obj = bpy.data.objects.new(name=name, object_data=source.data)
            new_obj.parent = parent_empty
            new_obj.location = (0, 0, z_offset)
            new_obj.rotation_euler = source.rotation_euler
            new_obj.scale = source.scale
            col.objects.link(new_obj)
            
        local_z = 0.0
        
        if ground_obj:
            spawn_module(ground_obj, "Ground_Floor", local_z)
            local_z += ground_obj.dimensions.z
            
        mid_height = mid_obj.dimensions.z
        for i in range(mid_floors):
            spawn_module(mid_obj, f"Mid_Floor {i+1}", local_z)
            local_z += mid_height
            
        if roof_obj:
            spawn_module(roof_obj, "Roof Top", local_z)
        
        return {'FINISHED'}
    
    
class OBJECT_OT_make_unique(bpy.types.Operator):
    bl_idname = "object.make_module_unique"
    bl_label = "Make Selected Unique"
    bl_description = "Make Selected Floor Unique to Edit It Specially"
    bl_options = {'REGISTER', 'UNDO'}
    
    def execute(self, context):
        count = 0
        for obj in context.selected_objects:
            if obj.type == 'MESH' and obj.data.users > 1:
                obj.data = obj.datacopy()
                count += 1
                
        self.report({'INFO'}, f"Made Unique {count} Modules")
        return {'FINISHED'}
    
    
class VIEW3D_PT_modular_panel(bpy.types.Panel):
    bl_space_type = "VIEW_3D"
    bl_region_type = 'UI'
    bl_category = 'ModBuild'
    bl_label = 'Modular Generation'
    
    def draw(self, context):
        layout = self.layout
        
        box = layout.box()
        box.label(text="Modules:", icon='OUTLINER_OB_GROUP_INSTANCE')
        box.prop(context.scene, "mod_ground_floor")
        box.prop(context.scene, "mod_mid_floor")
        box.prop(context.scene, "mod_roof_floor")
        
        box = layout.box()
        box.label(text="Settings:", icon='PREFERENCES')
        box.prop(context.scene, "mod_floors")
        
        layout.separator()
        row = layout.row()
        row.scale_y = 1.4
        row.operator("object.build_modular", icon='MOD_ARRAY')
        
        layout.separator()
        layout.operator("object.make_module_unique", icon='UNLINKED')
        

def mesh_poll(self, obj):
    return obj.type == 'MESH'

def register():
    bpy.utils.register_class(OBJECT_OT_build_modular)
    bpy.utils.register_class(OBJECT_OT_make_unique)
    bpy.utils.register_class(VIEW3D_PT_modular_panel)
    
    bpy.types.Scene.mod_ground_floor = bpy.props.PointerProperty(
        name="Ground (Base)", type=bpy.types.Object, poll=mesh_poll
    )
    bpy.types.Scene.mod_mid_floor = bpy.props.PointerProperty(
        name="Middle Floor", type=bpy.types.Object, poll=mesh_poll
    )
    bpy.types.Scene.mod_roof_floor = bpy.props.PointerProperty(
        name="Roof (Top)", type=bpy.types.Object, poll=mesh_poll
    )
    bpy.types.Scene.mod_floors = bpy.props.IntProperty(name="Mid Floors", default=4, min=1, max=100)

    
def unregister():
    bpy.utils.unregister_class(OBJECT_OT_build_modular)
    bpy.utils.unregister_class(OBJECT_OT_make_unique)
    bpy.utils.unregister_class(VIEW3D_PT_modular_panel)
    del bpy.types.Scene.mod_ground_floor
    del bpy.types.Scene.mod_mid_floor
    del bpy.types.Scene.mod_roof_floor
    del bpy.types.Scene.mod_floors

    
if __name__ == "__main__":
    register()
            