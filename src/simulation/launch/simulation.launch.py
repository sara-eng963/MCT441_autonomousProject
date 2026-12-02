
import os

from launch import LaunchDescription
from launch.actions import (
    IncludeLaunchDescription,
    SetEnvironmentVariable
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():

    pkg_share = get_package_share_directory('simulation')

    urdf_path = os.path.join(pkg_share, 'urdf', 'robot.urdf')
    world_path = os.path.join(pkg_share, 'worlds', 'lane_following.sdf')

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

    # Robot state publisher
    with open(urdf_path, 'r') as file:
        robot_description = file.read()

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{
            'robot_description': robot_description,
            'use_sim_time': True
        }],
        output='screen'
    )

    # Spawn robot in Gazebo
    spawn_robot = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-world', 'task1_lane',
            '-topic', 'robot_description',
            '-name', 'course_robot',
            '-x', '0.2',
            '-y', '0.0',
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
    return LaunchDescription([
        resource_path,
        gazebo,
        robot_state_publisher,
        spawn_robot,
        bridge
    ])
