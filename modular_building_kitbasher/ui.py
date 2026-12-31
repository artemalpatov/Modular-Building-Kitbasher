import bpy
import random
import math
from mathutils import Vector
from bpy.props import (
    IntProperty, FloatProperty,  BoolProperty, PointerProperty, CollectionProperty
)
from bpy.types import PropertyGroup, Operator, Panel
    

def mesh_poll(self, obj):
    return obj.type == 'MESH'

def curve_poll(seld, obj):
    return obj.type == 'CURVE'

class ModFloorItem(PropertyGroup):
    obj: PointerProperty(
        name="Floor mesh",
        type=bpy.types.Object,
        poll=mesh_poll
    )
            
    
class VIEW3D_PT_modular_panel(Panel):
    bl_space_type = "VIEW_3D"
    bl_region_type = 'UI'
    bl_category = 'ModBuild'
    bl_label = 'Modular Generation'
    
    def draw(self, context):
        layout = self.layout
        
        box = layout.box()
        box.label(text="Modules:", icon='OUTLINER_OB_GROUP_INSTANCE')
        box.prop(context.scene, "mod_ground_floor")
        
        row = box.row()
        row.label(text=f"Middle Floors ({len(context.scene.mod_mid_floors_list)}):")
        row.operator("object.add_floor_variation", text="", icon='ADD')
        
        for idx, item in enumerate(context.scene.mod_mid_floors_list):
            row = box.row(align=True)
            row.prop(item, "obj", text=f"Var {idx+1}")
            op = row.operator("object.remove_floor_variation", text="", icon='REMOVE')
            op.index = idx
        
        box.prop(context.scene, "mod_roof_floor")
        
        box = layout.box()
        box.label(text="Height & Variation:", icon='SORT_ASC')
        row = box.row(align=True)
        row.prop(context.scene, "mod_min_floors")
        row.prop(context.scene, "mod_max_floors")
        row.prop(context.scene, "mod_random_rot")
        
        box = layout.box()
        box.label(text="Spacing & Grid:", icon='GRID')
        box.prop(context.scene, "mod_street")
        sub = box.row(align=True)
        sub.enabled = (context.scene.mod_road_curve is None)
        sub.prop(context.scene, "mod_count_x")
        sub.prop(context.scene, "mod_count_y")
        
        box = layout.box()
        box.label(text="Road Curve:", icon='CURVE_BEZCURVE')
        box.prop(context.scene, "mod_road_curve")
        if context.scene.mod_road_curve:
            box.prop(context.scene, "mod_road_offset")
            box.prop(context.scene, "mod_both_sides")
        
        layout.separator()
        row = layout.row()
        row.scale_y = 1.5
        row.operator("object.build_modular", icon='MOD_ARRAY')
        
        box = layout.box()
        box.label(text="Edit & Export Tools:", icon='TOOL_SETTINGS')
        box.operator("object.make_module_unique", icon='UNLINKED')
        box.operator("object.merge_building_mesh", icon='AUTOMERGE_ON')
        

def register():
    bpy.utils.register_class(ModFloorItem)
    bpy.utils.register_class(VIEW3D_PT_modular_panel)
        
    bpy.types.Scene.mod_ground_floor = PointerProperty(name="Ground", type=bpy.types.Object, poll=mesh_poll)
    bpy.types.Scene.mod_mid_floors_list = CollectionProperty(type=ModFloorItem)
    bpy.types.Scene.mod_roof_floor = PointerProperty(name="Roof", type=bpy.types.Object, poll=mesh_poll)
    bpy.types.Scene.mod_min_floors = IntProperty(name="Min", default=2, min=1, max=100)
    bpy.types.Scene.mod_max_floors = IntProperty(name="Max", default=8, min=1, max=100)
    bpy.types.Scene.mod_random_rot = BoolProperty(name="Random Rotation", default=True)
    bpy.types.Scene.mod_count_x = IntProperty(name="Count X", default=3, min=1, max=50)
    bpy.types.Scene.mod_count_y = IntProperty(name="Count Y", default=3, min=1, max=50)
    bpy.types.Scene.mod_street = FloatProperty(name="Spacing", default=2.0, min=0.0, max=50.0)
    bpy.types.Scene.mod_road_curve = PointerProperty(name="Road Curve", type=bpy.types.Object, poll=curve_poll)
    bpy.types.Scene.mod_road_offset = FloatProperty(name="Side Offset", default=3.0, min=-50.0, max=50.0)
    bpy.types.Scene.mod_both_sides = BoolProperty(name="Both Sides of Road", default=True)

def unregister():
    bpy.utils.unregister_class(VIEW3D_PT_modular_panel)
    bpy.utils.unregister_class(ModFloorItem)
        
    del bpy.types.Scene.mod_ground_floor
    del bpy.types.Scene.mod_mid_floors_list
    del bpy.types.Scene.mod_roof_floor
    del bpy.types.Scene.mod_min_floors
    del bpy.types.Scene.mod_max_floors
    del bpy.types.Scene.mod_random_rot
    del bpy.types.Scene.mod_count_x
    del bpy.types.Scene.mod_count_y
    del bpy.types.Scene.mod_street
    del bpy.types.Scene.mod_road_curve
    del bpy.types.Scene.mod_road_offset
    del bpy.types.Scene.mod_both_sides

    
if __name__ == "__main__":
    register()
            