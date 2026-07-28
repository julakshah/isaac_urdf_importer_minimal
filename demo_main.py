#!/usr/bin/env python3
"""Create the robot through the python API

SETUP Isaac INTERNAL rclpy
export ROS_DISTRO=humble
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/<username>/isaacsim/exts/isaacsim.ros2.core/humble/lib

"""
import os
import time
import math

URDF_PATH = "/home/<username>/isaac_urdf_importer_minimal/carter/urdf/carter.urdf"
USD_OUTPUT_DIR = "/home/<username>/isaac_urdf_importer_minimal/carter/usd/"
TEST_USD_PATH = "/home/<username>/isaac_urdf_importer_minimal/SimpleRobot.usda"
FRESH_IMPORT = True

### LOGGING ###
LOG_FILE = os.environ.get("LOG_FILE", "/tmp/urdf_issue.log")

def log(msg: str) -> None:
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    with open(LOG_FILE, "a") as f:
        f.write(line + "\n")

log("\n\n##### LOGGER SETUP. FRESH RUN BEGINNING #####\n")

###############

from isaacsim import SimulationApp

log("Imported SimulationApp")

simulation_app = SimulationApp({
    "headless": False,
    #"limit_cpu_threads": 22,
    "extra_args": [
        "--app/installSignalHandlers",
        ],
    })
log("SimulationApp constructed")

import carb.settings
carb.settings.get_settings().set_bool("/omni/graph/core/debug", True)
carb.settings.get_settings().set_int("/omni/log/verbosity", 3)

import omni.kit.app
import omni.usd

ext_manager = omni.kit.app.get_app().get_extension_manager()

required_extensions = [
        #     "omni.graph.core",
        #     "omni.graph.action",
        #     "isaacsim.core.nodes",
        #     "isaacsim.sensors.physics",
    "isaacsim.ros2.bridge",
]

for ext_name in required_extensions:
    if not ext_manager.is_extension_enabled(ext_name):
        ext_manager.set_extension_enabled_immediate(ext_name, True)
        log(f"Extension {ext_name} loaded")


# Primary stage libs
import isaacsim.core.experimental.utils.app as app_utils
import isaacsim.core.experimental.utils.stage as stage_utils
from isaacsim.core.utils.stage import get_current_stage
from isaacsim.core.rendering_manager import RenderingManager
from isaacsim.core.simulation_manager import SimulationManager 
from isaacsim.core.experimental.materials import PhysicsMaterial
from isaacsim.asset.importer.urdf.impl import URDFImporter, URDFImporterConfig

def log_prim_tree(prim, indent=0) -> None:
    log("  " * indent + f"{prim.GetName()} ({prim.GetTypeName()}) - {prim.GetPath()}")
    if not prim.IsValid():
        log(f"[ERROR] Prim {prim.GetName()} not found in stage")
    for child in prim.GetChildren():
        log_prim_tree(child, indent + 1)

def validate_prims(prim) -> None:
        for p in stage.Traverse():
            log(f"Available prim: {p.GetPath()}")
        raise RuntimeError("Invalid ROBOT_PRIM")


def import_urdf(urdf_path:str, out_dir_path) -> None:
    import_config = URDFImporterConfig(
        urdf_path=urdf_path,
        usd_path=out_dir_path,
        merge_fixed_joints=False,
        merge_mesh=False,
        debug_mode=True,
        collision_from_visuals=False,
        collision_type="Convex Hull",
        allow_self_collision=False,
        robot_type="Wheeled",
        fix_base=False,
        link_density=None,
        joint_drive_type="force",
        joint_target_type="velocity",
        override_joint_stiffness=0.0,
        override_joint_damping=1000.0,
        run_asset_transformer=True,
        run_multi_physics_conversion=True,
    )

    importer = URDFImporter(import_config)
    output_path = importer.import_urdf()
    log("URDF File Imported")
    return output_path

def simulation_setup():
    SimulationManager.set_physics_dt(1.0/60.0)


if __name__ == "__main__":
    simulation_setup()

    if FRESH_IMPORT:
        usd_path = import_urdf(URDF_PATH, USD_OUTPUT_DIR)
        log(f"URDF->USD Output Path: {usd_path}")
    else:
        usd_path = TEST_USD_PATH
    
    success = omni.usd.get_context().open_stage(usd_path)
    if success:
        log("Successfully opened imported stage")
    else:
        msg = f"Couldn't open the imported urdf scene: {usd_path}"
        log(msg)
        raise Exception(msg)


    app_utils.play()
    log("Played")
    for i in range(100):
        simulation_app.update()

    simulation_app.close()

        


