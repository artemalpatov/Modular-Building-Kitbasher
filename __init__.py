bl_info = {
    "name": "Modular Building Kitbasher",
    "author": "You",
    "version": (2, 0),
    "blender": (3, 0, 0),
    "location": "View3D > N-Panel > ModBuild",
    "description": "Procedural modular building & city generator with instancing, curve placement, and export tools",
    "category": "Object",
}

import bpy

if "bpy" in locals():
    import importlib
    if "generator" in locals():
        importlib.reload(generator)
    if "ui" in locals():
        importlib.reload(ui)

from . import generator
from . import ui

def register():
    generator.register()
    ui.register()

def unregister():
    ui.unregister()
    generator.unregister()

if __name__ == "__main__":
    register()