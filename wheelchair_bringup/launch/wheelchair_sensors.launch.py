from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    GroupAction,
    IncludeLaunchDescription,
)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import (
    LaunchConfiguration,
    PathJoinSubstitution,
)
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    launch_arguments = [
        DeclareLaunchArgument(
            "use_rviz",
            default_value="True",
            description="Launch RViz2",
        ),
    ]

    use_rviz = LaunchConfiguration("use_rviz")

    camera_launch = GroupAction(
        scoped=True,
        forwarding=False,
        actions=[
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    PathJoinSubstitution(
                        [FindPackageShare("realsense2_camera"), "launch", "rs_launch.py"]
                    ),
                ),
                launch_arguments={}.items(),
            ),
        ],
    )

    livox_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution(
                [FindPackageShare("livox_ros_driver2"), "launch", "msg_MID360_launch.py"]
            ),
        ),
    )

    rviz_node = Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        output="log",
        arguments=[
            "-d",
            PathJoinSubstitution(
                [FindPackageShare("wheelchair_bringup"), "rviz", "sensors.rviz"]
            ),
        ],
        condition=IfCondition(use_rviz),
    )

    nodes = [
        camera_launch,
        livox_launch,
        rviz_node,
    ]

    return LaunchDescription(launch_arguments + nodes)