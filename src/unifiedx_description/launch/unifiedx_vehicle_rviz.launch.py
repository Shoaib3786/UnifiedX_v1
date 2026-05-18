
from launch import LaunchDescription
from ament_index_python.packages import get_package_share_directory
import os
from launch.actions import DeclareLaunchArgument
from launch_ros.parameter_descriptions import ParameterValue
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():

    """
    Get the xacro file, making it CLI input
    """
    robot_description_directory = get_package_share_directory("unifiedx_description")
    xacro_model_path = DeclareLaunchArgument(
        name="model",   # CLI argument name "-model: #xacrofile-path"
        default_value=os.path.join(robot_description_directory,"urdf","unifiedx_vehicle.urdf.xacro"),    # default xcarofile_path if arg not provided in CLI
    )

    """
    Fetching the xacro path and converting to URDF(pure-XML)
    """
    robot_description_urdf = ParameterValue(    # it assign Command output a storage, so to later use it as value for ros2-parameter "robot_description" when defined it in the node.
        Command(["xacro ", LaunchConfiguration("model")]),   # at run time it looks "xacro /unifiedx_vehicle.urdf.xacro" --> this internally converts xacro to URDF
        value_type=str, # ros2 parameter except URDF(pure XML) content as a string content.
    )


    """
    Starting the node - robot_state_publisher, it takes robo urdf from the 
    parameter robot_description and also takes joint state from the 
    topic /joint_states and publish fwd kinematics on /tf and /tf_static
    """
    robot_state_publisher = Node(
        package = "robot_state_publisher",
        executable = "robot_state_publisher",
        parameters=[{"robot_description": robot_description_urdf}]
    )


    """
    Starting the node - joint_state_publisher_gui, for publishing joint positions 
    at topic /joint_states.
    - It display gui slider for userinput joint state used for testing purposes in Rviz.
    """
    joint_state_publisher_from_gui = Node(
        package="joint_state_publisher_gui",
        executable="joint_state_publisher_gui"
    )

    """
    To open rviz from Launch file itself, otherwise we
    can even start rviz explicitly from the terminal rviz2
    """
    rviz_node = Node(
        package="rviz2",        # ros2 pkg name in which node .py file is present
        executable="rviz2",     # talker node name given in the setup.py entry point.
        name="rviz2",           # DISCLAIMER: talker node name as per launch file otherwise it will assign random name to the node.
        output="screen",        # output screen means displaying the logs on the terminal instead of logging them in log file.
        arguments=["-d", os.path.join(robot_description_directory, "rviz2", "rviz2_vehicle_config.rviz")] # '-d' is directory to pass
    )



    return LaunchDescription([
        xacro_model_path,
        joint_state_publisher_from_gui,
        robot_state_publisher,
        rviz_node
    ])