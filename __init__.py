bl_info = {
    "name": "Modular Building Kitbasher",
    "author": "You",
    "version": (1, 0),
    "blender": (3, 0, 0),
    "location": "View3D > N-Panel > ModBuild",
    "description": "Building and Block Generator with instansing and curve",
    "category": "Object",
}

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
  
    
class OBJECT_OT_add_floor_var(Operator):
    bl_idname = "object.add_floor_variation"
    bl_label = "Add Floor Variation"
    bl_description = "Add Slot for One More Floor"

    def execute(self, context):
        items = context.scene.mod_mid_floors_list
        max_f = context.scene.mod_max_floors
        if len(items) >= max_f:
            self.report({'WARNING'}, f"Maximum Variation Number is {max_f}(Max Floors)")
            return {'CANCELLED'}
        items.add()
        return {'FINISHED'}
    
class OBJECT_OT_remove_floor_var(Operator):
    bl_idname = "object.remove_floor_variation"
    bl_label = "Remove Floor Variation"
    bl_description = "Remove this Floor Variation"
    
    index: IntProperty()
    
    def execute(self, context):
        items = context.scene.mod_mid_floors_list
        if 0 <= self.index < len(items):
            items.remove(self.index)
        return {'FINISHED'}
    


class OBJECT_OT_build_modular(Operator):
    bl_idname = "object.build_modular"
    bl_label = "Build Block"
    bl_options = {'REGISTER', 'UNDO'}
    
    def execute(self,context):
        def get_real_bounds(obj):
            world_corners = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
            
            min_x = min(v.x for v in world_corners)
            max_x = max(v.x for v in world_corners)
            min_y = min(v.y for v in world_corners)
            max_y = max(v.y for v in world_corners)
            min_z = min(v.z for v in world_corners)
            max_z = max(v.z for v in world_corners)
            
            size = Vector((max_x - min_x, max_y - min_y, max_z - min_z))
            
            bottom_center_world =  Vector(((min_x + max_x) / 2, (min_y + max_y) / 2, min_z))
            pivot_offset = bottom_center_world - obj.location
            
            return size, pivot_offset
        
        ground_obj = context.scene.mod_ground_floor
        roof_obj = context.scene.mod_roof_floor
        
        mid_objects = [item.obj for item in context.scene.mod_mid_floors_list if item.obj]
        
        if not mid_objects:
            self.report({'WARNING'}, "Choose at least middle floor object for floors generation")
            return {'CANCELLED'}
        
        min_floors = context.scene.mod_min_floors
        max_floors = context.scene.mod_max_floors
        random_rot = context.scene.mod_random_rot
        
        count_x = context.scene.mod_count_x
        count_y = context.scene.mod_count_y
        street = context.scene.mod_street
        
        road_curve = context.scene.mod_road_curve
        road_offset = context.scene.mod_road_offset
        both_sides = context.scene.mod_both_sides
        
        if min_floors > max_floors:
            min_floors = max_floors
        
        col_name = "Generated_Buildings"
        old_col = bpy.data.collections.get(col_name)
        
        # IF NEED TO ALWAYS DELETE PREVIOUS BLOCK
        #if old_col:
         #   for obj in list(old_col.objects):
          #      bpy.data.objects.remove(obj, do_unlink=True)
           # bpy.data.collections.remove(old_col)
            
        col = bpy.data.collections.new(col_name)
        context.scene.collection.children.link(col)
            
        active_modules = list(set(mid_objects + [obj for obj in (ground_obj, roof_obj) if obj]))
        bounds_data = {obj: get_real_bounds(obj) for obj in active_modules}

        max_dim_x = max(bounds_data[obj][0].x for obj in active_modules)
        max_dim_y = max(bounds_data[obj][0].y for obj in active_modules)

        if random_rot and not road_curve:
            max_side = max(max_dim_x, max_dim_y)
            step_x = max_dim_x + street
            step_y = max_dim_y + street
        else:
            step_x = max_dim_x + street
            step_y = max_dim_y + street
            
        def build_single_tower(location, rot_z, floors_count, b_index):
            #Empty parent to move all building
            parent_empty = bpy.data.objects.new(f"Building_{b_index}_Root", None)
            parent_empty.location = location
            parent_empty.rotation_euler.z = rot_z
            col.objects.link(parent_empty)
            
            def spawn_module(source, name, z_offset):
                size, pivot_offset = bounds_data[source]
                new_obj = bpy.data.objects.new(name=name, object_data=source.data)
                new_obj.parent = parent_empty
                new_obj.location = (-pivot_offset.x, -pivot_offset.y, z_offset - pivot_offset.z)
                new_obj.rotation_euler = source.rotation_euler
                new_obj.scale = source.scale
                col.objects.link(new_obj)
                return size.z
                
            local_z = 0.0
            if ground_obj:
                local_z += spawn_module(ground_obj, f"B{b_index}_Ground", local_z)

            for i in range(floors_count):
                chosen_mid = random.choice(mid_objects)
                local_z += spawn_module(chosen_mid, f"B{b_index}_Mid_{i+1}", local_z)
                
            if roof_obj:
                spawn_module(roof_obj, f"B{b_index}_Roof", local_z)
            
        if road_curve:
            depsgraph = context.evaluated_depsgraph_get()
            eval_obj = road_curve.evaluated_get(depsgraph)
            temp_mesh = eval_obj.to_mesh()
            points = [road_curve.matrix_world @ v.co for v in temp_mesh.vertices]
            eval_obj.to_mesh_clear()
            
            sides = [1, -1] if both_sides else [1]
            building_num = 1
            
            
            for side in sides:
                dist_accum = 0.0
                for i in range(len(points) - 1):
                    p1 = points[i]
                    p2 = points[i + 1]
                    segment = p2 - p1
                    seg_len = segment.length
                    if seg_len == 0:
                        continue
                    
                    direction = segment.normalized()
                    side_normal = Vector((-direction.y, direction.x, 0.0))
                    angle_z = math.atan2(direction.y, direction.x)
                    
                    while dist_accum <= seg_len:
                        spawn_pos = p1 + (direction * dist_accum) + (side_normal * (road_offset * side))
                        rand_floors = random.randint(min_floors, max_floors)
                        
                        base_rot = angle_z if side == 1 else angle_z + math.pi
                        final_rot = base_rot + (random.choice([0, 2]) * math.radians(90) if random_rot else 0.0)
                        
                        build_single_tower(spawn_pos, final_rot, rand_floors, building_num)
                        building_num += 1
                        dist_accum += step_x
                        
                    dist_accum -= seg_len
          
        else:
            ref_obj = mid_objects[0]
            base_x = ref_obj.location.x + step_x + 2.0
            base_y = ref_obj.location.y
            base_z = ref_obj.location.z
        
            building_num = 1
            for x in range(count_x):
                for y in range(count_y):
                    pos = Vector((base_x + (x * step_x), base_y + (y * step_y), base_z))
                    rand_floors = random.randint(min_floors, max_floors)
                    rot_z = random.choice([0, 1, 2, 3]) * math.radians(90) if random_rot else 0.0
                    
                    build_single_tower(pos, rot_z, rand_floors, building_num)
                    building_num += 1
                
        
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
                obj.data = obj.data.copy()
                count += 1
                
        self.report({'INFO'}, f"Made Unique {count} Modules")
        return {'FINISHED'}
    
    
class OBJECT_OT_merge_building(Operator):
    bl_idname = "object.merge_building_mesh"
    bl_label = "Merge Building(For Export)"
    bl_description = "Choose Building_Root or any other floor to merge building into one mesh"
    bl_options = {'REGISTER', 'UNDO'}
    
    def execute(self, context):
        active = context.active_object
        if not active:
            self.report({'WARNING'}, "Choose Building_Root or any other floor!")
            return {'CANCELLED'}
        
        root = active.parent if active.parent else active
        children_meshes = [obj for obj in root.children if obj.type == 'MESH']
        
        if not children_meshes:
            self.report({'WARNING'}, "Choosen Object has no child floors to merge")
            return {'CANCELLED'}
        
        bpy.ops.object.select_all(action='DESELECT')
        for obj in children_meshes:
            if obj.data.users > 1:
                obj.data = obj.data.copy()
            obj.select_set(True)
                
        context.view_layer.objects.active = children_meshes[0]
        
        bpy.ops.object.join()
        merged_obj = context.active_object
        merged_obj.name = f"{root.name}_Merged"
        
        world_mat = merged_obj.matrix_world.copy()
        merged_obj.parent = None
        merged_obj.matrix_world = world_mat
        
        if root.type == 'EMPTY':
            bpt.data.objects.remove(root, do_unlink=True)
            
        self.report({'INFO'}, f"Building merged into: {merged_obj.name}")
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
        

classes = (
ModFloorItem,
OBJECT_OT_add_floor_var,
OBJECT_OT_remove_floor_var,
OBJECT_OT_build_modular,
OBJECT_OT_make_unique,
OBJECT_OT_merge_building,
VIEW3D_PT_modular_panel,
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)
        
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
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
        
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
            