# Modular Building Kitbasher (Blender Add-on)

A production-oriented Blender Python (`bpy`) add-on for procedural level design and environment assembly. It builds customizable buildings and city blocks from user-created 3D modules using memory-efficient instancing, automatic bounding-box alignment, and spline-based road placement.

![Modular Building Kitbasher Preview](Example1.png)
![Modular Building Kitbasher Preview](Example2.png)

## ✨ Key Features

* **Memory-Efficient Instancing (`Linked Duplicates`):** Spawns modular floors sharing mesh data (`object_data`), keeping scene memory footprint minimal while allowing real-time global edits across all buildings.
* **Dynamic Floor Variations (`+` / `-`):** Add multiple middle-floor variations via a dynamic UI list to randomize building facades per floor.
* **Zero-Setup Bounding Box Alignment:** Automatically computes world-space `bound_box` dimensions and pivot offsets (`matrix_world`) to stack modules of varying heights and unapplied scales seamlessly.
* **Dual Placement Modes:**
  * **Grid Mode:** Generates customizable X/Y city blocks with adjustable street spacing and random 90° building rotations.
  * **Spline Mode (`Bezier Curve`):** Distributes and aligns buildings along curved roads with automatic tangent orientation, adjustable side offsets, and a **Both Sides of Road** toggle.
* **Non-Destructive Customization & Game Export Tools:**
  * **Make Selected Unique:** Unlinks selected floor instances (`Single User`) for localized detailing (damage, props, AC units) without affecting other floors.
  * **Merge Building (For Export):** Joins a modular hierarchy into a single clean mesh ready for export to Unity, Unreal Engine, or Godot.

## 📂 Repository Structure

```text
modular_building_kitbasher/
├── __init__.py      # Add-on metadata (bl_info) and module registration
├── generator.py     # Core placement math, bound_box calculation, spline & export operators
└── ui.py            # N-Panel interface, dynamic CollectionProperty lists, and scene properties
```

## 🚀 Installation

1. Download the latest `modular_building_kitbasher.zip` from the [Releases](../../releases) page.
2. Open Blender (`3.0+` / `4.x` / `5.x`).
3. Go to **Edit → Preferences → Add-ons**.
4. Click **Install...** (or *Install from Disk...*), select `modular_building_kitbasher.zip`, and enable **Object: Modular Building Kitbasher**.

## 🎮 Quick Start Workflow

1. Create your modular kit pieces in Blender (e.g., *Ground Floor*, one or more *Middle Floors*, and a *Roof*).
2. Open the 3D Viewport sidebar (`N`) and go to the **ModBuild** tab.
3. Assign your **Ground** and **Roof** meshes, click **`+`** under **Middle Floors**, and pick your floor variations.
4. Set **Min/Max** floor height and **Spacing** (or pick a **Road Curve** for spline-based placement).
5. Click **Build Block**.
6. *(Optional)* Select any floor and click **Make Selected Unique** to edit it individually, or select a `Building_Root` and click **Merge Building (For Export)** before exporting to `.fbx` / `.glb`.
