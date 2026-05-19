from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
# from launch_ros.substitutions import FindPackageShare
from launch.substitutions import PathJoinSubstitution, Command, LaunchConfiguration
from launch.actions import SetEnvironmentVariable, IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.parameter_descriptions import ParameterValue
import os
from launch_ros.actions import Node
def generate_launch_description():

    """
    package path: it will return /install/<pkg_name>/share/<pkg_name>
    """
    unifiedx_pkg_path = get_package_share_directory('unifiedx_description') # return ros_ws/install/unifiedx_description/share/unifiedx_description


    """
    Create launch command argument named "my_xacro_model"
    """
    xacro_model=DeclareLaunchArgument(
        name="my_xacro_model",
        default_value=os.path.join(unifiedx_pkg_path,'urdf','unifiedx_vehicle.urdf.xacro')
    )

    """
    Convert xacro to urdf and storing converted urdf as string, but a string which is ros2 understandable which done by 'ParameterValue()'
    """
    urdf_converted_model = ParameterValue(
        value=Command(["xacro ", LaunchConfiguration(variable_name="my_xacro_model")]),
        value_type=str
    )


    """
    Set environment variables

    GZ_SIM_RESOURCE_PATH --> needs the path of the pkg unifiedx_description 
    which is in the /install folder so that it access all the 
    resource folders used in urdf like meshes, design, urdf-xacro 
    itself..etc
    """
    gz_sim_resource_path = SetEnvironmentVariable(
            name='GZ_SIM_RESOURCE_PATH',
            value=[unifiedx_pkg_path]
            ) # stores this path: /install/<pkg_name/share/<pkg_name>
    
    """
    Run python launch file "gz_sim.launch.py" with argument, within & through this launch file
    """
    ros_gz_sim_pkg_path = get_package_share_directory("ros_gz_sim") # returns /opt/ros/jazzy/ros_gz_sim
    gz_sim_launch_path = PathJoinSubstitution(
        [ros_gz_sim_pkg_path, 'launch', 'gz_sim.launch.py']
        )

    gz_sim_launch = IncludeLaunchDescription(
            PythonLaunchDescriptionSource(gz_sim_launch_path),
            launch_arguments={
                'gz_args': "-r empty.sdf",  # Replace with your own world file
                # 'gz_args': ["-v4 -r empty.sdf"],  # Replace with your own world file
                'on_exit_shutdown': 'True'
            }.items(),
        )
    

    """
    Robot publishing its state by reading its urdf model over topic /tf
    """
    """
    1. robot_state_publisher is the inbuilt ros package, it has the 
    node with the same name "robot_state_publisher" to get the access
    of the state of the robot.
    
    2. it takes the urdf file "robot_description" and then send 
    on /TF topic TF2 tool is provided by ros that handles 
    transformation matrixes for exach frames for fwd and Inv kinematics
    
    3. The parameter "robot_description" globally accessible 
    which is later used for spawning the robot
    """
    robot_state_publisher = Node(     
        package="robot_state_publisher",
        executable="robot_state_publisher",
        parameters=[{"robot_description": urdf_converted_model,   # robot_description is exact paramter name robot_state_publisher requires for passing the robot urdf
                     "use_sim_time": True}]      # it syncs the NODE to run according to the Gazebo simulation clock instead of real computer clock....therefore it hits the topic "/clock"
    )

    """
    Spawning my robo car
    """
    gz_spawn_launch_path = PathJoinSubstitution(
        [ros_gz_sim_pkg_path, 'launch', 'gz_spawn_model.launch.py']
        )
    spawn_model_description = IncludeLaunchDescription(
    PythonLaunchDescriptionSource(gz_spawn_launch_path),
    launch_arguments={
            # 'world': 'empty',
            'topic': 'robot_description',
            'entity_name': 'unifiedx_vehicle',
            'x': '0.0',
            'y': '0.0',
            'z': '2.0'
        }.items()
    )
    

    """
    1. bridging the msgs of Gazebo <--> ROS
    2. For bridging Ros and Gazebo for message transfering we need CLOCK of them to be synced
        - ROS run real system clock(wall clock), while Gazebo simulation clock run fast, slow, pause
    3. So synching clock we remap ROS clock topic with Gazebo clock topic through:
        /clock --> topic name
        @ --> remapping
        rosgraph_msgs/msg/Clock --> ROS message type
        gz.msgs.Clock --> GAZEBO message type
    """
    ros_gz_bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        arguments=[
            "/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock"
            ]
    )

    """
    ros_gz_bridge for establishing keyboard 
    """
    # keystroke_config_file_path=PathJoinSubstitution([unifiedx_pkg_path, 'config', 'keystroke_config.yaml'])
    # config_file_arg = DeclareLaunchArgument(
    #     name="config_file",
    #     default_value=keystroke_config_file_path
    # )
    
    # keyboard_stroke_node = Node(
    #     package="ros_gz_bridge",
    #     executable="parameter_bridge",
    #     parameters=[{
    #             'bridge_name': "mydemo_bridge",
    #             'config_file': LaunchConfiguration('config_file')
    #         }]

    # )

    # Add this BEFORE the return LaunchDescription
    vel_config_file_path=PathJoinSubstitution([unifiedx_pkg_path, 'config', 'cmd_vel_bridging.yaml'])
    config_file_arg = DeclareLaunchArgument(
        name="config_file",
        default_value=vel_config_file_path
    )
    parameter_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        parameters=[{
            'bridge_name': "mydemo_bridge",
            'config_file': LaunchConfiguration('config_file')
        }],
 
        output='screen',
    )

    """
    For controllers
    """
    controller_config_path = PathJoinSubstitution([unifiedx_pkg_path, 'config', 'gazebo_ros2_control.yaml'])
    # control_node=Node(
    #     package="controller_manager",
    #     executable="ros2_control_node",
    #     parameters=[controller_config_path],
    #     output="both",
    # )
    
    # Spawn diff_drive_controller
    spawn_diff_drive_controller = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["diff_drive_controller", "--param-file", controller_config_path],
        output="screen",
    )

    # Spawn joint_state_broadcaster  
    spawn_joint_state_broadcaster = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["joint_state_broadcaster"],
        output="screen",
    )


    return LaunchDescription([
        xacro_model, 
        gz_sim_resource_path, 
        gz_sim_launch,
        robot_state_publisher, 
        spawn_model_description, 
        ros_gz_bridge,
        config_file_arg,
        # # keyboard_stroke_node,
        parameter_bridge,
        # control_node,
        spawn_diff_drive_controller,
        spawn_joint_state_broadcaster


        ])
