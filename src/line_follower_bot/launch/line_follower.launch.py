import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
import xacro 

def generate_launch_description():
    """
    This is the main launch file for the hackathon.
    It sequentially launches all required nodes to prevent race conditions.
    """
    
    # --- 1. Get all paths ---
    package_name = 'line_follower_bot'
    pkg_path = get_package_share_directory(package_name)
    
    world_path = os.path.join(pkg_path, 'worlds', 'line_world.sdf')
    xacro_file = os.path.join(pkg_path, 'description', 'my_bot.urdf.xacro')
    
    # --- 2. Process xacro to get the URDF string ---
    robot_description_string = xacro.process_file(xacro_file).toxml()

    # --- 3. Start Gazebo ---
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': f'-r {world_path}'}.items()
    )

    # --- 4. Start Robot State Publisher ---
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_description_string,
                     'use_sim_time': True}]
    )

    # --- 5. Spawn the robot entity ---
    spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        output='screen',
        arguments=['-string', robot_description_string,
                   '-entity', 'my_bot',
                   '-z', '0.075'] # Spawn 10cm above ground (chassis is 0.05m + 0.05m radius)
    )

    # --- 6. Spawn the Joint State Broadcaster ---
    # We use the correct Jazzy controller manager name: /gz_ros2_control
    spawn_jsb = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["joint_state_broadcaster", "--controller-manager", "/gz_ros2_control"],
        output="screen",
    )

    # --- 7. Spawn the Differential Drive Controller ---
    spawn_diff_drive = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["diff_drive_controller", "--controller-manager", "/gz_ros2_control"],
        output="screen",
    )

    # --- 8. Start the Line Follower Node (The "Brain") ---
    line_follower_node = Node(
        package=package_name,
        executable='line_follower', # This name comes from setup.py
        output='screen'
    )

    # === This is the Sequential Launch Chain ===
    # This prevents all race conditions and "Failed to acquire lock" errors.
    
    ld = LaunchDescription([
        gazebo,
        robot_state_publisher,
        spawn_entity  # This is the first trigger
    ])

    # After spawn_entity is done, start spawn_jsb
    ld.add_action(
        RegisterEventHandler(
            event_handler=OnProcessExit(
                target_action=spawn_entity,
                on_exit=[spawn_jsb]
            )
        )
    )

    # After spawn_jsb is done, start spawn_diff_drive
    ld.add_action(
        RegisterEventHandler(
            event_handler=OnProcessExit(
                target_action=spawn_jsb,
                on_exit=[spawn_diff_drive]
            )
        )
    )
    
    # After spawn_diff_drive is done, start the line_follower_node
    ld.add_action(
        RegisterEventHandler(
            event_handler=OnProcessExit(
                target_action=spawn_diff_drive,
                on_exit=[line_follower_node]
            )
        )
    )

    return ld

