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

class OBJECT_OT_build_modular(bpy.types.Operator):
    bl_idname = "object.build_modular"
    bl_label = "Build Tower"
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
        mid_obj = context.scene.mod_mid_floor
        roof_obj = context.scene.mod_roof_floor
        
        min_floors = context.scene.mod_min_floors
        max_floors = context.scene.mod_max_floors
        random_rot = context.scene.mod_random_rot
        
        count_x = context.scene.mod_count_x
        count_y = context.scene.mod_count_y
        street = context.scene.mod_street
        
        road_curve = context.scene.mod_road_curve
        road_offset = context.scene.mod_road_offset
        
        if not mid_obj:
            self.report({'WARNING'}, "Choose at least middle floor object for floors generation")
            return {'CANCELLED'}
        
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
            
        active_modules = [obj for obj in (ground_obj, mid_obj, roof_obj) if obj]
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
                
            local_z = 0.0
            if ground_obj:
                spawn_module(ground_obj, f"B{b_index}_Ground", local_z)
                local_z += bounds_data[ground_obj][0].z

            mid_height = bounds_data[mid_obj][0].z
            for i in range(floors_count):
                spawn_module(mid_obj, f"B{b_index}_Mid_{i+1}", local_z)
                local_z += mid_height

            if roof_obj:
                spawn_module(roof_obj, f"B{b_index}_Roof", local_z)
            
        if road_curve:
            depsgraph = context.evaluated_depsgraph_get()
            eval_obj = road_curve.evaluated_get(depsgraph)
            temp_mesh = eval_obj.to_mesh()
            points = [road_curve.matrix_world @ v.co for v in temp_mesh.vertices]
            eval_obj.to_mesh_clear()
            
            dist_accum = 0.0
            building_num = 1
            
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
                    spawn_pos = p1 + (direction * dist_accum) + (side_normal * road_offset)
                    rand_floors = random.randint(min_floors, max_floors)
                    
                    final_rot = angle_z + (random.choice([0, 2]) * math.radians(90) if random_rot else 0.0)
                    
                    build_single_tower(spawn_pos, final_rot, rand_floors, building_num)
                    building_num += 1
                    dist_accum += step_x
                    
                dist_accum -= seg_len
          
        else:
            base_x = mid_obj.location.x + step_x + 2.0
            base_y = mid_obj.location.y
            base_z = mid_obj.location.z
        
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
        box.label(text="Height Variation:", icon='SORT_ASC')
        row = box.row(align=True)
        row.prop(context.scene, "mod_min_floors")
        row.prop(context.scene, "mod_max_floors")
        row.prop(context.scene, "mod_random_rot")
        
        layout.separator()
        box.label(text="Spacing and Grid:", icon='GRID')
        box.prop(context.scene, "mod_street")
        sub = box.row(align=True)
        sub.enabled = (context.scene.mod_road_curve is None)
        row.prop(context.scene, "mod_count_x")
        row.prop(context.scene, "mod_count_y")
        
        box = layout.box()
        box.label(text="Road Curve:", icon='CURVE_BEZCURVE')
        box.prop(context.scene, "mod_road_curve")
        if context.scene.mod_road_curve:
            box.prop(context.scene, "mod_road_offset")
        
        layout.separator()
        row = layout.row()
        row.scale_y = 1.5
        row.operator("object.build_modular", icon='MOD_ARRAY')
        
        layout.separator()
        layout.operator("object.make_module_unique", icon='UNLINKED')
        

def mesh_poll(self, obj):
    return obj.type == 'MESH'

def curve_poll(seld, obj):
    return obj.type == 'CURVE'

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
    bpy.types.Scene.mod_min_floors = bpy.props.IntProperty(name="Min", default=2, min=1, max=100)
    bpy.types.Scene.mod_max_floors = bpy.props.IntProperty(name="Max", default=8, min=1, max=100)
    bpy.types.Scene.mod_random_rot = bpy.props.BoolProperty(name="Random Rotation", default=True)
    bpy.types.Scene.mod_count_x = bpy.props.IntProperty(name="Count X", default=3, min=1, max=50)
    bpy.types.Scene.mod_count_y = bpy.props.IntProperty(name="Count Y", default=3, min=1, max=50)
    bpy.types.Scene.mod_street = bpy.props.FloatProperty(name="Building Spacing", default=2.0, min=0.0, max=50.0)
    bpy.types.Scene.mod_road_curve = bpy.props.PointerProperty(name="Road Curve", type=bpy.types.Object, poll=curve_poll)
    bpy.types.Scene.mod_road_offset = bpy.props.FloatProperty(name="Side Offset", default=3.0, min=-50.0, max=50.0)
    
def unregister():
    bpy.utils.unregister_class(OBJECT_OT_build_modular)
    bpy.utils.unregister_class(OBJECT_OT_make_unique)
    bpy.utils.unregister_class(VIEW3D_PT_modular_panel)
    del bpy.types.Scene.mod_ground_floor
    del bpy.types.Scene.mod_mid_floor
    del bpy.types.Scene.mod_roof_floor
    del bpy.types.Scene.mod_min_floors
    del bpy.types.Scene.mod_max_floors
    del bpy.types.Scene.mod_random_rot
    del bpy.types.Scene.mod_count_x
    del bpy.types.Scene.mod_count_y
    del bpy.types.Scene.mod_street
    del bpy.types.Scene.mod_road_curve
    del bpy.types.Scene.mod_road_offset

    
if __name__ == "__main__":
    register()
            