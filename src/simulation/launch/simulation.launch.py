
import os

from launch import LaunchDescription
from launch.actions import (
    IncludeLaunchDescription,
    SetEnvironmentVariable,
    DeclareLaunchArgument,
    OpaqueFunction
)
from launch.substitutions import LaunchConfiguration
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory


def launch_setup(context):

    pkg_share = get_package_share_directory('simulation')

    urdf_path = os.path.join(pkg_share, 'urdf', 'robot.urdf')

    # Select simulation task
    task = LaunchConfiguration('task').perform(context)

    if task == '1':
        world_file = 'lane_following.sdf'
        world_name = 'task1_lane'
        spawn_y = '0.0'
    else:
        world_file = 'obstacle_avoidance.sdf'
        world_name = 'task2_obstacles'
        spawn_y = '-0.21'

    world_path = os.path.join(pkg_share, 'worlds', world_file)

    # Gazebo resource paths
    resource_path = SetEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=os.pathsep.join([
            os.path.dirname(pkg_share),
            os.environ.get('GZ_SIM_RESOURCE_PATH', '')
        ])
    )

    # Launch Gazebo
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('ros_gz_sim'),
                'launch',
                'gz_sim.launch.py'
            )
        ),
        launch_arguments={
            'gz_args': f'-r {world_path}'
        }.items()
    )

    # Load robot description
    with open(urdf_path, 'r') as file:
        robot_description = file.read()

    # Robot state publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{
            'robot_description': robot_description,
            'use_sim_time': True
        }],
        output='screen'
    )

    # Spawn robot
    spawn_robot = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-world', world_name,
            '-topic', 'robot_description',
            '-name', 'course_robot',
            '-x', '0.2',
            '-y', spawn_y,
            '-z', '0.032'
        ],
        output='screen'
    )

    # ROS-Gazebo bridge
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
            '/model/course_robot/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
            '/model/course_robot/odometry@nav_msgs/msg/Odometry[gz.msgs.Odometry',
            '/model/course_robot/joint_state@sensor_msgs/msg/JointState[gz.msgs.Model'
        ],
        remappings=[
            ('/model/course_robot/cmd_vel', '/cmd_vel'),
            ('/model/course_robot/odometry', '/odom'),
            ('/model/course_robot/joint_state', '/joint_states')
        ],
        output='screen'
    )

    return [
        resource_path,
        gazebo,
        robot_state_publisher,
        spawn_robot,
        bridge
    ]


def generate_launch_description():

    return LaunchDescription([
        DeclareLaunchArgument(
            'task',
            default_value='1',
            choices=['1', '2'],
            description='Select simulation task'
        ),
        OpaqueFunction(function=launch_setup)
    ])
