# isaac_urdf_importer_minimal
This repo is part of a nvidia isaac sim discussions post.

## Steps to reproduce

Clone this repo to home. Have isaacsim 6.0.1 installed and enter the directory.

1) Export environment variables for the isaac's internal rclpy
```bash
export ROS_DISTRO=humble
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/jshah/isaacsim/exts/isaacsim.ros2.core/humble/lib
```

2)
```
./python.sh ~/isaac_urdf_importer_minimal/demo_main.py
```

## Notes

* logs from when I ran using the above steps are in the logs/ directory.
