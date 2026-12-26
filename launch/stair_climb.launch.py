"""Launch the BR controller with installed or user-supplied ROS parameters."""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

from ares_stair_climb.stair_climb_node import CHASSIS_VEL_TOPIC


def generate_launch_description():
    package = "ares_stair_climb"
    config = PathJoinSubstitution([FindPackageShare(package), "config", "stair_climb.yaml"])
    return LaunchDescription([
        DeclareLaunchArgument("config", default_value=config),
        DeclareLaunchArgument("use_sim_time", default_value="true"),
        DeclareLaunchArgument("clock_topic", default_value="/ares/env/clock"),
        DeclareLaunchArgument("chassis_vel_topic", default_value=CHASSIS_VEL_TOPIC),
        Node(
            package=package,
            executable="stair_climb_node",
            name=package,
            output="screen",
            parameters=[LaunchConfiguration("config"), {
                "use_sim_time": LaunchConfiguration("use_sim_time"),
                "chassis_vel_topic": LaunchConfiguration("chassis_vel_topic"),
            }],
            remappings=[("/clock", LaunchConfiguration("clock_topic"))],
        ),
    ])
