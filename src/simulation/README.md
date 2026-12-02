# Simulation Package

## Overview

This package provides the simulation environment for the
Autonomous Systems course project using ROS 2 Jazzy,
Gazebo Harmonic and RViz2.

The simulation operates independently of the physical robot
and provides the sensor feedback and motion interfaces required
by the perception, localization and control packages.

## Features

- Differential-drive mobile robot with a front caster.
- Two simulation environments for the required project tasks.
- Simulated wheel encoder feedback.
- IMU sensor.
- Forward-facing RGB camera.
- Front ultrasonic sensor.
- Wheel-based odometry.
- Robot and sensor TF transformations.
- Independent RViz visualization.

## Package Structure

```text
simulation/
├── include/
│   └── simulation/
├── src/
├── launch/
│   ├── simulation.launch.py
│   └── rviz.launch.py
├── meshes/
├── urdf/
│   └── robot.urdf
├── worlds/
│   ├── lane_following.sdf
│   └── obstacle_avoidance.sdf
├── rviz/
│   └── simulation.rviz
├── CMakeLists.txt
├── package.xml
└── README.md
```

## Requirements

- Ubuntu 24.04
- ROS 2 Jazzy
- Gazebo Harmonic
- ros_gz_sim
- ros_gz_bridge
- robot_state_publisher
- tf2_ros
- RViz2
- rqt_image_view

Install package dependencies from the workspace root:

```bash
source /opt/ros/jazzy/setup.bash
rosdep install --from-paths src/simulation --ignore-src -r -y
```

## Build

From the workspace root:

```bash
colcon build --packages-select simulation --symlink-install
source install/setup.bash
```

## Running the Simulation

### Task 1 — Lane Following

A straight 10 m track with a single 40 cm lane.
The robot starts at the center of the lane.

```bash
ros2 launch simulation simulation.launch.py task:=1
```

### Task 2 — Obstacle Avoidance

A 10 m track with two 40 cm lanes and two obstacles:

- Right-lane obstacle at x = 4 m.
- Left-lane obstacle at x = 8 m.

The robot starts in the right lane.

```bash
ros2 launch simulation simulation.launch.py task:=2
```

### RViz Visualization

Run in a separate terminal:

```bash
source install/setup.bash
ros2 launch simulation rviz.launch.py
```

The saved RViz configuration includes:

- Robot model.
- TF frames.
- Odometry history.
- Ultrasonic range visualization.
- Live camera feed.

### Launch Arguments

| Argument | Default | Description |
|---|---|---|
| task | 1 | Select Task 1 or Task 2 |
| camera_view | true | Enable the separate camera viewer |
| publish_odom_tf | true | Publish wheel-based odometry TF |

When using RViz, the separate camera viewer can be disabled:

```bash
ros2 launch simulation simulation.launch.py task:=2 camera_view:=false
```

## ROS 2 Interfaces

| Topic | Message Type | Direction |
|---|---|---|
| /cmd_vel | geometry_msgs/msg/Twist | Input |
| /odom | nav_msgs/msg/Odometry | Output |
| /joint_states | sensor_msgs/msg/JointState | Output |
| /imu/data | sensor_msgs/msg/Imu | Output |
| /camera/image_raw | sensor_msgs/msg/Image | Output |
| /camera/camera_info | sensor_msgs/msg/CameraInfo | Output |
| /ultrasonic/front | sensor_msgs/msg/Range | Output |
| /tf | tf2_msgs/msg/TFMessage | Output |
| /tf_static | tf2_msgs/msg/TFMessage | Output |
| /clock | rosgraph_msgs/msg/Clock | Output |
| /robot_description | std_msgs/msg/String | Output |

Directions are relative to the simulation package.

All nodes interacting with the simulation should use
simulation time (`use_sim_time: true`).

## Robot Parameters

| Parameter | Value |
|---|---|
| Drive configuration | Differential drive |
| Wheel radius | 0.030 m |
| Wheel separation | 0.270 m |
| Forward direction | Positive X |
| Left direction | Positive Y |
| Upward direction | Positive Z |

## Sensor Configuration

| Sensor | Parameter | Value |
|---|---|---|
| IMU | Update rate | 100 Hz |
| Wheel feedback | Configured update rate | 50 Hz |
| Camera | Resolution | 640 x 480 |
| Camera | Update rate | 30 Hz |
| Camera | Horizontal FOV | 1.5 rad |
| Camera | Downward tilt | 0.45 rad |
| Ultrasonic | Update rate | 20 Hz |
| Ultrasonic | Field of view | 15 degrees |
| Ultrasonic | Minimum range | 0.02 m |
| Ultrasonic | Maximum range | 4.0 m |

Update rates refer to simulation time.

## TF Architecture

```text
odom
└── base_link
    ├── left_wheel_link
    ├── right_wheel_link
    ├── front_caster_link
    ├── course_robot/base_link/imu_sensor
    ├── course_robot/base_link/front_camera
    └── course_robot/base_link/ultrasonic_front
```

The camera frame follows the ROS optical frame convention.

The odom-to-base_link transformation is generated from
simulated wheel odometry.

When the localization package publishes its own odometry
transformation, disable the simulation's odometry TF:

```bash
ros2 launch simulation simulation.launch.py task:=2 publish_odom_tf:=false
```

This prevents conflicting TF publishers while preserving
the raw odometry topic.

## Integration with Other Packages

| Package | Simulation Interfaces |
|---|---|
| Perception | Camera images, camera information and ultrasonic range |
| Localization | IMU, wheel feedback and raw odometry |
| Control | Velocity commands through /cmd_vel |

The simulation package does not implement perception,
sensor fusion, autonomous decision-making or control algorithms.

## Manual Testing

### Forward Motion

```bash
ros2 topic pub --rate 10 /cmd_vel geometry_msgs/msg/Twist \
"{linear: {x: 0.2}, angular: {z: 0.0}}"
```

### Rotation

```bash
ros2 topic pub --rate 10 /cmd_vel geometry_msgs/msg/Twist \
"{linear: {x: 0.0}, angular: {z: 0.5}}"
```

### Stop

Terminate the continuous velocity publisher using Ctrl+C,
then send:

```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist \
"{linear: {x: 0.0}, angular: {z: 0.0}}"
```

### Sensor Inspection

```bash
ros2 topic echo /imu/data --once
ros2 topic echo /odom --once
ros2 topic echo /joint_states --once
ros2 topic echo /camera/camera_info --once
ros2 topic echo /ultrasonic/front --once
```

## Validation Results

| Test | Status |
|---|---|
| Task 1 environment | PASS |
| Task 2 environment | PASS |
| Robot spawning | PASS |
| Linear and rotational motion | PASS |
| Wheel encoder feedback | PASS |
| Odometry | PASS |
| IMU stationary and dynamic response | PASS |
| Camera image and calibration data | PASS |
| Ultrasonic obstacle detection | PASS |
| Ultrasonic dynamic response | PASS |
| Sensor TF transformations | PASS |
| RViz visualization | PASS |
| Independent launch files | PASS |

These results validate the simulation infrastructure and
sensor interfaces, not autonomous task completion.

## Known Limitations

- Sensor noise and covariance are not realistically modeled.
- Ultrasonic sensing is approximated using a narrow ray-based
  sensor and exposed as a single ROS Range measurement.
- The ultrasonic bridge reports infrared radiation metadata
  due to its conversion implementation.
- Ultrasonic measurements greater than max_range indicate
  no valid obstacle detection. A reading of 5.0 m was observed
  in the obstacle-free environment.
- Camera wall-clock publishing frequency depends on simulation
  performance. Approximately 16–18 Hz was observed during testing.
- Wheel-based odometry is not fused localization or independent
  ground truth.

## Development Status

The simulation infrastructure, sensor integration, RViz
visualization and environment regression testing are complete.

The package is ready for integration with the perception,
localization and control packages.