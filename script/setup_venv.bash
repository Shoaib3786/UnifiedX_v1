#!/usr/bin/bash


# Source python venv
source ~/py_venv/ros2_unifiedX_pyvenv/bin/activate



# For making ROS accessible from any termianl(without sourcing below command everytime)
source /opt/ros/jazzy/setup.bash

# ROS Autocompletion
source /usr/share/colcon_argcomplete/hook/colcon-argcomplete.bash



# Source workspace roboArm
source ~/ros2_projects/unifiedx_rosws/install/setup.bash
