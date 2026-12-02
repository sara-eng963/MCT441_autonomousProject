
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
from launch.conditions import IfCondition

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
            '/model/course_robot/joint_state@sensor_msgs/msg/JointState[gz.msgs.Model',
            '/imu/data@sensor_msgs/msg/Imu[gz.msgs.IMU',
            '/camera/image_raw@sensor_msgs/msg/Image[gz.msgs.Image',
            '/camera/camera_info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo',
            '/simulation/ultrasonic/front/scan@sensor_msgs/msg/Range[gz.msgs.LaserScan',
        ],

        remappings=[
            ('/model/course_robot/cmd_vel', '/cmd_vel'),
            ('/model/course_robot/odometry', '/odom'),
            ('/model/course_robot/joint_state', '/joint_states'),
            ('/simulation/ultrasonic/front/scan', '/ultrasonic/front'),
        ],
        output='screen'
    )
        # IMU static transform
    imu_tf = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        arguments=[
            '--x', '0.09',
            '--y', '0.0',
            '--z', '0.02',
            '--roll', '0.0',
            '--pitch', '0.0',
            '--yaw', '0.0',
            '--frame-id', 'base_link',
            '--child-frame-id', 'course_robot/base_link/imu_sensor'
        ],
        output='screen'
    )
    # Camera optical transform
    camera_tf = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        arguments=[
            '--x', '0.16',
            '--y', '0.0',
            '--z', '0.09',
            '--roll', '-2.0207963',
            '--pitch', '0.0',
            '--yaw', '-1.5707963',
            '--frame-id', 'base_link',
            '--child-frame-id', 'course_robot/base_link/front_camera'
        ],
        output='screen'
    )
        # Front ultrasonic sensor transform
    ultrasonic_tf = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        arguments=[
            '--x', '0.20',
            '--y', '0.0',
            '--z', '0.03',
            '--roll', '0.0',
            '--pitch', '0.0',
            '--yaw', '0.0',
            '--frame-id', 'base_link',
            '--child-frame-id',
            'course_robot/base_link/ultrasonic_front'
        ],
        output='screen'
    )
    camera_viewer = Node(
        package='rqt_image_view',
        executable='rqt_image_view',
        arguments=['/camera/image_raw'],
        condition=IfCondition(LaunchConfiguration('camera_view')),
        output='screen'
    )
    odom_tf_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='odom_tf_bridge',
        arguments=[
            '/model/course_robot/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V',
        ],
        remappings=[
            ('/model/course_robot/tf', '/tf'),
        ],
        condition=IfCondition(
            LaunchConfiguration('publish_odom_tf')
        ),
        output='screen'
    )

    return [
        resource_path,
        gazebo,
        robot_state_publisher,
        spawn_robot,
        bridge,
        imu_tf,
        camera_viewer,
        camera_tf,
        odom_tf_bridge,
        ultrasonic_tf
    ]


def generate_launch_description():

    return LaunchDescription([
        DeclareLaunchArgument(
            'task',
            default_value='1',
            choices=['1', '2'],
            description='Select simulation task'
        ),
        DeclareLaunchArgument(
            'camera_view',
            default_value='true',
            description='Display live camera feed'
        ),
        DeclareLaunchArgument(
            'publish_odom_tf',
            default_value='true',
            description='Publish wheel odometry TF'
        ),
        OpaqueFunction(function=launch_setup)
    ])
